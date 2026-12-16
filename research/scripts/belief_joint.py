"""60. Offline five-comparison verification for the frozen founder pilot.

J1 and J5 predict sharp synthetic examples, J2 and J3 agreement with
enumeration, J4 a pinned and blinded rehearsal. Each must meet every stated
condition in results/joint_verification.md. No field study, outreach or
model updates. The queue depends on disagreements and missingness only.
The private report assumes the requested records can all be recovered.
"""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from secrets import SystemRandom
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from scripts.belief_queue import REQUIRED, score


def _solve(cost, upper, matrix, lower, limit, *, can_be_infeasible=False):
    """Minimize an integer cost and verify the returned primal and dual values."""
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "Unrecognized options detected.*", RuntimeWarning)
        res = milp(cost, integrality=1, bounds=Bounds(0, upper),
                   constraints=LinearConstraint(matrix, lower, limit),
                   options=dict(threads=1, random_seed=0, time_limit=30.,
                                mip_rel_gap=0., mip_abs_gap=0.))
    if can_be_infeasible and res.status == 2:
        return None
    if not res.success or res.status != 0:
        raise RuntimeError(f"Integer solver failed. Use a fresh process. {res.message}")
    x = np.rint(res.x).astype(int)
    product = matrix @ x
    if not (np.allclose(res.x, x, rtol=0, atol=1e-7)
            and np.all((0 <= x) & (x <= upper))
            and np.all((lower <= product) & (product <= limit))
            and abs(res.fun - cost @ x) < 1e-7
            and abs(res.mip_dual_bound - cost @ x) < 1e-7):
        raise RuntimeError("Inconsistent integer solution")
    return x


def _queue(incidence, firms, budget):
    """Rows are complete comparisons. Columns are disputed unknown accounts."""
    count = incidence.shape[1]
    size = np.minimum(budget, firms.sum(axis=1))
    if size.sum() in (0, count):
        return np.full(count, bool(size.sum()), dtype=bool)
    # t >= width_j - selected coverage_j. One unit of t matters more
    # than all possible changes in total coverage across the comparisons.
    widths = incidence.sum(axis=1)
    matrix = np.block([[incidence, np.ones((len(widths), 1), int)],
                       [firms, np.zeros((len(size), 1), int)]])
    cost = np.r_[-incidence.sum(axis=0), widths.sum() + 1]
    pick = _solve(cost, np.r_[np.ones(count, int), widths.max()], matrix,
                  np.r_[widths, size], np.r_[np.full(len(widths), np.inf), size])
    if pick[-1] != max(widths - incidence @ pick[:-1]):
        raise RuntimeError("Residual widths disagree")
    return pick[:-1].astype(bool)


def _possible_pass(incidence, firms, budget, lower):
    need = np.maximum(0, 1 - lower)
    if not need.any():
        return 0
    if not budget or np.any(need > incidence.sum(axis=1)):
        return None
    ones = np.ones(incidence.shape[1], int)
    pick = _solve(ones, ones, np.vstack((incidence, firms)),
                  np.r_[need, np.zeros(len(firms), int)],
                  np.r_[np.full(len(need), np.inf), np.full(len(firms), budget)],
                  can_be_infeasible=True)
    return None if pick is None else int(pick.sum())


def optimize(cases, budget):
    """One private mapping per firm, arm -> (integer lower, missing disputes).

    A single operator ranking absent from this batch removes that comparison
    from all optimization. Other complete comparisons can still defeat a pass.
    Never send the feasibility report or any direction to a records reviewer.
    """
    if type(budget) is not int or not 0 <= budget <= 20 or not cases:
        raise ValueError("expected nonempty cases and an integer budget from 0 to 20")
    sites = sorted(cases)
    arms = [j for j in REQUIRED if all(j in cases[s] for s in sites)]
    absent = [j for j in REQUIRED if j not in arms]
    if absent and absent != ["operator"]:
        raise ValueError("a mandatory model comparison is missing")
    records = sorted({(s, a) for s in sites for j in arms for a in cases[s][j][1]})
    incidence = np.array([[a in cases[s][j][1] for s, a in records] for j in arms], int)
    firms = np.array([[s == site for s, _ in records] for site in sites], int)
    chosen = _queue(incidence, firms, budget)
    selected = {pair for pair, take in zip(records, chosen) if take}

    # The following private diagnostics may use already observed labels.
    # They have no effect on which records are requested.
    lower = np.array([sum(cases[s][j][0] for s in sites) for j in arms], int)
    before = incidence.sum(axis=1)
    after = before - incidence @ chosen
    upper = lower + before
    reach = np.minimum(budget, incidence @ firms.T).sum(axis=1)
    failures = [max(0, int(u)) for u, k in zip(upper, reach) if u <= k]
    possible = None if absent else _possible_pass(incidence, firms, budget, lower)
    margin = [int(lower.min()), int(upper.min())]
    report = dict(companies=len(sites), complete_comparisons=arms, excluded=absent,
                  joint_margin=None if absent else margin, complete_margin=margin,
                  min_for_hold=possible, min_for_fail=min(failures, default=None),
                  budget_per_startup=budget, checks=len(selected), checks_for_exact=len(records),
                  width_before=dict(zip(arms, map(int, before))),
                  width_if_verified=dict(zip(arms, map(int, after))),
                  all_complete=not absent)
    return report, selected


def plan(dest, followup, output, digest, automatic_sha256, followup_sha256,
         tracked_through, budget, *, now=None):
    audit = {}
    scores = score(dest, followup, digest, automatic_sha256, followup_sha256,
                   tracked_through, now=now, audit=audit)
    report, chosen = optimize(audit, budget)
    lo, hi = report["complete_margin"]
    verdict = "fail" if hi <= 0 else "hold" if lo > 0 and report["all_complete"] else "unresolved"
    if verdict != scores["finite_list_check"]:
        raise ValueError("joint margin and scorer disagree")
    for arm, width in report["width_before"].items():
        if width != sum(r["HG_versus"][arm]["disputed_unknown"]
                        for r in scores["by_startup"].values()):
            raise ValueError("dispute counts disagree")
    checks = sorted(chosen)
    SystemRandom().shuffle(checks)
    text = io.StringIO(newline="")
    writer = csv.writer(text)
    writer.writerow(["startup", "account"])
    writer.writerows(checks)
    raw = text.getvalue().encode()
    with output.open("xb") as f:
        output.chmod(0o600)
        f.write(raw)
    report.update(finite_list_check=verdict, bundle_sha256=digest,
                  automatic_sha256=automatic_sha256, followup_sha256=followup_sha256,
                  tracked_through=tracked_through, queue_sha256=sha256(raw).hexdigest())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("dest", "followup", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--sha256", dest="digest", required=True)
    parser.add_argument("--automatic-sha256", required=True)
    parser.add_argument("--followup-sha256", required=True)
    parser.add_argument("--tracked-through", type=int, required=True)
    parser.add_argument("--budget", type=int, required=True)
    try:
        print(json.dumps(plan(**vars(parser.parse_args())), indent=2))
    except (OSError, ValueError, csv.Error, KeyError, TypeError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
