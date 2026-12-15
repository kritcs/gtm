"""Synthetic point-in-time checks for the ratings graph."""

import numpy as np
import pandas as pd
import pytest

from scripts.belief_graph import graph_features

DAY = 86400
NOW = 100 * DAY


def history():
    return pd.DataFrame([
        ("a", "x", NOW - 28 * DAY, 4.0),
        ("a", "y", NOW - 29 * DAY, 2.0),
        ("b", "x", NOW - DAY, 3.0),
        ("b", "z", NOW - 10, 5.0),
        ("c", "w", NOW - 10, 1.0),
    ], columns=["u", "i", "t", "r"])


def test_strict_cutoff_recent_window_and_shrinkage():
    past = history()
    future = pd.DataFrame([
        ("a", "z", NOW, 5.0), ("b", "y", NOW + 1, 1.0),
        ("new", "new", NOW + 2, 1.0),
    ], columns=past.columns)
    queries = pd.DataFrame({"u": ["a", "new"], "i": ["z", "new"]})
    result = graph_features(pd.concat([future, past]), queries, NOW)
    pd.testing.assert_frame_equal(result, graph_features(past, queries, NOW))
    row = result.iloc[0]
    assert (row.g_u_count, row.g_u_count28, row.g_u_span_days, row.g_u_recency_days) == (2, 1, 1, 28)
    assert (row.g_i_count, row.g_i_count28, row.g_i_mean) == (1, 1, 5)
    assert row.g_i_shrunk == pytest.approx(35 / 11)
    assert row.g_i_recency_days == pytest.approx(10 / DAY)


def test_cosine_and_alignment():
    q = pd.DataFrame({"u": ["c", "a", "a", "a"], "i": ["z", "z", "w", "z"]}, index=[8, 1, 8, 4])
    result = graph_features(history(), q, NOW)
    assert result.index.equals(q.index)
    cosine = 1 / (1 + np.sqrt(2))
    np.testing.assert_allclose(result.g_cf_mass, [0, cosine, 0, cosine])
    np.testing.assert_allclose(result.g_cf_max, result.g_cf_mass)
    np.testing.assert_allclose(result.g_cf_top50, [0, 1, 0, 1])
    assert result.iloc[1].g_cf_stars == pytest.approx(3 + cosine / (1 + cosine))
    pd.testing.assert_frame_equal(result.iloc[::-1], graph_features(history().iloc[::-1], q.iloc[::-1], NOW))


def test_repeated_events_and_cold_start():
    h = history()
    q = pd.DataFrame({"u": ["a", "a", "d"], "i": ["z", "unknown", "z"]})
    result = graph_features(pd.concat([h, h.iloc[[2]]]), q, NOW)
    np.testing.assert_allclose(result.g_cf_mass, graph_features(h, q, NOW).g_cf_mass)
    assert result.iloc[1].g_i_recency_days == result.iloc[2].g_u_recency_days == -1
    assert np.isfinite(result.to_numpy()).all()
    empty = graph_features(h.iloc[:0], q, NOW)
    assert (empty.g_cf_stars == 3).all()
    assert np.isfinite(empty.to_numpy()).all()
    assert graph_features(h, q.iloc[:0], NOW).shape == (0, 16)


def test_block_boundary_and_tied_neighbors():
    # Each user rated a common movie plus a unique one. All pairwise
    # similarities tie. The first 50 other users in ID order get selected.
    users = [f"u{n:03}" for n in range(130)]
    h = pd.DataFrame([(u, i, NOW - 1, 3.0) for u in users for i in ("common", u)],
                     columns=["u", "i", "t", "r"])
    q = pd.DataFrame({"u": users, "i": users[1:] + users[:1]})
    result = graph_features(h.iloc[::-1], q, NOW)
    np.testing.assert_allclose(result.g_cf_top50, [1 / 50] * 50 + [0] * 79 + [1 / 50])
    np.testing.assert_allclose(result.g_cf_mass, 1 / (1 + np.sqrt(130)))
