"""Distance to the stationary-additive class, measured instead of bounded: how much non-stationarity the corpus actually forces.

`EXP-833` inverted the difference spectrum and found that no stationary key pairs with prose to produce the corpus's differences - the
implied key had a negative entry. That is a statement about *one* reference plaintext, and the operator-norm bound it came with was loose
(0.847) because prose's own difference spectrum has a small eigenvalue. This lane replaces both with a number that needs no reference at all:

    the stationary-additive class is  M = { p + k  :  k stationary, differences of p as given }, and for a fixed plaintext reference the
    reachable difference spectra are exactly  d_p * d_k  with d_k in the simplex. So the distance from the corpus to the class is

        D = min over d_k >= 0, sum(d_k) = 1  of  || d_c - d_p * d_k ||_1

    which is a linear program in 29 variables - no key, no search, no reference key stream, and a *measured* effect size instead of a bound.

Three references are used (KJV transliterated, a Benford number list, and a uniform stream, the last of which makes the convolution trivial
and is therefore the sharpest case). Each is compared with the same statistic on:

    * plants that really are stationary - random key, no filter - which should sit at D = 0 up to sampling noise;
    * simulations of the fitted repair law, which really are non-stationary, and so calibrate what D looks like when the filter is present.

That calibration is the point: D on the corpus means nothing until it is compared with the D of a construction we know is non-stationary.

    python3 analysis/lane_918_stationary_distance.py
"""
import io
import json
import os
import random
import sys

import numpy as np
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_918_stationary_distance.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402
from lane_911_register_bigram import benford_list, transliterate  # noqa: E402

N = 29
S_HAT = 0.81287


def diffs(seq):
    a = np.asarray(seq)
    return ((a[1:] - a[:-1]) % N).astype(int)


def dist(d):
    return np.bincount(d, minlength=N).astype(float) / len(d)


def conv_matrix(dp):
    """Rows of the circulant matrix: (dp * dk)[k] = sum_j dp[j] dk[(k - j) mod N]."""
    M = np.zeros((N, N))
    for k in range(N):
        for j in range(N):
            M[k, (k - j) % N] = dp[j]
    return M


def distance(dc, dp):
    """min ||dc - M dk||_1 over the simplex, as a linear program."""
    M = conv_matrix(dp)
    # variables: dk (N) and t (N) with t >= |dc - M dk| componentwise
    c = np.concatenate([np.zeros(N), np.ones(N)])
    A_ub = np.vstack([
        np.hstack([M, -np.eye(N)]),      # M dk - t <= dc
        np.hstack([-M, -np.eye(N)]),     # -M dk - t <= -dc
    ])
    b_ub = np.concatenate([dc, -dc])
    A_eq = np.concatenate([np.ones(N), np.zeros(N)])[None, :]
    b_eq = np.array([1.0])
    bounds = [(0, None)] * N + [(0, None)] * N
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    return float(res.fun) if res.success else float("nan"), res.x[:N] if res.success else None


def repair_stream(n, s, rng):
    key = [rng.randrange(N) for _ in range(n * 2 + 100)]
    out, j = [], 0
    for _ in range(n):
        p = rng.randrange(N)
        c = (p + key[j]) % N
        while out and c == out[-1] and rng.random() < s:
            j += 1
            c = (p + key[j]) % N
        out.append(c)
        j += 1
    return out


def stationary_stream(n, rng):
    p = [rng.randrange(N) for _ in range(n)]
    k = [rng.randrange(N) for _ in range(n)]
    return [(a + b) % N for a, b in zip(p, k)]


def main():
    corpus, _ = load()
    dc = dist(diffs(corpus))
    refs = {
        "prose_kjv": dist(diffs(transliterate(200000))),
        "benford_list": dist(diffs(benford_list(200000, random.Random(11)))),
        "uniform": np.full(N, 1.0 / N),
    }

    obs = {}
    for name, dp in refs.items():
        D, dk = distance(dc, dp)
        obs[name] = {"D": D, "implied_key_min_entry": float(dk.min()) if dk is not None else None}

    rng = random.Random(3301)
    null_stationary = []
    for _ in range(20):
        s = dist(diffs(stationary_stream(len(corpus), rng)))
        null_stationary.append(distance(s, refs["prose_kjv"])[0])
    null_repair = []
    for k in range(20):
        s = dist(diffs(repair_stream(len(corpus), S_HAT, random.Random(4000 + k))))
        null_repair.append(distance(s, refs["prose_kjv"])[0])

    ns = np.asarray(null_stationary)
    nr = np.asarray(null_repair)
    result = {
        "corpus": {"runes": len(corpus), "differences": len(corpus) - 1},
        "observed": obs,
        "null_stationary": {"mean": float(ns.mean()), "sd": float(ns.std()), "max": float(ns.max())},
        "null_repair": {"mean": float(nr.mean()), "sd": float(nr.std()), "min": float(nr.min())},
        "z_vs_stationary": float((obs["prose_kjv"]["D"] - ns.mean()) / ns.std()) if ns.std() else None,
        "z_vs_repair": float((obs["prose_kjv"]["D"] - nr.mean()) / nr.std()) if nr.std() else None,
        "note": ("D is the L1 distance from the corpus's difference spectrum to the set reachable by a stationary additive key, for a given "
                 "plaintext reference; it is a linear program over the key-difference simplex, so it needs no key search. The two nulls are "
                 "what the same statistic looks like for a construction that is stationary (random key, D expected 0 up to sampling) and for "
                 "the fitted repair law (non-stationary, so D is expected positive). The corpus is only interpretable against the second."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    for name, row in obs.items():
        print("reference %-13s D = %.4f  implied key min entry %+.4f" % (name, row["D"], row["implied_key_min_entry"]))
    print("null stationary (random key, prose ref): %.4f +- %.4f, max %.4f" % (ns.mean(), ns.std(), ns.max()))
    print("null repair at s = %.3f:               %.4f +- %.4f, min %.4f" % (S_HAT, nr.mean(), nr.std(), nr.min()))
    print("corpus against stationary: z %+.2f ; against repair: z %+.2f"
          % (result["z_vs_stationary"], result["z_vs_repair"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
