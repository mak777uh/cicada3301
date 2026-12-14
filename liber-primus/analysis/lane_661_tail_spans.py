"""The tail is the last block, so its phase has no successor to respect: sweep spans with every offset.

COMMITMENTS.json says the last block may be shorter and that the plaintexts are lightly edited English, so block 18 is the
eighty-two runes we have, hashed without padding, and any phase path that ends anywhere is allowed.  That widens the model
compared with every earlier sweep, which assumed the phase returns to zero at the block end because the next block would
break.  Here: one span with any offset up to seven, then two spans with offsets up to two and any sign combination.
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

lo, hi = 1800, len(cipher)
L = hi - lo
c = cipher[lo:hi].astype(np.int64)
p0 = ph[lo:hi].astype(np.int64)
TXT = {d: "".join("%02d" % int(x) for x in (c - key[(p0 + d) % 8]) % N) for d in range(-7, 8)}
print("tail %d runes, offsets -7..7 prepared" % L)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def check(cand, label):
    if h(cand) in slots:
        print("HIT %s -> %s" % (label, h(cand)), flush=True)
        return True
    return False


base = TXT[0]
print("base tail: %s" % base, flush=True)
t0 = time.time()
found = None
# case A: one span, any offset
for a in range(L):
    for b in range(a + 1, L + 1):
        for d in list(range(-7, 0)) + list(range(1, 8)):
            cand = base[:2 * a] + TXT[d][2 * a:2 * b] + base[2 * b:]
            if check(cand, "one span (%d,%d,%d)" % (a, b, d)):
                found = ("one", a, b, d)
                break
        if found:
            break
    if found:
        break
print("case A done in %.0f s, found %s" % (time.time() - t0, found), flush=True)

# case B: two spans, offsets up to two, any signs
if not found:
    SIGN = [d for d in (-2, -1, 1, 2)]
    t1 = time.time()
    tried = 0
    for a1 in range(L):
        for b1 in range(a1 + 1, L + 1):
            head = base[:2 * a1]
            for d1 in SIGN:
                part = head + TXT[d1][2 * a1:2 * b1]
                for a2 in range(b1, L):
                    mid = base[2 * b1:2 * a2]
                    for b2 in range(a2 + 1, L + 1):
                        for d2 in SIGN:
                            tried += 1
                            cand = part + mid + TXT[d2][2 * a2:2 * b2] + base[2 * b2:]
                            if h(cand) in slots:
                                print("HIT two spans (%d,%d,%d,%d,%d,%d) -> %s"
                                      % (a1, b1, d1, a2, b2, d2, h(cand)), flush=True)
                                found = ("two", a1, b1, d1, a2, b2, d2)
                                break
                        if found:
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                break
        if found:
            break
    print("case B: %d hashes in %.0f s, found %s" % (tried, time.time() - t1, found), flush=True)

json.dump({"found": str(found)}, open(os.path.join(HERE, "lane_661_tail_spans.json"), "w"), indent=1)
print("wrote lane_661_tail_spans.json", flush=True)
