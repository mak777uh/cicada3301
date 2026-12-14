"""Two cheap questions about the last block: does the plaintext end before eighty-two runes, and does four substitutions at
the segmentation wildcards fix the wrecked span?

The tail may be shorter than the survivors of the printed text if the construction stopped early, and the commitment file
says only that the last block may be shorter.  So every prefix of the tail is hashed, bare and zero-padded.  Then the
wreckage that the word trie localises is attacked with four substitutions at those runes only.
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
seq = (cipher - key[ph]) % N
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N

tail = seq[1800:]
out = {"prefix": {}, "wild4": None}
found = None
for L in range(1, len(tail) + 1):
    body = "".join("%02d" % int(v) for v in tail[:L])
    for nm, payload in (("bare", body), ("zeros", body + "00" * (100 - L))):
        hh = hashlib.sha256(payload.encode()).hexdigest()
        out["prefix"]["%d/%s" % (L, nm)] = hh[:16]
        if hh in slots:
            print("PREFIX MATCH length %d (%s)" % (L, nm), flush=True)
            found = (L, nm)
print("prefix sweep done, match %s" % (found,), flush=True)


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
print("tail wildcards %s (segment %.1f)" % (wild, score), flush=True)
ALTV = ["%02d" % v for v in range(N)]
s0 = "".join("%02d" % int(v) for v in tail)
for k in (4, 5):
    if len(wild) < k:
        continue
    t0 = time.time()
    tried = 0
    hit = None
    for combo in itertools.combinations(wild, k):
        ba = list(s0)
        for vals in itertools.product(range(N), repeat=k):
            for idx, v in zip(combo, vals):
                ba[2 * idx] = ALTV[v][0]
                ba[2 * idx + 1] = ALTV[v][1]
            tried += 1
            if hashlib.sha256("".join(ba).encode()).hexdigest() in slots:
                hit = (combo, vals)
                break
        if hit:
            break
    print("k=%d: %d hashes in %.0f s, hit %s" % (k, tried, time.time() - t0, hit), flush=True)
    out["wild4"] = str(hit)
    if hit:
        break
json.dump(out, open(os.path.join(HERE, "lane_667_tail_prefix.json"), "w"), indent=1)
print("wrote lane_667_tail_prefix.json")
