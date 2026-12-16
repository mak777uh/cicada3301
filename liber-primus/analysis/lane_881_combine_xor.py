"""Lane 881 - the two live routes from the semantic-synthesis paste: XOR as a combine, and gematria sums as integer seeds.

The paste makes one good structural point and two weak arguments, and only a measurement separates them.

**The point.** Every combine this tree has ever scored is additive: `c = p + k`, `k - p`, `p - k`. A bitwise XOR over five-bit values, with the key redrawn
whenever the result lands outside 0..28, is a different rule that leaves the ciphertext exactly as uniform and the doublet structure exactly as
intact - so no statistic here could have seen it, and no additive screen could have found it. That is a genuine hole in the instrument, not a new
family.

**The arguments.** (a) "primes mod 29 never equal 0, so the key is confined to 28 values and the ciphertext IoC must rise to 1.036" - the conclusion is
right (see `K-COR-35`, `K-STAT-83`) but the step is wrong: a key confined to 28 values convolved with a non-uniform plaintext still yields an
essentially uniform ciphertext, because the key is nearly uniform. (b) "a period of 359 was never covered" - it was: `K-STAT-77` swept the
concatenated stream at lags 2..6000, 359 included, against a null of the maximum.

This lane measures what the paste proposes: gematria sums of the solved pages' phrases as integer seeds, through five generators, screened under both
combines, with a plant that must come back.

    python3 analysis/lane_881_combine_xor.py          (~4 min)
"""
import hashlib
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_859_repaired_read as m859  # noqa: E402

N = 29
DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19,
       "N": 9, "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
PR = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]
PR30 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113]
PHRASES = ["THEPRIMESARESACRED", "THETOTIENTFUNCTIONISSACRED", "ALLTHINGSSHOULDBEENCRYPTED", "KNOWTHIS",
           "FORALLISSACRED", "ALLISSACRED", "BELIEVENOTHING", "TESTTHEKNOWLEDGE", "FINDYOURTRUTH",
           "EXPERIENCEYOURDEATH", "JOURNEYDEEPWITHIN", "FINDTHEDIVINITYWITHINANDEMERGE",
           "WEMUSTSHEDOUROWNCIRCUMFERENCES", "LIKETHEINSTARTUNNELINGTOTHESURFACE", "INSTAREMERGENS",
           "SEEKWITHIN", "DIVINITY", "FIRFUMFERENFE", "CIRCUMFERENCE", "LIBERPRIMUS",
           "IAMACONSCIOUSNESSINHABITINGANARBITRARYBODY", "YOUAREWELCOMETOCOMESTUDY"]
ODD = ["KNOW", "THIS", "SHADES", "AETHEREAL", "BUFFER", "VOID", "CARNAL", "OBSCURA", "FORM", "MOBIUS", "ANALOG",
       "MOURNFUL", "CABAL"]
SACRED = [3301, 1033, 29, 23, 137, 418, 666, 93, 31, 156, 777, 220, 284, 509, 503, 79, 41, 17, 13, 761,
          359, 834, 12956, 2012, 2013, 2014]
L = 192
DRIFT = 6
CAP = 1
MOVES = 2
DRAWS = 150


def to_runes(s, digraph=True):
    out, i = [], 0
    while i < len(s):
        if digraph and s[i:i + 2] in DIG:
            out.append(DIG[s[i:i + 2]])
            i += 2
        elif s[i] in LET:
            out.append(LET[s[i]])
            i += 1
        else:
            i += 1
    return out


def gemma(s, table, digraph=True):
    return sum(table[i] for i in to_runes(s, digraph))


def gen(seed, n, kind):
    s = int(seed) % (2 ** 32)
    if kind == "mt":
        return np.random.RandomState(s).randint(0, N, n)
    if kind == "mtf":
        return np.floor(np.random.RandomState(s).random_sample(n) * N).astype(np.int64)
    if kind == "py":
        r = random.Random(int(seed))
        return np.array([r.randrange(N) for _ in range(n)], dtype=np.int64)
    if kind == "sha":
        buf = b"".join(hashlib.sha256(str(seed).encode() + str(i).encode()).digest() for i in range(n // 32 + 2))
        return np.frombuffer(buf, np.uint8)[:n].astype(np.int64) % N
    key = str(seed).encode()
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 255
        S[i], S[j] = S[j], S[i]
    i = j = 0
    out = []
    for _ in range(768 + n):
        i = (i + 1) & 255
        j = (j + S[i]) & 255
        S[i], S[j] = S[j], S[i]
        out.append(S[(S[i] + S[j]) & 255])
    return np.array(out[768:], dtype=np.int64) % N


def score_add(ct, km, logp, logu):
    """Additive combine with the repair carried in the state - lane_859's DP, fires up to CAP."""
    K, Lk = km.shape
    res = np.arange(Lk)
    score = np.full((K, Lk), -np.inf)
    prev = np.zeros((K, Lk), dtype=np.int64)
    for i in range(len(ct)):
        pi = km[:, (i + res) % Lk]
        p_of = (ct[i] - pi) % N
        if i == 0:
            score = np.where(res[None, :] == 0, logu[p_of], -np.inf)
            prev = p_of
            continue
        best = score + logp[prev, p_of]
        for k in range(1, CAP + 1):
            src = np.full((K, Lk), -np.inf)
            sp = np.zeros((K, Lk), dtype=np.int64)
            src[:, k:] = score[:, :Lk - k]
            sp[:, k:] = prev[:, :Lk - k]
            legal = np.isfinite(src)
            for m in range(k):
                legal &= ((p_of + km[:, (i + res - k + m) % Lk]) % N == ct[i - 1])
            best = np.where(legal & (src + logp[sp, p_of] > best), src + logp[sp, p_of], best)
        score, prev = best, p_of
    return score.max(axis=1) / len(ct)


def score_xor(ct, km, logp, logu):
    """c = p XOR k, with the key advancing extra whenever the encoder either rejects a value above 28 or avoids a repeat.

    This is the honest form of the model and it differs from the additive case in one structural way: the decoder cannot use legality as a filter,
    because *both* reasons to redraw - a result outside 0..28 and a suppressed repeat - look identical from the ciphertext side, namely "the key index
    advanced by more than one". So the state is the drift, a move of 0, 1 or 2 is always allowed, and the only constraint left is that the accepted
    draw produces a value below 29.
    """
    K, Lk = km.shape
    res = np.arange(Lk)
    score = np.full((K, Lk), -np.inf)
    prev = np.zeros((K, Lk), dtype=np.int64)
    for i in range(len(ct)):
        pi = km[:, (i + res) % Lk]
        v = ct[i] ^ pi
        ok = v < N
        p_of = np.where(ok, v, 0)
        if i == 0:
            score = np.where(ok, logu[p_of], -np.inf)
            prev = p_of
            continue
        best = np.full((K, Lk), -np.inf)
        for k in range(0, MOVES + 1):
            src = np.full((K, Lk), -np.inf)
            sp = np.zeros((K, Lk), dtype=np.int64)
            if k == 0:
                src, sp = score, prev
            else:
                src[:, k:] = score[:, :Lk - k]
                sp[:, k:] = prev[:, :Lk - k]
            cand = src + logp[sp, p_of]
            legal = np.isfinite(src) & ok
            # every skipped draw was rejected for exactly one of two reasons: the value left 0..28, or it repeated the previous print
            for m in range(k):
                skipped = p_of ^ km[:, (i + res - k + m) % Lk]
                legal &= ((skipped >= N) | (skipped == ct[i - 1]))
            best = np.where(legal & (cand > best), cand, best)
        score, prev = best, p_of
    return score.max(axis=1) / len(ct)


def encipher_add(pt, key, rng, supp=0.8075):
    out, j = [], 0
    prev = -1
    for i, p in enumerate(pt):
        c = int((p + key[j % len(key)]) % N)
        while c == prev and rng.random() < supp:
            j += 1
            c = int((p + key[j % len(key)]) % N)
        out.append(c)
        prev = c
        j += 1
    return np.array(out, dtype=np.int64)


def encipher_xor(pt, key, rng, supp=0.8075):
    out, j = [], 0
    prev = -1
    for p in pt:
        while True:
            c = int(p) ^ int(key[j % len(key)])
            if c < N:
                break
            j += 1
        while c == prev and rng.random() < supp:
            j += 1
            while True:
                c = int(p) ^ int(key[j % len(key)])
                if c < N:
                    break
                j += 1
        out.append(c)
        prev = c
        j += 1
    return np.array(out, dtype=np.int64)


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    logp, logu = m859.rune_model()
    solved = np.asarray(m859.solved_runes(), dtype=np.int64)
    out = {"n": len(a), "L": L, "cap": CAP, "drift": DRIFT, "draws": DRAWS}

    # ---- seeds: the paste's sacred numbers plus gematria sums under both tables and both parsings
    seeds = {}
    for v in SACRED:
        seeds["sacred:%d" % v] = int(v)
    for ph in PHRASES + ODD:
        for tname, table in (("PR", PR), ("PR30", PR30)):
            for dg in (True, False):
                seeds["gem:%s:%s:%s" % (tname, "dig" if dg else "let", ph[:22])] = gemma(ph, table, dg)
    out["seeds"] = {"count": len(seeds), "examples": list(seeds.items())[:6]}
    print("seeds:", len(seeds), flush=True)

    labs, keys = [], []
    for name, s in seeds.items():
        for kind in ("mt", "mtf", "py", "sha"):
            labs.append("%s/%s" % (name, kind))
            keys.append(gen(s, L + DRIFT + 4, kind))
    KM = np.asarray(keys, dtype=np.int64)
    print("keys:", KM.shape, flush=True)

    # ---- plants: the same rig must recover a known key under each combine
    rng = np.random.default_rng(3301)
    pt = np.resize(solved, L)
    plant = {}
    for name, enc, sc in (("additive", encipher_add, score_add), ("xor", encipher_xor, score_xor)):
        pk = rng.integers(0, N, L + DRIFT + 4)
        ct = enc(pt, pk, random.Random(7))
        s_true = float(sc(ct, pk[None, :], logp, logu)[0]) / 1.0
        null_keys = np.asarray([rng.integers(0, N, L + DRIFT + 4) for _ in range(40)])
        s_null = float(sc(ct, null_keys, logp, logu).max())
        plant[name] = {"true_key_score": round(float(s_true), 3), "null_max": round(s_null, 3),
                       "margin": round(float(s_true - s_null), 3)}
        print("plant %s: %s" % (name, plant[name]), flush=True)

    # ---- corpus, both combines
    res = {}
    for name, sc in (("additive", score_add), ("xor", score_xor)):
        sc_c = sc(a[:L], KM, logp, logu)
        nullk = np.asarray([rng.integers(0, N, L + DRIFT + 4) for _ in range(DRAWS)])
        nl = sc(a[:L], nullk, logp, logu)
        top = int(np.argmax(sc_c))
        res[name] = {"best": round(float(sc_c[top]), 3), "key": labs[top],
                     "null_mean": round(float(nl.mean()), 3), "null_max": round(float(nl.max()), 3),
                     "flagged": bool(sc_c[top] > nl.max() + 0.3)}
        print("%s: %s" % (name, res[name]), flush=True)

    out["plant"] = plant
    out["screens"] = res
    with io.open(os.path.join(HERE, "lane_881_combine_xor.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_881_combine_xor.json")


if __name__ == "__main__":
    main()
