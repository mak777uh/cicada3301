"""Lane 886 - the pasted semantic battery, run as its author asked, with the two combines it adds that our ledger does not have.

The paste reports that six attempts to run its own battery failed in its sandbox and asks for the numbers from a stable machine. Its claims have to be
separated from its instrument, because the claims are mostly *already adjudicated here* while the instrument adds something real.

**The claims.** Of the six "new facts", four are rows in this register: the 277..4000 coverage hole is `A5-10`, the continuity of the filter across word,
line and page boundaries is `A5-12` with the same 0.784 per cent figure, the acrostic inventory (3316 word-initial) is `A7-01`, and the gematria-sum
seeds as a live route are `K-STAT-86` - measured two passes ago with 664 keys under two combines, so "probably not covered" is stale by two passes. The
one item that is not in the register is the missing bigram, and this lane checks it.

**The instrument.** Its value is the two combine rules the seed family has never been run through: `k - c` (Beaufort) and `c + k` (variant). Our
`lane_881` screened `c - k` and `c XOR k` only. So this is the honest way to accept the paste: run all four combines over the same 830 keys, with a plant
and a null per combine, and let the two new rules either pass or fail on their own terms.

Everything below uses the paste's own settings - 256-rune block, drift 24, five generators, both prime tables and both parsings - so its numbers and
ours are comparable line for line.

    python3 analysis/lane_886_semantic_battery.py          (~3 min)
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
import corpus_canonical as cc  # noqa: E402

N = 29
PR = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]
PR30 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113]
DIG = {"TH": 2, "EO": 12, "NG": 21, "OE": 22, "AE": 25, "IA": 27, "EA": 28}
LET = {"A": 24, "B": 17, "C": 5, "D": 23, "E": 18, "F": 0, "G": 6, "H": 8, "I": 10, "J": 11, "L": 20, "M": 19, "N": 9,
       "O": 3, "P": 13, "R": 4, "S": 15, "T": 16, "U": 1, "W": 7, "X": 14, "Y": 26}
PHRASES = ["THEPRIMESARESACRED", "THETOTIENTFUNCTIONISSACRED", "ALLTHINGSSHOULDBEENCRYPTED", "KNOWTHIS", "FORALLISSACRED",
           "ALLISSACRED", "BELIEVENOTHING", "TESTTHEKNOWLEDGE", "FINDYOURTRUTH", "EXPERIENCEYOURDEATH", "JOURNEYDEEPWITHIN",
           "FINDTHEDIVINITYWITHINANDEMERGE", "WEMUSTSHEDOUROWNCIRCUMFERENCES", "LIKETHEINSTARTUNNELINGTOTHESURFACE",
           "INSTAREMERGENS", "SEEKWITHIN", "DIVINITY", "FIRFUMFERENFE", "CIRCUMFERENCE", "LIBERPRIMUS",
           "IAMACONSCIOUSNESSINHABITINGANARBITRARYBODY", "YOUAREWELCOMETOCOMESTUDY"]
ODD = ["SHADES", "AETHEREAL", "BUFFER", "VOID", "CARNAL", "OBSCURA", "FORM", "MOBIUS", "ANALOG", "MOURNFUL", "CABAL"]
SACRED = [3301, 1033, 29, 23, 137, 418, 666, 93, 31, 156, 777, 220, 284, 509, 503, 79, 41, 17, 13, 761, 359, 834, 12956,
          2012, 2013, 2014]
L, D = 256, 24
LN = L + D + 4
COMBINES = (("ADD c-k", 0), ("BEAUFORT k-c", 1), ("VARIANT c+k", 2), ("XOR", 3))


def tr(s, dg=True):
    o, i = [], 0
    while i < len(s):
        if dg and s[i:i + 2] in DIG:
            o.append(DIG[s[i:i + 2]])
            i += 2
        elif s[i] in LET:
            o.append(LET[s[i]])
            i += 1
        else:
            i += 1
    return o


def gem(s, tb, dg):
    return sum(tb[i] for i in tr(s, dg))


def gen(seed, n, kind, mod):
    if kind == "mt":
        return np.random.RandomState(seed % 2 ** 32).randint(0, mod, n)
    if kind == "mtf":
        return np.floor(np.random.RandomState(seed % 2 ** 32).random_sample(n) * mod).astype(int)
    if kind == "py":
        r = random.Random(seed)
        return np.array([r.randrange(mod) for _ in range(n)])
    if kind == "sha":
        h = b"".join(hashlib.sha256(str(seed).encode() + str(i).encode()).digest() for i in range(n // 32 + 2))
        return np.frombuffer(h, np.uint8)[:n] % mod
    k = str(seed).encode()
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + k[i % len(k)]) & 255
        S[i], S[j] = S[j], S[i]
    i = j = 0
    o = []
    for _ in range(768 + n):
        i = (i + 1) & 255
        j = (j + S[i]) & 255
        S[i], S[j] = S[j], S[i]
        o.append(S[(S[i] + S[j]) & 255])
    return np.array(o[768:]) % mod


def dec(ct, i, ks, off, rule):
    if rule == 3:
        return ct[i] ^ ks[:, i + off]
    if rule == 0:
        return (ct[i] - ks[:, i + off]) % N
    if rule == 1:
        return (ks[:, i + off] - ct[i]) % N
    return (ct[i] + ks[:, i + off]) % N


def score(ct, ks, rule, logu, lux):
    ks = np.asarray(ks, dtype=np.int64)
    K = len(ks)
    if ks.shape[1] < LN:
        ks = np.resize(ks, (K, LN))
    off = np.arange(D + 1)
    LU = lux if rule == 3 else logu
    sc = np.full((K, D + 1), -1e18)
    pv = np.zeros((K, D + 1), dtype=np.int64)
    for i in range(min(L, len(ct))):
        p = dec(ct, i, ks, off, rule)
        em = LU[np.clip(p, 0, 28)] if rule != 3 else LU[p]
        if i == 0:
            sc = np.where(off[None, :] == 0, em, -1e18)
            pv = np.clip(p, 0, 28)
            continue
        best = np.full((K, D + 1), -1e18)
        for k in range(3):
            if k == 0:
                src, src_p = sc, pv
            else:
                src = np.full((K, D + 1), -1e18)
                src_p = np.zeros((K, D + 1), dtype=np.int64)
                src[:, k:] = sc[:, :D + 1 - k]
                src_p[:, k:] = pv[:, :D + 1 - k]
            val = src + em
            if k:
                legal = np.isfinite(src)
                for m in range(1, k + 1):
                    legal &= (dec(ct, i, ks, all_offsets(off, m), rule) % N == ct[i - 1])
                val = np.where(legal, val, -1e18)
            best = np.maximum(best, val)
        sc, pv = best, np.clip(p, 0, 28)
    return sc.max(axis=1) / min(L, len(ct))


def all_offsets(off, m):
    return off - m


def bigram_audit(runes):
    a = np.asarray(runes, dtype=np.int64)
    seen = {}
    for x, y in zip(a[:-1], a[1:]):
        seen[(int(x), int(y))] = seen.get((int(x), int(y)), 0) + 1
    missing = [(i, j) for i in range(N) for j in range(N) if (i, j) not in seen]
    doubles = {i: seen.get((i, i), 0) for i in range(N)}
    total_d = sum(doubles.values())
    # if the doublets were spread over the 29 pairs at random, how many pairs would be empty?
    expect_empty = N * (1.0 - 1.0 / N) ** total_d
    return {"observed_pairs": len(seen), "possible_pairs": N * N, "missing": missing,
            "doublets_total": total_d, "doublet_pairs_observed": sum(1 for v in doubles.values() if v),
            "doublet_pairs_empty_expected_under_independence": round(expect_empty, 2),
            "doublets_by_pair": {cc.RUNES[i]: doubles[i] for i in sorted(doubles, key=lambda k: -doubles[k])[:6]},
            "missing_names": ["".join((cc.RUNES[i], cc.RUNES[j])) for i, j in missing],
            "missing_doublets": [p for p in missing if p[0] == p[1]],
            "rarest": sorted(seen.items(), key=lambda kv: kv[1])[:5]}


def main():
    runes, pages = cc.load()
    ct = np.asarray(runes, dtype=np.int64)
    out = {"n": int(len(ct)), "L": L, "drift": D, "combines": {}}

    # the one claim that is not already a register row
    out["bigrams"] = bigram_audit(runes)
    b = out["bigrams"]
    print("bigrams: %d of %d present; missing %s (doublets among them: %d)"
          % (b["observed_pairs"], b["possible_pairs"], b["missing_names"], len(b["missing_doublets"])))

    sp = json.load(io.open(os.path.join(ROOT, "SOLVED-PAGES.json"), encoding="utf-8"))
    lp1 = np.asarray([r for p in sp["pages"] for r in tr(p["plaintext_transliteration"])], dtype=np.int64)
    cnt = np.bincount(lp1, minlength=N).astype(np.float64)
    logu = np.log((cnt + 0.5) / (cnt.sum() + 14.5))
    lux = np.concatenate([logu, [np.log(1e-4)] * 3])

    seeds = set(SACRED)
    for ph in PHRASES + ODD:
        for tb in (PR, PR30):
            for dg in (True, False):
                seeds.add(gem(ph, tb, dg))
    seeds = sorted(seeds)
    out["seeds"] = len(seeds)
    print("seeds %d x 5 generators = %d keys per combine" % (len(seeds), len(seeds) * 5), flush=True)

    K = np.asarray([gen(s, LN, k, N) for s in seeds for k in ("mt", "mtf", "py", "sha", "rc4")], dtype=np.int64)
    XK = np.asarray([gen(s, LN, k, 32) for s in seeds for k in ("mt", "mtf", "py", "sha", "rc4")], dtype=np.int64)
    labels = ["%s(%d)" % (k, s) for s in seeds for k in ("mt", "mtf", "py", "sha", "rc4")]
    rng = np.random.default_rng(3301)
    nK = rng.integers(0, N, (len(K), LN))
    nX = rng.integers(0, 32, (len(K), LN))

    # plant through the corpus's own codebook, so the margin is the one a real read must clear
    pt = np.resize(lp1, L)
    pk = rng.integers(0, N, LN)
    pct = np.empty(L, dtype=np.int64)
    pct[0] = (int(pt[0]) + int(pk[0])) % N
    for i in range(1, L):
        v = (int(pt[i]) + int(pk[i])) % N
        if v == pct[i - 1] and rng.random() < 0.807:
            v = (int(pt[i]) + int(pk[i + 1])) % N
        pct[i] = v

    for name, rule in COMBINES:
        KK = XK if rule == 3 else K
        NN = nX if rule == 3 else nK
        sc = score(ct, KK, rule, logu, lux)
        nl = score(ct, NN, rule, logu, lux)
        bar = float(nl.max())
        best_i = int(np.argmax(sc))
        # plant for this combine: the same key through the same rule, on a ciphertext built by the first combine
        # the ciphertext each rule implies: ADD c = p+k, BEAUFORT c = k-p, VARIANT c = p-k, XOR c = p^k
        pc = pct if rule == 0 else np.asarray([(int(pk[i]) - int(pt[i])) % N if rule == 1 else
                                              ((int(pt[i]) - int(pk[i])) % N if rule == 2 else int(pt[i]) ^ int(pk[i]))
                                              for i in range(L)], dtype=np.int64)
        psc = float(score(pc, pk[None, :], rule, logu, lux)[0])
        out["combines"][name] = {"best": round(float(sc[best_i]), 4), "candidate": labels[best_i],
                                 "null_max": round(bar, 4), "null_mean": round(float(nl.mean()), 4),
                                 "vs_null": round(float(sc[best_i]) - bar, 4), "plant": round(psc, 4),
                                 "plant_margin": round(psc - bar, 4), "flag": bool(float(sc[best_i]) > bar + 0.3)}
        print("%-14s best %+7.4f [%s] null_max %+7.4f plant %+7.4f margin %+6.4f %s"
              % (name, sc[best_i], labels[best_i], bar, psc, psc - bar, "FLAG" if sc[best_i] > bar + 0.3 else ""), flush=True)

    flags = [k for k, v in out["combines"].items() if v["flag"]]
    out["verdict"] = ("no combine flags: %d keys over four combines, the two new ones (Beaufort and variant) included"
                      % len(K)) if not flags else "flagged: " + ", ".join(flags)
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_886_semantic_battery.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_886_semantic_battery.json")


if __name__ == "__main__":
    main()
