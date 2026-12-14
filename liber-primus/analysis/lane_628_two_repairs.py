"""Two repairs at once: a pair of phase shifts inside a bad block, or one interrupter decided differently.

A single misplaced skip does not fix any of the eight bad blocks, so the errors are either two shifts close together or an
interrupter that was read the wrong way.  Both are enumerable, and both are checked the only way that counts - against the
committed block hashes:

  * two shifts (and {-1,+1} each) at positions i < j inside the block: 100*99/2 * 4 variants per block, each hashed;
  * every printed F rune in turn re-read as a real rune (the model now nulls seven of them, so six of our seventy-nine
    earlier deletions are back; the other seventy-two are the candidates for the opposite mistake).

Whichever variant makes a block hash is, by construction, the correct reading of that block.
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
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
seq = ((full - key[phi]) % N)[keep]
ph = phi[keep]


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base = hits_of(seq)
nb = (len(seq) + 99) // 100
missing = [b for b in range(nb) if b not in base]
print("start: %d of %d blocks, missing %s" % (len(base), nb, missing))

found = {}
for b in missing:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    target_hashes = set()
    hit = None
    for (i, s), (j, t) in itertools.combinations_with_replacement(
            [(i, s) for i in range(lo, hi) for s in (1, -1)], 2):
        if j < i:
            continue
        cand_ph = ph[lo:hi].copy()
        cand_ph[i - lo:] = (cand_ph[i - lo:] + s) % 8
        if j > i:
            cand_ph[j - lo:] = (cand_ph[j - lo:] + t) % 8
        cand = (full[src[lo:hi]] - key[cand_ph]) % N
        if hashlib.sha256(ser(cand).encode()).hexdigest() in slots:
            hit = ((i - lo, s), (j - lo, t))
            break
    found[b] = hit
    print("  block %2d: %s" % (b, "pair fix %s" % (hit,) if hit else "no pair fix"))

# interrupter re-reads: flip each printed F decision and see how the block count moves
all_blocks = []
flips = []
for p in np.flatnonzero(full == F):
    kinds = list(kind)
    j = int(p)
    kinds[j] = "turn" if kinds[j] == "F" else "F"
    k2 = np.asarray([k != "F" for k in kinds])
    s2 = ((full - key[phi]) % N)[k2]
    h = hits_of(s2)
    flips.append((int(p), kinds[j], len(h), h))
    all_blocks.append((len(h), int(p), h))
all_blocks.sort(reverse=True)
print("\nbest single-interrupter flip: %s" % (all_blocks[0],))
print("next three: %s" % (all_blocks[1:4],))

json.dump({"base": base, "missing": missing, "pair_fixes": {str(k): v for k, v in found.items()},
           "best_flip": all_blocks[0], "top_flips": all_blocks[:6]},
          open(os.path.join(HERE, "lane_628_two_repairs.json"), "w"), indent=1)
print("wrote lane_628_two_repairs.json")
