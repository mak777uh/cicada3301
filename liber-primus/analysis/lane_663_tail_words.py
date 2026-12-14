"""The tail as a text problem: segment it with the book's vocabulary, then substitute only at the runes no word covers.

The tail is the last block, it may be shorter than a hundred runes, and the phase-path searches over one and two spans are
exhausted.  What the tail still has going for it is that it must read as English, and it almost does: "some peopl nsj
ootalc about" is the only wreckage.  So segment with the 4 603-word trie, take the runes that no word covers, and enumerate
substitutions there alone - up to four of them - over each candidate tail length, since the number of interrupters after
plaintext 1800 is not disclosed.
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

# tail variants: which interrupters after plaintext 1800 are decoys
tail = seq[1800:].copy()
VARIANTS = {"as-read": list(range(len(tail)))}
fs = [i for i, v in enumerate(cipher[1800:]) if v == 0]
print("tail %d runes, interrupters at %s" % (len(tail), fs))
for i in fs:
    VARIANTS["drop@%d" % i] = [j for j in range(len(tail)) if j != i]
if len(fs) == 2:
    VARIANTS["drop@%d+%d" % (fs[0], fs[1])] = [j for j in range(len(tail)) if j not in fs]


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


out = {"variants": {}}
ALTV = ["%02d" % v for v in range(N)]
for nm, idxs in VARIANTS.items():
    t = np.asarray([seq[1800 + j] for j in idxs], dtype=np.int64)
    score, parts = segment(t)
    wild = [s for (s, e, w) in parts if not w for s in range(s, e)]
    s0 = "".join("%02d" % int(v) for v in t)
    print("\n%s: %d runes, segment score %.1f, wildcards %s" % (nm, len(t), score, wild))
    hit = None
    tried = 0
    t0 = time.time()
    for k in range(1, min(4, len(wild)) + 1):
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
        print("  k=%d: %d hashes, %.0f s, hit %s" % (k, tried, time.time() - t0, hit), flush=True)
        if hit:
            break
    out["variants"][nm] = {"wild": wild, "hit": str(hit), "tried": tried}

json.dump(out, open(os.path.join(HERE, "lane_663_tail_words.json"), "w"), indent=1)
print("\nwrote lane_663_tail_words.json")
