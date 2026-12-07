"""Round 5 Tier C1x, pre-registered in results/round5_preregistration.md (Amendment 7).

Point estimates decide. Use pool features and mean ranking unless stated.
C7.1 holds if Bank L at n=0 by p falls by at least 1.0 lift from 3.58.
C7.2 holds if BO(E1) - BO(E1sh) at n=0 is larger by mean than by p on at least 3 of 4 datasets.
C7.3 holds if PAST+L matches or beats BO(E1) in lift at every n on at least 3 of 4 datasets.
C7.4 holds if PAST+BO(E1) - PAST+BO(E1sh) at n=0 is at least 0.1 on at most 1 of 4 datasets.
C7.5 holds if at n=500 with E4 on Bank and Hillstrom even the best PL variant loses at least 0.3
lift to L, while BO loses at most 0.1. Failure withdraws the pseudo-label robustness counterexample.
C7.6 holds if with E1 and n>=100 no PL variant beats BO by more than 0.1 on any dataset.
This script records metrics for Claude's scoring.

Usage: OMP_NUM_THREADS=2 .venv/bin/python scripts/round5_tierC1x.py --dataset trial --out results/round5_tierC1x_trial
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.special import expit, logit
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

if __package__:
    from . import round5_tierC1 as c1
else:
    import round5_tierC1 as c1

from fprior.inject import W_PL, fit_mixture, fit_model, method_specs, predictive_p

DATASETS = ("trial", "bank", "hill", "hm")
EXPERTS = ("E1", "E1sh", "E0", "E4", "E2")
PL_WEIGHTS = (10, 100, 1000)
CLIP = 10.0
HM_TRAIN_CAP = 200_000
HM_TRAIN_SEED = c1.SEED


def training_rows(dataset, n_rows):
    if dataset == "hm" and n_rows > HM_TRAIN_CAP:
        rng = np.random.default_rng(HM_TRAIN_SEED)
        return np.sort(rng.choice(n_rows, HM_TRAIN_CAP, replace=False))
    return slice(None)


def clip_columns(H):
    max_abs = np.max(np.abs(H), axis=0)
    clipped = np.clip(H, -CLIP, CLIP)
    return clipped, {
        "max_abs": max_abs.tolist(),
        "max_abs_clipped": np.minimum(max_abs, CLIP).tolist(),
        "n_clipped": np.count_nonzero(np.abs(H) > CLIP, axis=0).tolist(),
    }


def pool_features(encoded):
    # An exactly constant column can have a nonzero computed SD after rounding the mean.
    keep = np.ptp(encoded, axis=0) > 0
    retained = encoded[:, keep]
    scaled = np.zeros_like(encoded, dtype=float)
    scaled[:, keep] = (retained - retained.mean(axis=0)) / retained.std(axis=0)
    clipped, audit = clip_columns(scaled)
    audit["dropped"] = (~keep).tolist()
    return clipped[:, keep], audit


def fit_scores(components, idx, y):
    p, weights, fits = fit_mixture(components, idx, y)
    mean = sum(weight * fit.mean_logit for weight, fit in zip(weights, fits))
    return {"p": p, "mean": mean}


def fit_past(H_train, y_train, H_test, intercept):
    model = c1.label_model(H_train, intercept)[0][1]
    fit = fit_model(model, np.arange(len(y_train)), y_train)
    Z = np.column_stack((np.ones(len(H_test)), H_test))
    test_fit = replace(fit, mean_logit=Z @ fit.w, var_logit=np.einsum("ij,jk,ik->i", Z, fit.cov, Z))
    gbm = HistGradientBoostingClassifier(max_iter=200, early_stopping=True, validation_fraction=0.1, random_state=0)
    gbm.fit(H_train, y_train)
    return {"PAST-LR": {"p": predictive_p(test_fit), "mean": test_fit.mean_logit},
            "PAST-GBM": {"p": gbm.predict_proba(H_test)[:, 1]}}


def residual_specs(components, past_logit):
    shifted = []
    for weight, model in components:
        mu = model.mu.copy()
        mu[0] = 0.0
        shifted.append((weight, replace(model, mu=mu, offset=past_logit)))
    return shifted


def calibrated_pl(model, expert_logit, intercept):
    targets = expit(intercept + expert_logit)
    specs = {"PL-cal": [(1.0, replace(model, pl=(targets, W_PL)))]}
    for total in PL_WEIGHTS:
        specs[f"PL-cal-{total}"] = [(1.0, replace(model, pl=(targets, total / len(targets))))]
    return specs


def expert_specs(H_pool, H_train, belief, intercept, past_logit):
    pool = method_specs(H_pool, belief, 1 / H_pool.shape[1], (intercept, 1.5),
                        names=("FT", "BO", "BO-MIX", "PL"))
    train = method_specs(H_train, belief, 1 / H_train.shape[1], (intercept, 1.5), names=("BO", "PL"))
    # BO's last design column is the same centred logit that method_specs gives to PL.
    pool.update(calibrated_pl(pool["PL"][0][1], pool["BO"][0][1].Z[:, -1], intercept))
    for method in ("BO", "BO-MIX"):
        pool[f"PAST+{method}"] = residual_specs(pool[method], past_logit)
    return {"pool": pool, "train": train}


def run(dataset):
    H, outcome, hidden, public, metadata, training = c1.prepare(
        dataset, training_rows=lambda n: training_rows(dataset, n))
    split = metadata["split"]
    intercept = logit(split["train_pos"] / split["train_rows"])
    cap = metadata["test_pool_cap"]
    pool_size = min(cap, len(outcome)) if cap else len(outcome)
    if pool_size <= max(c1.NS) or hidden is None or public is None:
        raise ValueError("The dataset cannot support the registered label sets and expert dimensions")

    H_past_train, train_audit = clip_columns(training.H)
    H_past_test, test_audit = clip_columns(H)
    metadata["standardisation"] = {"clip": CLIP, "past_train": train_audit, "past_test": test_audit, "pool": []}
    metadata["past_split"] = {"train_rows": len(training.y), "train_pos": int(training.y.sum()),
                              "train_sample_seed": HM_TRAIN_SEED if len(training.y) < split["train_rows"] else None}
    print(f"{dataset}: prepared {split['train_rows']} train rows and {len(H)} test rows", flush=True)
    past_started = time.monotonic()
    past = fit_past(H_past_train, training.y, H_past_test, intercept)
    metadata["past_split"]["fit_seconds"] = time.monotonic() - past_started
    raw_test = training.raw_test
    del H_past_train, H_past_test, training

    rows = []
    for label_draw in range(c1.LABEL_DRAWS):
        draw_started = time.monotonic()
        pool, label_order, tie_order = c1.draw_pool(dataset, len(outcome), pool_size, label_draw)
        y, H_train = outcome[pool], H[pool]
        H_pool, audit = pool_features(raw_test[pool])
        metadata["standardisation"]["pool"].append(dict(audit, label_draw=label_draw))
        past_logit = past["PAST-LR"]["mean"][pool]
        base = c1.label_model(H_pool, intercept)
        base_specs = {"pool": {"L": base, "PAST+L": residual_specs(base, past_logit)},
                      "train": {"L": c1.label_model(H_train, intercept)}}
        fixed = {name: {rank: scores[pool] for rank, scores in by_rank.items()} for name, by_rank in past.items()}
        fixed.update({"RARE": {"p": hidden.rare_scores()[pool]}, "POP-SEG": {"p": public.history_scores()[pool]}})

        def metrics(ranks, eval_idx, k):
            return {rank: c1.measure(score[eval_idx], y[eval_idx], tie_order[eval_idx], k)
                    for rank, score in ranks.items()}

        baseline = []
        for idx, eval_idx, y_label, common in c1.slice_draw(dataset, label_draw, label_order, y, cap):
            k = common["k"]
            scores = {
                features: {name: metrics(fit_scores(components, idx, y_label), eval_idx, k)
                           for name, components in methods.items()}
                for features, methods in base_specs.items()
            }
            scores["pool"].update({name: metrics(ranks, eval_idx, k) for name, ranks in fixed.items()})
            baseline.append((idx, eval_idx, y_label, common, scores))

        for expert_draw in range(c1.EXPERT_DRAWS):
            experts = c1.draw_experts(dataset, hidden, public, pool, label_draw, expert_draw)
            for expert in EXPERTS:
                specs = expert_specs(H_pool, H_train, experts[expert], intercept, past_logit)
                for idx, eval_idx, y_label, common, base_scores in baseline:
                    for features, methods in specs.items():
                        scores = dict(base_scores[features])
                        scores.update({name: metrics(fit_scores(components, idx, y_label), eval_idx, common["k"])
                                       for name, components in methods.items()})
                        rows.extend(dict(common, expert=expert, expert_draw=expert_draw, method=name,
                                         features=features, rank=rank, **metric)
                                    for name, ranks in scores.items() for rank, metric in ranks.items())
        print(f"{dataset}: finished label draw {label_draw + 1}/{c1.LABEL_DRAWS} "
              f"in {time.monotonic() - draw_started:.2f}s", flush=True)
    return dict(metadata=metadata, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=DATASETS, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    start = time.monotonic()
    with threadpool_limits(limits=2):
        result = run(args.dataset)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_bytes = peak if sys.platform == "darwin" else peak * 1024
    result.update(dataset=args.dataset, runtime_seconds=time.monotonic() - start,
                  peak_rss_bytes=peak_bytes, seed=c1.SEED)
    out = args.out if args.out.suffix == ".json" else args.out.with_suffix(".json")
    temp = out.with_suffix(".json.tmp")
    temp.write_text(json.dumps(result, allow_nan=False) + "\n")
    temp.replace(out)
    print(f"{out}: {len(result['rows'])} rows, {result['runtime_seconds']:.2f}s, "
          f"{peak_bytes / 2**30:.2f} GiB RSS", flush=True)


if __name__ == "__main__":
    main()
