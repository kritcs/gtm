"""Synthetic checks for frozen automatic forecasts."""
import unittest

import numpy as np
from scipy.special import logit

from scripts.belief_automatic import predict


def row(company, account, role="target", event=None, use=None, **features):
    return dict(dict(startup=company, account=account, role=role, event=event,
                     use=use, employees=10, inbound=3, outbound=2, pricing=0,
                     distinct=1), **features)


class AutomaticTest(unittest.TestCase):
    def setUp(self):
        self.donors = [row("D", str(i), "donor", event, use, distinct=i)
                       for i, (event, use) in enumerate([(0, None), (1, 0), (1, 1)])]
        self.targets = [row(c, str(i), distinct=i) for c in ("A", "B") for i in range(3)]
        self.rows = self.donors + self.targets

    def test_constant_columns_and_breadth(self):
        forecasts = predict(self.rows)
        low, high = forecasts["A", "1"], forecasts["A", "2"]
        self.assertEqual(set(low), {"X", "G", "X0", "G0"})
        for arm in ("X", "G"):
            self.assertEqual(low[arm], low[arm + "0"])
        self.assertEqual(low["X"], high["X"])
        self.assertAlmostEqual(low["X"]["event"], 2/3)
        self.assertAlmostEqual(low["X"]["use"], .5)
        # Among starters the two breadth values standardize to -1 and +1.
        # At the optimum, symmetry gives intercept 0 and slope b = 2(1-p_high).
        p = high["G"]["use"]
        self.assertGreater(p, .5)
        self.assertAlmostEqual(low["G"]["use"], 1-p)
        self.assertAlmostEqual(logit(p), 2*(1-p))

    def test_endpoint_specific_median_and_missing_flag(self):
        donors = [dict(r, employees=size) for r, size in zip(self.donors, (500, 1, 9))]
        targets = [row("A", "missing", employees=None), row("A", "median", employees=5)]
        scores = predict(donors + targets)
        self.assertEqual(scores["A", "missing"]["X"]["use"], scores["A", "median"]["X"]["use"])
        donors[1]["employees"] = None
        scores = predict(donors + [targets[0], row("A", "known", employees=9)])
        self.assertLess(scores["A", "missing"]["X"]["use"], scores["A", "known"]["X"]["use"])

    def test_count_transforms(self):
        for name in ("inbound", "pricing", "outbound", "employees"):
            with self.subTest(feature=name):
                donors = [dict(r, **{name: n}) for r, n in zip(self.donors, (1, 3, 15))]
                targets = [row("A", str(n), **{name: n}) for n in (3, 7, 15)]
                scores = predict(donors + targets)
                logits = [logit(scores["A", str(n)]["X"]["use"]) for n in (3, 7, 15)]
                self.assertLess(logits[0], logits[2])
                self.assertAlmostEqual(logits[1], (logits[0] + logits[2])/2)

    def test_local_shift_only(self):
        zero = predict(self.rows)
        updated = predict(self.rows + [row("A", "history", "local", 1, 0)])
        for key in zero:
            if key[0] == "B":
                self.assertEqual(updated[key], zero[key])
            for arm in ("G0", "X0"):
                self.assertEqual(updated[key][arm], zero[key][arm])
        for arm in ("G", "X"):
            for endpoint, label in (("event", 1), ("use", 0)):
                before = np.array([zero["A", str(i)][arm][endpoint] for i in range(3)])
                after = np.array([updated["A", str(i)][arm][endpoint] for i in range(3)])
                np.testing.assert_array_equal(before.argsort(), after.argsort())
                np.testing.assert_allclose(logit(after)-logit(before), label-after[1], atol=1e-9)

    def test_no_local_starters(self):
        scores = predict(self.rows + [row("A", "history", "local", 0)])
        for arm in ("X", "G"):
            account = scores["A", "0"]
            self.assertEqual(account[arm]["use"], account[arm+"0"]["use"])
            self.assertLess(account[arm]["event"], account[arm+"0"]["event"])

    def test_invalid_inputs(self):
        bad = [row("A", "history", "donor", 0), row("A", "label", event=0),
               row("A", "label", use=1), row("A", "history", "local", 1),
               row("A", "history", "local", 0, 1), row("A", "history", "local"),
               row("B", "0", "local", 0), row("A", "bad", inbound=None),
               row("A", "bad", pricing=-1), row("A", "bad", employees=-2), {}]
        for extra in bad:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                predict(self.rows + [extra])
        with self.assertRaises(ValueError):
            predict(self.rows + [row("A", f"L{i}", "local", 0) for i in range(21)])

    def test_insufficient_donors(self):
        for donors in ([], self.donors[1:], self.donors[:-1],
                       [dict(r, employees=None) if r["event"] else r for r in self.donors]):
            with self.subTest(donors=donors), self.assertRaises(ValueError):
                predict(donors + self.targets)
