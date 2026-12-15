"""Frozen automatic forecasts for the proposed silent trial pilot.

The proposal predicts HG gains starts over G, X, H, O and matched exchange.
Require positive company-mean lower bounds against all five. Any nonpositive
upper bound fails, otherwise unresolved if any comparison remains uncertain.
This module fits only automatic arms. The loader must verify snapshot timing,
consent, history completeness and eligibility before calling predict.
"""
from collections import defaultdict
from collections.abc import Mapping
from numbers import Integral

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit


_COUNTS = ("inbound", "outbound", "pricing", "distinct")
_REQUIRED = {"startup", "account", "role", "event", "use", "employees", *_COUNTS}
_TOL = 1e-8


def _integer(value):
    return isinstance(value, Integral) and not isinstance(value, bool) and value >= 0


def _split(rows):
    donors, targets, local = [], [], defaultdict(list)
    keys = set()
    for row in rows:
        if not isinstance(row, Mapping) or not _REQUIRED.issubset(row):
            raise ValueError("incomplete automatic forecast row")
        key = row["startup"], row["account"]
        if not all(isinstance(s, str) and s and s == s.strip() for s in key) or key in keys:
            raise ValueError("invalid or duplicate startup/account")
        keys.add(key)
        if any(not _integer(row[k]) for k in _COUNTS) or (
            row["employees"] is not None and not _integer(row["employees"])
        ):
            raise ValueError("invalid or missing counts")
        role, event, use = row["role"], row["event"], row["use"]
        if role == "target":
            if event is not None or use is not None:
                raise ValueError("target labels must be absent")
            targets.append(row)
        elif role in ("donor", "local"):
            if not _integer(event) or event > 1:
                raise ValueError("invalid historical event")
            if event == 1 and (not _integer(use) or use > 1):
                raise ValueError("starter missing valid conditional use")
            if event == 0 and use is not None:
                raise ValueError("nonstarter has conditional use")
            if role == "donor":
                donors.append(row)
            else:
                local[key[0]].append(row)
        else:
            raise ValueError("unknown role")
    pilot = {r["startup"] for r in targets}
    if not pilot or not local.keys() <= pilot or any(len(group) > 20 for group in local.values()):
        raise ValueError("expected targets and 0–20 local rows per pilot startup")
    if any(r["startup"] in pilot for r in donors):
        raise ValueError("pilot startup in donor pool")
    return donors, local, targets


def _features(rows, median):
    values = [[median if r["employees"] is None else r["employees"],
               *(r[k] for k in _COUNTS)] for r in rows]
    logged = np.log1p(np.asarray(values, dtype=float))
    missing = [r["employees"] is None for r in rows]
    # Breadth is the final column and is excluded from X.
    return np.column_stack((logged[:, :-1], missing, logged[:, -1]))


def _fit(x, y):
    """Damped Newton steps for summed logistic loss with unpenalized intercept."""
    design = np.column_stack((np.ones(len(y)), x))
    penalty = np.eye(design.shape[1])
    penalty[0, 0] = 0
    beta = np.zeros(design.shape[1])

    def loss(b):
        return np.logaddexp(0, (1 - 2*y) * (design @ b)).sum() + 0.5 * (b[1:] @ b[1:])

    for _ in range(100):
        p = expit(design @ beta)
        grad = design.T @ (p - y) + penalty @ beta
        if np.max(np.abs(grad)) <= _TOL:
            return beta
        hessian = design.T @ ((p * (1 - p))[:, None] * design) + penalty
        step = np.linalg.solve(hessian, grad)
        old = loss(beta)
        scale = 1.
        while loss(beta - scale * step) > old - 1e-4 * scale * (grad @ step) + 8*np.spacing(old):
            scale *= 0.5
            if scale < 1e-14:
                raise RuntimeError("donor logistic line search failed")
        beta -= scale * step
    raise RuntimeError("donor logistic gradient exceeds tolerance")


def _adjust(logits, labels):
    def gradient(delta):
        return delta + (expit(logits + delta) - labels).sum()

    n = len(labels)
    delta = brentq(gradient, -n, n)
    if not abs(gradient(delta)) <= _TOL:
        raise RuntimeError("local intercept gradient exceeds tolerance")
    return delta


def predict(rows):
    """Return target (startup, account) -> arm -> endpoint -> probability."""
    donors, local, targets = _split(rows)
    keys = [(r["startup"], r["account"]) for r in targets]
    result = {k: {arm: {} for arm in ("X", "G", "X0", "G0")} for k in keys}
    for endpoint in ("event", "use"):
        train = [r for r in donors if r[endpoint] is not None]
        y = np.array([r[endpoint] for r in train], dtype=float)
        if set(y) != {0, 1}:
            raise ValueError(f"{endpoint} needs both donor classes")
        sizes = [r["employees"] for r in train if r["employees"] is not None]
        if not sizes:
            raise ValueError(f"{endpoint} has no donor employee counts")
        median = np.median(sizes)
        features = _features(train, median)
        for arm, width in (("X", 5), ("G", 6)):
            raw = features[:, :width]
            keep = np.ptp(raw, axis=0) > 0
            x = raw[:, keep]
            mean, scale = x.mean(axis=0), x.std(axis=0)
            beta = _fit((x - mean) / scale, y)

            def logits(group):
                z = (_features(group, median)[:, :width][:, keep] - mean) / scale
                return beta[0] + z @ beta[1:]

            shifts = {}
            for company, history in local.items():
                eligible = [r for r in history if r[endpoint] is not None]
                if eligible:
                    shifts[company] = _adjust(logits(eligible), [r[endpoint] for r in eligible])
            for key, score in zip(keys, logits(targets)):
                result[key][arm + "0"][endpoint] = float(expit(score))
                result[key][arm][endpoint] = float(expit(score + shifts.get(key[0], 0.)))
    return result
