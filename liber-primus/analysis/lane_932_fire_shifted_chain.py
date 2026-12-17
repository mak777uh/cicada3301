"""The one self-key the drift does not kill: a chain whose index is shifted by the fire count.

`K-INST-436` excluded every fixed-lag derivation, in both signs. There is exactly one self-referential form that survives that argument and has
not been tried: the chain index shifted by the filter itself. If the encoder's key at position i is the ciphertext L steps back *in key
positions*, then the observable index is i - L - F(i), where F(i) is the number of fires before i - and F is visible from the corpus, because
every fire shows up as a doublet. So the construction

    c_i = p_i + c_{i - L - F(i)}          and its Beaufort twin   c_i = c_{i - L - F(i)} - p_i

is decrypted by arithmetic, without a search, and the drift that kills fixed-lag periodicity does not apply to it at all: the shift is what
the drift is made of.

The plant is built the same way and in the same order - the index is always strictly less than i, so the chaining runs forward - and the
decode must return the plant's own plaintext at the plant's own lag before any corpus number is read.

    python analysis/lane_932_fire_shifted_chain.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_932_fire_shifted_chain.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import solved_runes  # noqa: E402

N = 29


def build_chain(p, L, sign=1):
    """c_i = p_i + c_{i-L-F(i)} (sign=1) or c_i = c_{i-L-F(i)} - p_i, where F(i) counts the doublets of c before i."""
    c = np.zeros(len(p), dtype=np.int64)
    fires = 0
    for i in range(len(p)):
        j = i - L - fires
        if j < 0:
            c[i] = int(p[i])
        elif sign == 1:
            c[i] = (int(p[i]) + int(c[j])) % N
        else:
            c[i] = (int(c[j]) - int(p[i])) % N
        if i and int(c[i]) == int(c[i - 1]):
            fires += 1
    return c


def decode_chain(c, L, sign=1):
    """The inverse, using the fire count the ciphertext itself shows - the encoder and the decoder agree on it, so this is exact."""
    p = np.empty(len(c), dtype=np.int64)
    fires = 0
    for i in range(len(c)):
        j = i - L - fires
        if j < 0:
            p[i] = int(c[i])
        elif sign == 1:
            p[i] = (int(c[i]) - int(c[j])) % N
        else:
            p[i] = (int(c[j]) - int(c[i])) % N
        if i and int(c[i]) == int(c[i - 1]):
            fires += 1
    return p


def unigram():
    pt = np.asarray(solved_runes(), dtype=np.int64)
    q = np.bincount(pt, minlength=N).astype(float) + 0.5
    return q / q.sum()


def score(a, q):
    a = np.asarray(a, dtype=np.int64)
    return float(np.mean(np.log(q[a]))) if len(a) > 9 else -np.inf


def main():
    runes, _ = cc.load()
    c = np.asarray(runes, dtype=np.int64)
    q = unigram()
    pt = np.asarray(solved_runes(), dtype=np.int64)
    res = {"runes": int(len(c)), "doublets": int((c[1:] == c[:-1]).sum())}

    # plant: a fire-shifted chain built from solved-page plaintext at a known lag, then decoded by the same rule
    plant = np.resize(pt, len(c))
    Lp = 41
    pc = build_chain(plant, Lp, 1)
    dec = decode_chain(pc, Lp, 1)
    res["plant"] = {"true_L": Lp, "recovers_exactly": bool(np.array_equal(dec, plant)),
                    "score_at_true_L": score(dec, q)}

    fam = {}
    for name, sign in (("fire_shifted_chain", 1), ("fire_shifted_beaufort", -1)):
        row = {}
        for L in range(1, 301):
            row[L] = score(decode_chain(c, L, sign), q)
        best = max(row, key=row.get)
        fam[name] = {"best_L": int(best), "best_score": float(row[best]),
                     "median_score": float(np.median(list(row.values()))),
                     "top5": sorted(row, key=row.get, reverse=True)[:5]}
    # the same decode against a plant-derived reference: what a genuine chain of this shape scores
    res["families"] = fam
    res["reference"] = {"genuine_chain_of_english": res["plant"]["score_at_true_L"],
                        "fixed_lag_best": -3.959, "uniform_sequence": float(np.mean(np.log(q)))}
    json.dump(res, open(OUT, "w"), indent=1)

    print("plant: lag %d recovers exactly %s, scores %.3f (uniform %.3f)"
          % (Lp, res["plant"]["recovers_exactly"], res["plant"]["score_at_true_L"], res["reference"]["uniform_sequence"]))
    for k, v in fam.items():
        print("%-24s best L %3d at %.3f (median %.3f), top5 %s" % (k, v["best_L"], v["best_score"], v["median_score"], v["top5"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
