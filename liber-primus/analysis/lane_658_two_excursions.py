"""Two separate phase excursions inside one block: the shape that opened blocks 3, 11, 15 and 16, generalised.

Those four blocks each needed one local shift of the key phase.  Block 9 needed two isolated skips.  The natural next class
is two disjoint excursions - the phase wrong over two spans, each with its own sign - which no earlier sweep covers: the
two-jump profile search allowed only one span, and the skip search allowed only isolated positions.  There are 4 082 925
ways to choose two ordered non-overlapping spans in a hundred runes and four sign pairs, so the whole class is hashable in
under a minute per block.  It also admits one excursion plus one isolated skip, the union a mixed repair would produce.
"""
import hashlib
import itertools
import json
import os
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
REC = os.path.join(HERE, "lane_658_two_excursions.json")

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
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N
n = len(seq)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100])) in slots]


base = hits_of(seq)
nb = (n + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d blocks, failing %s" % (len(base), nb, bad), flush=True)
out = {"hits": base, "blocks": {}}


def series(blk):
    lo, hi = blk * 100, min(n, blk * 100 + 100)
    c = cipher[lo:hi].astype(np.int64)
    p0 = ph[lo:hi].astype(np.int64)
    return {d: ser((c - key[(p0 + d) % 8]) % N) for d in (-2, -1, 0, 1, 2)}


for blk in bad:
    lo, hi = blk * 100, min(n, blk * 100 + 100)
    L = hi - lo
    sr = series(blk)
    s0 = sr[0]
    t0 = time.time()
    hit = None
    tried = 0
    for a1 in range(L):
        for b1 in range(a1 + 1, L + 1):
            pre = s0[:2 * a1]
            for d1 in (1, -1):
                head = pre + sr[d1][2 * a1:2 * b1]
                for a2 in range(b1, L):
                    for b2 in range(a2 + 1, L + 1):
                        mid = s0[2 * b1:2 * a2]
                        tail = s0[2 * b2:]
                        for d2 in (1, -1):
                            tried += 1
                            if h(head + mid + sr[d2][2 * a2:2 * b2] + tail) in slots:
                                hit = (a1, b1, d1, a2, b2, d2)
                                break
                        if hit:
                            break
                    if hit:
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            break
    print("block %2d: two excursions %s (%d hashes, %.0f s)"
          % (blk, hit, tried, time.time() - t0), flush=True)
    out["blocks"][str(blk)] = {"hit": str(hit), "tried": tried}
    if hit:
        a1, b1, d1, a2, b2, d2 = hit
        lo2 = blk * 100
        c = cipher[lo2:hi].astype(np.int64)
        p0 = ph[lo2:hi].astype(np.int64)
        seq[lo2 + a1:lo2 + b1] = (c[a1:b1] - key[(p0[a1:b1] + d1) % 8]) % N
        seq[lo2 + a2:lo2 + b2] = (c[a2:b2] - key[(p0[a2:b2] + d2) % 8]) % N

final = hits_of(seq)
whole = h(ser(seq)) == com["plaintext_sha256"]
print("\nfinal %d of %d blocks %s, whole %s" % (len(final), nb, final, whole), flush=True)
out["final"] = {"hits": final, "whole": bool(whole)}
json.dump(out, open(REC, "w"), indent=1)
if len(final) > len(base):
    open(os.path.join(C20, "tier1_read_lane658.txt"), "w", encoding="utf-8").write(
        "".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
print("wrote lane_658_two_excursions.json", flush=True)
