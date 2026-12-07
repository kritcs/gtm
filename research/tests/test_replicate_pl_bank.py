import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from scripts.replicate_pl_bank import EXPERTS, EXPERT_SEEDS, expert_scores, fit_map


def test_newton_map_matches_scipy_optimize():
    design = np.array([
        [1.0, -1.5, 0.1],
        [1.0, 0.2, -0.3],
        [1.0, 2.0, 0.4],
        [1.0, -0.3, 0.7],
        [1.0, 0.8, -0.2],
    ])
    targets = np.array([0.0, 0.25, 1.0, 0.75, 1.0])
    prior_mean = np.array([-1.0, 0.0, 0.5])
    precision = np.array([1 / 1.5**2, 1.0, 4.0])

    def objective(coef):
        logits = design @ coef
        log_likelihood = targets @ logits - np.logaddexp(0.0, logits).sum()
        prior_penalty = 0.5 * np.dot(precision, (coef - prior_mean)**2)
        return prior_penalty - log_likelihood

    expected = minimize(objective, np.zeros(3), method="BFGS", options={"gtol": 1e-7})
    assert expected.success, expected.message
    coef, factor = fit_map(design, targets, prior_mean, precision)
    np.testing.assert_allclose(coef, expected.x, atol=1e-7, rtol=0)
    probabilities = expit(design @ coef)
    curvature = np.diag(probabilities * (1 - probabilities))
    np.testing.assert_allclose(factor @ factor.T, design.T @ curvature @ design + np.diag(precision))


def test_expert_logit_correlation_matches_reliability():
    truth = np.array([-2.6, -3.0, -2.3, -1.8, -3.4, -2.2])
    for rho in EXPERTS.values():
        for seed in EXPERT_SEEDS:
            scores = expert_scores(truth, rho, np.random.default_rng(seed))
            np.testing.assert_allclose(np.corrcoef(truth, scores)[0, 1], rho, atol=1e-14)
            np.testing.assert_allclose(scores.mean(), 0.0, atol=1e-14)
            np.testing.assert_allclose(scores.std(), 1.0, atol=1e-14)
