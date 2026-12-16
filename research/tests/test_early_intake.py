import pandas as pd
import pytest
from scripts.early_intake import gate


def fixture():
    early = list(range(20))
    later = list(range(20, 31))
    g = pd.DataFrame(dict(team1=early+later, team2="a", week=[1]*20 + list(range(6, 17)),
                          y=1, elo_prob1=.4, qbelo_prob1=.6))
    g["date"] = pd.Timestamp("2019-09-05") + pd.to_timedelta(g.week * 7, unit="D")
    p = g[["week", "team1", "team2"]].assign(user_id="x", user_prob=.7, game_outcome=1)
    return g, p


def test_gate_distinct_support_and_clocks():
    g, p = fixture()
    meta, _, rows = gate(g, pd.concat([p, p.iloc[1:].assign(user_id="other")]))
    assert meta["gates"] == [True, True, True, False]
    assert len(rows) == 31 and meta["eligible"] == 1 and meta["days"] == 35
    assert not gate(g, pd.concat([p, p.iloc[:1]]))[0]["gates"][1]
    assert not gate(g, p.assign(game_outcome=.5))[0]["gates"][0]
    with pytest.raises(ValueError):
        gate(g, p.iloc[1:])
