import duckdb
import numpy as np
import pandas as pd

from scripts.round5_tierC1 import Relation, aggregate, aggregate_join, public_features


def test_aggregates_use_only_rows_at_or_before_each_cutoff():
    relation = Relation("events", "owner", "happened", ("amount",))
    with duckdb.connect(config={"threads": 2}) as con:
        con.execute("""
            CREATE TABLE task(entity, cutoff) AS VALUES
                (1, TIMESTAMP '2020-01-01'), (1, TIMESTAMP '2020-01-03'),
                (1, TIMESTAMP '2020-01-04'), (2, TIMESTAMP '2020-01-05');
            CREATE TABLE source(owner, happened, amount) AS VALUES
                (1, TIMESTAMP '2020-01-02', 2.0), (1, TIMESTAMP '2020-01-02', NULL),
                (1, TIMESTAMP '2020-01-03', 4.0), (1, TIMESTAMP '2020-01-05', 100.0),
                (2, TIMESTAMP '2020-01-06', 200.0);
        """)
        aggregate(con, "source", relation)
        join, cols = aggregate_join(relation, 0)
        got = con.execute(f"SELECT {', '.join(cols)} FROM task q {join} ORDER BY q.entity, q.cutoff").fetchnumpy()
    np.testing.assert_array_equal(got["events.count"], [0, 3, 3, 0])
    np.testing.assert_allclose(got["events.recency"].filled(np.nan), [np.nan, 0, 1, np.nan])
    np.testing.assert_allclose(got["events.mean_amount"].filled(np.nan), [np.nan, 3, 3, np.nan])


def test_public_features_remove_hidden_and_its_determinant_and_reserve_public_dimension():
    frame = pd.DataFrame({
        "hidden": ["a", "b", None, "a"],
        "raw_hidden": [100, 200, 300, 100],
        "public": ["X", "Y", "Z", "Z"],
        **{f"numeric_{i}": [0, 1, 2, 10 + i] for i in range(70)},
    })
    numeric = tuple(name for name in frame if name.startswith("numeric_"))
    H, kept, dropped = public_features(frame, frame, ("hidden", "public"),
                                       ("raw_hidden", *numeric), "hidden", "public", ("raw_hidden",))
    assert H.shape == (4, 64)
    assert {col.source for col in kept + dropped}.isdisjoint({"hidden", "raw_hidden"})
    assert {col.name for col in kept if col.source == "public"} == {
        "public=X", "public=Y", "public=Z", "public=<other>",
    }
    assert all(col.source != "public" for col in dropped)
