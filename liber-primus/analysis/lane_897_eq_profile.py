"""The equality profile of LP2 at lags 2..64 against the admitted law, with multiplicity control.

The admitted law (Round 48 / M1) is a random walk on Z_29 with independent increments, zero at rate 86/12955,
so x[i] == x[i+k] at rate 1/29 for every k >= 2 - the profile should be flat at 3.448 per cent and its
deviations should look like noise. Every "echo" claim in the wild is a deviation of this profile: our own
lag-5 number (z +3.61 against a within-word shuffle, +1.63 under a repaired null) and the other lab's (an
artefact of their null, since lag 2 sits at exactly 1/29 on our transcription).

This lane measures the profile directly and honestly: observed equality counts at lags 2..64, a null from the
admitted law itself at 400 draws per lag, a z per lag, and the multiplicity question that decides whether the
largest of them means anything - the maximum |z| over 63 lags is not a z, it is a maximum.

    python3 analysis/lane_897_eq_profile.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from corpus_canonical import load  # noqa: E402

N = 29
P0 = 86 / 12955
LAGS = list(range(2, 65))
DRAWS = 400


def coin(rng, n):
    u = rng.integers(1, N, n)
    u[rng.random(n) < P0] = 0
    u[0] = rng.integers(0, N)
    return np.cumsum(u) % N


def profile(x):
    a = np.asarray(x, dtype=np.int64)
    return np.array([int(np.sum(a[k:] == a[:-k])) for k in LAGS], dtype=float)


def main():
    runes, page = load()
    x = np.asarray(runes, dtype=np.int64)
    n = len(x)
    obs = profile(x)
    rng = np.random.default_rng(897)
    sims = np.array([profile(coin(rng, n)) for _ in range(DRAWS)], dtype=float)
    mu, sd = sims.mean(axis=0), sims.std(axis=0, ddof=1)
    z = (obs - mu) / sd
    # the multidim question: how often does a null stream beat the observed maximum |z|?
    zs = (sims - mu) / sd
    max_null = np.abs(zs).max(axis=1)
    obs_max = float(np.abs(z).max())
    p_max = float((1 + np.sum(max_null >= obs_max)) / (1 + DRAWS))
    worst = int(np.argmax(np.abs(z)))
    rate = obs / np.array([n - k for k in LAGS])

    print("  lag   observed   rate %%   null mean   null sd      z")
    for i, k in enumerate(LAGS):
        mark = "  <<<" if i == worst else ""
        print("  %3d   %8d   %6.3f   %9.1f   %7.1f   %+5.2f%s" % (k, obs[i], 100 * rate[i], mu[i], sd[i], z[i], mark))
    print()
    print("  worst lag %d: z %+0.2f, observed %.3f %% against %.3f %% expected"
          % (LAGS[worst], z[worst], 100 * rate[worst], 100 * mu[worst] / (n - LAGS[worst])))
    print("  maximum |z| over %d lags: %.2f; the admitted law reaches that in %d of %d draws (p %.3f)"
          % (len(LAGS), obs_max, int(np.sum(max_null >= obs_max)), DRAWS, p_max))
    print("  lag 5 specifically: z %+0.2f (count %d against %.1f)" % (z[4], obs[4], mu[4]))

    out = {"n": n, "lags": LAGS, "observed": obs.tolist(), "rate": rate.tolist(),
           "null_mean": mu.tolist(), "null_sd": sd.tolist(), "z": z.tolist(), "draws": DRAWS,
           "worst_lag": LAGS[worst], "worst_z": float(z[worst]), "max_abs_z": obs_max,
           "p_max_abs_z": p_max, "null_max_exceed": int(np.sum(max_null >= obs_max)),
           "lag5_z": float(z[4]), "lag5_observed": float(obs[4]), "lag5_null_mean": float(mu[4]),
           "lag11_z": float(z[LAGS.index(11)]), "lag11_observed": float(obs[LAGS.index(11)]),
           "seed": 897}
    json.dump(out, open(os.path.join(HERE, "lane_897_eq_profile.json"), "w"), indent=1)
    print("\n  wrote analysis/lane_897_eq_profile.json")


if __name__ == "__main__":
    main()
