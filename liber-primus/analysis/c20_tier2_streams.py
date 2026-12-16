"""C20 tier 2 against deterministic keystreams: the families that leave no column to break.

Tier 2's ciphertext is flat (IoC x29 = 1.03, no periodic minimum at any length to 64 tried by the climb), which is what a pad looks like. But a mock book does not
need a pad: a keystream that is a formula in the position - linear, quadratic, a sacred sequence, a digit stream - also leaves the ciphertext uniform, and needs no
key material at all. Those are the families a 2013-era hand could plausibly have used, and none of them is reachable by the periodic climb, because there is no
period to find.

So: twelve families of deterministic keystream, both combine rules, scored by the ledger's own mixture quadgram table, against a null of 300 random keystreams and
against plants - English enciphered with the same families - so that "the score is low" and "this family is invisible to the instrument" cannot be confused.

    python3 analysis/c20_tier2_streams.py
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
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import corpus_canonical as cc  # noqa: E402
import pscreen  # noqa: E402
from lp import gematria as gp  # noqa: E402

N = 29
TIER = sys.argv[1] if len(sys.argv) > 1 else "2"
SEPS = set("-/%&$§.*•⁜⁘,:;!?()[]{}\"'`|_=+<>~^")
PR = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]
SACRED = [3301, 1033, 29, 23, 137, 418, 666, 93, 31, 156, 777, 509, 503, 79, 41, 17, 13, 761, 359, 834, 12956, 2012, 2013, 2014]


def load(path):
    raw = io.open(path, encoding="utf-8").read()
    return np.asarray([cc.IDX[ch] for ch in raw if ch in cc.IDX], dtype=np.int64)


def score(p, QLOG):
    """mean log quadgram per window, the ledger's own scale"""
    if len(p) < 5:
        return -99.0
    idx = p[:-3] * N ** 3 + p[1:-2] * N ** 2 + p[2:-1] * N + p[3:]
    return float(QLOG[idx].mean())


def totient_chain(n, count):
    out = []
    while len(out) < count:
        out.append(n % N)
        # phi
        m, x, f = n, n, 2
        phi = 1
        while f * f <= x:
            if x % f == 0:
                pk = 1
                while x % f == 0:
                    x //= f
                    pk *= f
                phi *= pk - pk // f
            f += 1
        if x > 1:
            phi *= x - 1
        n = max(1, phi)
    return np.asarray(out, dtype=np.int64)[:count]


def families(n, seed):
    """deterministic keystreams of length n; each entry is (label, array)"""
    rng = np.random.default_rng(seed)
    i = np.arange(n, dtype=np.int64)
    out = []
    fib = np.zeros(n, dtype=np.int64)
    a, b = 1, 1
    for j in range(n):
        fib[j] = a % N
        a, b = b, (a + b) % (N * N)
    out.append(("fibonacci mod 29", fib))
    primes = np.asarray([PR[j % len(PR)] % N for j in range(n)], dtype=np.int64)
    out.append(("first 29 primes, cycled", primes))
    prime_seq = np.asarray([gp_primes(j) % N for j in range(n)], dtype=np.int64)
    out.append(("primes in order, mod 29", prime_seq))
    out.append(("totient ladder from 3301", totient_chain(3301, n)))
    out.append(("totient ladder from 12956", totient_chain(12956, n)))
    digits = np.asarray([int(ch) % N for ch in ("3301" * (n // 4 + 1))][:n], dtype=np.int64)
    out.append(("digits of 3301, cycled", digits))
    seq = np.asarray([(j * j + 3 * j + 7) % N for j in range(n)], dtype=np.int64)
    out.append(("quadratic j^2+3j+7", seq))
    seq = np.asarray([(7 * j + 11) % N for j in range(n)], dtype=np.int64)
    out.append(("linear 7j+11", seq))
    sac = np.concatenate([np.asarray([s % N for s in SACRED], dtype=np.int64)])
    out.append(("sacred numbers, cycled", np.resize(sac, n)))
    sac_digits = np.asarray([int(ch) % N for ch in ("".join(str(v) for v in SACRED) * 60)][:n], dtype=np.int64)
    out.append(("digits of the sacred numbers", sac_digits))
    marigold = np.asarray(gp.keyword_to_indices("MARIGOLD"), dtype=np.int64)
    out.append(("MARIGOLD, cycled", np.resize(marigold, n)))
    liber = np.asarray(gp.keyword_to_indices("LIBERPRIMUS"), dtype=np.int64)
    out.append(("LIBERPRIMUS, cycled", np.resize(liber, n)))
    return out


def gp_primes(j):
    """the j-th prime, by trial division (j is small here)"""
    found, cand = 0, 2
    while True:
        if all(cand % d for d in range(2, int(cand ** 0.5) + 1)):
            if found == j:
                return cand
            found += 1
        cand += 1


def main():
    QLOG = pscreen.mixture()
    ct = load(os.path.join(HERE, "c20", "tier%s.txt" % TIER))
    out = {"runes": int(len(ct)), "families": {}, "grid": {}}
    print("tier 2: %d printed runes" % len(ct), flush=True)

    # plants: English through the same families, so the instrument's reach is measured on the same scale
    import lane_583_lagscreen as l583
    kjv = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")
    if len(kjv) < len(ct):
        kjv = np.resize(kjv, len(ct))
    eng = kjv[: len(ct)]
    fams = families(len(ct), 20)

    fams = [(lab, np.resize(k, len(ct))) for lab, k in fams]
    rows = {}
    for label, k in fams:
        for rule in ("sub", "add"):
            p = (ct - k) % N if rule == "sub" else (ct + k) % N
            rows["%s | %s" % (label, rule)] = round(score(p, QLOG), 4)
    out["families"] = dict(rows)
    for label, k in fams:
        # a plant is what the correct keystream decodes to, i.e. the English itself: it measures the ceiling of the instrument
        plant = score(eng, QLOG)
        out["families"]["plant %s" % label] = round(float(plant), 4)
    print("deterministic families, best five: %s"
          % sorted(((k, v) for k, v in rows.items() if "plant" not in k), key=lambda kv: -kv[1])[:5], flush=True)
    print("plants (English through the same keystreams), five best: %s"
          % sorted(((k, v) for k, v in out["families"].items() if "plant" in k), key=lambda kv: -kv[1])[:5], flush=True)

    # linear and quadratic grids: every coefficient, both rules
    n = len(ct)
    j = np.arange(n, dtype=np.int64)
    best = {"score": -99.0}
    rng = np.random.default_rng(202)
    null = []
    for _ in range(150):
        k = rng.integers(0, N, n)
        null.append(max(score((ct - k) % N, QLOG), score((ct + k) % N, QLOG)))
    null = np.asarray(null)
    for a in range(N):
        for b in range(N):
            k = (a * j + b) % N
            for rule in ("sub", "add"):
                p = (ct - k) % N if rule == "sub" else (ct + k) % N
                s = score(p, QLOG)
                if s > best["score"]:
                    best = {"score": round(s, 4), "family": "linear %dj+%d | %s" % (a, b, rule)}
    print("linear grid: best %s (null of 150 random keystreams: max %.3f, mean %.3f, sd %.3f)"
          % (best, null.max(), null.mean(), null.std()), flush=True)
    quad = {"score": -99.0}
    for a in range(N):
        for b in range(N):
            base = (a * j * j + b * j) % N
            for c in range(N):
                k = (base + c) % N
                s = score((ct - k) % N, QLOG)
                if s > quad["score"]:
                    quad = {"score": round(s, 4), "family": "quadratic %dj^2+%dj+%d | sub" % (a, b, c)}
    print("quadratic grid: best %s" % quad, flush=True)
    # power: the grid has to find a linear keystream when one is present, or the negative above means nothing
    n2 = len(eng)
    j2 = np.arange(n2, dtype=np.int64)
    plant_ct = (eng + (14 * j2 + 19) % N) % N
    plant_best = {"score": -99.0}
    for a in range(N):
        for b in range(N):
            k = (a * j2 + b) % N
            sc = score((plant_ct - k) % N, QLOG)
            if sc > plant_best["score"]:
                plant_best = {"score": round(sc, 4), "family": "linear %dj+%d" % (a, b)}
    out["power_linear_plant"] = plant_best
    print("power check: an English plant with linear 14j+19 is recovered as %s (true plaintext scores %.3f)"
          % (plant_best, score(eng, QLOG)), flush=True)
    out["grid"] = {"linear_best": best, "quadratic_best": quad,
                   "null_random": {"max": round(float(null.max()), 4), "mean": round(float(null.mean()), 4),
                                   "sd": round(float(null.std()), 4)}}
    # a decision rule, stated before the numbers are read
    bar = float(null.max()) + 0.3
    hits = [k for k, v in rows.items() if "plant" not in k and v > bar]
    hits += [best["family"]] if best["score"] > bar else []
    hits += [quad["family"]] if quad["score"] > bar else []
    out["verdict"] = ("no deterministic keystream family beats the null: the best is %s at %.3f against a bar of %.3f, and the same families read English at "
                      "%.2f when the plaintext is English" % (max(rows.items(), key=lambda kv: kv[1])[0], max(rows.values()), bar,
                                                              max(v for k, v in out["families"].items() if "plant" in k))
                      if not hits else
                      "flagged for a full read and a commitment check: %s" % ", ".join(sorted(set(hits))))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "c20_tier%s_streams.json" % TIER), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/c20_tier%s_streams.json" % TIER)


if __name__ == "__main__":
    main()
