"""Lane 945 - the closure certificate: how much of the corpus's own structure is left.

The map's position is that the corpus is one law with one free parameter
(`K-STAT-51`), so no test of the ciphertext can say anything about the key.  That
position was built out of many separate negatives.  This lane states it as one
measurement with its resolution attached, using an instrument calibrated by
simulation from the fitted model rather than by an asymptotic formula:

1. a G-test of the 29 x 29 transition table against the one-parameter model
   P(v|u) = rho if v == u else (1-rho)/28, rho fitted from the corpus;
2. the same test with the repeat cell removed, so the deficit cannot carry it;
3. the conditional mutual information I(c_{i-2}; c_i | c_{i-1}) against a null
   generated *from the fitted chain itself* (400 replicates, fixed seed), which
   is the only honest way to ask about second-order structure at 12 956 runes -
   the 29 x 29 x 29 table is far too sparse for a chi-square;
4. the resolution: the standard error of a coincidence rate at one lag, and the
   z a given excess would produce.  This is what "the corpus has nothing left"
   means as a number, and it is the number a future internal test should be
   measured against.

It adds no new negative.  It prices the existing ones.
"""

import json
import os
import sys

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_945_closure_battery.json")
N = 29
SEED = 20130105
NSIM = 400


def cond_mi(x):
    a = np.asarray(x, dtype=np.int64)
    T = np.zeros((N, N, N))
    idx = np.arange(2, len(a))
    np.add.at(T, (a[idx - 2], a[idx - 1], a[idx]), 1)
    tot = T.sum()
    P = T / tot
    Pwu = T.sum(axis=2) / tot
    Puv = T.sum(axis=0) / tot
    Pu = Pwu.sum(axis=0)
    pv_u = Puv / Pu[:, None]
    pred = np.einsum("wu,uv->wuv", Pwu, pv_u)
    m = P > 0
    return float(np.sum(P[m] * np.log(P[m] / pred[m])))


def simulate(n, rho, rng):
    x = np.empty(n, dtype=np.int64)
    x[0] = rng.integers(N)
    d = rng.random(n)
    z = rng.integers(N - 1, size=n)
    for i in range(1, n):
        p = x[i - 1]
        x[i] = p if d[i] < rho else (z[i] + (z[i] >= p))
    return x


def main():
    runes, _ = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    pairs = n - 1
    rep = int((a[1:] == a[:-1]).sum())
    rho = rep / pairs

    B = np.zeros((N, N))
    for i in range(1, n):
        B[a[i - 1], a[i]] += 1

    E = np.empty_like(B)
    for u in range(N):
        E[u, :] = B[u].sum() * (1 - rho) / (N - 1)
        E[u, u] = B[u].sum() * rho
    m = (E >= 5) & (B > 0)
    G = float(2 * np.sum(B[m] * np.log(B[m] / E[m])))
    df = int(m.sum()) - N - 1

    M = B.copy()
    np.fill_diagonal(M, 0)
    tot = M.sum(axis=1)
    Eo = np.tile(tot[:, None] / (N - 1), (1, N))
    np.fill_diagonal(Eo, 0)
    m2 = (Eo >= 5) & (M > 0)
    G2 = float(2 * np.sum(M[m2] * np.log(M[m2] / Eo[m2])))
    df2 = int(m2.sum()) - N

    obs_mi = cond_mi(a)
    rng = np.random.default_rng(SEED)
    null = np.empty(NSIM)
    for r in range(NSIM):
        null[r] = cond_mi(simulate(n, rho, rng))
    p_mi = float((null >= obs_mi).mean())

    p0 = 1.0 / N
    se = float(np.sqrt(p0 * (1 - p0) / (n - 2)))
    power = {("%.1f%%" % (100 * d)): float(d / se) for d in (0.005, 0.01, 0.02, 0.05)}

    # the same resolution for the doublet rate itself, which is the one statistic
    # the corpus does have structure in
    se_dt = float(np.sqrt((rep / pairs) * (1 - rep / pairs) / pairs))

    res = {"lane": "945",
           "corpus": {"runes": n, "pairs": pairs, "doublets": rep, "rho": rho},
           "bigram": {"G": G, "df": df, "p": float(chi2.sf(G, df))},
           "bigram_no_repeat": {"G": G2, "df": df2, "p": float(chi2.sf(G2, df2))},
           "conditional_mi": {"observed": obs_mi, "null_mean": float(null.mean()),
                              "null_sd": float(null.std()), "sims": NSIM, "seed": SEED,
                              "p": p_mi},
           "resolution": {"se_coincidence_rate": se, "excess_z": power,
                          "se_doublet_rate": se_dt}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")

    print("corpus %d runes, %d doublets, rho %.5f" % (n, rep, rho))
    print("bigram vs one-parameter Markov: G %.1f df %d p %.3f" % (G, df, chi2.sf(G, df)))
    print("same without the repeat cell:   G %.1f df %d p %.3f" % (G2, df2, chi2.sf(G2, df2)))
    print("I(c_{i-2};c_i|c_{i-1}): %.6f nats, null %.6f +- %.6f, p %.3f (%d sims)" %
          (obs_mi, null.mean(), null.std(), p_mi, NSIM))
    print("resolution: coincidence rate se %.5f (%.2f%%); excess 1%% -> z %+.1f, 2%% -> z %+.1f" %
          (se, 100 * se, 0.01 / se, 0.02 / se))
    print("doublet rate se %.5f (%.2f%%), i.e. the 86-doublet count is known to %.1f%%" %
          (se_dt, 100 * se_dt, 100 * se_dt / (rep / pairs)))
    print("artifact -> %s" % os.path.basename(OUT))


if __name__ == "__main__":
    main()
