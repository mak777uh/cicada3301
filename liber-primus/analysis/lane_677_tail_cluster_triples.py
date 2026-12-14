"""Last sweep for the tail: three corrections with any values at all, inside the two damaged clusters.

Every key-value triple over the whole tail is excluded, and so are quads and more at the runes the word model flags.  What has
never been run is three arbitrary value changes restricted to the two places the text stops being English - the eighteen
runes around "peopl nsjoo talc" and the eight around "don now" - which is 71 million hashes and covers the case where the
wrong runes sit inside words the dictionary happens to accept.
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
B = {v: b"%02d" % v for v in range(N)}
print("tail %d runes" % L, flush=True)

CLUSTERS = list(range(32, 54)) + list(range(70, 82))
CLUSTERS = sorted({i for i in CLUSTERS if 0 <= i < L})
print("cluster positions %d" % len(CLUSTERS), flush=True)

hit = None
tried = 0
t0 = time.time()
for a, b, c in itertools.combinations(CLUSTERS, 3):
    for va in range(N):
        if va == int(cur[a]):
            continue
        ba = bytearray(s0)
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
                if hashlib.sha256(bytes(ba)).hexdigest() in slots:
                    hit = (a, va, b, vb, c, vc)
                    break
            if hit:
                break
        if hit:
            break
    if hit:
        break
print("cluster triples: %s (%d hashes, %.0f s)" % (hit, tried, time.time() - t0), flush=True)
json.dump({"hit": str(hit), "tried": tried, "clusters": CLUSTERS},
          open(os.path.join(HERE, "lane_677_tail_cluster_triples.json"), "w"), indent=1)
print("wrote lane_677_tail_cluster_triples.json")
