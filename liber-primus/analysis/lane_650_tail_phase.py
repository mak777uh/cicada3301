"""Two things the block hashes still allow: a wrong choice of nulls in the tail, and small structural edits inside a block.

Blocks 0-17 depend only on the first 1800 plaintext runes, so the last block is the only one a fresh interrupter decision at
the end of the text can fix.  This enumerates every tail convention with several paddings, tests adjacent transpositions
(single and paired) inside blocks 2 and 4, and runs the triple substitution over the segmentation wildcards of those blocks.
"""
import hashlib
import itertools
import json
import math
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
FIDX = 0

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
rd = np.asarray([gp.RUNE_TO_IDX[ch] for ch in open(os.path.join(C20, "tier1_read_lane631.txt"),
                                                   encoding="utf-8").read().strip() if ch in gp.RUNE_TO_IDX],
                dtype=np.int64)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100])) in slots]


base = hits_of(rd)
nb = (len(rd) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d blocks, failing %s" % (len(base), nb, bad))
result = {"hits": base, "tail": {}, "swap": {}, "triples": {}}

# ---- 1. tail conventions -------------------------------------------------
tail_printed = full[1807:]
tail_fs = [i for i, v in enumerate(tail_printed) if v == FIDX]
print("\ntail: %d printed runes, %d interrupters inside" % (len(tail_printed), len(tail_fs)))
cands = {"as-read": tail_printed}
for i in tail_fs:
    cands["drop@%d" % (1807 + i)] = np.delete(tail_printed, i)
    cands["drop@%d+keepF" % (1807 + i)] = np.concatenate([np.delete(tail_printed, i), [FIDX]])
hit_tail = None
for nm, t in cands.items():
    body = ser(t)
    pads = {"zeros": "00" * (100 - len(t))}
    if len(t) <= 100:
        pads["none"] = ""
        pads["repeat"] = body[:2 * (100 - len(t))]
    for pn, pad in pads.items():
        if len(t) + len(pad) // 2 != 100 and pn != "none":
            continue
        hh = h(body + pad)
        result["tail"]["%s/%s" % (nm, pn)] = hh[:16]
        if hh in slots:
            print("  TAIL MATCH %s pad=%s -> %s" % (nm, pn, hh))
            hit_tail = (nm, pn, hh)
print("  tail conventions tested %d, match %s" % (len(result["tail"]), hit_tail))

# ---- 2. adjacent transpositions -----------------------------------------
for b in (2, 4, 18):
    lo, hi = b * 100, min(len(rd), b * 100 + 100)
    block = rd[lo:hi].copy()
    found = None
    for i in range(hi - lo - 1):
        c1 = block.copy()
        c1[i], c1[i + 1] = c1[i + 1], c1[i]
        if h(ser(c1)) in slots:
            found = ("swap", i)
            break
    if found is None:
        for i, j in itertools.combinations(range(hi - lo - 1), 2):
            c1 = block.copy()
            c1[i], c1[i + 1] = c1[i + 1], c1[i]
            c1[j], c1[j + 1] = c1[j + 1], c1[j]
            if h(ser(c1)) in slots:
                found = ("swaps", i, j)
                break
    print("block %d adjacent transpositions: %s" % (b, found))
    result["swap"][str(b)] = str(found)

# ---- 3. triple substitutions over segmentation wildcards -----------------
import re  # noqa: E402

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
print("vocabulary %d words" % len(freq))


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
    return best[m], parts


_, parts = segment(rd)
wild = [s for (s, e, w) in parts if not w for s in range(s, e)]
print("\n%d segmentation wildcards over the whole reading" % len(wild))

for b in (2, 4):
    lo, hi = b * 100, b * 100 + 100
    inside = [i - lo for i in wild if lo <= i < hi]
    print("block %d: %d wildcard positions %s" % (b, len(inside), inside))
    block = rd[lo:hi].copy()
    s0 = ser(block)
    hit, tried = None, 0
    if 3 <= len(inside) <= 10:
        for combo in itertools.combinations(inside, 3):
            a, c, e = combo
            pre, m1 = s0[:2 * a], s0[2 * a + 2:2 * c]
            m2, suf = s0[2 * c + 2:2 * e], s0[2 * e + 2:]
            for v1 in range(29):
                hd = pre + "%02d" % v1 + m1
                for v2 in range(29):
                    hd2 = hd + "%02d" % v2 + m2
                    for v3 in range(29):
                        tried += 1
                        if h(hd2 + "%02d" % v3 + suf) in slots:
                            hit = (combo, (v1, v2, v3))
                            break
                    if hit:
                        break
                if hit:
                    break
            if hit:
                break
    print("  block %d triples over wildcards: %s (%d hash tests)" % (b, hit, tried))
    result["triples"][str(b)] = {"hit": str(hit), "tried": tried}

json.dump(result, open(os.path.join(HERE, "lane_650_tail_phase.json"), "w"), indent=1)
print("wrote lane_650_tail_phase.json")
