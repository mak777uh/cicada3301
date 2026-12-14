"""Second-generation repair search for blocks 2, 4, 9 and 18: pairs of shifts that may be two key steps wide.

The first-generation search allowed each phase shift to be one key step wide and found four blocks.  The four survivors get
the wider version - shifts of +-1 and +-2 - keeping the requirement that the pair cancels, because a pair that does not cancel
would repair this block by breaking the ones after it, which is not a repair at all.

Every candidate is rebuilt from the ciphertext and hashed, and only a hash that sits in the committed slot set counts.
"""
import hashlib
import json
import os
import sys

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

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
ph = phi[keep].copy()

repairs = json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"]
for b, fx in repairs.items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


seq = (full[src] - key[ph]) % N
hits = hits_of(seq)
nb = (len(seq) + 99) // 100
print("base after first-generation repairs: %d of %d blocks, missing %s"
      % (len(hits), nb, [b for b in range(nb) if b not in hits]))

fixed = {}
for b in [b for b in range(nb) if b not in hits]:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    found = None
    base_ph = ph[lo:hi].copy()
    for i in range(lo, hi):
        for j in range(i + 1, hi):
            for s1 in (1, 2, -1, -2):
                cand_ph = base_ph.copy()
                cand_ph[i - lo:j - lo] = (cand_ph[i - lo:j - lo] + s1) % 8
                cand = (full[src[lo:hi]] - key[cand_ph]) % N
                if hashlib.sha256(ser(cand).encode()).hexdigest() in slots:
                    found = (i - lo, s1, j - lo)
                    break
            if found:
                break
        if found:
            break
    if found:
        i1, s1, j2 = found
        ph[lo + i1:lo + j2] = (ph[lo + i1:lo + j2] + s1) % 8
        fixed[b] = found
        print("  block %2d fixed: phase %+d on [%d, %d)" % (b, s1, i1, j2))
    else:
        print("  block %2d: nothing up to +-2" % b)

seq = (full[src] - key[ph]) % N
hits = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s, %d runes"
      % (len(hits), (len(seq) + 99) // 100, hits, whole, len(seq)))
out = os.path.join(C20, "tier1_read_lane631.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane631_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": hits, "fixed": {str(k): v for k, v in fixed.items()}, "whole": bool(whole), "artifact": out,
           "phase": [int(x) for x in ph]}, open(os.path.join(HERE, "lane_631_wide2.json"), "w"), indent=1)
print("wrote lane_631_wide2.json")
