"""Score round 5 Tier B mechanically (rules: round5_preregistration.md, Amendments 1-4). Point estimates of seed means."""

import json
import sys
from collections import defaultdict

import numpy as np
from scipy.stats import spearmanr

src = sys.argv[1] if len(sys.argv) > 1 else "results/round5_tierB.json"
d = json.load(open(src))
rows = d["rows"]
seeds = sorted({r["seed"] for r in rows})
cell = {(r["seed"], r["n"], r["expert"]): r for r in rows}


def diff(e, n, a, b):
    v = np.array([cell[(s, n, e)][f"lift_{a}"] - cell[(s, n, e)][f"lift_{b}"] for s in seeds])
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def lift(e, n, a):
    v = np.array([cell[(s, n, e)][f"lift_{a}"] for s in seeds])
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


res = []


def score(name, rule, ok, detail):
    res.append((name, rule, detail, "HOLDS" if ok else "FAILS"))


f = lambda x: f"{x[0]:+.2f} ± {x[1]:.2f}"  # noqa: E731

# P3
g_bo, g_ft = diff("E1", 0, "BO", "L"), diff("E1", 0, "FT", "L")
score("P3", "E1, n = 0: BO − L ≥ 0.5 and FT − L ≤ 0.1", g_bo[0] >= 0.5 and g_ft[0] <= 0.1, f"BO {f(g_bo)}; FT {f(g_ft)}")
# P4
e2 = diff("E2", 500, "BO", "L")
e1_20, e1_500 = diff("E1", 20, "BO", "L"), diff("E1", 500, "BO", "L")
ok4 = e2[0] <= 0.1 and e1_500[0] >= 0.5 * e1_20[0]
score("P4", "E2 gain at n = 500 ≤ 0.1; E1 gain at 500 ≥ 50% of gain at 20", ok4,
      f"E2@500 {f(e2)}; E1@20 {f(e1_20)}; E1@500 {f(e1_500)}")
# P5
nu, gain = [], []
for s in seeds:
    for j in range(5):
        for n in (5, 20, 100, 500):
            r = cell[(s, n, f"E3_{j}")]
            nu.append(r["nu"]); gain.append(r["lift_BO"] - r["lift_L"])
r5 = spearmanr(nu, gain).correlation
score("P5", "Spearman(ν, BO − L) over E3 × n ∈ {5,20,100,500} ≥ 0.6", r5 >= 0.6, f"{r5:.2f} ({len(nu)} cells)")
# P6
p6a = [diff("E2", n, "BO", "LF") for n in (100, 500)]
p6b = [diff("E1", n, "LF", "BO") for n in (100, 500)]
ok6 = all(x[0] >= 0.2 for x in p6a) and all(abs(x[0]) <= 0.2 for x in p6b)
score("P6", "E2, n ≥ 100: BO − LF ≥ 0.2; E1, n ≥ 100: |LF − BO| ≤ 0.2", ok6,
      "E2 BO−LF " + ", ".join(f(x) for x in p6a) + "; E1 LF−BO " + ", ".join(f(x) for x in p6b))
# P7
h = {m: diff("E4", 500, "L", m) for m in ("BO", "GE", "PL")}
ok7 = h["BO"][0] <= 0.1 and h["GE"][0] <= 0.2 and h["PL"][0] >= 0.5
score("P7", "E4, n = 500: harm L − BO ≤ 0.1, L − GE ≤ 0.2, L − PL ≥ 0.5", ok7,
      "; ".join(f"{k} {f(v)}" for k, v in h.items()))
# P8
p8 = [diff("E5", n, "BO-D", "BO") for n in (100, 500)]
c8 = diff("E1", 5, "BO", "BO-D")
nstar = next((n for n in (0, 5, 20, 100, 500) if n > 0 and diff("E5", n, "BO-D", "BO")[0] >= 0.05), None)
ok8 = all(x[0] >= 0.2 for x in p8) and c8[0] <= 0.1 and nstar == 5
score("P8", "E5: BO-D − BO ≥ 0.2 at n = 100, 500; E1 n = 5 cost ≤ 0.1; crossover n* = 5", ok8,
      f"E5 {f(p8[0])}, {f(p8[1])}; E1 cost {f(c8)}; n* = {nstar}")
# P9
p9 = [diff(e, n, "BO-R", "BO") for e in ("E6a", "E6b") for n in (5, 20)]
c9 = [diff("E1", n, "BO", "BO-R") for n in (0, 5, 20, 100, 500)]
ok9 = all(x[0] >= 0.2 for x in p9) and all(x[0] <= 0.05 for x in c9)
score("P9", "E6a/b, n = 5, 20: BO-R − BO ≥ 0.2; E1 cost ≤ 0.05 at every n", ok9,
      "E6 " + ", ".join(f(x) for x in p9) + "; E1 cost " + ", ".join(f(x) for x in c9))
# P10
o = diff("E7", 20, "KI_oracle", "L")[0]
rr, rs = diff("E7", 20, "KI_right", "L")[0], diff("E7", 20, "KI_sel", "L")[0]
cw = [diff("E7", n, "L", "KI_wrong") for n in (0, 5, 20, 100, 500)]
ok10 = o > 0 and rr / o >= 0.5 and rs / o <= 0.25 and all(x[0] <= 0.1 for x in cw)
score("P10", "E7, n = 20: KI-right ≥ 50% of oracle gain; selection ≤ 25%; KI-wrong cost ≤ 0.1 at every n", ok10,
      f"oracle gain {o:+.2f}; right {rr:+.2f} ({rr/o:.0%}); selected {rs:+.2f} ({rs/o:.0%}); wrong cost "
      + ", ".join(f(x) for x in cw))
# P12
hb, hm = max(0, diff("E4", 100, "L", "BO")[0]), max(0, diff("E4", 100, "L", "BO-MIX")[0])
gb, gm = diff("E1", 5, "BO", "L")[0], diff("E1", 5, "BO-MIX", "L")[0]
ok12 = hm <= 0.5 * hb + 1e-12 and gm >= 0.8 * gb
score("P12", "E4 n = 100: MIX harm ≤ 50% of BO's; E1 n = 5: MIX gain ≥ 80% of BO's", ok12,
      f"harm BO {hb:.2f}, MIX {hm:.2f}; gain BO {gb:+.2f}, MIX {gm:+.2f}")
# P13
a13, b13 = diff("E1", 5, "BO-H", "BO"), diff("E5", 500, "BO-H", "BO-D")
score("P13", "|BO-H − BO| ≤ 0.05 on E1 n = 5; |BO-H − BO-D| ≤ 0.05 on E5 n = 500",
      abs(a13[0]) <= 0.05 and abs(b13[0]) <= 0.05, f"{f(a13)}; {f(b13)}")
# P14, P14'
nu14, h14 = [], []
for s in seeds:
    for j in range(5):
        r = cell[(s, 100, f"E3w_{j}")]
        nu14.append(r["nu"]); h14.append(r["lift_L"] - r["lift_BO"])
r14 = spearmanr(nu14, h14).correlation
score("P14", "E3w, n = 100: Spearman(ν, L − BO) ≥ 0.6", r14 >= 0.6, f"{r14:.2f}")
z = [diff(f"E3z_{j}", 20, "L", "BO") for j in range(5)]
score("P14′", "E3z (ρ = 0), n = 20: L − BO ≤ 0.1 for every θ", all(x[0] <= 0.1 for x in z), ", ".join(f(x) for x in z))

out = ["# Round 5, Tier B: relational simulator, Bernoulli outcomes", "",
       f"{len(seeds)} seeds; runtime {d['runtime']:.0f}s. Expected lift@100 on unlabelled entities. "
       "Generated by `scripts/score_round5_tierB.py`.", "", "## Mechanical scoring", "",
       "| prediction | rule | result | verdict |", "|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {v} |" for a, b, c, v in res]
out += ["", "P2(b) was not run as a separate model: in the logistic solver FT and BO(μ_b = 0, s = 1) are the same Model, "
        "so the comparison is identical by construction (deviation; it would carry no information).", ""]
methods = ["L", "FT", "BO", "BO-D", "BO-H", "BO-MIX", "BO-R", "FX", "LF", "GE", "PL", "OR"]
out += ["## Lift@100 minus L (paired mean ± SE); L and OR columns absolute", ""]
for e in ["E1", "E2", "E4", "E5", "E6a", "E6b", "E1sh"] + [f"E3_{j}" for j in range(5)] + [f"E3w_{j}" for j in range(5)] \
        + [f"E3z_{j}" for j in range(5)]:
    out += [f"### {e}", "", "| n | ν | " + " | ".join(methods) + " |", "|---" * (len(methods) + 2) + "|"]
    for n in (0, 5, 20, 100, 500):
        vals = []
        for m in methods:
            if m in ("L", "OR"):
                vals.append(f"{lift(e, n, m)[0]:.2f}")
            else:
                vals.append(f"{diff(e, n, m, 'L')[0]:+.2f}±{diff(e, n, m, 'L')[1]:.2f}")
        nuv = np.mean([cell[(s, n, e)]["nu"] for s in seeds])
        out.append(f"| {n} | {nuv:.2f} | " + " | ".join(vals) + " |")
    out.append("")
out += ["### E7 (strong-and-smooth graph regime)", "", "| n | L | KI-right − L | KI-wrong − L | KI-sel − L | KI-oracle − L | OR | "
        "selection weight on R1 |", "|---|---|---|---|---|---|---|---|"]
for n in (0, 5, 20, 100, 500):
    w1 = np.mean([cell[(s, n, "E7")]["ki_sel_weight_R1"] for s in seeds])
    out.append(f"| {n} | {lift('E7', n, 'L')[0]:.2f} | " + " | ".join(f(diff("E7", n, m, "L"))
               for m in ("KI_right", "KI_wrong", "KI_sel", "KI_oracle")) + f" | {lift('E7', n, 'OR')[0]:.2f} | {w1:.2f} |")
open(src.replace(".json", ".md"), "w").write("\n".join(out) + "\n")
print("\n".join(out[:22]))
