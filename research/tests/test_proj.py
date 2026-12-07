import numpy as np

from scripts import round5_proj as proj
from scripts import round5_tierC1 as c1
from scripts import round5_tierC1x as c1x


def test_projection_matches_augmented_least_squares():
    encoded = np.array([[1, 1, 1], [2, 2, 0], [3, 3, 2], [5, 5, 7]], dtype=float)
    H, _ = c1x.pool_features(encoded)
    Hc = H - H.mean(axis=0)
    identity = np.eye(Hc.shape[1])
    l = np.array([-2.0, -0.5, 3.0, -0.5])
    augmented = np.vstack((Hc, identity))
    weights = np.linalg.lstsq(augmented, np.r_[l, np.zeros(Hc.shape[1])], rcond=None)[0]
    expected = Hc @ weights
    expected *= l.std() / expected.std()

    projected, zero = proj.project_expert(Hc, Hc.T @ Hc + identity, l)

    assert not zero
    np.testing.assert_allclose(projected, expected, atol=1e-14)
    np.testing.assert_allclose(projected.std(), l.std())


def test_zero_spread_projection_is_reported_and_stays_zero():
    Hc = np.array([[-1.0], [0.0], [1.0]])
    gram = Hc.T @ Hc + np.eye(1)
    for l in (np.array([1.0, -2.0, 1.0]), np.full(3, 0.1)):
        projected, zero = proj.project_expert(Hc, gram, l)
        assert zero
        np.testing.assert_array_equal(projected, np.zeros(3))


def mock_pool(monkeypatch):
    i = np.arange(12)
    H = np.column_stack((i, i % 2, i**2)).astype(float)
    y = (i % 2).astype(float)
    hidden = c1.Dimension(i % 3, np.array([4, 5, 8]), np.array([0.2, 0.3, 0.7]))
    public = c1.Dimension(i // 4, np.array([5, 7, 9]), np.array([0.1, 0.4, 0.5]))
    metadata = {"split": {"train_rows": 12, "train_pos": 5}, "test_pool_cap": None}
    training = c1.TrainingFeatures(H, y, H)
    monkeypatch.setattr(c1, "prepare", lambda *args, **kwargs: (H, y, hidden, public, metadata, training))
    monkeypatch.setattr(c1, "LABEL_DRAWS", 2)
    monkeypatch.setattr(c1, "NS", (0, 2, 5))
    monkeypatch.setattr(c1x, "fit_scores", lambda comps, *_: {
        "mean": sum(weight * (model.Z @ model.mu) for weight, model in comps),
    })
    return y


def test_projection_ignores_labels_and_is_reused_for_all_n(monkeypatch):
    y = mock_pool(monkeypatch)
    calls = []
    project_expert = proj.project_expert

    def record_projection(Hc, gram, l):
        fitted = project_expert(Hc, gram, l)
        calls.append((Hc.copy(), l.copy(), fitted[0].copy()))
        return fitted

    monkeypatch.setattr(proj, "project_expert", record_projection)
    proj.run("bank", expert_draws=3)
    first = calls.copy()
    assert len(first) == c1.LABEL_DRAWS * 3 * len(proj.EXPERTS)
    assert all(len(Hc) == len(y) for Hc, _, _ in first)

    y[:] = 1 - y
    calls.clear()
    proj.run("bank", expert_draws=3)
    np.testing.assert_array_equal([item[0] for item in first], [item[0] for item in calls])
    np.testing.assert_array_equal([item[1:] for item in first], [item[1:] for item in calls])


def test_e1_expert_draws_zero_to_two_equal_tier_c1x(monkeypatch):
    y = mock_pool(monkeypatch)
    monkeypatch.setattr(c1x, "EXPERTS", ("E1",))
    monkeypatch.setattr(c1x, "fit_past", lambda *_: {"PAST-LR": {"mean": np.zeros(len(y))}})
    c1x_models, proj_models = [], []
    c1x_specs, proj_specs = c1x.expert_specs, proj.expert_models

    def record_c1x(*args):
        specs = c1x_specs(*args)
        c1x_models.append(specs["pool"])
        return specs

    def record_proj(*args):
        specs = proj_specs(*args)
        proj_models.append(specs)
        return specs

    monkeypatch.setattr(c1x, "expert_specs", record_c1x)
    monkeypatch.setattr(proj, "expert_models", record_proj)
    c1x.run("bank")
    proj.run("bank", expert_draws=3)

    observed_e1 = proj_models[::len(proj.EXPERTS)]
    assert len(observed_e1) == len(c1x_models) == c1.LABEL_DRAWS * 3
    for observed, expected in zip(observed_e1, c1x_models):
        for method in ("BO", "BO-MIX", *proj.PL_METHODS):
            for (weight, model), (want_weight, want) in zip(observed[method], expected[method], strict=True):
                assert weight == want_weight
                np.testing.assert_array_equal(model.Z, want.Z)
                np.testing.assert_array_equal(model.mu, want.mu)
                np.testing.assert_array_equal(model.Sigma, want.Sigma)
                if want.pl is not None:
                    np.testing.assert_array_equal(model.pl[0], want.pl[0])
                    assert model.pl[1] == want.pl[1]
