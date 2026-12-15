"""Synthetic tests only."""
import itertools
import json
import unittest

import numpy as np

from scripts.six_bounds import bounds, risk_ratio_bounds, tipping


class MissingBoundsTest(unittest.TestCase):
    def test_exhaustive(self):
        # Dyadic weights give exact arithmetic. Include shared selections.
        a = np.array([1, .75, .25, .5, 0, .5])
        b = np.array([.25, 0, .75, 1, .5, .5])
        for labels in itertools.product([0, 1, np.nan], repeat=len(a)):
            y = np.array(labels)
            missing = np.isnan(y)
            totals, erasing_counts = [], []
            for bits in itertools.product([0, 1], repeat=int(missing.sum())):
                completion = y.copy()
                completion[missing] = bits
                total = a @ completion - b @ completion
                totals.append(total)
                if total <= 0:
                    erasing_counts.append(int(completion[missing & (a < b)].sum()))
            result = bounds(y, a, b)
            tip = tipping(y, a, b)
            self.assertEqual(result["lower"], min(totals))
            self.assertEqual(result["upper"], max(totals))
            self.assertEqual(tip["min_adverse_positives"], min(erasing_counts, default=None))
            json.dumps([result, tip], allow_nan=False)

    def test_partial_checklist(self):
        y = [1, 0, 1, np.nan, np.nan, np.nan]
        a = [1, .5, .5, .75, 0, .25]
        b = [.5, .25, 1, 0, 1, .25]
        self.assertEqual(bounds(y, a, b), dict(
            n=6, known=3, unknown=3, known_positive=2, known_negative=1,
            n_changed=5, n_unknown_plus=1, n_unknown_minus=1, capacity=3,
            known_gains=.5, known_losses=.5, known_net=0,
            known_plus_mass=.75, known_minus_mass=.5,
            unknown_plus_mass=.75, unknown_minus_mass=1, lower=-1, upper=.75))

    def test_risk_assumptions(self):
        y = [1, 0, 1, 0, np.nan, np.nan]
        a = [.25, .75, 0, 0, 1, 0]
        b = [0, 0, .75, .25, 0, 1]
        one = risk_ratio_bounds(y, a, b, 1)
        self.assertEqual((one["lower"], one["upper"]), (-1, -1))
        two = risk_ratio_bounds(y, a, b, 2)
        self.assertEqual((two["lower"], two["upper"]), (-1.375, -.375))
        no_obs = risk_ratio_bounds([np.nan, np.nan], [1, 0], [0, 1], 1)
        self.assertIsNone(no_obs["known_plus_rate"])
        self.assertEqual((no_obs["lower"], no_obs["upper"]), (-1, 1))
        json.dumps(no_obs, allow_nan=False)
        zero = risk_ratio_bounds([0, np.nan, np.nan], [.5, .5, 0], [0, 0, 1], 2)
        self.assertEqual((zero["lower"], zero["upper"]), (-1, 0))

    def test_invalid(self):
        for inputs in [
            ([0], [1], [0]), ([1], [1, 0], [1]), ([[1]], [1], [1]),
            ([1], [np.nan], [1]), ([1], [1], [np.inf]), ([1], [-1], [-1]),
            ([0], [1.01], [1.01]), ([.5], [1], [1]), ([np.inf], [1], [1]),
            ([None], [1], [1]), (np.ma.array([0], mask=[True]), [1], [1]),
        ]:
            with self.assertRaises(ValueError):
                bounds(*inputs)
        for gamma in (.99, np.inf, np.nan):
            with self.assertRaises(ValueError):
                risk_ratio_bounds([0], [1], [1], gamma)
