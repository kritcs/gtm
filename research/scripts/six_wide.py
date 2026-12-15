"""53. Richer comparators on reused SCE development, no 2024 reports.

W1 inputs link and each covariate block has >=70% valid coverage. W2 richer
B beats original B on observed Brier. W3 F still improves observed Brier
vs richer B. W4 Simple still improves worst-case over richer B. W5 fails
to establish gain over Raw. W6 both independent arithmetic checks agree.
See results/six_purchase.md for gates before running.
"""
import json
import os

import numpy as np

from scripts import six_demog as demog
from scripts import six_purchase as study
from scripts import six_update as update
from scripts.six_panel import OUT


def augmentation(df, mat):
    if mat.shape != (len(df), 16) or not np.isfinite(mat).all():
        raise ValueError("features")
    keys = df[["wave", "u"]].reset_index(drop=True).copy()
    def apply(frame):
        if not frame[["wave", "u"]].reset_index(drop=True).equals(keys):
            raise ValueError("unaligned inputs")
        return frame.assign(**{f"extra{k}": mat[:,k] for k in range(16)})
    return apply


def coverage(a):
    n = a["rows"]
    return (n > 0 and a["with_prior"] == n and a["valid_growth"] >= .70*n
            and all(a["valid"][k] >= .70*n for k in demog.CORE))


def wide(rows, start, end, tag):
    df, _ = study.roster(rows, end)
    matrix, meta = demog.features(df, end)
    (OUT / f"wide_{tag}_coverage.json").write_text(json.dumps(meta, indent=2))
    if not coverage(meta):
        raise ValueError("W1 coverage stop")
    add = augmentation(df, matrix)
    study.run(rows, start, end, f"wide_{tag}", augment=add)
    update.run(rows, end, f"wide_{tag}", f"wide_revision_{tag}", augment=add)


if __name__ == "__main__":
    os.umask(0o077)
    wide(study.read_panel(202312), 201904, 202312, "dev")
