"""Pure source roster for category transfer. No fitting, scoring or panel I/O."""
from hashlib import sha256

import numpy as np
import pandas as pd

from scripts.six_panel import plus


def _valid(checks, target):
    """Apply checklist rules only to the eight visible entries.

    Target alone leaves no evidence of an answer. None plus target counts
    as none because the contradiction cannot be detected after masking.
    """
    if checks is None or len(checks) != 9:
        return False
    visible = [checks[i] for i in range(9) if i != target]
    return (all(v in (0, 1) for v in visible) and any(visible)
            and (not checks[7] or sum(visible) == 1))


def donor(rows, target, end):
    """Expand first source appearances with scheduled follow-up through end.

    Input is six_panel.assemble output. The caller must enforce due < origin
    for training and handle missing y. Only own and other0..3 are features.
    """
    if not isinstance(target, (int, np.integer)) or not 0 <= target < 6:
        raise ValueError("invalid target")
    cats = [c for c in range(6) if c != target]
    panel = {}
    for wave, u, _, age, checks, forecasts in rows:
        if not 201608 <= wave <= end:
            continue
        digest = sha256(str(int(u)).encode()).digest()
        if int.from_bytes(digest, "big") % 4 >= 2:
            continue
        if (wave, u) in panel:
            raise ValueError("duplicate source key")
        panel[wave, u] = age, checks, forecasts

    seen, records = set(), []
    for wave, u in sorted(panel):
        if u in seen:
            continue
        seen.add(u)
        age, checks, forecasts = panel[wave, u]
        due = plus(wave)
        if due > end or age is None or not 2 <= age <= 8 or not _valid(checks, target):
            continue
        if not all(forecasts[c] is not None and 0 <= forecasts[c] <= 100 for c in cats):
            continue
        p = {c: forecasts[c] / 100 for c in cats}
        follow = panel.get((due, u))
        answers = follow[1] if follow is not None else None
        known = _valid(answers, target)
        for c in cats:
            if checks[c] == 0:
                others = sorted(p[i] for i in cats if i != c)
                y = float(answers[c]) if known else np.nan
                records.append((wave, u, due, c, p[c], *others, y))
    return pd.DataFrame(records, columns=[
        "wave", "u", "due", "cat", "own", "other0", "other1", "other2", "other3", "y"])
