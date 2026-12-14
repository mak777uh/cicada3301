"""Where the word-aligned path agrees with the book at 99 of 100, the edit is the disagreement: try values there.

The word-level alignment forced a phase at 81% of positions, and a path now exists whose plaintext equals the book at 99 of
block 2's 100 runes - and that path still does not hash.  There is only one way for both to be true: the committed plaintext
is *not* the book at every one of those 99 positions, or the single position where the path cannot match the book is not the
edit.  Either way the answer is in a handful of positions, and their values are enumerable:

    for each near-optimal phase path, take the positions where its plaintext differs from the book, and substitute every
    rune value at one of them (and at pairs, when only a few positions are in play), hashing each candidate.

That is a few thousand hashes per block instead of millions, and it is the last place an error of this shape can hide.
"""
import hashlib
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
STEPS = (0, 1, 2, 3)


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
book_words, book_offsets, pos = [], [], 0
for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body):
    w = tr_word(m.group(0).replace("'", ""))
    if w:
        book_words.append(w)
        book_offsets.append(pos)
        pos += len(w)
book_flat = np.concatenate([np.asarray(w, dtype=np.int64) for w in book_words])
freq = Counter(book_words)
trie = {}
END = -1
for w, nw in freq.items():
    node = trie
    for r in w:
        node = node.setdefault(r, {})
    node[END] = node.get(END, 0) + nw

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

# segment our reading (wildcard-tolerant) and align words to the book
best = np.full(n + 1, -1e18)
back = np.zeros(n + 1, dtype=np.int64)
best[0] = 0.0
for i in range(n):
    if best[i] < -1e17:
        continue
    node, j = trie, i
    while j < n:
        node = node.get(int(seq[j]))
        if node is None:
            break
        j += 1
        f = node.get(END)
        if f and best[i] + math.log(f) - 2.0 > best[j]:
            best[j] = best[i] + math.log(f) - 2.0
            back[j] = i
    for k2 in range(1, 7):
        if i + k2 <= n and best[i] - 20.0 * k2 > best[i + k2]:
            best[i + k2] = best[i] - 20.0 * k2
            back[i + k2] = i + k2 - 1 if k2 == 1 else i
words = []
j = n
while j > 0:
    i = int(back[j])
    words.append((i, j))
    j = i
words.reverse()
our_words = [tuple(int(x) for x in seq[i:jj]) for i, jj in words]
import difflib
sm = difflib.SequenceMatcher(a=our_words, b=book_words, autojunk=False)
map_rune = {}
for blk in sm.get_matching_blocks():
    for t in range(blk.size):
        oi, oj = words[blk.a + t]
        bo = book_offsets[blk.b + t]
        for k2 in range(oj - oi):
            map_rune[oi + k2] = bo + k2
print("start %d of %d, failing %s; %d of %d positions have a book rune"
      % (len(base), nb, bad, len(map_rune), n))

fixed = {}
for b in bad:
    lo, hi = b * 100, min(n, b * 100 + 100)
    forced = []
    for i in range(lo, hi):
        g = map_rune.get(i)
        if g is None or g >= len(book_flat):
            forced.append(set(range(8)))
        else:
            want = int((cipher[i] - book_flat[g]) % N)
            cands = {p for p in range(8) if int(key[p]) == want}
            forced.append(cands or set(range(8)))
    states = {p: [(0, [p])] for p in range(8)}
    for i in range(lo + 1, hi):
        nxt = {}
        for p in range(8):
            cand = []
            for st in STEPS:
                prev = (p - st) % 8
                for sc, path in states.get(prev, ()):
                    cand.append((sc + (1 if p in forced[i - lo] else 0), path + [p]))
            if cand:
                cand.sort(key=lambda x: -x[0])
                nxt[p] = cand[:40]
        states = nxt
    allp = sorted((pp for v in states.values() for pp in v), key=lambda x: -x[0])
    top = allp[0][0]
    tried = 0
    hit = None
    for sc, path in allp:
        if sc < top - 3:
            continue
        cand = (cipher[lo:hi] - key[np.asarray(path) % 8]) % N
        bookr = np.asarray([book_flat[map_rune[lo + t]] if (lo + t) in map_rune and map_rune[lo + t] < len(book_flat)
                            else -1 for t in range(hi - lo)], dtype=np.int64)
        diff = [t for t in range(hi - lo) if bookr[t] >= 0 and int(cand[t]) != int(bookr[t])]
        positions = diff if diff else list(range(hi - lo))
        # single substitutions at the disagreement positions
        for t in positions[:8]:
            s = ser(cand)
            head, tail = s[:2 * t], s[2 * t + 2:]
            for v in range(N):
                if v == int(cand[t]):
                    continue
                tried += 1
                if hashlib.sha256((head + "%02d" % v + tail).encode()).hexdigest() in slots:
                    cand[t] = v
                    hit = cand.copy()
                    break
            if hit is not None:
                break
        if hit is not None:
            break
        # and pairs across the same small set
        if hit is None and 2 <= len(positions) <= 6:
            for a1 in range(len(positions)):
                for a2 in range(a1 + 1, len(positions)):
                    t1, t2 = positions[a1], positions[a2]
                    for v1 in range(N):
                        for v2 in range(N):
                            cand2 = cand.copy()
                            cand2[t1] = v1
                            cand2[t2] = v2
                            tried += 1
                            if hashlib.sha256(ser(cand2).encode()).hexdigest() in slots:
                                hit = cand2
                                break
                        if hit is not None:
                            break
                    if hit is not None:
                        break
                if hit is not None:
                    break
        if hit is not None:
            break
    if hit is not None:
        seq[lo:hi] = hit
        fixed[b] = tried
        print("  block %2d FIXED after %d hash tests" % (b, tried))
    else:
        print("  block %2d: %d hash tests, %d near-optimal paths, best agreement %d of %d"
              % (b, tried, len(allp), top, hi - lo))

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane645.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane645_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": fixed, "whole": bool(whole), "artifact": out},
          open(os.path.join(HERE, "lane_645_edit_values.json"), "w"), indent=1)
print("wrote lane_645_edit_values.json")
