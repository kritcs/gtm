"""Synthetic checks for registration 45."""
import unittest

from scripts.belief_support import summary


def slate(T, outcomes, a=0, stars=0, system=0, u='01'):
    return [dict(T=str(T), u=u, i=str(i), y=str(y), p=-i, a=int(i == a),
                 stars=int(i == stars), system=int(i == system))
            for i, y in enumerate(outcomes)]


class TestSupport(unittest.TestCase):
    def test_width_and_paired_comparison(self):
        rows = (slate(1, [0, 0, 1], a=2, stars=1) +
                slate(2, [0, 1, 0], a=2, system=1) +
                slate(3, [0, 1]) + slate(4, [1]) +
                slate(3, [0, 0], u='1'))
        r = summary(rows)
        self.assertEqual((r['decisions'], r['possible']), (4, 3))
        top = r['budgets'][1]
        pair = top['p+a']
        self.assertEqual((pair['slots'], pair['mean_width']), (6, 1.5))
        self.assertEqual((pair['hits'], pair['matched_p_hits']), (1, 1))
        self.assertEqual((pair['gained_vs_matched_p'], pair['lost_vs_matched_p']), (1, 1))
        self.assertEqual((top['p@2L']['hits'], top['p@4L']['slots']), (2, 10))
        self.assertEqual((top['p+stars']['hits'], top['p+system']['hits']), (0, 1))
        self.assertEqual(top['all']['net_vs_p1'], 2)
        self.assertEqual(r['outside_four_top_choices'], 1)
        self.assertEqual(r['holds'], {'H1': False, 'H2': True})
        for stats in r['budgets'][8].values():
            self.assertEqual((stats['slots'], stats['hits']), (10, 3))

    def test_ties_lexical_and_multiple_hits(self):
        rows = slate(1, [0, 1, 1], a=0)
        for row, item in zip(rows, ['2', '10', '11']):
            row.update(i=item, p=1)
        r = summary(reversed(rows))
        self.assertEqual(r['possible'], 1)
        top = r['budgets'][1]
        self.assertEqual(top['p']['hits'], 1)
        self.assertEqual(top['a']['lost_vs_p1'], 1)
        self.assertEqual(top['all']['hits'], 1)

    def test_thresholds_and_deeper_prefixes(self):
        rows = slate(1, [0] * 16 + [1], a=16)
        rows += slate(2, [0, 0, 1])
        self.assertEqual(summary(rows)['holds'], {'H1': False, 'H2': False})
        rows += slate(3, [0, 0, 1])
        self.assertTrue(summary(rows)['holds']['H1'])
        rows += slate(4, [0, 1, 0], a=2)
        self.assertTrue(summary(rows)['holds']['H2'])  # tie only at L=1

    def test_invalid_rows(self):
        rows = slate(1, [0, 1])
        for bad in [rows[:1], rows + rows, rows + slate(2, [2, 0]),
                    [rows[0], dict(rows[1], p='nan')]]:
            with self.assertRaises(ValueError):
                summary(bad)
