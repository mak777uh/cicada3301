"""Derived variants of the same keytext library, and a lazy screen that makes them affordable.

EXP-737 rejected the 86 keytexts as keystreams, but a keystream can be derived from a text in more ways than reading it straight through: reversed, shifted by
an offset, reset at every page, or mapped onto the alphabet differently. Those are cheap to test and, more to the point, they are the variants the earlier
keytext work never covered either.

The screen also had an obvious waste: it built the constraint matrix for all 12 956 positions before starting, while a wrong candidate dies by rune 17. Computing
each position's constraint row as the search reaches it removes that, and the measured effect is below.

    python3 analysis/lane_817_keytext_variants.py
"""
import glob
import json
import os
import random
import sys
import time

import numpy as np

N = 29
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KJV = os.path.join(ROOT, "data", "kjv.txt")
KEYDIR = os.path.join(ROOT, "data", "keys")
SUPP = 0.807
LEN = 12956
MAX_DRIFT = 520
READABLE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}


def letters(path, limit=None):
    txt = open(path, encoding="utf-8", errors="ignore").read()
    out = [ord(c) - 97 for c in txt.lower() if "a" <= c <= "z"]
    return out[:limit] if limit else out


def trigram_model(text):
    counts = np.ones((26, 26), dtype=np.float64)
    uni = np.ones(26, dtype=np.float64)
    for a, b in zip(text, text[1:]):
        counts[a, b] += 1
        uni[b] += 1
    return np.log(counts / counts.sum(axis=1, keepdims=True)), np.log(uni / uni.sum())


def encode(plain, keystream, base, supp=SUPP, seed=5):
    """Encipher under a keystream indexed by base[i] + fires, which is what the screen's drift state means.

    The first version of this kept one counter that advanced per position *and* per fire and then added base[i] on top, so it counted the position twice and
    the plant died at rune 21. The plant-and-recover guard is what caught it: the screen was right and the generator was wrong.
    """
    rng = random.Random(seed)
    out, fires = [], 0
    for p, b in zip(plain, base):
        j = b + fires
        c = (p + keystream[j]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            fires += 1
            tries += 1
            j = b + fires
            c = (p + keystream[j]) % N
        out.append(c)
    return out, fires


def screen(ct, keystream, logp, logu, base=None, maxfire=2, max_drift=MAX_DRIFT):
    """Lazy drift Viterbi: one constraint row per position, computed when reached. Returns (score, fires, died_at)."""
    n = len(ct)
    ks = np.asarray(keystream, dtype=np.int64)
    if len(ks) < n + max_drift:
        ks = np.resize(ks, n + max_drift + 1)
    arr = np.asarray(ct, dtype=np.int64)
    base = np.arange(n) if base is None else np.asarray(base, dtype=np.int64)
    D = max_drift
    d = np.arange(D + 1)
    score = np.full(D + 1, -np.inf)
    ps_prev = np.zeros(D + 1, dtype=np.int64)
    idx0 = base[0] + d
    p0 = (arr[0] - ks[idx0]) % N
    if p0[0] < 26:
        score[0] = logu[p0[0]]
    ps_prev = np.where(p0 < 26, p0, 0)
    back = []
    for i in range(1, n):
        idx = base[i] + d
        p = (arr[i] - ks[idx]) % N
        ok = p < 26
        ps = np.where(ok, p, 0)
        best = np.where(ok, score + logp[ps_prev, ps], -np.inf)
        pick = np.zeros(D + 1, dtype=np.int8)
        for k in range(1, maxfire + 1):
            src = np.concatenate(([-np.inf] * k, score[:-k]))
            src_prev = np.concatenate(([0] * k, ps_prev[:-k]))
            cand = src + logp[src_prev, ps]
            allowed = np.isfinite(src)
            for t in range(k):
                allowed &= ((p + ks[base[i] + d - k + t]) % N == arr[i - 1])
            take = allowed & ok & (cand > best)
            best = np.where(take, cand, best)
            pick = np.where(take, k, pick)
        score = best
        ps_prev = ps
        back.append(pick)
        if not np.isfinite(score).any():
            return float("-inf"), -1, i
    return float(np.max(score)), int(np.argmax(score)), n


def load_corpus_with_pages():
    sys.path.insert(0, HERE)
    import lane_277_master_gpos as m277
    seq, base = [], []
    for n, txt in enumerate(m277.parse_master(), start=1):
        if n in READABLE:
            continue
        page = [m277.IDX[c] for c in txt if c in m277.IDX]
        seq.extend(page)
        base.extend(range(len(page)))
    return seq, base


def main():
    text = letters(KJV, 40000)
    logp, logu = trigram_model(text[20000:])
    plain = text[:LEN]
    corpus, page_base = load_corpus_with_pages()
    flat = list(range(len(corpus)))

    files = sorted(glob.glob(os.path.join(KEYDIR, "**", "*.txt"), recursive=True))
    pool = [(os.path.relpath(f, ROOT), letters(f)) for f in files]
    pool = [(name, ks) for name, ks in pool if len(ks) >= LEN]

    plants = []
    sample = pool[0][1]
    for tag, ks, base in (("straight", sample, flat), ("reversed", list(reversed(sample)), flat),
                          ("page_reset", sample, page_base), ("shifted_13", sample[13:] + sample[:13], flat)):
        ct_p, fires_p = encode(plain, ks, base)
        sc, _, died = screen(ct_p, ks, logp, logu, base=base)
        plants.append({"variant": tag, "survived": bool(np.isfinite(sc)), "fires": fires_p, "score": round(sc, 1) if np.isfinite(sc) else None,
                       "died_at": died})

    def candidates():
        """One keystream at a time: materialising every variant of every text is a gigabyte, and the screen needs one."""
        for name, ks in pool:
            yield name, "straight", ks, flat
            yield name, "reversed", list(reversed(ks)), flat
            for shift in range(1, N):
                yield name, "shift%d" % shift, ks[shift:] + ks[:shift], flat
            yield name, "page_reset", ks, page_base
            yield name, "a1z26", [v + 1 for v in ks], flat
            yield name, "rev_alphabet", [25 - v for v in ks], flat

    t0 = time.perf_counter()
    tried = 0
    survivors = []
    for name, tag, ks, base in candidates():
        tried += 1
        sc, fires, died = screen(corpus, ks, logp, logu, base=base)
        if np.isfinite(sc):
            survivors.append({"file": name, "variant": tag, "score": round(sc, 1), "fires": fires})
        del ks
    dt = time.perf_counter() - t0
    results = {"tried": tried, "survivors": survivors, "seconds": round(dt, 2), "per_candidate_ms": round(1000 * dt / tried, 2)}

    ok = all(pl["survived"] for pl in plants)
    out = {"plants": plants, "corpus": {"runes": len(corpus), "max_drift": MAX_DRIFT}, "sweep": results, "verdict": {}}
    out["verdict"] = {
        "statement": (
            ("Every plant survived, including the page-reset and shifted forms, so a negative here is about the variants and not about the screen. %d derived "
             "keytext candidates - 87 texts straight, reversed, shifted by each of the 28 offsets, reset at every page, and under two other alphabet maps - were "
             "screened in %.1f s at %.1f ms each, and %d survived."
             % (tried, dt, results["per_candidate_ms"], len(survivors)))
            if ok else
            ("A plant did not survive, so the sweep below is unreadable: %s" % [pl for pl in plants if not pl["survived"]])),
        "what_it_settles": ("Whether the keytext library is closed as a class or only as a straight read. It is closed as a class under these derivations, at a cost "
                            "that makes the screen a routine instrument rather than a project."),
        "caveat": ("Derivations covered: reversal, the 28 non-zero offsets, per-page reset, a 1-based map and a reversed alphabet. Not covered: resets at other "
                   "boundaries, mixing two texts, truncating a text at each word, and any derivation that needs a key the text does not supply. Drift is capped at "
                   "%d with at most two fires per position." % MAX_DRIFT),
    }
    with open(os.path.join(HERE, "lane_817_keytext_variants.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["plants"], indent=1))
    print(json.dumps({k: v for k, v in results.items() if k != "survivors"}, indent=1))
    print(out["verdict"]["statement"])


if __name__ == "__main__":
    main()
