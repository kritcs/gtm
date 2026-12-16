"""Paired squared-loss diagnostics for trust in a fixed set of forecasts.

All arrays describe one exchangeable set for the *chosen* reassignment
control. Use one call per matched group. Average the additive terms with
the evaluation weights, then compute the path bound only once. Outcomes
are needed for scoring. The resulting optimum is never a fitted policy.
"""
from math import isfinite
import numpy as np


def audit_group(base, advice, outcome, learned, blind):
    """Evaluate active rows, with a common forecast or target allowed.

    Supply one learned and one outcome-blind weight per adviser. If an
    adviser has multiple targets, first define the desired exchange unit.
    Shuffling independent rows then does not represent shuffling advisers.
    """
    w, z = (np.asarray(a, dtype=float) for a in (learned, blind))
    if w.ndim != 1 or w.size == 0 or z.shape != w.shape:
        raise ValueError("supply paired, nonempty adviser vectors")
    b, h, y = (np.broadcast_to(np.asarray(a, dtype=float), w.shape)
               for a in (base, advice, outcome))
    if any(not np.all((0 <= a) & (a <= 1)) for a in (b, h, y, w, z)):
        raise ValueError("all forecasts, outcomes and weights must lie in [0,1]")
    x = h-b
    prediction = b+w*x
    anchor = b+z*x
    move = prediction-anchor
    mean_loss = np.mean((b+w.mean()*x-y)**2)
    variance = w.var()*np.mean(x**2)
    return {k: float(v) for k, v in {
        "base_loss": np.mean((b-y)**2),
        "advice_loss": np.mean((h-y)**2),
        "blind_loss": np.mean((anchor-y)**2),
        "personal_loss": np.mean((prediction-y)**2),
        "mean_loss": mean_loss,
        "random_loss": mean_loss+variance,
        "variance_term": variance,
        "slope": 2*np.mean((y-anchor)*move),
        "path_cost": np.mean(move**2),
    }.items()}


def path_bound(slope, path_cost):
    """Return (best fraction, largest gain) along the scored line segment."""
    if not isfinite(slope) or not isfinite(path_cost) or path_cost < 0:
        raise ValueError("expected finite slope and nonnegative squared movement")
    if path_cost == 0:
        if slope != 0:
            raise ValueError("a zero movement has zero slope")
        return 0., 0.
    step = min(1., max(0., slope/(2*path_cost)))
    return step, step*(slope-step*path_cost)
