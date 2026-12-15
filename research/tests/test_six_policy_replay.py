"""Synthetic panels only. No survey file or primary analysis dependencies."""
import csv
import io
import itertools
import unittest

from scripts.six_policy_replay import replay


def panel(wave=202301, n=10, offset=0):
    # Full and bit share a missing selection. Hist ties on all scores.
    return [dict(wave=wave, cat=c, u=f"{i + offset:04d}",
                 y="" if i < 3 else int(i == 9), hist=0,
                 base=int(i == 1), full=int(i == 0), raw=int(i == 2),
                 swap=int(i == 9), bit=int(i == 0))
            for c in range(6) for i in range(n)]


def run(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    stream.seek(0)
    return replay(stream)


class ReplayTest(unittest.TestCase):
    def test_common_completions(self):
        result = run(panel())
        self.assertEqual(result["observed"], 42)
        self.assertEqual(result["slots"], 6)
        picks = dict(full=0, bit=0, base=1, raw=2, hist=9, swap=9)
        expected = {"full-hist", "full-base", "full-raw", "full-swap",
                    "full-bit", "bit-base", "raw-base"}
        self.assertEqual(set(result["contrasts"]), expected)
        completions = [list(bits) + [0] * 6 + [1]
                       for bits in itertools.product((0, 1), repeat=3)]
        for name, metrics in result["contrasts"].items():
            a, b = (picks[p] for p in name.split("-"))
            values = [y[a] - y[b] for y in completions]
            self.assertEqual(metrics["known"], values[0])
            self.assertEqual(metrics["lower"], min(values))
            self.assertEqual(metrics["upper"], max(values))
            self.assertEqual(metrics["changed"], int(a != b))
        # Separate worst cases would produce [-1.8, 1.8].
        values = [(y[0] - y[1]) - .8 * (y[0] - y[1]) for y in completions]
        self.assertAlmostEqual(result["retention"]["lower"], min(values))
        self.assertAlmostEqual(result["retention"]["upper"], max(values))
        self.assertEqual(result["contrasts"]["full-swap"]["brier_gain"], -1 / 7)
        self.assertEqual(result, run(panel()[::-1]))

    def test_cell_weights_and_floor(self):
        second = panel(202305, 29, 100)
        for row in second:
            row.update(full=0, base=0, y=0, hist=0, swap=0, bit=0, raw=0)
        first = panel()
        for row in first:
            if row["cat"] != 0:
                row["full"] = row["swap"]
        result = run(first + second)
        self.assertEqual(result["slots"], 18)
        self.assertEqual(result["rows"], 234)
        self.assertEqual(result["waves"], 2)
        self.assertEqual(result["cells"], 12)
        pair = result["contrasts"]["full-swap"]
        self.assertEqual(pair["known"], -1 / 12)
        self.assertAlmostEqual(pair["brier_gain"], -1 / 84)
        self.assertEqual(pair["changed"], 1 / 12)
        self.assertEqual(result["retention"]["known"], -4 / 12)

    def test_no_observed(self):
        rows = panel()
        for row in rows[:10]:
            row["y"] = ""
        pair = run(rows)["contrasts"]["full-swap"]
        self.assertIsNone(pair["brier_gain"])
        self.assertEqual(pair["upper"], 1 / 6)
        self.assertEqual(pair["lower"], -1)

    def test_distinct_risk_sets(self):
        self.assertEqual(run(panel(n=11)[1:])["rows"], 65)

    def test_reject_invalid(self):
        for rows in [panel(n=9), panel()[1:], panel()[10:], panel() + panel()[:1],
                     panel() + panel(202305), panel(202313), panel(20231)]:
            with self.assertRaises(ValueError):
                run(rows)
        for field, value in [("u", "1"), ("u", "0.5"), ("cat", -1),
                             ("cat", 6), ("bit", "nan"), ("hist", 1.1), ("y", 2)]:
            rows = panel()
            rows[0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                run(rows)
