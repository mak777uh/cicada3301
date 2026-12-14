"""Local interrupter transpositions: one F re-read as a rune, another as a null, inside the same block.

The phase search reached 96-98 of 100 book agreement inside the failing blocks without hashing, which says the phase is
nearly right and the residual is a different kind of error: an *interrupter* pair.  One printed F that the model nulled
(dropping a real plaintext rune) plus one it kept (a spurious plaintext rune) leaves the plaintext length unchanged - so the
blocks after it stay correct - while shifting the runes between the two positions inside the block.  That is invisible to
every phase-based repair, and it is exactly the shape of a block that "almost" matches.

So: for each failing block, take the printed F runes whose plaintext index falls inside it, and try every transposition -
one flipped to null, another to a real rune - rebuilding the plaintext and hashing all 19 blocks each time.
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
_a, phi, kind0 = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
kind0 = list(kind0)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def build(kinds, repairs):
    keep = np.asarray([k != "F" for k in kinds])
    src = np.flatnonzero(keep)
    ph = phi[keep].copy()
    for b, fx in repairs.items():
        if not fx:
            continue
        (i1, s1), (i2, _s2) = fx
        lo = int(b) * 100
        if lo + i2 > len(ph):
            continue
        ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
    return src, ph, (full[src] - key[ph % 8]) % N


def hits_of(seq):
    return [b // 100 for b in range(0, len(seq), 100)
            if hashlib.sha256(ser(seq[b:b + 100]).encode()).hexdigest() in slots]


repairs = json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"]
src, ph, seq = build(kind0, repairs)
base = hits_of(seq)
nb = (len(seq) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start: %d of %d blocks, failing %s" % (len(base), nb, bad))

f_printed = np.flatnonzero(full == F)
plain_index = {int(p): int(np.searchsorted(src, p)) for p in f_printed}
print("printed F runes: %d, of which nulled: %d"
      % (len(f_printed), sum(1 for k in kind0 if k == "F")))

best = (len(base), None, None)
for b in bad:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    inside = [int(p) for p in f_printed if lo <= plain_index[int(p)] < hi]
    print("  block %2d: %d printed F runes inside" % (b, len(inside)))
    for p1, p2 in itertools.permutations(inside, 2):
        kinds = list(kind0)
        # p1 becomes a null, p2 becomes a real rune
        kinds[p1] = "F"
        kinds[p2] = "turn" if kinds[p2] == "F" else "turn"
        s2, _ph2, seq2 = build(kinds, repairs)
        h = hits_of(seq2)
        if len(h) > best[0]:
            best = (len(h), (p1, p2), h)
            print("    transposition (%d -> null, %d -> rune): %d blocks %s" % (p1, p2, len(h), h))

print("\nbest transposition: %s blocks %s" % (best[0], best[2]))
json.dump({"base": base, "best_blocks": best[0], "best": best[1], "hits": best[2]},
          open(os.path.join(HERE, "lane_636_transpose.json"), "w"), indent=1)
print("wrote lane_636_transpose.json")
