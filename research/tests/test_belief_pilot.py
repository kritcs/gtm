"""Synthetic checks only. No field records or external services."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import belief_pilot as pilot


def read(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))


def write(path, rows):
    with path.open("w", newline="") as f:
        csv.writer(f).writerows(rows)


class PilotTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name) / "demo"
        self.forecasts = self.directory / "forecasts.csv"
        self.labels = self.directory / "followup.csv"
        self.target = self.directory / "freeze.json"
        self.cli = [sys.executable, "-B", pilot.__file__]
        subprocess.check_call(self.cli + ["--example", self.directory])

    def test_cli_and_bounds(self):
        digest = subprocess.check_output(self.cli + ["freeze", self.forecasts, self.target],
                                         text=True).strip()
        output = subprocess.check_output(self.cli + ["score", self.target, self.labels,
                                                     "--sha256", digest], text=True)
        self.assertNotIn("A01", output)
        self.assertNotIn("S01", output)
        report = json.loads(output)
        self.assertEqual([d["extra_hits_bounds"] for d in report["by_startup"]],
                         [[1, 1], [-1, -1], [-1, 0], [0, 1], [0, 0]])
        pooled = report["pooled"]
        self.assertEqual(pooled["extra_hits_bounds"], [-1, 1])
        self.assertEqual(pooled["extra_hits_per_offer_bounds"], [-.01, .01])
        self.assertEqual((pooled["definite_gains"], pooled["definite_losses"]), (1, 1))
        self.assertEqual(pooled["changed_with_starter"], 5)
        self.assertEqual(pooled["event"]["observed"], 98)
        self.assertEqual(pooled["event"]["coverage"], .85)
        self.assertEqual(pooled["use"]["eligible"], 7)
        self.assertEqual(pooled["use"]["observed"], 6)
        self.assertAlmostEqual(pooled["use"]["base_brier"], .36)
        self.assertAlmostEqual(pooled["use"]["blend_brier"], (4*.36 + 2*.25)/6)
        self.assertAlmostEqual(report["by_startup"][0]["event"]["brier_gain"], (.64-.16)/20)

    def test_freeze(self):
        digest = pilot.freeze(self.forecasts, self.target)
        self.assertEqual(self.target.stat().st_mode & 0o222, 0)
        with self.assertRaises(FileExistsError):
            pilot.freeze(self.forecasts, self.target)
        with self.assertRaises(FileExistsError):
            pilot.example(self.directory)
        fields, *rows = read(self.forecasts)
        write(self.forecasts, [fields] + rows[::-1])
        self.assertEqual(pilot.freeze(self.forecasts, self.directory / "second"), digest)
        self.target.chmod(0o600)
        self.target.write_bytes(self.target.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "digest"):
            pilot.score(self.target, self.directory / "absent", digest)

    def test_passes_and_no_starters(self):
        fields, *rows = read(self.forecasts)
        for row in rows:
            row[-2:] = ["", ""]
        write(self.forecasts, [fields] + rows)
        digest = pilot.freeze(self.forecasts, self.target)
        write(self.labels, [pilot.FOLLOWUP] + [r[:2] + ["0", "NA"] for r in reversed(rows)])
        p = pilot.score(self.target, self.labels, digest)["pooled"]
        self.assertEqual(p["replacements"], 0)
        self.assertEqual(p["event"]["brier_gain"], 0)
        self.assertEqual(p["event"]["coverage"], 0)
        self.assertIsNone(p["use"]["blend_brier"])
        self.assertIsNone(p["use"]["ascertainment"])

    def test_bad_inputs(self):
        digest = pilot.freeze(self.forecasts, self.target)
        for path, edits in [
            (self.forecasts, [(0, "company"), (1, "A02"), (2, "21"), (2, "3"),
                              (3, "02"), (4, ""), (5, "nan"), (6, "-1"), (7, "1.1")]),
            (self.labels, [(1, "A02"), (1, "A99"), (2, ""), (2, "yes"), (3, "1")]),
        ]:
            original = read(path)
            for column, value in edits + [(None, None)]:
                with self.subTest(path=path.name, column=column, value=value):
                    rows = [row[:] for row in original]
                    if column is None:
                        rows.pop()
                    else:
                        rows[1][column] = value
                    write(path, rows)
                    with self.assertRaises(ValueError):
                        if path == self.forecasts:
                            pilot.freeze(path, self.directory / "invalid")
                        else:
                            pilot.score(self.target, path, digest)


def test_matching_is_blind_and_respects_distance():
    def card(a,b,c,d):
        return dict(base_event=a,base_use=b,founder_event=c,founder_use=d)
    x = [card('.1','.2','.9','.8'),card('.2','.2','.1','.3'),
         card('.1','.2','','.3'),card('.2','.31','.6','.4'),
         card('.1','.2','','')]
    pilot.assign_swaps(x)
    assert [z['paired'] for z in x]==[True,True,False,False,False]
    assert x[0]['swapped_event']=='.1' and x[1]['swapped_use']=='.8'
    for row in x[2:]:
        assert row['swapped_event']==row['founder_event']


def test_wrong_account_bounds_and_blind_order():
    with tempfile.TemporaryDirectory() as root:
        here = Path(root)/'study'
        pilot.example(here)
        path = here/'forecasts.csv'
        h,*rows = read(path)
        for i,r in enumerate(rows):
            r[-2:] = ['1' if i%20==5 else '.2','.5']
        write(path,[h]+rows)
        digest = pilot.freeze(path,here/'f')
        write(path,[h]+rows[::-1])
        assert digest==pilot.freeze(path,here/'g')
        out = pilot.score(here/'f',here/'followup.csv',digest)['pooled']
        assert out['wrong_account']==dict(pairs=50,unmatched=0,changed_event_answers=10,
                                            changed_use_answers=0,replacements=5,extra_hits_bounds=[-1,1])
        assert out['swapped_top5']==out['base_top5']
