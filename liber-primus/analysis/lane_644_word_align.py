"""Align by words, not by runes: the drift that hid the phase cannot move a whole word.

Every book-guided attempt so far aligned runes with a wandering cursor, and the cursor's freedom is exactly what let it drift
by hundreds of runes and what let it "explain" a passage with the wrong phase.

Words do not drift like that.  Our reading segments into words (a trie over the book's own vocabulary), the book has the same
words in order, and difflib on the word sequences gives a correspondence that is right at word granularity even where it is
wrong within a word.  Inside a matched word the runes are known exactly, so at every position of a failing block the phase is
*forced*: key[phase] = ciphertext - book rune, eight candidates, usually one.

Then the block is a shortest-path problem over those forced phases with steps 0-3, and every path near the optimum is hashed.
"""
import hashlib
import json
import math
import os
import re
import sys
import difflib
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

# the book as a word list with rune offsets
book_words, book_offsets = [], []
pos = 0
for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body):
    w = tr_word(m.group(0).replace("'", ""))
    if w:
        book_words.append(w)
        book_offsets.append(pos)
        pos += len(w)
book_flat = np.concatenate([np.asarray(w, dtype=np.int64) for w in book_words])
print("book: %d words, %d runes" % (len(book_words), len(book_flat)))

freq = Counter(book_words)
trie = {}
END = -1
for w, n in freq.items():
    node = trie
    for r in w:
        node = node.setdefault(r, {})
    node[END] = node.get(END, 0) + n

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


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base = hits_of(seq)
nb = (len(seq) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d, failing %s" % (len(base), nb, bad))

# segment our reading into words: dynamic programme maximising sum of log frequencies
n = len(seq)
best = np.full(n + 1, -1e18)
back = np.zeros(n + 1, dtype=np.int64)
best[0] = 0.0
for i in range(n):
    if best[i] < -1e17:
        continue
    node = trie
    j = i
    while j < n:
        node = node.get(int(seq[j]))
        if node is None:
            break
        j += 1
        f = node.get(END)
        if f:
            sc = best[i] + math.log(f) - 2.0
            if sc > best[j]:
                best[j] = sc
                back[j] = i
    # wildcard: skip one to six runes that no word covers, so the segmentation always completes
    for k2 in range(1, 7):
        if i + k2 <= n:
            sc = best[i] - 20.0 * k2
            if sc > best[i + k2]:
                best[i + k2] = sc
                back[i + k2] = i + k2 - 1 if k2 == 1 else i
print("segmentation score %.1f" % best[n])
words, j = [], n
while j > 0:
    i = int(back[j])
    words.append((i, j))
    j = i
words.reverse()
our_words = [tuple(int(x) for x in seq[i:jj]) for i, jj in words]
print("our reading: %d words" % len(our_words))

sm = difflib.SequenceMatcher(a=our_words, b=book_words, autojunk=False)
map_rune = {}
for blk in sm.get_matching_blocks():
    for t in range(blk.size):
        wi = blk.a + t
        wb = blk.b + t
        oi, oj = words[wi]
        bo = book_offsets[wb]
        for k2 in range(oj - oi):
            map_rune[oi + k2] = bo + k2
print("positions with a book rune: %d of %d (%.1f%%)" % (len(map_rune), n, 100.0 * len(map_rune) / n))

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
    # k-best Viterbi over phases with the word-aligned constraints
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
    hit = None
    for sc, path in allp:
        if sc < top - 3:
            continue
        cand_seq = (cipher[lo:hi] - key[np.asarray(path) % 8]) % N
        if hashlib.sha256(ser(cand_seq).encode()).hexdigest() in slots:
            hit = (sc, cand_seq.copy())
            break
    if hit:
        seq[lo:hi] = hit[1]
        fixed[b] = int(hit[0])
        print("  block %2d FIXED with word-aligned phase (agreement %d of %d)" % (b, hit[0], hi - lo))
    else:
        print("  block %2d: %d candidates hashed, best agreement %d of %d" % (b, len(allp), top, hi - lo))

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane644.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane644_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": fixed, "whole": bool(whole), "word_map": len(map_rune), "artifact": out},
          open(os.path.join(HERE, "lane_644_word_align.json"), "w"), indent=1)
print("wrote lane_644_word_align.json")
