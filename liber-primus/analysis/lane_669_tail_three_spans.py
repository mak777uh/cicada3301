"""Three phase spans in the tail, mixed signs: the last shape the wreckage can be.

Reading the tail against the book localises two defects - "peopl nsjoo talc" where the book has "people who tal-k", and
"don now" where it has "do not know".  One span and two spans are excluded, and the second span may need a different sign
from the first, so this enumerates three segments with independent offsets in -3..3: 88 560 boundary triples and 343 offset
triples.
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
c = cipher[lo:].astype(np.int64)
p0 = ph[lo:].astype(np.int64)
L = len(c)
TXT = {d: "".join("%02d" % int(x) for x in (c - key[(p0 + d) % 8]) % N) for d in range(-3, 4)}
print("tail %d runes" % L, flush=True)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


find = None
t0 = time.time()
tried = 0
offs = [d for d in range(-3, 4) if d != 0]
END = TXT[0]
for a in range(1, L - 1):
    for b in range(a + 1, L):
        mid_base = END[:2 * a]
        for cpos in range(b + 1, L + 1):
            tail_base = END[2 * cpos:]
            for d1 in offs:
                part = mid_base + TXT[d1][2 * a:2 * b]
                for d2 in offs:
                    mid = part + TXT[d2][2 * b:2 * cpos]
                    for d3 in offs + [0]:
                        tried += 1
                        if h(mid + (TXT[d3][2 * cpos:] if d3 else tail_base)) in slots:
                            find = (a, b, cpos, d1, d2, d3)
                            break
                    if find:
                        break
                if find:
                    break
            if find:
                break
        if find:
            break
    if find:
        break
print("three spans: %s (%d hashes, %.0f s)" % (find, tried, time.time() - t0), flush=True)
json.dump({"found": str(find), "tried": tried},
          open(os.path.join(HERE, "lane_669_tail_three_spans.json"), "w"), indent=1)
print("wrote lane_669_tail_three_spans.json")
