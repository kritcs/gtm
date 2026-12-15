"""Fictional workflow fixture only. No empirical predictions or study data."""

import csv
from pathlib import Path
from random import Random

_DAY = 86_400
_CUTOFF = 1_740_000_000


def example(path: Path) -> None:
    """Create four synthetic CSVs together in a new owner-only directory."""
    path.mkdir(mode=0o700)
    rng = Random(1729)
    accounts, contacts, answers, followup = [], [], [], []

    for s, n in enumerate((0, 1, 5, 10, 20, 40, 40, 40), 1):
        startup = f"S{s:02}"
        priorities = rng.sample(range(1, 21), 20)
        ranks = rng.sample(range(1, 21), 20)
        for i in range(n + (20 if s <= 5 else 0)):
            key = startup, f"A{i + 1:03}"
            target = i >= n
            j = i - n
            cutoff = _CUTOFF if target else _CUTOFF - (50 + i) * _DAY
            invited = cutoff + _DAY
            size = ("", "") if i % 9 == 0 else (rng.randint(1, 500), cutoff - _DAY)
            if target:
                accounts.append((*key, "target", priorities[j], cutoff, invited, *size, "", "", ""))
                operator = ("", "") if s == 5 else (ranks[j], cutoff - 60)
                first = "" if s != 1 and j in (2, 9) else f"{rng.randrange(101) / 100:.2f}"
                second = "" if j in (2, 14) else f"{rng.randrange(101) / 100:.2f}"
                answers.append((*key, cutoff + 600 + j, first, second, *operator))
                event = "?" if j == 19 else int(j % 3 == 0)
                use = ("?" if j == 0 else j % 2) if event == 1 else "NA"
                followup.append((*key, event, use))
            else:
                event = int(i % 2 == 1)
                use = (i // 2) % 2 if event else "NA"
                role = "local" if s <= 5 else "donor"
                accounts.append((*key, role, "", cutoff, invited, *size, event, use, invited + 37 * _DAY))

            # Vary the number of people independently of the number of replies.
            kinds = ["reply"] * rng.randrange(6) + ["pricing"] * rng.randrange(3)
            kinds += ["outbound"] * rng.randint(1, 4)
            logs = [(kind, cutoff - rng.randint(1, 29) * _DAY, 60) for kind in kinds]
            # One stale message, one late arrival and one future message.
            logs.extend([("reply", cutoff - 31 * _DAY, 60),
                         ("pricing", cutoff - 60, 120), ("reply", cutoff + 60, 60)])
            for kind, occurred, delay in logs:
                person = f"P{i * 4 + rng.randint(1, 4)}"
                contacts.append((*key, f"C{len(contacts) + 1}", person, kind, occurred, occurred + delay))

    for name, header, rows in (
        ("accounts", "startup,account,role,priority,cutoff,invited,employees,employee_at,event,use,resolved", accounts),
        ("contacts", "startup,account,contact,person,kind,occurred,available", contacts),
        ("answers", "startup,account,received,founder_event,founder_use,operator_rank,operator_at", answers),
        ("followup", "startup,account,event,use", followup),
    ):
        with (path / f"{name}.csv").open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header.split(","))
            writer.writerows(rows)
