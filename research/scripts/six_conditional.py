"""Conditional likelihood arithmetic for fixed support rosters. No data access."""
import numpy as np


def _loglik(logits, y, counts):
    # Every admissible subset has the same size, so a row intercept cancels.
    z = logits - logits.max(axis=1, keepdims=True)
    # dp[:, j] is log elementary symmetric polynomial j of the odds seen so far.
    degree = int(counts.max())
    dp = np.full((len(z), degree + 1), -np.inf)
    dp[:, 0] = 0.0
    for i, x in enumerate(z.T, start=1):
        k = min(i, degree)
        dp[:, 1:k + 1] = np.logaddexp(dp[:, 1:k + 1], dp[:, :k] + x[:, None])
    return (z * y).sum(axis=1) - dp[np.arange(len(z)), counts]


def evidence(b, f, y):
    """Return log P_F(y | count) - log P_B(y | count) for each E-by-n row.

    Under independent Bernoulli models, the weight of any fixed-size subset
    is proportional to exp(sum of its logits). Conditioning removes any
    row-specific additive shift, including a different shift for each model.
    """
    b, f, y = (np.asarray(a, dtype=float) for a in (b, f, y))
    if b.ndim != 2 or b.shape != f.shape or b.shape != y.shape:
        raise ValueError("expected matching two-dimensional arrays")
    if not (np.isfinite(b).all() and np.isfinite(f).all()):
        raise ValueError("logits must be finite")
    if not ((y == 0) | (y == 1)).all():
        raise ValueError("observations must be binary")

    counts = y.sum(axis=1, dtype=int)
    mixed = (counts > 0) & (counts < y.shape[1])
    out = np.zeros(len(y))
    if mixed.any():
        labels, k = y[mixed], counts[mixed]
        out[mixed] = _loglik(f[mixed], labels, k) - _loglik(b[mixed], labels, k)
    return out
