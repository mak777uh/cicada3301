"""The word model both C20 tiers 2 and 3 and real LP2 need, with its coverage measured before it is trusted.

lane_698's vocabulary came from the KJV alone: 9 790 rune words, enough to separate English from noise by five nats, but not
enough to *require* dictionary coverage rune by rune - on tier 1's real text a strict trie walk dies after a few dozen runes
because Wells' vocabulary is not the KJV's. This module widens the lexicon from two public lists the project now ships:
`data/words_english.txt` (370 105 words, for coverage) and `data/words_top10k.txt` (10 000 ranked words, for frequency,
plus the KJV counts the rig already had), and it scores a stream by its best segmentation with a penalty for runes no word
covers, so coverage and frequency are one number. Coverage of real English versus random runes is measured here, because that
ratio is exactly the power a decoder built on it can have.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
UNKNOWN = -9.0
MIN_LEN, MAX_LEN = 2, 15
_V = None


def word_idx(w):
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


def _add(table, path, logp, keep_min):
    try:
        with open(os.path.join(ROOT, "data", path), encoding="utf-8", errors="ignore") as fh:
            lines = fh.read().split("\n")
    except FileNotFoundError:
        return 0
    n = 0
    for line in lines:
        w = line.strip().upper()
        if not w or not w.isalpha():
            continue
        r = word_idx(w)
        if not r or not (MIN_LEN <= len(r) <= MAX_LEN):
            continue
        table.setdefault(r, logp)
        n += 1
    return n


def vocab():
    """rune sequence -> log probability; KJV counts first, then ranked lists, then bare coverage"""
    global _V
    if _V is not None:
        return _V
    table = {}
    txt = open(os.path.join(ROOT, "data", "kjv.txt"), encoding="utf-8", errors="ignore").read(4_000_000)
    counts = {}
    for w in re.findall(r"[A-Za-z]+", txt):
        r = word_idx(w.upper())
        if r and MIN_LEN <= len(r) <= MAX_LEN:
            counts[r] = counts.get(r, 0) + 1
    total = sum(counts.values()) or 1
    for seq, k in counts.items():
        table[seq] = math.log(k / total)

    for path, scale in (("words_top10k.txt", 10_000), ("words_english.txt", 300_000)):
        try:
            lines = open(os.path.join(ROOT, "data", path), encoding="utf-8", errors="ignore").read().split("\n")
        except FileNotFoundError:
            continue
        for rank, line in enumerate(lines):
            w = line.strip().upper()
            if not w or not w.isalpha():
                continue
            r = word_idx(w)
            if not r or not (MIN_LEN <= len(r) <= MAX_LEN):
                continue
            table.setdefault(r, math.log(1.0 / (scale + rank + 1)) - 3.0)
    _V = table
    return _V


def score(runes, return_coverage=False):
    """best segmentation: per-rune log frequency with -9 for uncovered runes; coverage fraction on request"""
    V = vocab()
    n = len(runes)
    best = [UNKNOWN * (i + 1) for i in range(n + 1)]
    cover = [0] * (n + 1)
    best[0] = 0.0
    for i in range(n):
        base = best[i]
        for L in range(MIN_LEN, min(MAX_LEN, n - i) + 1):
            w = V.get(tuple(runes[i:i + L]))
            if w is not None and base + w > best[i + L]:
                best[i + L] = base + w
                cover[i + L] = cover[i] + L
        v = base + UNKNOWN
        if v > best[i + 1]:
            best[i + 1] = v
            cover[i + 1] = cover[i]
    if return_coverage:
        return best[n] / max(1, n), cover[n] / max(1, n)
    return best[n] / max(1, n)


_TRIE = None


def trie():
    """(children, terminal log weight) per node, over the whole vocabulary"""
    global _TRIE
    if _TRIE is not None:
        return _TRIE
    V = vocab()
    children, weight = [{}], [0.0]
    for seq, logp in V.items():
        node = 0
        for x in seq:
            nxt = children[node].get(x)
            if nxt is None:
                children.append({})
                weight.append(0.0)
                nxt = len(children) - 1
                children[node][x] = nxt
            node = nxt
        weight[node] = logp
    _TRIE = (children, weight)
    return _TRIE


if __name__ == "__main__":
    import random

    V = vocab()
    print("vocabulary: %d rune words" % len(V))
    ch, wt = trie()
    print("trie: %d nodes" % len(ch))
    P = gp.runes_to_indices(open(os.path.join(HERE, "c20", "tier1_read_full.txt"), encoding="utf-8").read())
    s, c = score(P, True)
    print("tier-1 plaintext: word %.4f per rune, coverage %.3f" % (s, c))
    rng = random.Random(1)
    rnd = [rng.randrange(N) for _ in range(len(P))]
    s2, c2 = score(rnd, True)
    print("random runes:     word %.4f per rune, coverage %.3f" % (s2, c2))
