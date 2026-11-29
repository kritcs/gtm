"""Exploratory: why does the no-founder PC-RFM reach lift ~1.6-1.8 on Bank with zero labels?
Hypothesis: it ranks accounts by how *rare* their category is. (a) In the training prior, a sigmoid link at low
base rates makes high-variance (small?) segments buy more on average; (b) on Bank, small segments buy more
(Spearman size-rate -0.36). Tests: correlation of nf scores with group / band / segment size; lift of a
'rarest-first' heuristic; size-rate relation inside the PFN prior."""
import sys, numpy as np, torch
from scipy.stats import spearmanr
sys.path.insert(0, "."); sys.path.insert(0, "scripts")
from eval_pfn import load, pfn_scores
from fprior.metrics import lift_at_k
from fprior.real_bank import load_pool, make_bank_market, split_pool
from fprior.sim import FounderConfig, OutreachConfig, make_founder, run_outreach
torch.set_num_threads(2)
pool = load_pool("bank"); A, B = split_pool(pool)
nf = load("runs/pfn_v01_nf/model.pt", "cpu")
R = []
for seed in range(30):
    m = make_bank_market(pool, A, B, 3000, np.random.default_rng([seed, 5]))
    rng = np.random.default_rng([seed, 1000, 0])
    f = make_founder(m, FounderConfig(reliability=0.0), rng)
    out = run_outreach(m, f, OutreachConfig(n_customers=0), rng)
    with torch.no_grad():
        s = pfn_scores(nf, m, f, out, False, "cpu")
    cnt = lambda a: np.bincount(a)[a]
    sz = dict(group=cnt(m.industry), band=cnt(m.size), segment=cnt(m.segment))
    er = lambda: np.random.default_rng([seed, 7])
    rare = -(np.log(sz["group"]) + np.log(sz["band"]))
    R.append([lift_at_k(s, m.y, 100, er()), lift_at_k(rare, m.y, 100, er()), lift_at_k(-sz["segment"].astype(float), m.y, 100, er()),
              *[spearmanr(s, -sz[k]).correlation for k in ("group", "band", "segment")]])
R = np.array(R); mu, se = R.mean(0), R.std(0, ddof=1) / np.sqrt(len(R))
names = ["lift nf model", "lift rarest group+band", "lift rarest segment", "spearman(score, rarity of group)",
         "spearman(score, rarity of band)", "spearman(score, rarity of segment)"]
for n_, a, b in zip(names, mu, se): print(f"{n_:36s} {a:+.3f} ± {b:.3f}")
# (c) inside the training prior: does segment size predict segment mean p?
from fprior.pfn.data import PriorConfig, sample_batch
ck = torch.load("runs/pfn_v01_nf/model.pt", map_location="cpu", weights_only=False)
from dataclasses import fields
pr = PriorConfig(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in ck["prior"].items() if k in {f.name for f in fields(PriorConfig)}})
g = torch.Generator().manual_seed(1); rho = []
for _ in range(8):
    b = sample_batch(pr, 32, g, "cpu")
    ind = b.x[..., :8].argmax(-1) if b.x.shape[-1] > 8 else None
    for i in range(b.x.shape[0]):
        seg = (b.x[i, :, :8].argmax(-1) * 4 + b.x[i, :, 8:12].argmax(-1)).numpy()
        c = np.bincount(seg, minlength=32); p = b.target_p[i].numpy()
        ok = c > 0; mp = np.bincount(seg, weights=p, minlength=32)[ok] / c[ok]
        rho.append(spearmanr(c[ok], mp).correlation)
print(f"prior: spearman(segment size, segment mean p) {np.nanmean(rho):+.3f} ± {np.nanstd(rho)/np.sqrt(len(rho)):.3f}")
