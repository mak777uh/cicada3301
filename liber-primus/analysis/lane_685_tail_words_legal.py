"""Enumerate only the tails that are both key-legal and made of dictionary words.

At each position the plaintext must be one of the eight runes the key can supply, and the text is a book passage, so every rune
belongs to a word the book uses.  Those two constraints together are a walk through the word trie where the next rune must be
in the key's candidate set: the branching collapses, and the survivors can simply all be hashed.  Outside the two damaged
clusters our reading is kept fixed, because it already segments into words and any change there would have to break one.
"""
import hashlib
import json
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

N = 29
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


_raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
_body = _raw[_raw.find("*** START OF THIS PROJECT GUTENBERG"):_raw.find("*** END OF THIS PROJECT GUTENBERG")]
freq = Counter(tr_word(m.group(0).replace("'", "")) for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", _body))
freq = Counter({w: c for w, c in freq.items() if w})
MAXW = max(len(w) for w in freq)
trie = {}
END = None
for w, c in freq.items():
    node = trie
    for r in w:
        node = node.setdefault(r, {})
    node[END] = True

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
cipher = full[keep]
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
for lo_p, hi_p, d in ((202, 205, -1), (206, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

lo = 1800
c = cipher[lo:].astype(np.int64)
p0 = ph[lo:].astype(np.int64)
cur = [int(x) for x in (c - key[p0 % 8]) % N]
L = len(cur)
CAND = [sorted({int((c[i] - key[(p0[i] + d) % 8]) % N) for d in range(8)}) for i in range(L)]
FREE = set(list(range(32, 54)) + list(range(68, 82)))
print("tail %d, free positions %d" % (L, len(FREE)), flush=True)

paths = []
maxdepth = [0]
hits = []
count = [0]


def emit(acc):
    count[0] += 1
    body = "".join("%02d" % int(x) for x in acc)
    if hashlib.sha256(body.encode()).hexdigest() in slots:
        hits.append("".join(gp.IDX_TO_TRANS[int(x)] for x in acc))
        print("HIT: %s" % hits[-1], flush=True)


def walk(i, node, acc):
    if i > maxdepth[0]:
        maxdepth[0] = i
    if count[0] > 60000000:
        return
    if i == L:
        emit(acc)                             # the last word may run past the end of the block
        return
    opts = CAND[i] if i in FREE else [cur[i]]
    for v in opts:
        nxt = node.get(v)
        if nxt is not None:
            acc.append(v)
            walk(i + 1, nxt, acc)
            acc.pop()
        if END in node:                       # close a word here and start the next
            start = trie.get(v)
            if start is not None:
                acc.append(v)
                walk(i + 1, start, acc)
                acc.pop()


# the tail starts mid-word (the T that completes WHAT), so the first word is a suffix: seed at any depth
# the tail begins mid-word: its first rune is the last letter of WHAT, so start the walk after it
for v0 in (CAND[0] if 0 in FREE else [cur[0]]):
    walk(1, trie, [v0])
print("depth reached: %s" % maxdepth, flush=True)
print("word-legal tails: %d" % len(paths), flush=True)
hits = []
print("cap raised to 20 M paths", flush=True)
for p in paths:
    body = "".join("%02d" % int(x) for x in p)
    if hashlib.sha256(body.encode()).hexdigest() in slots:
        hits.append("".join(gp.IDX_TO_TRANS[int(x)] for x in p))
        print("HIT: %s" % hits[-1], flush=True)
print("hashed %d, hits %d" % (len(paths), len(hits)), flush=True)
json.dump({"paths": len(paths), "hits": hits}, open(os.path.join(HERE, "lane_685_tail_words_legal.json"), "w"), indent=1)
print("wrote lane_685_tail_words_legal.json")
