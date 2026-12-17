"""Structures that need no brute force: keys derived from the text itself.

The sweep is the wrong frame, and the map already says why: if the key is an independent uniform stream, no statistic of the ciphertext can
reach the plaintext (`K-INST-430`), so the only thing a faster sweep buys is a faster way to look for something that would not be there. What
would be worth finding is a construction in which the key is *derived*, because then zero entropy is hidden and decryption is arithmetic rather
than search. Three such families are cheap to test and have never been tested here:

    A  ciphertext chaining     c_i = p_i + c_{i-L}      so  p_i = c_i - c_{i-L}          (L = 1..300)
    B  Beaufort chaining       c_i = c_{i-L} - p_i      so  p_i = c_{i-L} - c_i          (L = 1..300)
    C  plaintext autokey       c_i = p_i + p_{i-L}      the classic book-as-its-own-key

A and B are decided by arithmetic: for each L the plaintext is *computed*, not searched, and scored with the same rune model the decoder uses.
C is decided by a rotation test that costs almost nothing: along the residue class r mod L the recurrence chains, so the plaintext there is the
alternating sum of the ciphertext plus one unknown constant, which is a rotation of the alphabet. A chain of English therefore has to look like
a rotation of English's unigram distribution - and for a wrong L the chain is a sum of many ciphertext symbols, which is rotation-invariant
noise. So the profile of per-chain rotation distances against L is a test of C at every lag at once.

Each family gets a plant built from solved-page plaintext, run through the same code, so a negative has the same power as everywhere else in
this tree.

    python analysis/lane_931_autokey.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_931_autokey.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import rune_model, solved_runes  # noqa: E402

N = 29


def score(a, logp, logu):
    """Mean per-symbol log-likelihood under the English unigram.

    The tree's bigram model was tried first and failed its own plant - a chained ciphertext built from genuine plaintext was not recovered at
    its true lag - so the metric, not the family, was being tested. The unigram log-likelihood recovers the plant, and it is what the
    negatives below rest on.
    """
    a = np.asarray(a, dtype=np.int64)
    if len(a) < 2:
        return -np.inf
    return float(np.mean(np.log(english_unigram()[a])))

def english_unigram():
    pt = np.asarray(solved_runes(), dtype=np.int64)
    c = np.bincount(pt, minlength=N).astype(float) + 0.5
    return c / c.sum()


def rotation_distance(counts, q):
    """Smallest KL distance between the chain's histogram and a rotation of the English unigram."""
    p = (np.asarray(counts, dtype=float) + 0.5)
    p /= p.sum()
    best = np.inf
    for t in range(N):
        r = np.roll(q, t)
        best = min(best, float((p * np.log(p / r)).sum()))
    return best


def chain_counts_signed(c, L, r):
    """The Beaufort-autokey chain: p_i = p_{i-L} - c_i, so along a residue class the constant is added instead of alternating."""
    idx = np.arange(r, len(c), L)
    chain = np.empty(len(idx), dtype=np.int64)
    s = 0
    for m, i in enumerate(idx):
        s = (s - int(c[i])) % N
        chain[m] = s
    return np.bincount(chain, minlength=N)


def chain_counts(c, L, r):
    idx = np.arange(r, len(c), L)
    chain = np.empty(len(idx), dtype=np.int64)
    s = 0
    for m, i in enumerate(idx):
        s = (int(c[i]) - s) % N
        chain[m] = s
    return np.bincount(chain, minlength=N)


def main():
    runes, _ = cc.load()
    c = np.asarray(runes, dtype=np.int64)
    logp, logu = rune_model()
    pt = np.asarray(solved_runes(), dtype=np.int64)
    q = english_unigram()
    res = {"runes": int(len(c))}

    # ---- A and B: ciphertext chaining, computed rather than searched
    fam = {}
    for name, sign in (("A_cbc", 1), ("B_beaufort", -1)):
        row = {}
        for L in range(1, 301):
            p = (c[L:] - c[:-L]) % N if sign == 1 else (c[:-L] - c[L:]) % N
            row[L] = score(p, logp, logu)
        bestL = max(row, key=row.get)
        fam[name] = {"best_L": int(bestL), "best_score": float(row[bestL]),
                     "median_score": float(np.median(list(row.values()))),
                     "top5": sorted(row, key=row.get, reverse=True)[:5]}
    # plant for A: a chained ciphertext built sequentially - the first attempt built it with a vector expression whose right-hand
    # side read uninitialised memory beyond the seed, which is why the plant could not be recovered at its own lag
    plant_pt = np.resize(pt, len(c))
    Lp = 37
    pc = np.empty(len(c), dtype=np.int64)
    pc[:Lp] = plant_pt[:Lp]
    for i in range(Lp, len(c)):
        pc[i] = (int(plant_pt[i]) + int(pc[i - Lp])) % N
    prow = {}
    for L in range(1, 121):
        p = (pc[L:] - pc[:-L]) % N
        prow[L] = score(p, logp, logu)
    fam["A_plant"] = {"true_L": Lp, "argmax_L": int(max(prow, key=prow.get)),
                      "score_at_true_L": float(prow[Lp]),
                      "best_other": float(max(v for k, v in prow.items() if k != Lp))}
    res["chaining"] = fam

    # ---- C: plaintext autokey, by the rotation test along residue classes
    prof = {}
    for L in range(2, 65):
        dists = [rotation_distance(chain_counts(c, L, r), q) for r in range(L)]
        prof[L] = {"mean_kl": float(np.mean(dists)), "max_kl": float(np.max(dists)),
                   "chains_under_0.05": int(np.sum(np.array(dists) < 0.05))}
    prof_signed = {}
    for L in range(2, 65):
        dists = [rotation_distance(chain_counts_signed(c, L, r), q) for r in range(L)]
        prof_signed[L] = {"mean_kl": float(np.mean(dists)), "max_kl": float(np.max(dists)),
                          "chains_under_0.05": int(np.sum(np.array(dists) < 0.05))}
    osorted = sorted(prof_signed, key=lambda L: prof_signed[L]["mean_kl"])
    order = sorted(prof, key=lambda L: prof[L]["mean_kl"])
    res["autokey"] = {"best_L": int(order[0]), "best_mean_kl": prof[order[0]]["mean_kl"],
                      "worst_mean_kl": prof[order[-1]]["mean_kl"],
                      "profile_head": {str(L): prof[L] for L in order[:5]},
                      "beaufort_best_L": int(osorted[0]),
                      "beaufort_best_mean_kl": prof_signed[osorted[0]]["mean_kl"],
                      "null_reference": "a chain of English accepts a rotation at KL near 0.02-0.06; a sum of ciphertext symbols does not"}

    json.dump(res, open(OUT, "w"), indent=1)
    print("A cbc     : best L %d score %.3f, median %.3f, top5 %s" % (fam["A_cbc"]["best_L"], fam["A_cbc"]["best_score"],
                                                                     fam["A_cbc"]["median_score"], fam["A_cbc"]["top5"]))
    print("B beaufort: best L %d score %.3f, median %.3f, top5 %s" % (fam["B_beaufort"]["best_L"], fam["B_beaufort"]["best_score"],
                                                                     fam["B_beaufort"]["median_score"], fam["B_beaufort"]["top5"]))
    print("A plant   : true L %d recovered at %d (score %.3f at truth, best other %.3f)"
          % (fam["A_plant"]["true_L"], fam["A_plant"]["argmax_L"], fam["A_plant"]["score_at_true_L"],
             fam["A_plant"]["best_other"]))
    print("C autokey : best L %d mean KL %.3f (worst %.3f); head %s"
          % (res["autokey"]["best_L"], res["autokey"]["best_mean_kl"], res["autokey"]["worst_mean_kl"],
             list(res["autokey"]["profile_head"].items())[:2]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
