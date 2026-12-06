import numpy as np
from scipy.special import expit

from fprior.inject import Model, fit_mixture, fit_model, method_specs, predictive_p


def _toy(seed=0, N=600, d=4, n=150):
    rng = np.random.default_rng(seed)
    H = rng.standard_normal((N, d))
    seg = rng.integers(5, size=N)
    lam = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
    l = lam[seg]
    f = -1.0 + H @ np.array([0.5, -0.3, 0.0, 0.2]) + 0.8 * l
    y_all = (rng.random(N) < expit(f)).astype(float)
    idx = rng.choice(N, n, replace=False)
    return H, [l], idx, y_all[idx]


def test_newton_stationary_and_laplace():
    H, cols, idx, y = _toy()
    m = method_specs(H, cols, beta_var=1.0)["BO"][0][1]
    f = fit_model(m, idx, y)
    Zl = m.Z[idx]
    g = Zl.T @ (y - expit(Zl @ f.w)) - np.linalg.solve(m.Sigma, f.w - m.mu)
    assert np.max(np.abs(g)) < 1e-6
    assert np.all(np.linalg.eigvalsh(f.cov) > 0)


def test_ft_equals_zero_mean_bo():
    H, cols, idx, y = _toy(1)
    sp = method_specs(H, cols, beta_var=1.0)
    ft = sp["FT"][0][1]
    bo0 = Model(ft.Z.copy(), ft.mu.copy(), ft.Sigma.copy())
    a, b = fit_model(ft, idx, y), fit_model(bo0, idx, y)
    assert np.allclose(a.mean_logit, b.mean_logit, atol=1e-10)


def test_weak_prior_matches_mle_direction():
    H, cols, idx, y = _toy(2, N=4000, n=3000)
    sp = method_specs(H, cols, beta_var=100.0)
    f = fit_model(sp["FT"][0][1], idx, y)
    # coefficient on the belief column should be near its true value 0.8 with many labels and a weak prior
    assert abs(f.w[-1] - 0.8) < 0.25


def test_mixture_weights_and_shapes():
    H, cols, idx, y = _toy(3)
    sp = method_specs(H, cols, beta_var=1.0)
    for name in ("BO-H", "BO-MIX"):
        p, wts, fits = fit_mixture(sp[name], idx, y)
        assert abs(wts.sum() - 1) < 1e-12 and p.shape == (H.shape[0],)
        assert np.all((p > 0) & (p < 1))


def test_all_methods_run_with_zero_labels():
    H, cols, _, _ = _toy(4)
    sp = method_specs(H, cols, beta_var=1.0)
    for name, comps in sp.items():
        p, _, _ = fit_mixture(comps, np.zeros(0, int), np.zeros(0))
        assert np.all(np.isfinite(p)), name


def test_predictive_p_shrinks_toward_half():
    from fprior.inject import Fit
    f = Fit(w=np.zeros(1), cov=np.eye(1), log_evidence=0.0, mean_logit=np.array([3.0]), var_logit=np.array([4.0]))
    assert 0.5 < predictive_p(f)[0] < expit(3.0)
