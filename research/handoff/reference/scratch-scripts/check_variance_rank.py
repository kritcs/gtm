import sys, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "scripts")
import round5_tierC1 as T
from fprior.inject import fit_model, method_specs, predictive_p
from scipy.special import logit
from scipy.stats import rankdata
ds = sys.argv[1]
H, y, hid, pub, meta = T.prepare(ds)
sp = meta["split"]; icpt = logit(sp["train_pos"] / sp["train_rows"])
pool = np.arange(len(y)); k = 100 if ds not in ("hm", "stack") else len(y)//100
def lift(s, rng):
    tie = rng.permutation(len(s)); top = np.lexsort((tie, -s))[:k]; return y[top].mean() / y.mean()
def auc(s):
    r = rankdata(s); P = y.sum(); N = len(y) - P; return (r[y == 1].sum() - P*(P+1)/2) / (P*N)
empty = np.array([], int)
print(ds, "base rate test", y.mean().round(3), "train", round(sp["train_pos"]/sp["train_rows"], 3), "intercept", round(icpt, 2))
rng0 = np.random.default_rng(0)
for e in ["L", "E1", "E1sh", "E0", "E4"]:
    res = {"p": [], "mean": [], "var": []}
    for d in range(3):
        rng = np.random.default_rng([7, d])
        if e == "L":
            mdl = T.label_model(H, icpt)[0][1]
        else:
            good, sh = hid.beliefs(pool, 0.9, rng, placebo=True)
            l = {"E1": good, "E1sh": sh, "E0": hid.beliefs(pool, 0.0, rng)[0], "E4": hid.beliefs(pool, -0.5, rng)[0]}[e]
            mdl = method_specs(H, [l], 1 / H.shape[1], (icpt, 1.5), names=["L", "BO"])["BO"][0][1]
        f = fit_model(mdl, empty, np.array([]))
        for name, s in (("p", predictive_p(f)), ("mean", f.mean_logit), ("var", f.var_logit)):
            res[name].append((lift(s, rng), auc(s)))
    print(f"{e:5s}", "  ".join(f"rank by {k}: lift {np.mean([a for a,_ in v]):.2f} auc {np.mean([b for _,b in v]):.3f}" for k, v in res.items()))