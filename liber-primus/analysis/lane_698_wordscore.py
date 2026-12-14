"""Word-level scoring: the constraint that rune quadgrams cannot supply.

K-INST-275 says it plainly - a decoder with free phase choices is unpoliceable by quadgrams, because a wrong trajectory still
looks plausible rune by rune.  Wordhood is the missing constraint: a wrong phase breaks words within a few runes.  This lane
builds the instrument and measures its separation before anything is claimed with it.  A word list from the KJV text the rig
already ships is transliterated to rune sequences greedily (the same greedy multi-letter rule the benchmark's normaliser uses),
stored in a trie, and a decoded stream is scored by its best segmentation into those words: a per-rune log-frequency gain for
every word found, a fixed penalty for every rune that cannot be part of one.  Score is per rune, so it can be added to the
quadgram score of the same stream.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
UNKNOWN = -9.0            # per rune that no dictionary word covers
_MIN, _MAX = 2, 15        # word lengths in runes worth storing
_VOCAB = None
_TOTAL = None


def _word_idx(w):
    """greedy multi-letter transliteration, exactly as the benchmark normaliser reads a word"""
    out, i = [], 0
    while i < len(w):
        for t, idx in gp._TRANS_SORTED:
            if w.startswith(t, i):
                out.append(idx)
                i += len(t)
                break
        else:
            return None
    return tuple(out)


def vocab():
    """rune sequences of the KJV word list with their counts"""
    global _VOCAB, _TOTAL
    if _VOCAB is not None:
        return _VOCAB, _TOTAL
    txt = open(os.path.join(ROOT, "data", "kjv.txt"), encoding="utf-8", errors="ignore").read(4_000_000)
    counts = {}
    for w in re.findall(r"[A-Za-z]+", txt):
        r = _word_idx(w.upper())
        if r and _MIN <= len(r) <= _MAX:
            counts[r] = counts.get(r, 0) + 1
    total = sum(counts.values())
    _VOCAB = {k: math.log(v / total) for k, v in counts.items()}
    _TOTAL = total
    return _VOCAB, _TOTAL


def word_score(runes):
    """best segmentation: per-rune average of word log frequencies, with a penalty for uncovered runes"""
    V, _ = vocab()
    n = len(runes)
    best = [UNKNOWN * (i + 1) for i in range(n + 1)]
    best[0] = 0.0
    for i in range(n):
        base = best[i]
        # every prefix starting at i that is a word
        for L in range(_MIN, min(_MAX, n - i) + 1):
            w = V.get(tuple(runes[i:i + L]))
            if w is not None:
                v = base + w
                if v > best[i + L]:
                    best[i + L] = v
        v = base + UNKNOWN
        if v > best[i + 1]:
            best[i + 1] = v
    return best[n] / max(1, n)


def strict_enc(P, K):
    out, j, cp = [], 0, None
    p = len(K)
    for x in P:
        while (x + K[j % p]) % N == cp:
            j += 1
        cp = (x + K[j % p]) % N
        out.append(cp)
        j += 1
    return out


def plain_decode(C, K):
    p = len(K)
    return [(c - K[i % p]) % N for i, c in enumerate(C)]


def main():
    V, total = vocab()
    print("vocabulary: %d rune words, %d tokens" % (len(V), total))
    P = gp.runes_to_indices(open(os.path.join(HERE, "c20", "tier1_read_full.txt"), encoding="utf-8").read())
    print("tier-1 plaintext: %.4f per rune (this is what real English scores here)" % word_score(P))

    import numpy as np
    K = [int(x) for x in np.random.default_rng(1).integers(0, N, size=8)]
    C = strict_enc(P, K)
    print("plant, true key: %.4f" % word_score(plain_decode(C, K)))
    rng = np.random.default_rng(2)
    wrong = []
    for _ in range(20):
        Kw = [int(x) for x in rng.integers(0, N, size=8)]
        wrong.append(word_score(plain_decode(C, Kw)))
    wrong.sort()
    print("plant, 20 wrong keys: min %.4f  median %.4f  max %.4f" % (wrong[0], wrong[10], wrong[-1]))
    json.dump({"true": word_score(plain_decode(C, K)), "wrong": wrong, "english": word_score(P),
               "vocab": len(V)},
              open(os.path.join(HERE, "lane_698_wordscore.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
