"""Tail, last shape: several positions corrected with key-step values, up to six at once.

Every repair this benchmark has needed is a key step, so at a wrecked position the plausible values are the eight the key can
supply there, not all twenty-nine.  That turns an infeasible enumeration into a cheap one: the ten runes the word trie cannot
cover, three thousand or so candidate values each, and subsets up to six.  Six corrections at once is a wider class than any
span sweep, and it is the only shape left that the tail has not been shown to resist.
"""
import hashlib
import itertools
import json
import math
import os
import re
import sys
import time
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
trie, END = {}, -1
for w, c in freq.items():
    node = trie
    for r in w:
        node = node.setdefault(r, {})
    node[END] = node.get(END, 0) + c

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
for lo_p, hi_p, d in ((202, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

lo = 1800
c = cipher[lo:].astype(np.int64)
p0 = ph[lo:].astype(np.int64)
tail = (c - key[p0 % 8]) % N
L = len(tail)


def segment(sequence):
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
    return best[m], list(reversed(parts))


score, parts = segment(tail)
wild = [s for (s, e, w) in parts if not w for s in range(s, e)]
print("tail %d, wildcards %s" % (L, wild), flush=True)
# candidate values per wildcard: the eight the key can supply there, plus nothing else
cands = {i: sorted({int((c[i] - key[(p0[i] + d) % 8]) % N) for d in range(8)}) for i in wild}
s0 = bytearray("".join("%02d" % int(x) for x in tail).encode())
B = {v: b"%02d" % v for v in range(N)}
out = {"wild": wild, "hits": {}}
t0 = time.time()
found = None
for k in (3, 4, 5, 6):
    if len(wild) < k:
        continue
    tried = 0
    for combo in itertools.combinations(wild, k):
        for vals in itertools.product(*[cands[i] for i in combo]):
            ba = bytearray(s0)
            for i, v in zip(combo, vals):
                ba[2 * i:2 * i + 2] = B[v]
            tried += 1
            if hashlib.sha256(bytes(ba)).hexdigest() in slots:
                found = (combo, vals)
                break
        if found:
            break
    print("k=%d: %d hashes (%.0f s total), hit %s" % (k, tried, time.time() - t0, found), flush=True)
    out["hits"][str(k)] = str(found)
    if found:
        break
json.dump(out, open(os.path.join(HERE, "lane_670_tail_keysteps.json"), "w"), indent=1)
print("wrote lane_670_tail_keysteps.json")
