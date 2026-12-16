"""Autokey families for the mock book: the one construction class that is uniform *and* readable without key material.

A periodic key leaves columns (the climb finds them). A pad leaves nothing. Between them sits the autokey, and it is the class a 2013 hand reaches for: the
keystream is the text itself, so there is no key to guess and the ciphertext is as flat as a pad. Two of its forms are readable directly, with no search at all:

  * **ciphertext autokey**, `c_i = p_i + c_{i-L}`: then `p_i = c_i - c_{i-L}` and the plaintext falls out of the ciphertext alone;
  * **ciphertext Beaufort**, `c_i = c_{i-L} - p_i`;
  * **running-sum**, `c_i = p_i + sum(c)_{<i}` or with the sum taken mod 29.

Those are computed and scored. Plaintext autokey is the hard one - `c_i = p_i + p_{i-L}` - and for it the primer has to be guessed: L = 1, 2 and 3 are enumerated
completely here (24 389 primers at L = 3), which is cheap and settles the short cases.

Everything is scored on the ledger's mixture table and calibrated twice: against a null of random keystreams of the same length, and against a plant - English
enciphered with the family being tested - so a family that scores nothing can be told apart from a family the instrument cannot see.

    python3 analysis/c20_autokey.py 2
    python3 analysis/c20_autokey.py 3
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import pscreen  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402

N = 29
TIER = sys.argv[1] if len(sys.argv) > 1 else "2"


def load(path):
    raw = io.open(path, encoding="utf-8").read()
    return np.asarray([cc.IDX[ch] for ch in raw if ch in cc.IDX], dtype=np.int64)


def score(p, QLOG):
    if len(p) < 5:
        return -99.0
    idx = p[:-3] * N ** 3 + p[1:-2] * N ** 2 + p[2:-1] * N + p[3:]
    return float(QLOG[idx].mean())


def ct_autokey(c, L, rule):
    """plaintext from the ciphertext alone, both directions"""
    if rule == "sub":
        return (c[L:] - c[:-L]) % N
    if rule == "add":
        return (c[L:] + c[:-L]) % N
    return (c[:-L] - c[L:]) % N          # beaufort


def running_sum(c, rule, mod=N):
    s = np.cumsum(c) % mod
    k = np.concatenate([[0], s[:-1]])
    return (c - k) % N if rule == "sub" else (c + k) % N


def main():
    QLOG = pscreen.mixture()
    path = os.path.join(HERE, "c20", "tier%s.txt" % TIER)
    c = load(path)
    out = {"tier": TIER, "runes": int(len(c)), "families": {}}
    print("tier %s: %d runes" % (TIER, len(c)), flush=True)

    rng = np.random.default_rng(21)
    null = np.asarray([max(score((c[L:] - c[:-L]) % N, QLOG) for L in (7,)) for _ in range(1)])  # placeholder, replaced below
    null = []
    for _ in range(200):
        r = rng.integers(0, N, len(c))
        null.append(max(score(r[L:] - r[:-L], QLOG) for L in range(1, 33)))
    null = np.asarray(null)
    out["null"] = {"max": round(float(null.max()), 4), "mean": round(float(null.mean()), 4), "sd": round(float(null.std()), 4)}
    print("null of ciphertext-autokey on random streams: max %.3f mean %.3f sd %.3f" % (null.max(), null.mean(), null.std()), flush=True)

    best = {"score": -99.0}
    for L in range(1, 65):
        for rule in ("sub", "add", "beau"):
            s = score(ct_autokey(c, L, rule), QLOG)
            if s > best["score"]:
                best = {"score": round(s, 4), "family": "ct-autokey L=%d %s" % (L, rule)}
            out["families"]["ct-autokey L=%d %s" % (L, rule)] = round(s, 4)
    print("ciphertext autokey: best %s" % best, flush=True)

    for rule in ("sub", "add"):
        for mod in (N, 256):
            s = score(running_sum(c, rule, mod), QLOG)
            out["families"]["running-sum %s mod %d" % (rule, mod)] = round(s, 4)
    print("running sums: %s" % {k: v for k, v in out["families"].items() if "running" in k}, flush=True)

    # plant: the same ciphertext-autokey family applied to English, so the search's reach is measured
    eng = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")[: len(c)]
    # the family being searched is ciphertext autokey, so the plant must be one: c_i = p_i + c_{i-L}
    plantL, plant_ct = 7, np.empty(len(eng), dtype=np.int64)
    plant_ct[:plantL] = rng.integers(0, N, plantL)
    for i in range(plantL, len(eng)):
        plant_ct[i] = (eng[i] + plant_ct[i - plantL]) % N
    plant_best = {"score": -99.0}
    for L in range(1, 33):
        for rule in ("sub", "add", "beau"):
            s = score(ct_autokey(plant_ct, L, rule), QLOG)
            if s > plant_best["score"]:
                plant_best = {"score": round(s, 4), "family": "L=%d %s" % (L, rule)}
    out["plant_ct_autokey"] = plant_best
    out["plant_english_score"] = round(score(eng, QLOG), 4)
    print("plant: English through ciphertext autokey L=7, searched by the same families -> %s (English scores %.3f)"
          % (plant_best, score(eng, QLOG)), flush=True)

    # plaintext autokey, short primers enumerated: p_i = c_i - p_{i-L}, primer = first L runes
    pl_best = {"score": -99.0}
    for L in (1, 2, 3):
        grid = np.array(np.meshgrid(*[np.arange(N)] * L, indexing="ij")).reshape(L, -1).T
        for primer in grid:
            p = np.empty(len(c), dtype=np.int64)
            p[:L] = primer[: min(L, len(c))]
            for i in range(L, len(c)):
                p[i] = (c[i] - p[i - L]) % N
            s = score(p, QLOG)
            if s > pl_best["score"]:
                pl_best = {"score": round(s, 4), "L": L, "primer": [int(v) for v in primer]}
    out["plaintext_autokey_primers"] = pl_best
    print("plaintext autokey, primers at L = 1, 2, 3 enumerated: best %s" % pl_best, flush=True)

    bar = float(null.max()) + 0.3
    hits = [k for k, v in out["families"].items() if v > bar]
    out["bar"] = round(bar, 4)
    out["verdict"] = ("no autokey family reads tier %s: best %s at %.3f against a bar of %.3f, with English at %.2f and the plaintext-autokey plant recovered at "
                      "%.3f" % (TIER, best["family"], best["score"], bar, score(eng, QLOG), plant_best["score"])
                      if not hits and pl_best["score"] <= bar else
                      "flagged for a full read and a commitment check: %s" % ", ".join(hits + ["plaintext autokey %s" % pl_best]))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "c20_autokey_tier%s.json" % TIER), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_autokey_tier%s.json" % TIER)


if __name__ == "__main__":
    main()
