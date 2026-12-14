"""Fix the eight blocks that still miss, one phase shift at a time, using the block hash as the oracle.

Eleven of nineteen committed blocks already match, which pins three things: the key (eight runes), the interrupter
convention (only 7 of the 79 printed F runes are nulls) and the phase path up to the start of the first bad block.  A block
is a hard oracle - either its 100 runes hash to a committed value or they do not - so the remaining errors can be searched
for exactly, without any language model in the loop:

    for each position i inside a bad block, for each phase shift s in +-1, +-2:
        rebuild the runes from i to the end of that block with the phase shifted by s, hash the block

A wrong skip decision is exactly such a shift: it leaves the correspondence between ciphertext and plaintext untouched and
moves every key index after it by one.  So if the error in a block is a single mis-placed skip, this finds it, and the block
stops being bad.  Then the same is repeated with two shifts, for blocks whose error is a pair.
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
from lp import score as _score  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
Q = _score.default()
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)

_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
plain = (full - key[phi]) % N
keep = np.asarray([k != "F" for k in kind])
# the ciphertext index that produced each plaintext rune, so a phase edit can be applied in plaintext space
src = np.flatnonzero(keep)
seq = plain[keep]
ph = phi[keep]


def ser(idx):
    return "".join("%02d" % int(v) for v in idx)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base_hits = hits_of(seq)
nblocks = (len(seq) + 99) // 100
missing = [b for b in range(nblocks) if b not in base_hits]
print("start: %d of %d blocks, missing %s" % (len(base_hits), nblocks, missing))

current = seq.copy()
current_ph = ph.copy()
fixed = {}
for b in missing:
    lo, hi = b * 100, min(len(current), b * 100 + 100)
    found = None
    for i in range(lo, hi):
        for s in (1, -1, 2, -2):
            cand = current.copy()
            cand[i:hi] = (full[src[i:hi]] - key[(current_ph[i:hi] + s) % 8]) % N
            h = hashlib.sha256(ser(cand[lo:hi]).encode()).hexdigest()
            if h in slots:
                found = (i, s)
                current_ph[i:] = (current_ph[i:] + s) % 8
                current[i:] = (full[src[i:]] - key[current_ph[i:]]) % N
                break
        if found:
            break
    if found:
        fixed[b] = found
        print("  block %2d fixed by a %+d phase shift at plaintext position %d" % (b, found[1], found[0]))
    else:
        print("  block %2d: no single-shift fix" % b)

hits = hits_of(current)
print("\nafter single-shift repair: %d of %d blocks %s (fixed %s)"
      % (len(hits), nblocks, hits, sorted(fixed)))
whole = hashlib.sha256(ser(current).encode()).hexdigest() == com["plaintext_sha256"]
print("whole plaintext hash: %s" % ("MATCH" if whole else "no"))
out = os.path.join(C20, "tier1_read_lane627.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in current))
print("wrote %s (%d runes)" % (out, len(current)))
json.dump({"blocks": hits, "fixed": fixed, "whole": bool(whole), "artifact": out},
          open(os.path.join(HERE, "lane_627_single_shift.json"), "w"), indent=1)
print("wrote lane_627_single_shift.json")
