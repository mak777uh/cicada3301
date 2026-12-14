"""Build the tail into words instead of guessing which rune is wrong.

Only eight plaintext runes are possible at each position - one per key index - so the tail is a choice of key index per
position, and the truth is the choice that makes English.  The word model is the reliable instrument here (it covers 98 % of
the reading), so climb it: at each position, take whichever of the eight key-supplied values improves the segmentation score
of the whole tail, repeat until nothing improves, then hash the result and every single-position neighbour of it.
"""
import hashlib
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
L = len(c)


def h(v):
    return hashlib.sha256("".join("%02d" % int(x) for x in v).encode()).hexdigest()


def seg_score(sequence):
    m = len(sequence)
    best = np.full(m + 1, -1e18)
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
            if f:
                sc = best[i] + math.log(f) - 2.0
                if sc > best[j]:
                    best[j] = sc
        if best[i] - 20.0 > best[i + 1]:
            best[i + 1] = best[i] - 20.0
    return best[m]


CANDS = np.asarray([[(int(c[i] - key[(p0[i] + d) % 8]) % N) for d in range(8)] for i in range(L)], dtype=np.int64)
cur = (c - key[p0 % 8]) % N
best = seg_score(cur)
print("start segmentation %.1f" % best, flush=True)
t0 = time.time()
for it in range(40):
    changed = 0
    for i in range(L):
        for v in CANDS[i]:
            if v == cur[i]:
                continue
            trial = cur.copy()
            trial[i] = v
            sc = seg_score(trial)
            if sc > best + 1e-9:
                cur = trial
                best = sc
                changed += 1
    print("pass %d: score %.1f, %d changes (%.0f s)" % (it, best, changed, time.time() - t0), flush=True)
    if not changed:
        break

txt_out = "".join(gp.IDX_TO_TRANS[int(v)] for v in cur)
print("candidate tail: %s" % txt_out, flush=True)
hit = None
if h(cur) in slots:
    hit = "climb"
print("hash of climbed tail: %s" % hit, flush=True)
if hit is None:
    s = "".join("%02d" % int(x) for x in cur)
    for i in range(L):
        for v in CANDS[i]:
            if v == cur[i]:
                continue
            cand = s[:2 * i] + "%02d" % v + s[2 * i + 2:]
            if hashlib.sha256(cand.encode()).hexdigest() in slots:
                hit = "neighbour %d -> %d" % (i, v)
                break
        if hit:
            break
print("single-neighbour hash: %s" % hit, flush=True)
json.dump({"score": best, "hit": str(hit), "tail": txt_out},
          open(os.path.join(HERE, "lane_671_tail_words_climb.json"), "w"), indent=1)
print("wrote lane_671_tail_words_climb.json")
