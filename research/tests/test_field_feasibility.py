"""No partner data. Enumerate unknown binary labels independently of calculator."""
import json
from itertools import product
import sys

import pytest

from scripts.field_feasibility import evaluate, main


def row(i, k=(0, 0), r=(0, 0), default="K", answer="pass"):
    return dict(id=str(i), eligible=10, slots=2, k_hits=k[0], k_unknown=k[1],
                r_hits=r[0], r_unknown=r[1], default=default, answer=answer)


def brute(rows, fallback):
    outcomes = []
    for d in rows:
        k = [d["k_hits"] + sum(bits) for bits in product((0, 1), repeat=d["k_unknown"])]
        r = [d["r_hits"] + sum(bits) for bits in product((0, 1), repeat=d["r_unknown"])]
        outcomes.append(list(product(k, r)))
    samples = {"perfect": [], "actual": []}
    for completion in product(*outcomes):
        k_total = sum(k for k, r in completion)
        r_total = sum(r for k, r in completion)
        deploy = actual = perfect = 0
        for d, (k, r) in zip(rows, completion):
            default = k if d["default"] == "K" else r
            deploy += default
            perfect += max(k, r)
            if d["answer"] in ("pass", "timeout"):
                actual += {"deployment": default, "K": k, "R": r}[fallback]
            else:
                actual += k if d["answer"] == "K" else r
        for name, total in (("perfect", perfect), ("actual", actual)):
            samples[name].append(dict(K=total-k_total, R=total-r_total,
                                      deployment=total-deploy,
                                      best_fixed=total-max(k_total, r_total)))
    for name, values in samples.items():
        for base in values[0]:
            diffs = [v[base] for v in values]
            yield name, base, [min(diffs), max(diffs)]


def check(rows, fallback="deployment"):
    result = evaluate(rows, fallback=fallback)
    for policy, base, interval in brute(rows, fallback):
        assert result[policy]["incremental_hits"][base] == interval


def test_all_two_decision_one_slot_cases():
    options = list(product(((0, 0), (1, 0), (0, 1)), repeat=2))
    decisions = list(product(options, "KR", ("K", "R", "pass")))
    for pair in product(decisions, repeat=2):
        rows = [dict(row(i, k, r, default, answer), slots=1)
                for i, ((k, r), default, answer) in enumerate(pair)]
        check(rows)


def test_asymmetric_unknowns_and_fallback():
    rows = [row(0, (0, 2), (0, 1), "K", "timeout"),
            row(1, (0, 1), (0, 2), "R", "pass"),
            row(2, (1, 1), (1, 1), "R", "K"),
            row(3, (2, 0), (0, 1), "K", "R")]
    for fallback in ("K", "R", "deployment"):
        check(rows, fallback)


def test_incompatible_endpoints():
    for n in (1, 3, 5):
        rows = [row(i, (0, 1), (0, 1)) for i in range(n)]
        check(rows)
        gains = evaluate(rows)["perfect"]["incremental_hits"]
        assert gains["K"] == gains["R"] == [0, n]
        assert gains["best_fixed"] == [0, n // 2]


def test_break_even_passes_and_timeouts():
    rows = [row(0, r=(1, 0), answer="R"), row(1), row(2, answer="timeout")]
    result = evaluate(rows, cost=".10", value=".30")
    assert (result["passes"], result["timeouts"], result["switches"]) == (1, 1, 1)
    assert result["displaced_slots"] == 2
    assert result["break_even_hits_per_question"] == "1/3"
    assert result["minimum_total_hits_for_profit"] == 2
    assert result["actual"]["net_vs_deployment"] == ["0", "0"]
    assert result["actual"]["strict_profit_vs_deployment"] == "none"
    for v, expected in ((".29", "none"), (".31", "all")):
        assert evaluate(rows, cost=".10", value=v)["actual"]["strict_profit_vs_deployment"] == expected
    rows[0]["r_unknown"] = 1
    assert evaluate(rows, cost=".10", value=".30")["actual"]["strict_profit_vs_deployment"] == "some"


def test_historical_only_and_tie():
    d = row(0, (1, 0), (1, 0))
    del d["answer"]
    result = evaluate([d])
    assert "actual" not in result and "total_cost" not in result
    assert all(v == [0, 0] for v in result["perfect"]["incremental_hits"].values())
    with pytest.raises(ValueError):
        evaluate([d, row(1)])


@pytest.mark.parametrize("patch", [dict(k_hits=-1), dict(k_unknown=1.0), dict(r_hits=True),
                                   dict(eligible=3), dict(r_hits=2, r_unknown=1),
                                   dict(default="pass"), dict(answer=None), dict(id=" "),
                                   dict(unexpected="extra")])
def test_bad_fields(patch):
    with pytest.raises(ValueError):
        evaluate([row(0) | patch])


def test_bad_inputs():
    for rows in ([], [row(0)] * 2, [{}]):
        with pytest.raises(ValueError):
            evaluate(rows)
    for cost, value in ((None, 1), (1, None), (-1, 1), (1, 0), ("NaN", 1), (1, "inf")):
        with pytest.raises(ValueError):
            evaluate([row(0)], cost=cost, value=value)


def test_cli(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(sys, "argv", ["calculator", "--example", "--cost", "6", "--value", "60"])
    main()
    assert json.loads(capsys.readouterr().out)["synthetic_example"]
    path = tmp_path / "synthetic.json"
    path.write_text(json.dumps([row("private_key")]))
    monkeypatch.setattr(sys, "argv", ["calculator", "--input", str(path)])
    main()
    out = capsys.readouterr().out
    assert "private_key" not in out and not json.loads(out)["synthetic_example"]
