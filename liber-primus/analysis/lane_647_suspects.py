"""Use the word dictionary to *locate* the wrong runes, then enumerate only there.

The last sweeps enumerated errors blindly - every position, every value - which is why two wrong runes cost 3.9 million
candidates.  But the plaintext is a book, so a wrong rune almost always sits inside a word the book does not have: segment the
reading with the book's vocabulary and the runes that no word covers are the suspects.  A correct block segments completely.

So: segment, collect the wildcard positions inside each failing block, and enumerate substitutions only there - singles,
pairs, and triples when the suspect set is small enough.  Every candidate is hashed, and a candidate that hashes is the
answer by definition.
"""
import hashlib
import itertools
import json
import math
import os
import re
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import pscreen  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))


def tr_word(w):
    out, up, i = [], w.upper(), 0
    while i < len(up):
        for t, idx in TRANS:
            if up.startswith(t, i):
                out.append(idx)
                i += len(t)
                break
        else:
            a = ALIAS.get(up[i])
            if a is not None:
                out.append(a)
            i += 1
    return tuple(out)


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
freq = Counter(tr_word(m.group(0).replace("'", "")) for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body))
freq = Counter({w: c for w, c in freq.items() if w})
trie = {}
END = -1
for w, c in freq.items():
    node = trie
    for r in w:
        node = node.setdefault(r, {})
    node[END] = node.get(END, 0) + c
print("vocabulary %d words" % len(freq))

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
cipher = full[src]
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N
n = len(seq)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base = hits_of(seq)
nb = (n + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d, failing %s" % (len(base), nb, bad))


def segment(sequence):
    """Best segmentation; returns (score, list of (start, end, is_word))."""
    m = len(sequence)
    best = np.full(m + 1, -1e18)
    back = np.zeros(m + 1, dtype=np.int64)
    kindm = np.zeros(m + 1, dtype=np.int8)
    best[0] = 0.0
    for i in range(m):
        if best[i] < -1e17:
            continue
        node, j = trie, i
        while j < m:
            node = node.get(int(sequence[j]))
            if node is None:
                break
            j += 1
            f = node.get(END)
            if f and best[i] + math.log(f) - 2.0 > best[j]:
                best[j] = best[i] + math.log(f) - 2.0
                back[j] = i
                kindm[j] = 1
        if best[i] - 20.0 > best[i + 1]:
            best[i + 1] = best[i] - 20.0
            back[i + 1] = i
            kindm[i + 1] = 0
    pos, parts = m, []
    while pos > 0:
        st = int(back[pos])
        parts.append((st, pos, bool(kindm[pos])))
        pos = st
    parts.reverse()
    return best[m], parts


score, parts = segment(seq)
wild = [s for (s, e, w) in parts if not w for s in range(s, e)]
print("segmentation %.1f, %d parts, %d wildcard runes" % (score, len(parts), len(wild)))

fixed = {}
for b in bad:
    lo, hi = b * 100, min(n, b * 100 + 100)
    suspects = [i for i in wild if lo <= i < hi]
    if not suspects:
        suspects = list(range(lo, lo + min(20, hi - lo)))
    inside = [i - lo for i in suspects]
    print("  block %2d: %d suspect runes inside" % (b, len(inside)))
    block = seq[lo:hi].copy()
    s0 = ser(block)
    hit = None
    tried = 0
    # singles
    for t in inside:
        head, tail = s0[:2 * t], s0[2 * t + 2:]
        for v in range(N):
            if v == int(block[t]):
                continue
            tried += 1
            if hashlib.sha256((head + "%02d" % v + tail).encode()).hexdigest() in slots:
                block[t] = v
                hit = block.copy()
                break
        if hit is not None:
            break
    # pairs
    if hit is None:
        for t1, t2 in itertools.combinations(inside, 2):
            for v1 in range(N):
                if v1 == int(block[t1]):
                    continue
                c1 = block.copy()
                c1[t1] = v1
                for v2 in range(N):
                    if v2 == int(block[t2]):
                        continue
                    c1[t2] = v2
                    tried += 1
                    if hashlib.sha256(ser(c1).encode()).hexdigest() in slots:
                        hit = c1.copy()
                        break
                if hit is not None:
                    break
            if hit is not None:
                break
    # triples, when the suspect set is small
    if hit is None and 3 <= len(inside) <= 9:
        for combo in itertools.combinations(inside, 3):
            for vals in itertools.product(range(N), repeat=3):
                if any(vals[k] == int(block[combo[k]]) for k in range(3)):
                    continue
                c1 = block.copy()
                for k in range(3):
                    c1[combo[k]] = vals[k]
                tried += 1
                if hashlib.sha256(ser(c1).encode()).hexdigest() in slots:
                    hit = c1.copy()
                    break
            if hit is not None:
                break
    if hit is not None:
        seq[lo:hi] = hit
        fixed[b] = tried
        print("    FIXED after %d hash tests" % tried)
    else:
        print("    no single/pair/triple at the suspects fixes it (%d hash tests)" % tried)

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane647.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane647_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": fixed, "whole": bool(whole), "wildcards": len(wild), "artifact": out},
          open(os.path.join(HERE, "lane_647_suspects.json"), "w"), indent=1)
print("wrote lane_647_suspects.json")
