"""52. Require identical counts and replay agreement within 1e-10. No model check."""
import json
import sys
from scripts.six_panel import OUT


def compare(name):
    report = json.loads((OUT / f"{name}.json").read_text())
    check = json.loads((OUT / f"{name}_check.json").read_text())
    if check["cells"] != len(report["cells"]):
        raise ValueError("different cell count")
    diffs = []
    for k in ("hist", "base", "raw"):
        for policy in ("safe", "simple"):
            ref, s = check[k][policy], report["summary"][k][policy]
            if s["empty"] != ref["no_swaps"]:
                raise ValueError("empty cells differ")
            for key in ("lower", "known", "upper", "changed", "swaps"):
                j = {"changed":"turnover","swaps":"mean_swapped"}.get(key,key)
                delta = abs(s[key]["mean"] - ref[j])
                if not delta <= 1e-10:
                    raise ValueError((k,policy,key))
                diffs.append(delta)
    return dict(metrics=len(diffs), max_abs=max(diffs), cells=check["cells"])


if __name__ == "__main__":
    print(json.dumps(compare(sys.argv[1])))
