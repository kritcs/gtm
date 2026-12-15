"""Synthetic checks for the independent paired exchange replay."""
import csv
import hashlib
import io
import random
import unittest

from scripts.six_update_check import replay


def roster(n, wave="a", cat="1"):
    return [dict(wave=wave, cat=cat, u=i, y="", hist=0, base=0, raw=0,
                 full=0, bit=0, swap=0, r=1, avg=0.5) for i in range(n)]


def run(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    stream.seek(0)
    return replay(stream)


class TestUpdateReplay(unittest.TestCase):
    def test_equal_cells_sharp_bounds_and_ties(self):
        rows = roster(29)
        rows[0].update(hist=1, y=1)
        rows[1].update(hist=1)
        rows[2].update(full=1, y=0)
        rows[3].update(full=1)
        other = roster(10, cat="2")
        other[0].update(hist=1, y=1)
        other[1].update(full=1, r=0)
        result = run(rows + other)
        self.assertEqual(result["cells"], 2)
        self.assertEqual(result["hist"]["safe"], dict(
            lower=-0.5, known=-0.25, upper=0, turnover=0.5,
            mean_swapped=1, no_swaps=1))
        # Constant response 1/2 gives equality even at the extremes.
        self.assertEqual(result["hist"]["simple"], dict(
            lower=0, known=0, upper=0, turnover=0, mean_swapped=0, no_swaps=2))

    def test_digest_dismissal_and_admission(self):
        rows = roster(20)
        # SHA-256("10") < SHA-256("1"), SHA-256("9") < SHA-256("0").
        rows[10].update(hist=1, y=1)
        rows[1].update(hist=1, y=0)
        rows[9].update(full=1, y=1)
        rows[0].update(full=1, y=0)
        # One outsider strictly beats both tied insiders.
        rows[9]["r"] = .5
        rows[10]["full"] = rows[1]["full"] = .25
        rows[0]["r"] = .25
        self.assertEqual(run(rows)["hist"]["safe"]["known"], .5)
        # Two tied outsiders strictly beat just one insider.
        rows[0]["r"] = .5
        rows[10]["full"] = .5
        self.assertEqual(run(rows)["hist"]["safe"]["known"], .5)

    def test_joint_ranking_oracle(self):
        rng = random.Random(100)
        for n in (10, 39, 100):
            rows = roster(n)
            for row in rows:
                for score in ("hist", "raw", "base", "full", "r"):
                    row[score] = rng.randrange(5) / 4
                row.update(y=rng.choice(["", 0, 1]), avg=.875)
            result = run(rows)
            self.assertEqual(result, run(rows[::-1]))
            k = n // 10
            digests = [hashlib.sha256(str(i).encode()).hexdigest() for i in range(n)]
            for arm in ("hist", "base", "raw"):
                initial = set(sorted(range(n), key=lambda i: (-rows[i][arm], digests[i]))[:k])
                for policy, rate in (("safe", "r"), ("simple", "avg")):
                    def key(i):
                        p = rows[i][rate]
                        score = rows[i]["full"] * p + (1 - p) * (i in initial)
                        return -score, i not in initial, digests[i]

                    chosen = set(sorted(range(n), key=key)[:k])
                    entry = result[arm][policy]
                    self.assertEqual(entry["mean_swapped"], len(chosen - initial))
                    for metric, fill in (("lower", initial), ("known", set()), ("upper", chosen)):
                        hits = {i for i in range(n) if rows[i]["y"] == 1 or
                                (rows[i]["y"] == "" and i in fill)}
                        self.assertEqual(entry[metric], (len(hits & chosen) - len(hits & initial)) / k)

    def test_reject_bad_cells(self):
        for patch in (dict(u="01"), dict(avg=.6), dict(y=2), dict(r="NaN")):
            rows = roster(10)
            rows[0].update(patch)
            with self.assertRaises(ValueError):
                run(rows)
        with self.assertRaises(ValueError):
            run(roster(9))
