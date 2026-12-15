"""Synthetic CSV contract and point-in-time checks."""
import csv
from pathlib import Path
import tempfile
import unittest

from scripts.belief_inputs import ACCOUNTS, CONTACTS, load

DAY = 86400
C = 100 * DAY
DONOR = dict(startup="S0", account="A0", role="donor", priority="", cutoff=40*DAY,
             invited=41*DAY, employees=0, employee_at=40*DAY-1, event=0, use="NA",
             resolved=78*DAY)
LOCAL = dict(DONOR, startup="S1", role="local", event=1, use=0)
CONTACT = dict(startup="S1", account="A1", contact="C1", person="P1", kind="reply",
               occurred=C-1, available=C-1)


def targets(startup="S1", cutoff=C):
    return [dict(startup=startup, account=f"A{i}", role="target", priority=100+i,
                 cutoff=cutoff, invited=cutoff+i, employees="", employee_at="",
                 event="", use="", resolved="") for i in range(1, 21)]


class InputsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.accounts = Path(temp.name) / "accounts.csv"
        self.contacts = Path(temp.name) / "contacts.csv"

    def read(self, accounts=None, contacts=()):
        if accounts is None:
            accounts = [DONOR, *targets()]
        for path, fields, rows in ((self.accounts, ACCOUNTS, accounts),
                                   (self.contacts, CONTACTS, contacts)):
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
        return load(self.accounts, self.contacts)

    def test_typed_and_sorted(self):
        rows = self.read([*targets(), LOCAL, DONOR])
        self.assertEqual([(r["startup"], r["account"]) for r in rows],
                         sorted((r["startup"], r["account"]) for r in rows))
        zeros = dict(inbound=0, pricing=0, outbound=0, distinct=0)
        self.assertEqual(rows[0], dict(DONOR, priority=None, use=None, **zeros))
        self.assertEqual(rows[1], dict(LOCAL, priority=None, **zeros))
        self.assertEqual(rows[2], dict(targets()[0], employees=None, employee_at=None,
                                      event=None, use=None, resolved=None, **zeros))

    def test_contact_window_and_identity(self):
        contacts = [
            CONTACT,
            dict(CONTACT, contact="C2", kind="pricing", occurred=C-30*DAY),
            dict(CONTACT, contact="C3", person="P2", kind="pricing"),
            dict(CONTACT, contact="C4", person="P3", kind="outbound"),
            dict(CONTACT, contact="C5", occurred=C-30*DAY-1),
            dict(CONTACT, contact="C6", available=C),
            dict(CONTACT, contact="C7", occurred=C, available=C),
            dict(CONTACT, contact="C8", occurred=C+1, available=C+1),
            dict(CONTACT, startup="S0", account="A0", occurred=40*DAY-1, available=40*DAY),
            dict(CONTACT, startup="S0", account="A0", contact="C2",
                 occurred=10*DAY, available=10*DAY),
        ]
        donor, target, *others = self.read(contacts=contacts[::-1])
        self.assertEqual(donor["inbound"], 1)
        self.assertEqual([target[k] for k in ("inbound", "pricing", "outbound", "distinct")],
                         [3, 2, 1, 2])
        self.assertFalse(any(r["inbound"] for r in others))

    def test_company_clocks_and_local_limit(self):
        group = [DONOR, *targets(), *targets("S2", C+1)]
        history = [dict(LOCAL, startup="S2", account=f"A{i}", resolved=C)
                   for i in range(21, 42)]
        self.assertEqual(len(self.read(group + history[:20])), 61)
        for rows in (group + history, group + [dict(LOCAL, resolved=C)],
                     [dict(DONOR, resolved=C), *group[1:]],
                     group + [dict(history[0], resolved=C+1)]):
            with self.assertRaises(ValueError):
                self.read(rows)

    def test_invalid_rosters(self):
        batch = targets()
        for rows in ([DONOR], batch, [DONOR, *batch[:-1]], [DONOR, *batch, batch[0]],
                     [DONOR, *batch, dict(DONOR, startup="S1")],
                     [DONOR, *batch, dict(LOCAL, startup="S2")],
                     [DONOR, *batch, dict(LOCAL, account="A1")]):
            with self.assertRaises(ValueError):
                self.read(rows)

    def test_account_fields(self):
        batch = targets()
        for change in (dict(startup="S１"), dict(account="A"), dict(role="unknown"),
                       dict(priority=""), dict(priority=0), dict(priority=102),
                       dict(cutoff=C-1), dict(invited=C), dict(cutoff=0),
                       dict(employees=1), dict(employee_at=1), dict(employees=1, employee_at=C),
                       dict(employees=-1, employee_at=1), dict(employees="1.0", employee_at=1),
                       dict(event=0), dict(use="NA"), dict(resolved=C)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.read([DONOR, dict(batch[0], **change), *batch[1:]])
        for change in (dict(priority=1), dict(event=""), dict(event=2), dict(use=0),
                       dict(use=""), dict(event=1), dict(event=1, use=2), dict(resolved=""),
                       dict(resolved=DONOR["resolved"]-1), dict(invited=DONOR["cutoff"])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.read([dict(DONOR, **change), *batch])

    def test_contact_fields_even_if_excluded(self):
        late = dict(CONTACT, occurred=C, available=C+1)
        for change in (dict(account="A99"), dict(contact="name"), dict(person="P-1"),
                       dict(kind="open"), dict(available=C-1), dict(occurred=0),
                       dict(occurred="1e4"), dict(available="")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.read(contacts=[dict(late, **change)])
        with self.assertRaises(ValueError):
            self.read(contacts=[CONTACT, dict(late, account="A2")])

    def test_csv_structure(self):
        self.read()
        for path in (self.accounts, self.contacts):
            original = path.read_bytes()
            for malformed in (b"", b"extra," + original, original + b"short\n",
                              original + b'"unfinished', original + b"\n"):
                path.write_bytes(malformed)
                with self.assertRaises(ValueError):
                    load(self.accounts, self.contacts)
            path.write_bytes(original)
