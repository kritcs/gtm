"""Projected expert injection, pre-registered in round5_preregistration.md (Amendment 8).

Use paired lift point estimates under posterior-mean ranking.
A8.1 holds if BO+proj's B at n=0 is at least BO's B + 0.2 on Bank and Hillstrom.
A8.2 holds if BO+proj's W is at most 0.15 at every n>=20 on all three datasets.
A8.3 holds if BO+proj's W at n=0 exceeds BO's W on Bank or Hillstrom.
A8.4 holds if no PL-cal weight has both B higher by >0.05 and W lower by >0.05
than BO+proj at n in {5, 20, 100} on any of the three datasets.
A8.5 holds if BO+proj's expert spread at n=20 is at most half of PL-cal-1000's
on Bank and Hillstrom.
A8.6 holds if BO+proj's B at n=0 is at least max(BO's B, PROJ's B) - 0.05
on Bank and Hillstrom.
If A8.1 or A8.2 fails, BO+proj is not carried forward. Claude scores the predictions.

Usage: OMP_NUM_THREADS=2 .venv/bin/python scripts/round5_proj.py --dataset trial --expert-draws 30 --out results/round5_proj_trial
"""

from __future__ import annotations

import argparse
import gzip
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag
from scipy.special import logit
from threadpoolctl import threadpool_limits

if __package__:
    from . import round5_tierC1x as c1x
else:
    import round5_tierC1x as c1x

from fprior.inject import MU_B, S_B, MIX_W, MIX_S0, Model

c1 = c1x.c1
DATASETS = ("trial", "bank", "hill")
EXPERTS = ("E1", "E1sh", "E4", "E0")
EXPERT_DRAWS = 30
MAX_RUNTIME_SECONDS = 90 * 60
PL_METHODS = tuple(f"PL-cal-{weight}" for weight in c1x.PL_WEIGHTS)
METHODS = ("L", "BO", "BO-MIX", "BO+proj", "BO+proj-MIX", "PROJ", *PL_METHODS)


def project_expert(Hc, ridge_gram, expert_logit):
    """Pool ridge fit with ridge 1, rescaled to the expert's pool SD."""
    projected = Hc @ np.linalg.solve(ridge_gram, Hc.T @ expert_logit)
    if np.ptp(projected) == 0 or np.ptp(expert_logit) == 0:
        return np.zeros_like(projected), True
    sd = projected.std()
    if sd == 0:
        return np.zeros_like(projected), True
    return projected * (expert_logit.std() / sd), False


def trust_model(base, columns, mean, sd):
    q = len(columns)
    return Model(np.column_stack((base.Z, *columns)), np.r_[base.mu, np.full(q, mean)],
                 block_diag(base.Sigma, np.eye(q) * sd**2))


def expert_models(base, expert_logit, projected):
    projection_column = projected - projected.mean()
    bo = trust_model(base, (expert_logit,), MU_B, S_B)
    bo_proj = trust_model(base, (expert_logit, projection_column), MU_B, S_B)
    calibrated = c1x.calibrated_pl(base, expert_logit, base.mu[0])
    return {
        "BO": [(1.0, bo)],
        "BO-MIX": [(MIX_W, bo), (1 - MIX_W, trust_model(base, (expert_logit,), 0.0, MIX_S0))],
        "BO+proj": [(1.0, bo_proj)],
        "BO+proj-MIX": [(MIX_W, bo_proj),
                        (1 - MIX_W, trust_model(base, (expert_logit, projection_column), 0.0, MIX_S0))],
        "PROJ": [(1.0, trust_model(base, (projection_column,), MU_B, S_B))],
        **{name: calibrated[name] for name in PL_METHODS},
    }


def run(dataset, expert_draws=EXPERT_DRAWS):
    started = time.monotonic()
    _, outcome, hidden, public, metadata, training = c1.prepare(dataset, training_rows=lambda _: slice(None))
    split = metadata["split"]
    intercept = logit(split["train_pos"] / split["train_rows"])
    cap = metadata["test_pool_cap"]
    pool_size = min(cap, len(outcome)) if cap else len(outcome)
    if pool_size <= max(c1.NS) or hidden is None or public is None:
        raise ValueError("The dataset cannot support the registered label sets and expert dimensions")
    raw_test = training.raw_test
    del training
    print(f"{dataset}: prepared {len(outcome)} evaluation rows", flush=True)

    rows = []
    zero_projections = dict.fromkeys(EXPERTS, 0)
    draws_started = time.monotonic()
    for label_draw in range(c1.LABEL_DRAWS):
        draw_started = time.monotonic()
        pool, label_order, tie_order = c1.draw_pool(dataset, len(outcome), pool_size, label_draw)
        y = outcome[pool]
        H, _ = c1x.pool_features(raw_test[pool])
        Hc = H - H.mean(axis=0)
        ridge_gram = Hc.T @ Hc + np.eye(Hc.shape[1])
        base = c1.label_model(H, intercept)

        def metrics(components, idx, eval_idx, y_label, k):
            score = c1x.fit_scores(components, idx, y_label)["mean"]
            result = c1.measure(score[eval_idx], y[eval_idx], tie_order[eval_idx], k)
            return {"lift": result["lift"], "auroc": result["auroc"]}

        slices = []
        for idx, eval_idx, y_label, common in c1.slice_draw(dataset, label_draw, label_order, y, cap):
            k = common["k"]
            baseline = metrics(base, idx, eval_idx, y_label, k)
            slices.append((idx, eval_idx, y_label, k, baseline))

        for expert_draw in range(expert_draws):
            beliefs = c1.draw_experts(dataset, hidden, public, pool, label_draw, expert_draw)
            for expert in EXPERTS:
                belief, = beliefs[expert]
                expert_logit = belief - belief.mean()
                projected, zero = project_expert(Hc, ridge_gram, expert_logit)
                zero_projections[expert] += int(zero)
                specs = expert_models(base[0][1], expert_logit, projected)
                for idx, eval_idx, y_label, k, baseline in slices:
                    common = dict(dataset=dataset, expert=expert, n=len(idx), label_draw=label_draw,
                                  expert_draw=expert_draw)
                    rows.append(dict(common, method="L", **baseline))
                    rows.extend(dict(common, method=method, **metrics(model, idx, eval_idx, y_label, k))
                                for method, model in specs.items())
        completed = label_draw + 1
        now = time.monotonic()
        elapsed = now - draws_started
        projected_runtime = draws_started - started + elapsed * c1.LABEL_DRAWS / completed
        print(f"{dataset}: finished label draw {completed}/{c1.LABEL_DRAWS} in {now - draw_started:.2f}s "
              f"(projected total {projected_runtime / 60:.1f} min)", flush=True)
        if completed < c1.LABEL_DRAWS and projected_runtime > MAX_RUNTIME_SECONDS:
            raise RuntimeError(f"{dataset} projected runtime exceeds 90 minutes")
    return dict(dataset=dataset, rows=rows, expert_draws=expert_draws, seed=c1.SEED,
                pool_size=pool_size, zero_projections=zero_projections)


def frontier(rows, expert_draws):
    """Pair within each draw, then average labels before summarising across experts."""
    values = np.full((len(METHODS), len(EXPERTS), len(c1.NS), expert_draws, c1.LABEL_DRAWS), np.nan)
    for row in rows:
        key = (METHODS.index(row["method"]), EXPERTS.index(row["expert"]), c1.NS.index(row["n"]),
               row["expert_draw"], row["label_draw"])
        if not np.isnan(values[key]):
            raise ValueError(f"Duplicate row for {key}")
        values[key] = row["lift"]
    if not np.isfinite(values).all():
        raise ValueError("The frontier requires a finite lift for every registered row")

    good, placebo, wrong = (EXPERTS.index(name) for name in ("E1", "E1sh", "E4"))
    baseline = values[METHODS.index("L")]
    benefit = (values[:, good] - baseline[good]).mean(axis=-1)
    net = (values[:, good] - values[:, placebo]).mean(axis=-1)
    harm = (baseline[wrong] - values[:, wrong]).mean(axis=-1)
    for m, method in enumerate(METHODS):
        for j, n in enumerate(c1.NS):
            samples = (benefit[m, j], net[m, j], harm[m, j])
            cells = [f"{sample.mean():.6f} ± {sample.std(ddof=1) / np.sqrt(expert_draws):.6f}"
                     for sample in samples]
            cells += [f"{np.percentile(harm[m, j], 90):.6f}", f"{harm[m, j].std(ddof=1):.6f}"]
            yield f"| {method} | {n} | " + " | ".join(cells) + " |"


def write_report(path, result_paths):
    datasets = {"trial": "Trial", "bank": "Bank", "hill": "Hillstrom"}
    lines = ["# Round 5 Amendment 8 — Projected expert injection", "",
             "Lift at 100 from posterior-mean logits. Differences are paired within label draws and",
             "averaged over 10 label draws before summarising across 30 expert draws. Negative W",
             "indicates higher lift than L. W90 uses the linearly interpolated 90th percentile.", "",
             "Hillstrom uses the registered random split within a single campaign (Amendment 6).", "",
             "| Dataset | Pool rows | Result rows | Runtime (s) | Peak RSS (GiB) | Zero projections E1 / E1sh / E4 / E0 |",
             "|---|---:|---:|---:|---:|---:|"]
    tables = []
    for result_path in result_paths:
        with gzip.open(result_path, "rt", encoding="utf-8") as handle:
            result = json.load(handle)
        dataset = datasets[result["dataset"]]
        zeros = " / ".join(str(result["zero_projections"][expert]) for expert in EXPERTS)
        lines.append(f"| {dataset} | {result['pool_size']:,} | {len(result['rows']):,} | "
                     f"{result['runtime_seconds']:.2f} | {result['peak_rss_bytes'] / 2**30:.2f} | {zeros} |")
        tables.extend(["", f"## {dataset}", "", "| Method | n | B ± SE | Bnet ± SE | W ± SE | W90 | Expert SD |",
                       "|---|---:|---:|---:|---:|---:|---:|",
                       *frontier(result["rows"], result["expert_draws"])])
    lines.extend(tables)
    lines.extend(["", "## Implementer questions", "",
                  "Claude confirmed before the run that B, Bnet, and W use the sample SD over the 30 expert draws",
                  "divided by √30. W90 and the across-expert sample SD are reported as descriptive point values.",
                  "Point estimates decide the registered predictions."])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=DATASETS, required=True)
    parser.add_argument("--expert-draws", type=int, default=EXPERT_DRAWS)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.expert_draws < 1:
        parser.error("--expert-draws must be positive")
    started = time.monotonic()
    with threadpool_limits(limits=2):
        result = run(args.dataset, args.expert_draws)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_bytes = peak if sys.platform == "darwin" else peak * 1024
    result.update(runtime_seconds=time.monotonic() - started, peak_rss_bytes=peak_bytes)
    out = args.out if args.out.name.endswith(".json.gz") else args.out.with_suffix(".json.gz")
    temp = out.with_suffix(".gz.tmp")
    with gzip.open(temp, "wt", encoding="utf-8") as handle:
        json.dump(result, handle, allow_nan=False)
        handle.write("\n")
    temp.replace(out)
    print(f"{out}: {len(result['rows'])} rows, {result['runtime_seconds']:.2f}s, "
          f"{peak_bytes / 2**30:.2f} GiB RSS", flush=True)


if __name__ == "__main__":
    main()
