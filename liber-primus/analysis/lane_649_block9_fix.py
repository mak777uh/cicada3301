"""Record the block-9 repair, read the book's English near the remaining blocks, and test last-block padding conventions.

Block 9 fell to a pair substitution at two book-disagreement positions, so the class is real but the localisation has to be
exact.  This replays that fix with logging, prints the book's own words around blocks 2, 4 and 18 so the passages can be read,
and checks whether the last block is merely a padding-convention problem: 1882 runes leaves block 18 eighty-two runes long,
and the padded hash may use zeros, nothing, or an overlapping 100-rune tail.
"""
import hashlib
import itertools
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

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
    return out


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
words, book = [], []
for mm in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body):
    rs = tr_word(mm.group(0))
    words.append((len(book), mm.group(0), len(rs)))
    book.extend(rs)
book = np.asarray(book, dtype=np.int64)
starts = np.asarray([w[0] for w in words])

rd = np.asarray([gp.RUNE_TO_IDX[ch] for ch in open(os.path.join(C20, "tier1_read_lane631.txt"),
                                                   encoding="utf-8").read().strip() if ch in gp.RUNE_TO_IDX],
                dtype=np.int64)
n = len(rd)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


probe = rd[50:200]
best, best_off = -1, 0
for off in range(0, len(book) - 2100):
    sc = int((book[off:off + 150] == probe).sum())
    if sc > best:
        best, best_off = sc, off
win_lo = max(0, best_off - 120)
win = book[win_lo:min(len(book), best_off + n + 200)]
m = len(win)
MATCH, MIS, GAP = 1.0, -1.0, -2.0
S = np.full((n + 1, m + 1), -1e18, dtype=np.float32)
S[0, :] = GAP * np.arange(m + 1)
S[:, 0] = GAP * np.arange(n + 1)
eq = rd[:, None] == win[None, :]
for i in range(1, n + 1):
    prev, cur = S[i - 1], S[i]
    cur[1:] = prev[:-1] + np.where(eq[i - 1], MATCH, MIS)
    np.maximum(cur[1:], prev[1:] + GAP, out=cur[1:])
    np.maximum(cur[1:], cur[:-1] + GAP, out=cur[1:])
i, j, map_ = n, m, {}
while i > 0 and j > 0:
    cur = S[i, j]
    if abs(cur - (S[i - 1, j - 1] + (MATCH if eq[i - 1, j - 1] else MIS))) < 1e-4:
        map_[i - 1] = j - 1
        i, j = i - 1, j - 1
    elif abs(cur - (S[i - 1, j] + GAP)) < 1e-4:
        i -= 1
    else:
        j -= 1

# book English around each block
for b in (2, 4, 9, 18):
    lo, hi = b * 100, min(n, b * 100 + 100)
    qs = [map_[p] for p in range(lo, hi) if p in map_]
    if not qs:
        continue
    g0, g1 = win_lo + min(qs) - 60, win_lo + max(qs) + 60
    idx = np.searchsorted(starts, [g0, g1])
    eng = " ".join(w[1] for w in words[idx[0]:max(idx[0] + 1, idx[1])])
    print("\n[book english for block %d] %s" % (b, eng[:600]))

# replay the block-9 fix with logging
lo, hi = 900, 1000
cand = [p - lo for p in range(lo, hi) if p in map_ and rd[p] != win[map_[p]]]
block = rd[lo:hi].copy()
s0 = ser(block)
found = None
for t in cand:
    head, tail = s0[:2 * t], s0[2 * t + 2:]
    for v in range(29):
        if v == int(block[t]):
            continue
        if hashlib.sha256((head + "%02d" % v + tail).encode()).hexdigest() in slots:
            found = ("single", t, int(block[t]), v)
            break
    if found:
        break
if not found:
    for t1, t2 in itertools.combinations(cand, 2):
        for v1 in range(29):
            if v1 == int(block[t1]):
                continue
            c1 = block.copy()
            c1[t1] = v1
            for v2 in range(29):
                if v2 == int(block[t2]):
                    continue
                c1[t2] = v2
                if hashlib.sha256(ser(c1).encode()).hexdigest() in slots:
                    found = ("pair", (t1, t2), (int(block[t1]), int(block[t2])), (v1, v2))
                    break
            if found:
                break
        if found:
            break
print("\nblock 9 fix: %s" % (found,))

# padding conventions for the tail
base = hits_of(rd)
print("\ncurrent hits %d of 19" % len(base))
tail = rd[1800:]
print("tail %d runes" % len(tail))
variants = {}
variants["zeros"] = ser(tail) + "00" * (100 - len(tail))
variants["none"] = ser(tail)
variants["repeat"] = ser(tail) + "".join("%02d" % int(x) for x in itertools.islice(itertools.cycle(tail), 100 - len(tail)))
for nm, payload in variants.items():
    h = hashlib.sha256(payload.encode()).hexdigest()
    print("  tail %-8s -> %s %s" % (nm, h[:16], "MATCH" if h in slots else ""))
# overlapping window ending at the text end
for lo2 in range(1782, 1801):
    pass
h = hashlib.sha256(ser(rd[n - 100:]).encode()).hexdigest()
print("  tail last-100 -> %s %s" % (h[:16], "MATCH" if h in slots else ""))
j = {"block9_fix": str(found), "hits": base}
json.dump(j, open(os.path.join(HERE, "lane_649_block9_fix.json"), "w"), indent=1)
print("wrote lane_649_block9_fix.json")
