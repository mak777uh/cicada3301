"""The last tractable class for the tail: three arbitrary value errors anywhere in the eighty-two runes.

Pairs are excluded, and triples are excluded for values drawn from the key.  What has never run is three changes with any of
the twenty-nine values at any position - 2.2 billion hashes, about an hour of background work, and the end of the enumeration
in the only sense that matters: after this, a remaining error is either four or more positions, or a shape no substitution
expresses.  Progress is printed every fifty million hashes so the run is auditable while it happens.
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
slots = {bytes.fromhex(x) for x in com["block_hashes_padded"]}
REC = os.path.join(HERE, "lane_679_tail_triples_any.json")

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
cur = (cipher[lo:] - key[ph[lo:] % 8]) % N
L = len(cur)
s0 = bytearray("".join("%02d" % int(x) for x in cur).encode())
B = [b"%02d" % v for v in range(N)]
print("tail %d runes, %d target digests" % (L, len(slots)), flush=True)

hit = None
tried = 0
t0 = time.time()
last = 0
for a, b, c in itertools.combinations(range(L), 3):
    ba = bytearray(s0)
    for va in range(N):
        if va == int(cur[a]):
            continue
        ba[2 * a:2 * a + 2] = B[va]
        for vb in range(N):
            if vb == int(cur[b]):
                continue
            ba[2 * b:2 * b + 2] = B[vb]
            for vc in range(N):
                if vc == int(cur[c]):
                    continue
                ba[2 * c:2 * c + 2] = B[vc]
                tried += 1
                if hashlib.sha256(bytes(ba)).digest() in slots:
                    hit = (a, va, b, vb, c, vc)
                    break
            if hit:
                break
        if hit:
            break
    if hit:
        break
    if tried - last > 50_000_000:
        last = tried
        print("%d hashes, %.0f s, at triple %s" % (tried, time.time() - t0, (a, b, c)), flush=True)
        json.dump({"tried": tried, "hit": None, "at": [a, b, c]}, open(REC, "w"), indent=1)

print("triples any values: %s (%d hashes, %.0f s)" % (hit, tried, time.time() - t0), flush=True)
json.dump({"hit": str(hit), "tried": tried}, open(REC, "w"), indent=1)
print("wrote lane_679_tail_triples_any.json")
