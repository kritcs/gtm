"""Independent, batched ridge logistic fits for small labeled support sets."""

import numpy as np
from scipy.special import expit


def _newton(x, offset, center):
    """Minimize sum softplus(offset + x @ theta) + ||theta - center||² / 2."""
    eye = np.eye(len(center))
    theta = np.broadcast_to(center, (len(x), len(center))).copy()
    active = np.arange(len(x))
    for _ in range(50):
        current = theta[active]
        z = offset + np.einsum("eki,ei->ek", x, current)
        p = expit(z)
        deviation = current - center
        grad = deviation + np.einsum("eki,ek->ei", x, p)
        keep = ~np.all(np.abs(grad) <= 1e-10, axis=1)
        if not keep.any():
            return theta

        # Retire converged rows independently so batch composition has no effect.
        active = active[keep]
        x, offset = x[keep], offset[keep]
        grad, z, p, deviation = grad[keep], z[keep], p[keep], deviation[keep]
        hess = eye + np.einsum("eki,ek,ekj->eij", x, p * expit(-z), x)
        step = np.linalg.solve(hess, grad[..., None])[..., 0]
        dz = np.einsum("eki,ei->ek", x, step)
        descent = (grad * step).sum(axis=1)
        loss = np.logaddexp(0, z).sum(axis=1)
        scale = np.ones((len(active), 1))
        # Separate Armijo searches. Allow roundoff near a stationary point.
        for _ in range(40):
            move = scale * step
            delta = np.logaddexp(0, z - scale * dz).sum(axis=1) - loss
            delta += (move * (0.5 * move - deviation)).sum(axis=1)
            accepted = delta <= 1e-14 * (1 + loss) - 1e-4 * scale[:, 0] * descent
            if accepted.all():
                break
            scale[~accepted] *= 0.5
        else:
            raise RuntimeError("Ridge logistic line search failed")
        theta[active] -= move
    raise RuntimeError("Ridge logistic Newton solver did not converge")


def fit(b, d, y, mode):
    """Return (intercept, b slope, d slope) per environment as an E x 3 array.

    Inputs are matching E x k arrays of baseline logits, full minus baseline
    logits, and binary outcomes. Use summed log loss and unit ridge on each
    fitted parameter, centered at zero for intercept and one for slopes.
    'free' fits both slopes, 'fixed' and 'off' fix the d slope at 1 and 0,
    and 'recal' fits one slope on b+d with one slope penalty. Empty support
    gives the constrained prior center. Callers handle probability clipping.
    """
    if mode not in ("free", "fixed", "off", "recal"):
        raise ValueError("Unknown fit mode")
    b, d, y = (np.asarray(a, dtype=float) for a in (b, d, y))
    if b.ndim != 2 or b.shape != d.shape or b.shape != y.shape:
        raise ValueError("Expected matching E x k arrays")
    if not (np.isfinite(b).all() and np.isfinite(d).all()):
        raise ValueError("Logits must be finite")
    if not ((y == 0) | (y == 1)).all():
        raise ValueError("Expected binary labels")

    # Encode the binary outcome in the sign of the softplus argument.
    sign = 1 - 2 * y
    columns = [sign, sign * (b + d if mode == "recal" else b)]
    offset = np.zeros_like(b)
    if mode == "free":
        columns.append(sign * d)
    elif mode == "fixed":
        offset = sign * d
    theta = _newton(np.stack(columns, axis=-1), offset, np.array([0., 1., 1.])[:len(columns)])
    if mode == "free":
        return theta
    w = theta[:, 1] if mode == "recal" else np.full(len(b), float(mode == "fixed"))
    return np.column_stack((theta, w))
