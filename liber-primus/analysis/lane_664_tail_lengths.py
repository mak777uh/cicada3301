"""Tail length and phase together: the last block may be eighty-two, eighty-one or eighty runes.

Every span sweep so far assumed eighty-two tail runes, i.e. that neither of the two interrupters after plaintext 1800 is a
decoy.  COMMITMENTS.json does not disclose that, and a decoy there changes the tail's length and therefore every rune after
it.  This runs the span searches over all four candidate lengths.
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


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


REC = os.path.join(HERE, "lane_664_tail_lengths.json")
out = {"runs": []}
for drop in ([], [1800 + 1], [1800 + 38], [1800 + 1, 1800 + 38]):
    if not drop:
        continue
    keep2 = keep.copy()
    for p in drop:
        keep2[p] = False
    cip = full[keep2]
    phv = ph.copy()
    # phase is a function of plaintext index only, so it survives a decoy removal after the point (period 8 per rune)
    seq = (cip - key[phv[:len(cip)]]) % N
    tail = seq[1800:]
    L = len(tail)
    TXT = {}
    c = cip[1800:].astype(np.int64)
    p0 = phv[1800:1800 + L].astype(np.int64)
    for d in range(-7, 8):
        TXT[d] = "".join("%02d" % int(x) for x in (c - key[(p0 + d) % 8]) % N)
    base = TXT[0]
    label = "drop%s (L=%d)" % (drop, L)
    print("\n%s" % label, flush=True)
    found = None
    t0 = time.time()
    for a in range(L):
        for b in range(a + 1, L + 1):
            for d in list(range(-7, 0)) + list(range(1, 8)):
                if h(base[:2 * a] + TXT[d][2 * a:2 * b] + base[2 * b:]) in slots:
                    found = ("one", a, b, d)
                    break
            if found:
                break
        if found:
            break
    print("  one span: %s (%.0f s)" % (found, time.time() - t0), flush=True)
    if not found:
        t1 = time.time()
        SIGN = (-2, -1, 1, 2)
        for a1 in range(L):
            for b1 in range(a1 + 1, L + 1):
                head = base[:2 * a1]
                for d1 in SIGN:
                    part = head + TXT[d1][2 * a1:2 * b1]
                    for a2 in range(b1, L):
                        mid = base[2 * b1:2 * a2]
                        for b2 in range(a2 + 1, L + 1):
                            for d2 in SIGN:
                                if h(part + mid + TXT[d2][2 * a2:2 * b2] + base[2 * b2:]) in slots:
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
        print("  two spans: %s (%.0f s)" % (found, time.time() - t1), flush=True)
    out["runs"].append({"label": label, "found": str(found)})
    json.dump(out, open(REC, "w"), indent=1)
print("\ndone", flush=True)
