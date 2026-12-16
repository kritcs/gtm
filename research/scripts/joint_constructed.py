"""Registration 60, frozen score constructions only. See results/joint_verification.md.

J1 predicts four distinct lists, 15 versus 20 initially disputed accounts,
then joint margin [-4, 1] with shortest possible pass/fail costs 5 and 1.
J5 predicts the specified five rankings and a feasible passing certificate at
18 checks but none at 17. Each holds only if every corresponding assertion
passes. No donor fit, observed company data or empirical efficacy claim.
"""
from scripts import belief_pilot, belief_queue, belief_trace
from scripts.belief_joint import optimize


def _account(i):
    return f"A{i:02}"


def _fixture(pairs, priority, operator, x_top=None):
    """Number accounts 1 to 20 in construction order, independently of priority."""
    order = sorted(range(1, 21), key=lambda i: (i not in operator, i))
    rows = []
    for i, (g, h) in enumerate(pairs, 1):
        x = g if x_top is None else ("0.99" if i in x_top else "0.01")
        rows.append(dict(
            startup="S01", account=_account(i), n_prior="0",
            priority=str(priority.index(i) + 1), operator_rank=order.index(i) + 1,
            founder_event=h, founder_use="0.50",
            p={k: dict(event=v, use="0.50") for k, v in
               (("G", g), ("G0", g), ("X", x), ("X0", x))},
        ))

    def table(arm):
        forecasts = [
            dict(startup=r["startup"], account=r["account"], priority=r["priority"],
                 n_prior=r["n_prior"], founder_event=r["founder_event"],
                 founder_use=r["founder_use"], base_event=r["p"][arm]["event"],
                 base_use=r["p"][arm]["use"])
            for r in rows
        ]
        return {(r["startup"], r["account"]): r for r in belief_pilot.register(forecasts)}

    return rows, table("G"), table("X")


def _audit(fixture, outcomes):
    rows, g, x = fixture
    labels = {}
    for i, r in enumerate(rows, 1):
        event = outcomes.get(i, "?")
        labels[r["startup"], r["account"]] = dict(event=event, use="?" if event == "1" else "NA")
    audit = {}
    belief_queue.score_group(rows, labels, g, x, audit=audit)
    return audit


def _rankings(fixture, chosen, expected):
    # With every event unknown the entire symmetric difference is observable.
    audit = _audit(fixture, {})
    g = fixture[1]
    assert {i for i in range(1, 21) if g["S01", _account(i)]["blend_pick"]} == chosen
    for arm, alternative in expected.items():
        assert audit["S01"][arm][1] == {_account(i) for i in chosen ^ alternative}
    return audit


def test_j1():
    a, b, c, d = [set(range(i, i + 5)) for i in (1, 6, 11, 16)]
    pairs = ([("0.70", "0.70")] * 5 + [("0.87", "0.02")] * 5
             + [("0.70", "0.05")] * 5 + [("0.02", "0.94")] * 5)
    priority = [j for i in range(1, 6) for j in (i, i + 10)] + sorted(b | d)
    fixture = _fixture(pairs, priority, d)
    audit = _rankings(fixture, a, dict(G=b, X=b, exchange=c, H=d, operator=d))

    def old_queue(data):
        arms = data["S01"]
        return belief_trace.schedule(arms["G"][1], arms["exchange"][1],
                                     {_account(i): j for j, i in enumerate(priority, 1)})

    assert set(old_queue(audit)) == {_account(i) for i in a | b | c}
    assert optimize(audit, 20)[1] == {("S01", _account(i)) for i in range(1, 21)}
    observed = {i: "1" if i == 1 else "0" for i in a | b | c}
    partial = _audit(fixture, observed)
    assert old_queue(partial) == []
    report, selected = optimize(partial, 5)
    assert selected == {("S01", _account(i)) for i in d}
    assert report["joint_margin"] == [-4, 1]
    assert (report["min_for_hold"], report["min_for_fail"]) == (5, 1)
    misses = _audit(fixture, {**observed, **{i: "0" for i in d}})
    assert optimize(misses, 0)[0]["joint_margin"] == [1, 1]
    hit = _audit(fixture, {**observed, 16: "1"})
    assert optimize(hit, 0)[0]["joint_margin"][1] == 0


def test_j5():
    pairs = ([("0.50", "0.95"), ("0.95", "0.50"), ("0.73", "0.73"),
              ("0.60", "0.60"), ("0.60", "0.60")]
             + [("0.75", "0.10")] * 3 + [("0.10", "0.75")] * 3
             + [("0.73", "0.10")] + [("0.60", "0.10")] * 2 + [("0.01", "0.01")] * 6)
    priority = [3, 12, 4, 13, 5, 14, 1, 2] + list(range(6, 12)) + list(range(15, 21))
    expected = dict(G={2, 3, 6, 7, 8}, H={1, 3, 9, 10, 11}, exchange={1, 2, 12, 13, 14},
                    X={1, 2, 15, 16, 17}, operator={1, 2, 18, 19, 20})
    fixture = _fixture(pairs, priority, expected["operator"], expected["X"])
    _rankings(fixture, {1, 2, 3, 4, 5}, expected)
    partial = _audit(fixture, {4: "0", 5: "0"})
    assert optimize(partial, 18)[0]["min_for_hold"] == 18
    assert optimize(partial, 17)[0]["min_for_hold"] is None
