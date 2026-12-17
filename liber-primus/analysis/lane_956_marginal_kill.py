"""Lane 956 - which generator families the monogram kills without a sweep.

The ledger's remaining brute-force queue is a list of 2013-era generators: RC4 and
OpenSSL byte streams, xorshift*, .NET System.Random, V8, bash $RANDOM, a TeX LCG.
At the measured cascade rate a 2^32 sweep is about twelve core-days, so it matters
which of those can be excluded by an argument that costs a second instead of a
week.

The argument is the monogram. A key rune produced as `byte mod 29` is not uniform:
256 = 8 x 29 + 24, so 24 residues get nine preimages and 5 get eight, and the
ciphertext inherits a 1.95 per cent relative excess on those 24 symbols. The
corpus's monogram is flat (chi-square 26.4 on 28 df, p 0.553), so a mapping that
would put its mass on those symbols must show up as non-centrality.

This lane computes the non-centrality exactly for k-bit values mod 29, then
*simulates* a ciphertext built with an 8-bit mod-29 key to check that the number
is the one that comes out, and reports the power of the corpus's monogram test
against each convention. It excludes nothing about the corpus that the corpus has
not already said; it prices the sweeps.

    python analysis/lane_956_marginal_kill.py
"""

import json
import os
import sys

import numpy as np
from scipy.stats import chi2, ncx2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_956_marginal_kill.json")
N = 29
SEED = 3301
NSIM = 400


def mapping_probs(k):
    """exact distribution of (uniform k-bit value) mod 29"""
    M = 1 << k
    base, rem = divmod(M, N)
    p = np.full(N, base, dtype=float)
    p[:rem] += 1
    return p / M


def noncentrality(k, n):
    p = mapping_probs(k)
    q = np.full(N, 1.0 / N)
    return float(n * np.sum((p - q) ** 2 / q))


def main():
    runes, _ = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    counts = np.bincount(a, minlength=N)
    obs = float(((counts - n / N) ** 2 / (n / N)).sum())
    p_obs = float(chi2.sf(obs, N - 1))
    print("corpus monogram: chi2 %.1f on %d df, p %.3f over %d runes" % (obs, N - 1, p_obs, n))

    rows = []
    for k in (8, 16, 24, 32):
        nc = noncentrality(k, n)
        crit = float(chi2.ppf(0.99, N - 1))
        power = float(ncx2.sf(crit, N - 1, nc))
        rows.append({"bits": k, "noncentrality": round(nc, 2),
                     "expected_chi2": round(N - 1 + nc, 1),
                     "power_at_1pct": round(power, 4)})
        print("  %2d-bit value mod 29: expected chi2 %5.1f (28 + %.1f), power of the corpus's monogram test %.3f"
              % (k, N - 1 + nc, nc, power))

    # simulate the 8-bit case end to end: a one-time pad whose key is byte mod 29
    rng = np.random.default_rng(SEED)
    sims = np.empty(NSIM)
    for r in range(NSIM):
        key = rng.integers(0, 256, size=n) % N
        c = (a + key) % N
        cc_ = np.bincount(c, minlength=N)
        sims[r] = ((cc_ - n / N) ** 2 / (n / N)).sum()
    print("\nsimulated 8-bit mod-29 keystream over the real corpus, %d replicates: chi2 %.1f +- %.1f"
          % (NSIM, sims.mean(), sims.std()))
    print("  the corpus reads %.1f, so the value is %.1f sigma below the mean of that family"
          % (obs, (sims.mean() - obs) / sims.std()))

    # the same test for a rejection-sampled (uniform) key, as the control
    rng = np.random.default_rng(SEED + 1)
    sims2 = np.empty(NSIM)
    for r in range(NSIM):
        key = rng.integers(0, N, size=n)
        c = (a + key) % N
        cnt = np.bincount(c, minlength=N)
        sims2[r] = ((cnt - n / N) ** 2 / (n / N)).sum()
    print("control, uniform (rejection-sampled) key: chi2 %.1f +- %.1f - indistinguishable from the corpus's %.1f"
          % (sims2.mean(), sims2.std(), obs))

    res = {"lane": "956", "corpus_chi2": round(obs, 2), "corpus_p": round(p_obs, 3),
           "runes": int(n), "families": rows,
           "sim_8bit": {"mean": round(float(sims.mean()), 1), "sd": round(float(sims.std()), 1),
                        "sigma_below": round(float((sims.mean() - obs) / sims.std()), 2)},
           "sim_uniform": {"mean": round(float(sims2.mean()), 1), "sd": round(float(sims2.std()), 1)}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
