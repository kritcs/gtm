"""Synthetic-only independent replay tests."""
import csv
import hashlib
import io
import unittest
from zipfile import ZipFile

from scripts.belief_verify import BELIEFS, HEADERS, RATINGS, rating_time, verify


def report(film, time="2023-03-12 01:00:00", seen="0", stars="3.5", certainty="2", user="01"):
    return [user, film, seen, "", "", stars, certainty, time, "", "x", ""]


def replay(prompts, ratings=(), labels=False):
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, records in [(BELIEFS, prompts), (RATINGS, ratings)]:
            stream = io.StringIO()
            stream.write(HEADERS[name] + "\n")
            csv.writer(stream).writerows(records)
            archive.writestr("folder/" + name, stream.getvalue())
    with ZipFile(buffer) as archive:
        return verify(archive, labels)


class VerifyTest(unittest.TestCase):
    def test_chicago(self):
        self.assertEqual(str(rating_time("2023-03-12 02:32:57")), "2023-03-12 08:00:00")
        self.assertEqual(str(rating_time("2023-11-05 01:30:00")), "2023-11-05 07:30:00")

    def test_eligibility(self):
        prompts = [
            report("a", "2023-03-31 00:00:00"),
            report("b", "2023-03-31 00:00:01"), report("b", "2023-04-05 00:00:00"),
            report("c"), report("c", "2023-02-05 00:00:00"),
            report("d"), report("d"),
            report("e"), report("e"), report("e", "2023-03-01 00:00:00"),
            report("f", "2023-04-01 00:00:00", seen="1"), report("f"),
            report("g", "2023-04-01 00:00:01", seen="1"), report("g"),
            report("h", stars="0"), report("i", certainty="2.5"),
            report("j", seen="-1"), report("k", stars="NaN"),
            report("l", "2024-03-01 00:00:00"), report("l", certainty="6"),
            report("m", "2024-04-01 00:00:00"),
        ]
        result = replay(prompts)
        self.assertEqual(set(result), {"origins"})
        counts = result["origins"]
        self.assertEqual(len(counts), 13)
        self.assertEqual(counts["2023-04-01"], dict(n=3, users=1, films=3))
        self.assertEqual(counts["2024-04-01"]["n"], 1)
        self.assertEqual(sum(row["n"] for row in counts.values()), 4)

    def test_incidence(self):
        prompts = [report("z"), report("10"), report("2"), report("z", user="1")]
        ratings = [
            ("01", "10", "4.0", "2023-04-28 19:00:00"),
            ("01", "2", "4", "2023-04-28 19:00:01"),
            ("01", "2", "0", "2023-04-01 00:00:00"),
            ("01", "z", "0.5", "2023-03-31 19:00:01"),
            ("01", "z", "5", "2023-04-02 19:00:01"),
            ("1", "z", "5", "2023-04-02 19:00:01"),
            ("1", "z", "5", "2023-03-31 19:00:00"),
            ("01", "10", "4.25", "2023-03-31 18:00:00"),
        ]
        result = replay(prompts, ratings, labels=True)
        self.assertEqual(result["origins"]["2023-04-01"], dict(n=3, users=1, films=3, hits=2))
        payload = (b'[["2023-04-01","01","10",1],["2023-04-01","01","2",0],'
                   b'["2023-04-01","01","z",1]]')
        self.assertEqual(result["sha256"], hashlib.sha256(payload).hexdigest())
        self.assertEqual(result, replay(prompts[::-1], ratings[::-1], labels=True))
