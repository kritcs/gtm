"""Blind Bank replication. Pre-registration written before the full run.

Primary comparison: train-half standardisation, predictive-probability ranking,
and E4. Give the four label budgets equal weight in the paired lift contrasts.
P1: PL lowers lift relative to L. Holds if the mean PL - L is strictly below 0.
P2: BO preserves lift relative to L. Holds if the mean BO - L is at least 0.
Append the contrasts and verdicts (1 = holds, 0 = fails) after the run. All other
cells and AUROC are reported without a hold/fail rule.

Expert-seed sensitivity (registered before the 30-draw run):
S1: The reference contrast of -1.45 falls in the central 80% of seed-level
PL - L lift contrasts for E4 at n=500 with train-half scaling and predictive
ranking. Holds if p10 <= -1.45 <= p90, using the label-averaged seed contrasts.
"""

import argparse
import resource
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.linalg import cho_solve, cholesky, solve_triangular
from scipy.special import expit, logit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CSV = ROOT / "data/raw/bank/bank-additional/bank-additional-full.csv"
DEFAULT_REPORT = ROOT / "results/replicate_pl_bank.md"
CATEGORICAL = ("marital", "education", "default", "housing", "loan", "contact", "poutcome")
NUMERIC = (
    "age", "campaign", "pdays", "previous", "emp.var.rate", "cons.price.idx",
    "cons.conf.idx", "euribor3m", "nr.employed",
)
BUDGETS = (0, 20, 100, 500)
EXPERTS = {"E1": 0.9, "E4": -0.5}
METHODS = ("L", "BO", "PL", "PL-cal")
RANKINGS = ("Predictive probability", "Posterior mean")
LABEL_SEEDS = tuple(range(62001, 62011))
EXPERT_SEEDS = (62101, 62102, 62103)
TIE_SEED = 62201
EXPERT_ANALYSIS_HEADING = "## Train-half expert-seed sensitivity"
EXPERT_REFERENCE = -1.45


def load_data(path):
    frame = pd.read_csv(path, sep=";", usecols=[*CATEGORICAL, *NUMERIC, "job", "y"])
    split = len(frame) // 2
    columns = [frame[list(NUMERIC)].to_numpy(dtype=float)]
    for name in CATEGORICAL:
        codes, levels = pd.factorize(frame[name], sort=True, use_na_sentinel=False)
        # Sorted codes also give the level-name tie order, with missing last.
        counts = np.bincount(codes[:split], minlength=len(levels))
        frequent = sorted(np.flatnonzero(counts), key=lambda code: (-counts[code], code))[:20]
        indicators = codes[:, None] == np.asarray(frequent)[None, :]
        columns.extend((indicators, ~indicators.any(axis=1, keepdims=True)))

    features = np.column_stack(columns)
    job, _ = pd.factorize(frame["job"], sort=True, use_na_sentinel=False)
    outcomes = frame["y"].eq("yes").to_numpy(dtype=float)
    return (
        features[:split], features[split:], job[:split], job[split:],
        outcomes[:split], outcomes[split:],
    )


def standardised_features(train, pool):
    constant = train.max(axis=0) == train.min(axis=0)
    mean = np.where(constant, train[0], train.mean(axis=0))
    variance = train.var(axis=0)
    train_scaled = (pool - mean) / np.where(constant, 1.0, np.sqrt(variance))
    # A column with one unique value can acquire a tiny computed SD from rounding.
    varying = pool.max(axis=0) != pool.min(axis=0)
    kept = pool[:, varying]
    pool_scaled = np.clip((kept - kept.mean(axis=0)) / kept.std(axis=0), -10.0, 10.0)
    return {"Train half": train_scaled, "Pool": pool_scaled}


def expert_scores(true_logits, rho, rng):
    z = true_logits - true_logits.mean()
    z /= z.std()
    noise = rng.standard_normal(len(z))
    noise -= noise.mean()
    noise -= z * (noise @ z) / (z @ z)
    noise /= noise.std()
    scores = rho * z + np.sqrt(1 - rho**2) * noise
    return (scores - scores.mean()) / scores.std()


def make_beliefs(train_job, pool_job, train_y, expert_seeds=EXPERT_SEEDS):
    levels = max(train_job.max(), pool_job.max()) + 1
    counts = np.bincount(train_job, minlength=levels)
    positives = np.bincount(train_job, weights=train_y, minlength=levels)
    true_logits = logit((positives + 1) / (counts + 2))
    true_sd = true_logits[pool_job].std()
    beliefs = {}
    for expert, rho in EXPERTS.items():
        beliefs[expert] = []
        for seed in expert_seeds:
            scores = expert_scores(true_logits, rho, np.random.default_rng(seed))
            logits = true_sd * scores[pool_job]
            beliefs[expert].append(logits - logits.mean())
    return beliefs


def fit_map(design, targets, prior_mean, precision):
    """Return the MAP and a Cholesky factor of the posterior precision."""
    def objective(coef, logits):
        error = coef - prior_mean
        loss = (1 - targets) * np.logaddexp(0.0, logits) + targets * np.logaddexp(0.0, -logits)
        return loss.sum() + 0.5 * (precision * error) @ error

    coef = prior_mean.copy()
    logits = design @ coef
    value = objective(coef, logits)
    for _ in range(100):
        prob = expit(logits)
        curvature = prob * expit(-logits)
        hessian = design.T @ (curvature[:, None] * design) + np.diag(precision)
        factor = cholesky(hessian, lower=True, check_finite=False)
        residual = (1 - targets) * prob - targets * expit(-logits)
        gradient = design.T @ residual + precision * (coef - prior_mean)
        step = cho_solve((factor, True), gradient, check_finite=False)
        descent = gradient @ step
        if descent <= 1e-20:
            return coef, factor

        logit_step = design @ step
        rate = 1.0
        for _ in range(50):
            next_coef = coef - rate * step
            next_logits = logits - rate * logit_step
            next_value = objective(next_coef, next_logits)
            roundoff = 8 * np.finfo(float).eps * max(1.0, abs(value))
            if next_value <= value - 1e-4 * rate * descent + roundoff:
                coef, logits, value = next_coef, design @ next_coef, next_value
                break
            rate *= 0.5
        else:
            raise RuntimeError("Newton line search did not converge")
    raise RuntimeError("Newton MAP did not converge")


def ranking_metrics(scores, y, tie_order):
    order = np.lexsort((tie_order, -scores))
    ranked = y[order]
    lift = ranked[:100].mean() / ranked.mean()
    cumulative_negatives = np.cumsum(1 - ranked)
    negatives_below = cumulative_negatives[-1] - cumulative_negatives[ranked == 1]
    auc = negatives_below.sum() / (ranked.sum() * cumulative_negatives[-1])
    return lift, auc


def evaluate(fit_design, targets, score_design, y, ties, prior_mean, precision):
    coef, factor = fit_map(fit_design, targets, prior_mean, precision)
    mean = score_design @ coef
    whitened = solve_triangular(factor, score_design.T, lower=True, check_finite=False)
    variance = np.einsum("ij,ij->j", whitened, whitened)
    predictive = expit(mean / np.sqrt(1 + np.pi * variance / 8))
    return np.array([ranking_metrics(scores, y, ties) for scores in (predictive, mean)])


def run_grid(feature_sets, train_y, pool_y, beliefs, *, by_expert_seed=False):
    base_logit = logit(train_y.mean())
    ties = np.random.default_rng(TIE_SEED).permutation(len(pool_y))
    samples = [np.random.default_rng(seed).permutation(len(pool_y)) for seed in LABEL_SEEDS]
    results = {}
    seed_shape = (len(next(iter(beliefs.values()))),) if by_expert_seed else ()
    for scaler, features in feature_sets.items():
        n_features = features.shape[1]
        design = np.column_stack((np.ones(len(pool_y)), features))
        prior_mean = np.r_[base_logit, np.zeros(n_features)]
        precision = np.r_[1 / 1.5**2, np.full(n_features, n_features, dtype=float)]
        bo_mean = np.r_[prior_mean, 0.5]
        bo_precision = np.r_[precision, 1 / 0.5**2]
        bo_designs = {
            expert: [np.column_stack((design, logits)) for logits in experts]
            for expert, experts in beliefs.items()
        }
        for n in BUDGETS:
            cells = np.empty((len(samples), len(EXPERTS), *seed_shape, len(METHODS), len(RANKINGS), 2))
            for draw, sample in enumerate(samples):
                labeled = np.sort(sample[:n])
                unlabeled = np.ones(len(pool_y), dtype=bool)
                unlabeled[labeled] = False
                score_y, score_ties = pool_y[unlabeled], ties[unlabeled]
                labeled_y = pool_y[labeled]
                score_design = design[unlabeled]
                baseline = evaluate(
                    design[labeled], labeled_y, score_design, score_y, score_ties,
                    prior_mean, precision,
                )
                for expert_index, (expert, expert_draws) in enumerate(beliefs.items()):
                    contrasts = []
                    for logits, bo_design in zip(expert_draws, bo_designs[expert], strict=True):
                        bo = evaluate(
                            bo_design[labeled], labeled_y, bo_design[unlabeled], score_y,
                            score_ties, bo_mean, bo_precision,
                        )
                        pseudo_results = []
                        for offset in (0.0, base_logit):
                            targets = expit(offset + logits)
                            targets[labeled] = labeled_y
                            pseudo_results.append(evaluate(
                                design, targets, score_design, score_y, score_ties,
                                prior_mean, precision,
                            ))
                        contrasts.append(np.array([bo, *pseudo_results]) - baseline)
                    if by_expert_seed:
                        cells[draw, expert_index, :, 0] = 0.0
                        cells[draw, expert_index, :, 1:] = contrasts
                    else:
                        cells[draw, expert_index, 0] = baseline
                        cells[draw, expert_index, 1:] = np.mean(contrasts, axis=0)
            results[scaler, n] = cells
            print(f"{scaler}, n={n} complete", flush=True)
    return results


def report_text(results, feature_sets, train_y, pool_y, seconds, peak_mib, expert_seeds=EXPERT_SEEDS):
    expert_count = "three" if len(expert_seeds) == 3 else str(len(expert_seeds))
    lines = [
        "# Bank pseudo-label replication",
        "",
        "## Interpretations",
        "",
        "- Train scaling divides by population SD, using 1 for zero-variance columns. "
        "Pool scaling divides by population SD after dropping constant columns, then clips to ±10.",
        "- The superseded run divided by train-half population variance. The tables below use "
        "the corrected SD divisor.",
        "- Job levels span both halves, with null as its own level. A level absent from the train "
        "half gets a smoothed rate of 1/2. The CSV's `unknown` values are treated as literal levels.",
        "- Each label seed gives one uniform permutation and nested prefixes across label budgets. "
        f"The {expert_count} expert seeds are shared across reliabilities, budgets and scalers. "
        "The same fixed row order breaks ties for lift and AUROC.",
        "- The coefficient prior uses the number of H columns for all methods. Each PL fit uses "
        "one weight-1 target per row, using the observed outcome for labeled rows.",
        "",
        f"Label seeds {LABEL_SEEDS[0]}–{LABEL_SEEDS[-1]}. "
        f"Expert seeds {', '.join(map(str, expert_seeds))}. Tie seed {TIE_SEED}.",
        "",
        f"Train rows {len(train_y):,}, positives {int(train_y.sum()):,}. "
        f"Pool rows {len(pool_y):,}, positives {int(pool_y.sum()):,}. "
        f"H columns {feature_sets['Train half'].shape[1]} (train half), "
        f"{feature_sets['Pool'].shape[1]} (pool).",
        "",
        "Cells give lift@100 / AUROC as mean ± SE over 10 label draws, "
        f"after averaging the {expert_count} paired expert draws.",
    ]
    for scaler in feature_sets:
        for ranking_index, ranking in enumerate(RANKINGS):
            lines.extend([
                "", f"## {scaler} · {ranking}", "",
                "| Expert | Method | n = 0 | n = 20 | n = 100 | n = 500 |",
                "|---|---|---:|---:|---:|---:|",
            ])
            for expert_index, expert in enumerate(EXPERTS):
                for method_index, method in enumerate(METHODS):
                    values = []
                    for n in BUDGETS:
                        draws = results[scaler, n][:, expert_index, method_index, ranking_index]
                        means = draws.mean(axis=0)
                        errors = draws.std(axis=0, ddof=1) / np.sqrt(len(draws))
                        values.append(" / ".join(
                            f"{mean:.4f} ± {se:.4f}" for mean, se in zip(means, errors, strict=True)
                        ))
                    label = "L" if method == "L" else f"{method} − L"
                    lines.append(f"| {expert} | {label} | {' | '.join(values)} |")

    e4_index = tuple(EXPERTS).index("E4")
    bo = np.mean([results["Train half", n][:, e4_index, 1, 0, 0].mean() for n in BUDGETS])
    pl = np.mean([results["Train half", n][:, e4_index, 2, 0, 0].mean() for n in BUDGETS])
    lines.extend([
        "", "## Runtime and peak memory", "",
        f"Wall time {seconds:.2f} s. Peak RSS {peak_mib:.2f} MiB.",
        "", "## Scoring (written after the run)", "",
        "### implementer's own predictions (not part of the brief)", "",
        "| Prediction | Mean lift contrast | Score (1 = holds, 0 = fails) |",
        "|---|---:|---:|",
        f"| P1 | {pl:.4f} | {int(pl < 0)} |",
        f"| P2 | {bo:.4f} | {int(bo >= 0)} |",
        "",
    ])
    return "\n".join(lines)


def expert_analysis_text(results, expert_seeds, seconds, peak_mib):
    label_averaged = {n: results["Train half", n].mean(axis=0) for n in BUDGETS}
    lines = [
        EXPERT_ANALYSIS_HEADING,
        "",
        f"{len(expert_seeds)} expert draws (seeds {expert_seeds[0]}–{expert_seeds[-1]}) "
        f"reuse the {len(LABEL_SEEDS)} label draws above. Each expert draw is paired with L "
        "within label draw and then averaged over label draws. Cells give the mean / sample SD / "
        "10th percentile / 90th percentile across expert draws. L − L is zero in every cell.",
        "",
        "In PL and PL-cal, each labelled row contributes only its observed outcome at weight 1. "
        "The fit assigns one pseudo-label at weight 1 to each unlabelled row.",
    ]
    for ranking_index, ranking in enumerate(RANKINGS):
        for metric_index, metric in enumerate(("Lift@100", "AUROC")):
            lines.extend([
                "", f"### {ranking} · {metric}", "",
                "| Expert | n | BO − L | PL − L | PL-cal − L |",
                "|---|---:|---:|---:|---:|",
            ])
            for expert_index, expert in enumerate(EXPERTS):
                for n in BUDGETS:
                    draws = label_averaged[n][expert_index, :, 1:, ranking_index, metric_index]
                    p10, p90 = np.percentile(draws, (10, 90), axis=0)
                    stats = zip(draws.mean(axis=0), draws.std(axis=0, ddof=1), p10, p90, strict=True)
                    cells = [" / ".join(f"{value:.4f}" for value in method) for method in stats]
                    lines.append(f"| {expert} | {n} | {' | '.join(cells)} |")

    e4_index = tuple(EXPERTS).index("E4")
    pl_index = METHODS.index("PL")
    p10, p90 = np.percentile(label_averaged[500][e4_index, :, pl_index, 0, 0], (10, 90))
    lines.extend([
        "", f"Wall time {seconds:.2f} s. Peak RSS {peak_mib:.2f} MiB.",
        "", "### Scoring (written after the run)", "",
        "| Prediction | Reference lift contrast | Score (1 = holds, 0 = fails) |",
        "|---|---:|---:|",
        f"| S1 | {EXPERT_REFERENCE:.2f} | {int(p10 <= EXPERT_REFERENCE <= p90)} |",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--out", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--expert-seeds", type=int, default=len(EXPERT_SEEDS), metavar="K",
                        help="use K expert draws, starting with the original seeds (default: %(default)s)")
    parser.add_argument("--expert-analysis", action="store_true",
                        help="run train-half scaling and add seed-level summaries to an existing report")
    args = parser.parse_args()
    if args.expert_seeds < 1:
        parser.error("--expert-seeds must be positive")
    if args.expert_analysis and args.expert_seeds < 2:
        parser.error("--expert-analysis requires at least two expert draws")
    if args.expert_analysis and not args.out.is_file():
        parser.error("--expert-analysis requires an existing report at --out")
    expert_seeds = tuple(range(EXPERT_SEEDS[0], EXPERT_SEEDS[0] + args.expert_seeds))

    start = perf_counter()
    train, pool, train_job, pool_job, train_y, pool_y = load_data(args.csv)
    features = standardised_features(train, pool)
    if args.expert_analysis:
        features = {"Train half": features["Train half"]}
    beliefs = make_beliefs(train_job, pool_job, train_y, expert_seeds)
    results = run_grid(features, train_y, pool_y, beliefs, by_expert_seed=args.expert_analysis)
    seconds = perf_counter() - start
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_mib = rss / (1024**2 if sys.platform == "darwin" else 1024)
    if args.expert_analysis:
        existing_report = args.out.read_text(encoding="utf-8")
        original_report, _, _ = existing_report.partition(f"\n{EXPERT_ANALYSIS_HEADING}\n")
        analysis = expert_analysis_text(results, expert_seeds, seconds, peak_mib)
        report = f"{original_report.rstrip()}\n\n{analysis}"
    else:
        report = report_text(results, features, train_y, pool_y, seconds, peak_mib, expert_seeds)
    args.out.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
