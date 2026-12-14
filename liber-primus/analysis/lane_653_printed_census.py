"""Census of the printed layer inside each plaintext block: interrupters, printed doublets, and their exact positions.

Blocks 2, 4 and 18 survive every substitution, rotation and phase profile, so the difference must lie in the printed layer
rather than in values.  This maps every printed interrupter and every printed doublet onto the plaintext grid, so it is
visible which blocks contain them and where.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

C20 = os.path.join(HERE, "c20")
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
NULLS = [77, 84, 306, 325, 977, 1169, 1700]
nullset = set(NULLS)


def to_plain(p):
    return p - sum(1 for q in NULLS if q < p)


print("printed %d runes" % len(full))
print("\ninterrupters (value 0):")
rows = []
for p in np.flatnonzero(full == 0):
    p = int(p)
    rows.append((p, to_plain(p), p in nullset))
for p, q, isnull in rows:
    print("  printed %4d -> plaintext %4d block %2d offset %3d %s"
          % (p, q, q // 100, q % 100, "NULL" if isnull else ""))
print("  total %d" % len(rows))

print("\nprinted doublets (equal adjacent printed runes):")
for p in range(len(full) - 1):
    if full[p] == full[p + 1]:
        q = to_plain(p)
        print("  printed %4d..%4d value %2d (%s) -> plaintext %4d block %2d offset %3d"
              % (p, p + 1, int(full[p]), gp.IDX_TO_RUNE[int(full[p])], q, q // 100, q % 100))

print("\nper-block census (plaintext grid):")
seq = np.asarray([gp.RUNE_TO_IDX[ch] for ch in open(os.path.join(C20, "tier1_read_lane652.txt"),
                                                    encoding="utf-8").read().strip() if ch in gp.RUNE_TO_IDX],
                 dtype=np.int64)
hits = [0, 1, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
print("  blk  hit  Fs  printed-doublets  our-doublets  nulls")
for b in range((len(seq) + 99) // 100):
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    fs = sum(1 for p, q, nl in rows if q // 100 == b and lo <= q < hi and not nl)
    pd = sum(1 for p in range(len(full) - 1) if full[p] == full[p + 1] and lo <= to_plain(p) < hi)
    od = int((seq[lo:hi - 1] == seq[lo + 1:hi]).sum())
    nl = sum(1 for q in NULLS if lo <= to_plain(q) < hi)
    print("  %3d  %3s  %2d  %16d  %12d  %5d" % (b, "Y" if b in hits else "-", fs, pd, od, nl))
