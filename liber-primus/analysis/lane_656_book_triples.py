"""Finish the value enumeration where the book points: triples for block 2, quadruples for block 4.

The book localisation is noisy but it is the only prior that names positions inside these blocks, and three and four
substitutions at those positions has never been run to completion: block 2 was skipped past triples because it has eleven
candidate positions, block 4 stopped at triples over seven.  Both are affordable with a bytearray and a direct sha256.
"""
import hashlib
import itertools
import json
import os
import re
import sys
import time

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
    return out


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
book = np.asarray([r for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body) for r in tr_word(m.group(0))],
                  dtype=np.int64)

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
seq = (cipher - key[ph]) % N
n = len(seq)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def h(b):
    return hashlib.sha256(bytes(b)).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100]).encode()) in slots]


base = hits_of(seq)
nb = (n + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d blocks, failing %s" % (len(base), nb, bad))

probe = seq[50:200]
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
eq = seq[:, None] == win[None, :]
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

out = {"hits": base, "sweeps": {}}
ALTV = [b"%02d" % v for v in range(N)]
for blk, kmax in ((2, 3), (4, 4)):
    lo, hi = blk * 100, min(n, blk * 100 + 100)
    cand = [p - lo for p in range(lo, hi) if p in map_ and seq[p] != win[map_[p]]]
    print("\nblock %d: %d book-disagreement positions %s" % (blk, len(cand), cand))
    s0 = ser(seq[lo:hi]).encode()
    t0 = time.time()
    hit = None
    tried = 0
    for k in range(1, kmax + 1):
        for combo in itertools.combinations(cand, k):
            ba = bytearray(s0)
            for vals in itertools.product(range(N), repeat=k):
                for idx, v in zip(combo, vals):
                    ba[2 * idx:2 * idx + 2] = ALTV[v]
                tried += 1
                if h(ba) in slots:
                    hit = (combo, vals)
                    break
            if hit:
                break
        print("  k=%d: %d hashes, %.0f s" % (k, tried, time.time() - t0))
        if hit:
            break
    print("  block %d: %s (%d hashes)" % (blk, hit, tried))
    out["sweeps"][str(blk)] = {"hit": str(hit), "tried": tried, "positions": cand}

json.dump(out, open(os.path.join(HERE, "lane_656_book_triples.json"), "w"), indent=1)
print("wrote lane_656_book_triples.json")
