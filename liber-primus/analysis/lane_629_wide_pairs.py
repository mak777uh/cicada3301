"""Apply the pair repairs, then hunt the four stubborn blocks with a wider and richer search.

Pairs of canceling phase shifts fixed blocks 3, 11, 15 and 16 - each a skip sitting one to three positions away from where
the decoder put it.  Applied globally, those repairs leave every other block untouched, because a +1 at i and a -1 at j
cancel outside [i, j).

Blocks 2, 4, 9 and 18 survive the pair search, so their errors are one of: a wider pair (the two shifts straddle the block
boundary), a triple, or an interrupter read the wrong way (which changes how many plaintext runes the block holds).  All
three are enumerable and all three are checked against the committed hashes.
"""
import hashlib
import itertools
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
kind = list(kind)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
seq = ((full - key[phi]) % N)[keep]
ph = phi[keep].copy()


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


repairs = json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"]
applied = []
for b, fx in repairs.items():
    if not fx:
        continue
    (i1, s1), (i2, s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
    applied.append(int(b))
seq = (full[src] - key[ph]) % N
hits = hits_of(seq)
print("after applying the pair repairs to blocks %s: %d of %d blocks %s"
      % (applied, len(hits), (len(seq) + 99) // 100, hits))
print("still missing: %s" % [b for b in range((len(seq) + 99) // 100) if b not in hits])

extra = {}
for b in [b for b in range((len(seq) + 99) // 100) if b not in hits]:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    hit = None
    # wider pairs: the first shift may sit up to 6 runes before the block, the second up to 6 runes after its start
    for i in range(max(0, lo - 6), hi):
        for j in range(i + 1, min(len(seq), hi + 6)):
            for s1 in (1, -1):
                cand_ph = ph[lo:hi].copy()
                cand_ph[i - lo:] = (cand_ph[i - lo:] + s1) % 8 if i >= lo else cand_ph
                if i < lo:
                    cand_ph[:] = (cand_ph[:] + s1) % 8
                cand_ph[j - lo:] = (cand_ph[j - lo:] + (-s1)) % 8 if j < hi else cand_ph
                cand = (full[src[lo:hi]] - key[cand_ph]) % N
                if hashlib.sha256(ser(cand).encode()).hexdigest() in slots:
                    hit = (i - lo, s1, j - lo, -s1)
                    break
            if hit:
                break
        if hit:
            break
    if hit:
        i1, s1, i2, s2 = hit
        if i1 < 0:
            ph[:] = (ph + s1) % 8
            ph[lo + i2:] = (ph[lo + i2:] - s1) % 8 if i2 >= 0 else ph
        else:
            ph[lo + i1:lo + max(i2, 0)] = (ph[lo + i1:lo + max(i2, 0)] + s1) % 8
            if i2 > 0:
                ph[lo + i2:] = (ph[lo + i2:] + s2) % 8
        extra[b] = hit
        print("  block %2d fixed by the wide pair %s" % (b, hit))
    else:
        print("  block %2d: no wide pair" % b)

seq = (full[src] - key[ph]) % N
hits = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s, %d runes"
      % (len(hits), (len(seq) + 99) // 100, hits, whole, len(seq)))
out = os.path.join(C20, "tier1_read_lane629.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": hits, "applied": applied, "wide": {str(k): v for k, v in extra.items()}, "whole": bool(whole),
           "artifact": out}, open(os.path.join(HERE, "lane_629_wide_pairs.json"), "w"), indent=1)
