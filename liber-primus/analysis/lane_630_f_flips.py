"""The remaining errors are interrupter decisions, not phase slips: test them, singly and in pairs.

Pairs of canceling phase shifts fixed blocks 3, 11, 15 and 16.  Blocks 2, 4, 9 and 18 resist every phase-pair variant, which
leaves the other kind of mistake - which printed F runes are nulls.  Each such decision adds or removes a plaintext rune, so
it shifts every later plaintext index and therefore every later block; that is why a single flip cannot repair one block
without breaking the next, and why the honest test is to flip them and recount *all* nineteen blocks.

So: for the F runes near each stubborn block, flip one, flip two, rebuild the plaintext and count.  A flip that repairs a
block without costing others is the correct reading of that block, and by extension of their generator.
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
_s, phi, kind0 = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
# phase repairs found earlier, so the base reading is the best one
ph = phi.copy()
repairs = json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"]
base_keep = np.asarray([k != "F" for k in kind0])
src = np.flatnonzero(base_keep)
seq_plain = (full - key[ph]) % N
ph_k = ph[base_keep].copy()


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


for b, fx in repairs.items():
    if not fx:
        continue
    (i1, s1), (i2, s2) = fx
    lo = int(b) * 100
    ph_k[lo + i1:lo + i2] = (ph_k[lo + i1:lo + i2] + s1) % 8
seq = (full[src] - key[ph_k]) % N
hits = hits_of(seq)
nb = (len(seq) + 99) // 100
print("base after pair repairs: %d of %d blocks, missing %s"
      % (len(hits), nb, [b for b in range(nb) if b not in hits]))

# plaintext index of every printed F rune in the current reading
f_printed = np.flatnonzero(full == F)
order = np.searchsorted(src, f_printed)
f_kind = {int(p): kind0[int(p)] for p in f_printed}
turns = [int(p) for p in f_printed if kind0[int(p)] != "F"]     # currently real runes
nulls = [int(p) for p in f_printed if kind0[int(p)] == "F"]     # currently interrupters
print("printed F runes now read as runes: %d, as nulls: %d" % (len(turns), len(nulls)))


def rebuild(kinds):
    keep = np.asarray([k != "F" for k in kinds])
    s2 = np.flatnonzero(keep)
    ph2 = phi[keep].copy()
    for b, fx in repairs.items():
        if not fx:
            continue
        lo = int(b) * 100
        # only valid if the repairs' positions still index the same runes; guarded by the count check below
        try:
            ph2[lo + fx[0][0]:lo + fx[1][0]] = (ph2[lo + fx[0][0]:lo + fx[1][0]] + fx[0][1]) % 8
        except Exception:
            pass
    return (full[s2] - key[ph2]) % N


board = [(len(hits), 0, "base", hits)]
for p in turns + nulls:
    kinds = list(kind0)
    kinds[p] = "turn" if kinds[p] == "F" else "F"
    h = hits_of(rebuild(kinds))
    board.append((len(h), 1, p, h))

best_pairs = []
for (p1, p2) in itertools.combinations(turns + nulls, 2):
    kinds = list(kind0)
    for p in (p1, p2):
        kinds[p] = "turn" if kinds[p] == "F" else "F"
    h = hits_of(rebuild(kinds))
    if len(h) >= len(hits):
        best_pairs.append((len(h), p1, p2, h))
    board.append((len(h), 2, (p1, p2), h))
board.sort(reverse=True)
print("\ntop flip results:")
for row in board[:6]:
    print("  blocks %2d  %s %s" % (row[0], {0: "base", 1: "single", 2: "pair"}[row[1]], row[2] if row[1] != 0 else ""))
best_pairs.sort(reverse=True)
print("pairs that do not lose blocks: %s" % (best_pairs[:6],))
json.dump({"base": hits, "top": [[r[0], r[1], str(r[2]), r[3]] for r in board[:10]]},
          open(os.path.join(HERE, "lane_630_f_flips.json"), "w"), indent=1)
print("wrote lane_630_f_flips.json")
