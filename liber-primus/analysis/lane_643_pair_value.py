"""Two wrong runes in a block: exhaustive over position pairs and values.

Single-rune value errors are excluded (2 900 candidates per block, none matched) and every phase-path family is excluded (320
thousand paths hashed).  The next class up is two wrong values with the phase path correct: 100*99/2 position pairs times
28*28 value pairs, about 3.9 million candidates per block.  That is small enough to enumerate fully - no heuristic anywhere -
and the committed hash decides.

The search is written to run one block per invocation so it fits a shell budget, and it prints the first hit immediately.
"""
import hashlib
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

N, F = 29, 0
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
BLOCK = int(sys.argv[1]) if len(sys.argv) > 1 else 2

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
cipher = full[src]
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N

lo, hi = BLOCK * 100, min(len(seq), BLOCK * 100 + 100)
block = seq[lo:hi]
n = len(block)
pairs = ["%02d" % v for v in range(N)]
base_pairs = [pairs[int(v)] for v in block]
base = "".join(base_pairs)
print("block %d: %d runes, %d candidate strings" % (BLOCK, n, n * (n - 1) // 2 * (N - 1) * (N - 1)))

t0 = time.time()
found = None
tried = 0
for i in range(n):
    pre_i = base[:2 * i]
    for j in range(i + 1, n):
        mid = base[2 * i + 2:2 * j]
        suf = base[2 * j + 2:]
        for vi in range(N):
            if vi == block[i]:
                continue
            pi = pairs[vi]
            head = pre_i + pi + mid
            for vj in range(N):
                if vj == block[j]:
                    continue
                tried += 1
                if hashlib.sha256((head + pairs[vj] + suf).encode()).hexdigest() in slots:
                    found = (i, int(block[i]), vi, j, int(block[j]), vj)
                    break
            if found:
                break
        if found:
            break
    if found:
        break

if found:
    i, oi, vi, j, oj, vj = found
    print("  FIXED: rune %d %d->%d and rune %d %d->%d" % (i, oi, vi, j, oj, vj))
    seq[lo + i] = vi
    seq[lo + j] = vj
else:
    print("  no pair of value errors fixes block %d (%d strings tried, %.0f s)" % (BLOCK, tried, time.time() - t0))

out = os.path.join(C20, "tier1_read_lane643_block%d.txt" % BLOCK)
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
json.dump({"block": BLOCK, "found": found, "tried": tried, "seconds": round(time.time() - t0, 1), "artifact": out},
          open(os.path.join(HERE, "lane_643_pair_value_b%d.json" % BLOCK), "w"), indent=1)
print("wrote %s" % out)
