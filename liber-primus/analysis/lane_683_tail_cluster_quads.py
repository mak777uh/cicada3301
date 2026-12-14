"""Four key-step corrections at once, inside the two damaged clusters.

Three corrections with key values over the whole tail are excluded, and so are six at the runes the word model flags.  The gap
between those two sweeps is four and five corrections at the positions where the text actually stops being English: the
twenty-two runes around "peopl nsjoo talc" and the twelve around "don now".  Four is 46 376 subsets times 4 096 value
combinations, 190 million hashes, which is minutes; five is too much and is left unswept on purpose.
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
REC = os.path.join(HERE, "lane_683_tail_cluster_quads.json")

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
for lo_p, hi_p, d in ((202, 205, -1), (206, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

lo = 1800
c = cipher[lo:].astype(np.int64)
p0 = ph[lo:].astype(np.int64)
cur = (c - key[p0 % 8]) % N
s0 = bytearray("".join("%02d" % int(x) for x in cur).encode())
CANDS = [[v for v in dict.fromkeys(int((c[i] - key[(p0[i] + d) % 8]) % N) for d in range(8)) if v != int(cur[i])]
         for i in range(len(cur))]
B = {v: b"%02d" % v for v in range(N)}
CL = sorted({i for i in list(range(32, 54)) + list(range(70, 82)) if 0 <= i < len(cur)})
print("cluster positions %d, four corrections" % len(CL), flush=True)

hit = None
tried = 0
t0 = time.time()
for combo in itertools.combinations(CL, 4):
    lists = [CANDS[i] for i in combo]
    for vals in itertools.product(*lists):
        ba = bytearray(s0)
        for i, v in zip(combo, vals):
            ba[2 * i:2 * i + 2] = B[v]
        tried += 1
        if hashlib.sha256(bytes(ba)).digest() in slots:
            hit = (combo, vals)
            break
    if hit:
        break
    if tried % 20_000_000 < 4096 and tried > 0:
        print("%d hashes, %.0f s" % (tried, time.time() - t0), flush=True)
print("cluster quads: %s (%d hashes, %.0f s)" % (hit, tried, time.time() - t0), flush=True)
json.dump({"hit": str(hit), "tried": tried, "positions": CL}, open(REC, "w"), indent=1)
print("wrote lane_683_tail_cluster_quads.json")
