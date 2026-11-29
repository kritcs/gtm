"""Exploratory: which real job groups / age bands fill the no-founder model's top-100 on Bank (n = 0)?
Also: is the model's score a function of the (relabelled) group/band only, and how much does it vary by seed?"""
import sys, numpy as np, torch
sys.path.insert(0, "."); sys.path.insert(0, "scripts")
from eval_pfn import load, pfn_scores
from fprior.metrics import lift_at_k
from fprior.real_bank import load_pool, make_bank_market, split_pool, N_GROUPS, N_BANDS
from fprior.sim import FounderConfig, OutreachConfig, make_founder, run_outreach
torch.set_num_threads(2)
pool = load_pool("bank"); A, B = split_pool(pool)
nf = load("runs/pfn_v01_nf/model.pt", "cpu")
topg, topb, lifts, seg_frac, within = np.zeros(N_GROUPS), np.zeros(N_BANDS), [], [], []
for seed in range(30):
    rng0 = np.random.default_rng([seed, 5])
    idx_state = rng0.bit_generator.state
    m = make_bank_market(pool, A, B, 3000, np.random.default_rng([seed, 5]))
    # recover the real (un-relabelled) group / band of each account by replaying the market's draws
    r = np.random.default_rng([seed, 5]); idx = r.choice(B, size=3000, replace=False)
    rg, rb = pool.group[idx], pool.band[idx]
    rng = np.random.default_rng([seed, 1000, 0])
    f = make_founder(m, FounderConfig(reliability=0.0), rng)
    out = run_outreach(m, f, OutreachConfig(n_customers=0), rng)
    with torch.no_grad():
        s = pfn_scores(nf, m, f, out, False, "cpu")
    top = np.argsort(-s)[:100]
    topg += np.bincount(rg[top], minlength=N_GROUPS); topb += np.bincount(rb[top], minlength=N_BANDS)
    lifts.append(lift_at_k(s, m.y, 100, np.random.default_rng([seed, 7])))
    # share of score variance explained by segment
    segmean = np.bincount(m.segment, weights=s, minlength=32) / np.maximum(np.bincount(m.segment, minlength=32), 1)
    within.append(1 - np.var(s - segmean[m.segment]) / np.var(s))
rate_g = np.array([pool.y[A][pool.group[A] == k].mean() for k in range(N_GROUPS)])
rate_b = np.array([pool.y[A][pool.band[A] == k].mean() for k in range(N_BANDS)])
share_g = np.bincount(pool.group[B], minlength=N_GROUPS) / len(B); share_b = np.bincount(pool.band[B], minlength=N_BANDS) / len(B)
print("group: share of top-100 vs share of population (rate in split A)")
for k in range(N_GROUPS): print(f"  g{k}: top {topg[k]/topg.sum():.2f} pop {share_g[k]:.2f} rate {rate_g[k]:.3f}")
print("band:")
for k in range(N_BANDS): print(f"  b{k}: top {topb[k]/topb.sum():.2f} pop {share_b[k]:.2f} rate {rate_b[k]:.3f}")
print(f"lift {np.mean(lifts):.2f}; per-seed lifts min {min(lifts):.2f} max {max(lifts):.2f}; score variance explained by segment {np.mean(within):.2f}")
