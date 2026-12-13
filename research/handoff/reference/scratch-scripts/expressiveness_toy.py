# Toy Gaussian model: K segments, segment logit m_j, observed segment mean y_j ~ N(m_j, 1/(n p_j pi (1-pi))).
# Expert says l_j. Compare L (prior N(0,s^2)), global trust (m = b l + e, one b), per-dim trust (b_j each).
# Exact risk of a linear estimator for fixed truth: bias^2 + variance, weighted by p_j. Report risk(L) - risk(method) (>0 = gain).
import numpy as np
rng = np.random.default_rng(0)
K, pi, s, mub, sb, se = 10, 0.08, 1.0, 0.5, 0.5, 1.0
p = np.full(K, 1 / K)
def risk(Ccov, mean, m, D):  # posterior mean = mean + Ccov (Ccov + D)^-1 (y - mean)
    A = Ccov @ np.linalg.inv(Ccov + D)
    bias = (np.eye(K) - A) @ (mean - m)
    return p @ bias**2 + p @ np.diag(A @ D @ A.T)
out = {}
for case in ["right", "wrong", "half"]:
    for n in [5, 20, 100, 500, 2000]:
        g = {"global": [], "perdim": []}
        for _ in range(200):
            l = rng.normal(0, 1, K)
            m = {"right": l, "wrong": rng.normal(0, 1, K), "half": np.where(np.arange(K) < K // 2, l, rng.normal(0, 1, K))}[case]
            D = np.diag(1 / (n * p * pi * (1 - pi)))
            rL = risk(s**2 * np.eye(K), np.zeros(K), m, D)
            Cg = sb**2 * np.outer(l, l) + se**2 * np.eye(K)          # one shared trust
            Cd = np.diag(sb**2 * l**2 + se**2)                        # one trust per segment
            g["global"].append(rL - risk(Cg, mub * l, m, D))
            g["perdim"].append(rL - risk(Cd, mub * l, m, D))
        out[(case, n)] = {k: np.mean(v) for k, v in g.items()}
print(f"{'case':6} {'n':>5} {'pos':>6} {'global':>8} {'perdim':>8}")
for (case, n), v in out.items():
    print(f"{case:6} {n:5d} {n*pi:6.1f} {v['global']:+8.3f} {v['perdim']:+8.3f}")