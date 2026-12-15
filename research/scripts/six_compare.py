"""51 P6. Require exact shared counts, identical missingness and absolute error <=1e-10."""
import json
import sys
from scripts.six_panel import OUT


def verify(file, replay):
    a = json.loads((OUT / (file+".json")).read_text())
    s = a["summary"]
    r = json.loads((OUT / (replay+".json")).read_text())
    other = dict(rows=s["n"], cells=len(a["cells"]), slots=s["slots"],
                 observed=s["observed"], waves=len(s["waves"]))
    if any(v != r[k] for k, v in other.items()):
        raise ValueError("counts differ")
    diffs = []
    for k, fields in dict(**r["contrasts"], retention=r["retention"]).items():
        for f, v in fields.items():
            if v is None or not abs(s[k][f]["mean"]-v) <= 1e-10:
                raise ValueError((k, f))
            diffs.append(abs(s[k][f]["mean"]-v))
    return dict(**other, metrics=len(diffs), max_abs=max(diffs))


if __name__ == "__main__":
    print(json.dumps(verify(*sys.argv[1:]), sort_keys=True))
