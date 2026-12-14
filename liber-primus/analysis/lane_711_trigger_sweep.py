"""Which condition, if any, spends tier 1's extra key symbols: a trigger sweep with a permutation null.

K-INST-281 and K-INST-282 leave one question: 51 key symbols are spent that the plaintext does not account for, and they are not
explained by a ciphertext doublet, a plaintext doublet, or a key symbol equal to its neighbour. Guessing a mechanism one at a
time has already produced four misses, so this lane does it properly: a family of twenty boolean features is computed at every
plaintext position, and each is asked how many of the 51 extras it covers versus how many it would cover by chance. Chance is
measured, not assumed - the 51 positions are drawn at random from the same text ten thousand times - and the maximum over all
features gives a family-wise p, because twenty features tested separately will always produce a "winner".

The features are chosen to span the plausible rules: alignment artefacts (positions where the ciphertext equals its neighbours,
one or two back), the arithmetic relations between key, plaintext and ciphertext, and text structure (word starts and ends from
the transliterated reading, runs of the same word length, sentence-sized gaps).
"""
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
TRIALS = 10000


def aligned():
    """per-plaintext-position arrays: plaintext rune, cipher rune, key symbol used, and the extras"""
    spec = json.load(open(os.path.join(C20, "tier1_spec.json")))
    K = spec["key"]
    decoys = set(spec["decoys"])
    P = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    C = gp.runes_to_indices(open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read())
    t, j, prev = 0, None, None
    plain, ciph, used, extra = [], [], [], []
    for i, c in enumerate(C):
        if i in decoys:
            continue
        x = (c - P[t]) % N
        if j is None:
            j = K.index(x)
        else:
            step = (K.index(x) - j) % len(K) or len(K)
            if step > 1:
                extra.append(t)
            j += step
        plain.append(P[t])
        ciph.append(c)
        used.append(x)
        t += 1
    return np.array(plain), np.array(ciph), np.array(used), sorted(extra)


def word_marks(P):
    """word starts and ends from a greedy longest-match segmentation: an approximation, stated as one

    The transliterated reading of tier 1 is spaceless (the maker stripped the spaces), so word structure has to be inferred.
    Longest match against the lexicon is the cheapest inference available; a real text-structure trigger should still show as an
    excess over chance, and if nothing does, the approximation belongs in the result rather than out of sight.
    """
    import wordscorer as ws
    V = ws.vocab()
    starts, ends, t = set(), set(), 0
    while t < len(P):
        for L in range(min(14, len(P) - t), 2, -1):
            if tuple(P[t:t + L]) in V:
                starts.add(t)
                ends.add(t + L - 1)
                t += L
                break
        else:
            t += 1
    return starts, ends


def features(P, C, K, starts, ends):
    """name -> boolean array over plaintext positions"""
    n = len(P)
    f = {}
    prev = lambda a, k: np.concatenate([np.zeros(k, dtype=a.dtype), a[:-k]]) if k else a
    f["cipher equals previous cipher"] = C == prev(C, 1)
    f["cipher equals cipher two back"] = C == prev(C, 2)
    f["plain equals previous plain"] = P == prev(P, 1)
    f["plain equals plain two back"] = P == prev(P, 2)
    f["cipher equals plain"] = C == P
    f["key equals plain"] = K == P
    f["key equals previous plain"] = K == prev(P, 1)
    f["key equals previous cipher"] = K == prev(C, 1)
    f["key equals previous key"] = K == prev(K, 1)
    f["key equals key two back"] = K == prev(K, 2)
    f["plain equals previous cipher"] = P == prev(C, 1)
    f["cipher equals previous plain"] = C == prev(P, 1)
    f["cipher less than plain"] = C < P
    f["key is an odd index"] = (K % 2) == 1
    f["key is a vowel rune"] = np.isin(K, [1, 3, 10, 12, 18, 22])
    f["plain is a vowel rune"] = np.isin(P, [1, 3, 10, 12, 18, 22])
    f["position starts a word"] = np.isin(np.arange(n), sorted(starts))
    f["position ends a word"] = np.isin(np.arange(n), sorted(ends))
    f["position is second rune of a word"] = np.isin(np.arange(n), sorted({s + 1 for s in starts}))
    f["position is penultimate in a word"] = np.isin(np.arange(n), sorted({e - 1 for e in ends}))
    f["cipher is F"] = C == 0
    f["plain is F"] = P == 0
    return f


def main():
    P, C, K, extra = aligned()
    starts, ends = word_marks(P)
    print("plaintext %d, extras %d" % (len(P), len(extra)))
    feats = features(P, C, K, starts, ends)
    idx = np.array(extra)
    n = len(P)

    rows = []
    for name, mask in feats.items():
        hits = int(mask[idx].sum())
        total = int(mask.sum())
        rows.append((name, hits, total))

    # null: draw the same number of positions at random from the same text, many times
    rng = np.random.default_rng(3301)
    draws = np.array([rng.choice(n, size=len(extra), replace=False) for _ in range(TRIALS)])
    print("\nfeature                                extras  positions  chance   p(perm)  max-over-features p")
    names = [r[0] for r in rows]
    per_hits = np.zeros((len(names), TRIALS), dtype=np.int16)
    for i, (name, mask) in enumerate(zip(names, [feats[k] for k in names])):
        per_hits[i] = mask[draws].sum(axis=1)
    best = []
    for i, (name, hits, total) in enumerate(rows):
        null = per_hits[i]
        p = float((null >= hits).mean())
        best.append((p, name, hits, total, float(null.mean()), float(np.percentile(null, 99))))
    # family-wise: compare the smallest per-feature p with the smallest p a random draw reaches across the same features,
    # because features with different base rates cannot be ranked by raw hit counts
    observed_p = np.array([(per_hits[i] >= rows[i][1]).mean() for i in range(len(rows))])
    trial_p = np.stack([np.array([(per_hits[i] >= per_hits[i][j]).mean() for i in range(len(rows))])
                        for j in range(TRIALS)]).min(axis=1)
    p_fam = float((trial_p <= observed_p.min()).mean())
    top = int(rows[int(observed_p.argmin())][1])

    for p, name, hits, total, mean_null, q99 in sorted(best):
        flag = "  <-- exceeds 99th pct" if hits > q99 else ""
        print("  %-36s %4d   %6d   %5.1f    %.4f%s" % (name, hits, total, mean_null, p, flag))
    print("\nfamily-wise: best feature covers %d of %d extras; P(random draw reaches that) = %.4f" % (top, len(extra), p_fam))

    out = {"extras": len(extra), "features": [{"name": nm, "hits": h, "positions": t_, "p": p}
                                             for p, nm, h, t_, _, _ in sorted(best)],
           "top_hits": top, "family_wise_p": p_fam, "trials": TRIALS}
    json.dump(out, open(os.path.join(HERE, "lane_711_trigger_sweep.json"), "w"), indent=1)
    print("\nwrote lane_711_trigger_sweep.json")


if __name__ == "__main__":
    main()
