"""Lane 547b: what does 'best of 25 259 primers' score on data that is NOT autokey?

The read in lane_547 maximises a quadgram score over every primer of length 1-3.  That is a selection maximum over
25 259 hypotheses per block, and its size on *garbage* is the only thing that says whether a corpus cell means anything.
The plant gate already failed in the way this warns about: on a genuine autokey plant with primer [5, 11, 27] the search
returned [3, 11, 27], because a wrong primer only corrupts the positions congruent to the error modulo the primer length -
(L-1)/L of the text survives - so the score landscape is flat by construction and the true primer need not be its maximum.

Three arms, same length, same alphabet, same search:

  autokey plant   real cleartext, real primer            -> what a true positive looks like
  corpus block    an unsolved block as transcribed       -> what the book looks like
  random block    uniform random runes, no structure     -> what the maximisation returns on nothing

A family is readable only if the plant separates from the random arm by more than the corpus sits inside it.
"""
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_547b_autokey_null.json")


def autokey_encipher(pt, primer, sign=+1):
    L = len(primer)
    n = len(pt)
    k = list(primer) + [int(x) for x in pt[:n - L]]
    return np.array([(int(pt[i]) + sign * k[i]) % N for i in range(n)], dtype=np.int64)


def primers(L):
    grids = np.meshgrid(*[np.arange(N, dtype=np.int64)] * L, indexing="ij")
    return np.stack([g.ravel() for g in grids], axis=1)


def best_over_primers(ct, QLOG, L, sign, chunk=6000):
    ct = np.asarray(ct, dtype=np.int64)
    n = len(ct)
    allp = primers(L)
    best = (-1e30, None)
    for start in range(0, allp.shape[0], chunk):
        pr = allp[start:start + chunk]
        m = pr.shape[0]
        p = np.empty((m, n), dtype=np.int64)
        p[:, :L] = (sign * (ct[:L][None, :] - pr)) % N
        for i in range(L, n):
            p[:, i] = (sign * (ct[i] - p[:, i - L])) % N
        idx = p[:, :-3] * N ** 3 + p[:, 1:-2] * N ** 2 + p[:, 2:-1] * N + p[:, 3:]
        sc = QLOG[idx].sum(axis=1) / float(n - 3)
        j = int(np.argmax(sc))
        if sc[j] > best[0]:
            best = (float(sc[j]), pr[j].tolist(), p[j])
    return best


def main():
    QLOG = pscreen.mixture()
    n = 240
    pt = np.asarray(l477.cleartext(2400), dtype=np.int64)[:n]
    out = {}
    rng = random.Random(547)

    pages = l520.pages_ct()
    corpus = np.asarray(pages[45], dtype=np.int64)[:n]

    arms = {}
    for sign in (+1, -1):
        arms["plant/sign%+d" % sign] = autokey_encipher(pt, [5, 11, 27], sign=sign)
        arms["corpus/sign%+d" % sign] = corpus
        arms["random/sign%+d" % sign] = np.array([rng.randrange(N) for _ in range(n)], dtype=np.int64)

    for label, ct in arms.items():
        sign = +1 if label.endswith("+1") else -1
        row = {}
        for L in (1, 2, 3):
            score, primer, decoded = best_over_primers(ct, QLOG, L, sign)
            rec = float(np.mean(decoded == pt)) if label.startswith("plant") else None
            row["L%d" % L] = dict(score=round(score, 4), primer=primer, recovery=rec)
            print("%-18s L=%d  best %8.4f  primer %-14s%s"
                  % (label, L, score, primer, "" if rec is None else "  recovery %.4f" % rec), flush=True)
        out[label] = row

    sep = {}
    for sign in ("+1", "-1"):
        for L in ("L1", "L2", "L3"):
            p = out["plant/sign" + sign][L]["score"]
            r = out["random/sign" + sign][L]["score"]
            c = out["corpus/sign" + sign][L]["score"]
            sep["sign%s/%s" % (sign, L)] = dict(plant_minus_random=round(p - r, 4),
                                                corpus_inside_random=bool(c <= r + 0.05),
                                                corpus_minus_random=round(c - r, 4))
            print("separation sign%-2s %s : plant-random %+.4f | corpus-random %+.4f | corpus is null: %s"
                  % (sign, L, p - r, c - r, c <= r + 0.05), flush=True)
    out["separation"] = sep
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
