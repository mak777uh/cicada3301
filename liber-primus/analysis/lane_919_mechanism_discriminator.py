"""Inside the non-stationary class: which mechanism does the corpus's difference process look like?

`EXP-834` put the corpus 18 sigma outside the stationary-additive class and 1 sigma inside the fitted repair law, but that test only measures
*that* the construction is position-dependent. Three mechanisms survive the closure map and all three are position-dependent:

    burn    the key draw is rejected and redrawn when it would print the previous symbol (what the doublet law describes)
    delete  the plaintext symbol is dropped when it would print the previous symbol
    additive  no filter at all - the control, which the class test already excludes

They are not the same process even when they produce the same doublet rate, because the filter sits on different sides. This lane asks what
the difference process looks like under each and whether the corpus sits with one of them.

Statistics, all on the sequence of first differences d_i = c_i - c_{i-1} mod 29:

    * the doublet rate (matched by construction, so it cannot discriminate - it is the sanity check)
    * lag-1 autocorrelation of the sequence 1[d_i = 0]
    * P(d_i = 0 | d_{i-1} = 0) against P(d_i = 0 | d_{i-1} != 0), i.e. whether doublets repel or attract
    * the conditional entropy H(d_i | d_{i-1}) over the 29 values
    * the mean and the shape (coefficient of variation) of the gaps between doublets

Each is calibrated on 60 simulations per mechanism at the corpus's length, and the corpus is placed by z against each mechanism's own spread.
That is the only honest way to ask "which one is it": a statistic that separates the mechanisms in simulation, measured on the book.

    python3 analysis/lane_919_mechanism_discriminator.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_919_mechanism_discriminator.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402

N = 29
S_HAT = 0.81287
RUNS = 60


def burn_stream(n, s, rng):
    key = [rng.randrange(N) for _ in range(n * 3 + 100)]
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


def delete_stream(n, s, rng):
    """The plaintext symbol is dropped when it would print the previous symbol."""
    key = [rng.randrange(N) for _ in range(n * 3 + 100)]
    out, j, placed = [], 0, 0
    while placed < n:
        p = rng.randrange(N)
        c = (p + key[j]) % N
        if out and c == out[-1] and rng.random() < s:
            j += 1
            continue
        out.append(c)
        placed += 1
        j += 1
    return out


def additive_stream(n, rng):
    p = [rng.randrange(N) for _ in range(n)]
    k = [rng.randrange(N) for _ in range(n)]
    return [(a + b) % N for a, b in zip(p, k)]


def diffs(seq):
    a = np.asarray(seq)
    return ((a[1:] - a[:-1]) % N).astype(int)


def stats(seq):
    d = diffs(seq)
    z = (d == 0).astype(float)
    rate = float(z.mean())
    ac1 = float(np.corrcoef(z[:-1], z[1:])[0, 1]) if z.std() > 0 and z[:-1].std() > 0 else 0.0
    p00 = float(z[1:][z[:-1] == 1].mean()) if (z[:-1] == 1).sum() > 0 else 0.0
    p10 = float(z[1:][z[:-1] == 0].mean())
    pairs = np.bincount(d[:-1] * N + d[1:], minlength=N * N).reshape(N, N).astype(float) + 0.5
    P = pairs / pairs.sum(axis=1, keepdims=True)
    cond = float(-(pairs / pairs.sum() * np.log(P)).sum() / np.log(N))
    idx = np.flatnonzero(d == 0)
    gaps = np.diff(idx) if len(idx) > 2 else np.array([0.0])
    cv = float(gaps.std() / gaps.mean()) if len(idx) > 2 and gaps.mean() > 0 else 0.0
    return {"doublet_rate": rate, "ac1_zero": ac1, "p_zero_after_zero": p00, "p_zero_after_nonzero": p10,
            "cond_entropy": cond, "gap_mean": float(gaps.mean()), "gap_cv": cv}


def main():
    corpus, _ = load()
    obs = stats(corpus)
    arms = {"burn": [], "delete": [], "additive": []}
    for k in range(RUNS):
        rng = random.Random(7000 + k)
        arms["burn"].append(stats(burn_stream(len(corpus), S_HAT, rng)))
        arms["delete"].append(stats(delete_stream(len(corpus), S_HAT, rng)))
        arms["additive"].append(stats(additive_stream(len(corpus), rng)))

    keys = ["doublet_rate", "ac1_zero", "p_zero_after_zero", "p_zero_after_nonzero", "cond_entropy",
            "gap_mean", "gap_cv"]
    table = {}
    for name, rows in arms.items():
        table[name] = {}
        for k in keys:
            v = np.asarray([r[k] for r in rows])
            table[name][k] = {"mean": float(v.mean()), "sd": float(v.std()),
                              "z_corpus": float((obs[k] - v.mean()) / v.std()) if v.std() > 0 else None}

    sep = {}
    for k in keys:
        b, d = table["burn"][k], table["delete"][k]
        pooled = (b["sd"] ** 2 + d["sd"] ** 2) ** 0.5
        sep[k] = float(abs(b["mean"] - d["mean"]) / pooled) if pooled > 0 else 0.0

    result = {
        "corpus_stats": obs, "mechanisms": table, "separation_burn_vs_delete": sep,
        "runs": RUNS, "s": S_HAT,
        "note": ("The three mechanisms are generated at the corpus's length with the same suppression, so the doublet rate is matched by "
                 "construction and cannot discriminate - it is reported as the sanity check. Separation is the difference between the burn "
                 "and delete means in pooled standard deviations; z_corpus places the corpus against each mechanism's own spread."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("corpus: " + "  ".join("%s=%.4f" % (k, obs[k]) for k in keys))
    for name in ("burn", "delete", "additive"):
        print("%-9s " % name + "  ".join("%s=%.4f" % (k, table[name][k]["mean"]) for k in keys))
    print("separation burn vs delete: " + "  ".join("%s=%.2f" % (k, sep[k]) for k in keys))
    print("z of corpus vs burn:   " + "  ".join("%s=%+.2f" % (k, table["burn"][k]["z_corpus"]) for k in keys))
    print("z of corpus vs delete: " + "  ".join("%s=%+.2f" % (k, table["delete"][k]["z_corpus"]) for k in keys))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
