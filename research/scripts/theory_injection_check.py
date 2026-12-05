"""Check the linear-Gaussian injection theory before pre-registering it.
Truth: f = H beta + c_par * l_par + c_perp * l_perp + r. Expert gives l = cos(t) l_par_hat + sin(t) l_perp_hat.
"""
import numpy as np
rng = np.random.default_rng(0)
N, d, sig = 400, 10, 1.0
H = rng.standard_normal((N, d)) / np.sqrt(d)
Q, _ = np.linalg.qr(H)
def unit(x): return x / np.linalg.norm(x) * np.sqrt(N)
lpar = unit(Q @ rng.standard_normal(d))                    # inside feature span
z = rng.standard_normal(N); z -= Q @ (Q.T @ z); lperp = unit(z)  # outside span
KH = H @ H.T + 0.3**2 * np.eye(N)                            # feature kernel + residual

def post(m, K, idx, y):
    Ks = K[:, idx]; A = K[np.ix_(idx, idx)] + sig**2 * np.eye(len(idx))
    G = Ks @ np.linalg.inv(A); return G, m + G @ (y - m[idx])

def exact_risk(m, K, idx, mstar, Kstar):
    Ks = K[:, idx]; A = K[np.ix_(idx, idx)] + sig**2 * np.eye(len(idx))
    G = Ks @ np.linalg.inv(A); S = np.zeros((len(idx), N)); S[np.arange(len(idx)), idx] = 1
    B = np.eye(N) - G @ S
    return (np.sum((B @ (m - mstar))**2) + np.trace(B @ Kstar @ B.T) + sig**2 * np.trace(G @ G.T)) / N

def truth(theta, cexp=1.0):
    # truth mean: expert direction with strength cexp; covariance: features + residual
    l = np.cos(theta) * lpar + np.sin(theta) * lperp
    return cexp * l / np.sqrt(N) * 1.0, KH, l

for theta, name in [(0.0, "redundant"), (np.pi/4, "mixed"), (np.pi/2, "novel")]:
    l = np.cos(theta) * lpar + np.sin(theta) * lperp; l = unit(l) / np.sqrt(N) * 1.5  # ||l||^2/N = 2.25/N... scale
    l = l / l.std()  # unit per-coordinate scale
    mstar = 1.0 * l; Kstar = KH
    out = []
    for n in [5, 20, 100, 400 - 50]:
        idx = rng.choice(N, n, replace=False)
        meths = {
            "labels":  (np.zeros(N), KH),
            "feature": (np.zeros(N), KH + 1.0 * np.outer(l, l)),
            "offset":  (0.5 * l, KH + 0.5**2 * np.outer(l, l)),
            "fixed":   (l, KH),
        }
        r = {k: exact_risk(m, K, idx, mstar, Kstar) for k, (m, K) in meths.items()}
        # Monte Carlo check of one method
        mc = []
        L = np.linalg.cholesky(Kstar + 1e-9 * np.eye(N))
        for _ in range(300):
            f = mstar + L @ rng.standard_normal(N); y = f[idx] + sig * rng.standard_normal(n)
            m, K = meths["offset"]; _, fh = post(m, K, idx, y); mc.append(np.mean((fh - f)**2))
        out.append((n, {k: round(v, 3) for k, v in r.items()}, round(np.mean(mc), 3), round(np.std(mc)/np.sqrt(300), 3)))
    print(name); [print("  ", o) for o in out]
