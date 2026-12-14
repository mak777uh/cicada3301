"""Test the trigger: is every key repair caused by a doublet at that position?

If the generator adjusts the key only when a repeat would appear, then each repair position is predictable from the text:
either the plaintext rune equals its predecessor, or the ciphertext does.  This prints the neighbourhood of every repair we
have ever found - the four recorded pair repairs, the two block-9 skips, and the two excursions that opened blocks 2 and 4 -
with plaintext, ciphertext and the doublet flags on both sides of the repair.  A rule that holds at all eight places is the
generator's rule, and it can then be applied where the phase path is still unknown.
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
import pscreen  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402

N = 29
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
cipher = full[keep]
ph = phi[keep].copy()

repairs = {}
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    repairs.setdefault(int(b), []).append((lo + i1, lo + i2, s1))
repairs.setdefault(2, []).append((202, 208, -1))
repairs.setdefault(4, []).append((428, 429, 1))
repairs.setdefault(4, []).append((461, 465, 1))

# phase path with every repair applied, and the reading that results
ph2 = ph.copy()
for _b, spans in repairs.items():
    for lo_p, hi_p, d in spans:
        ph2[lo_p:hi_p] = (ph2[lo_p:hi_p] + d) % 8
seq = (cipher - key[ph2]) % N
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N

R = gp.IDX_TO_RUNE
print("repair              plaintext around position        doublet p  ciphertext around position      doublet c")
for b in sorted(repairs):
    for lo_p, hi_p, d in repairs[b]:
        for p in range(lo_p, hi_p):
            a, z = max(0, p - 3), min(len(seq), p + 4)
            pt = "".join(R[int(v)] for v in seq[a:z])
            ct = "".join(R[int(v)] for v in cipher[a:z])
            mark = " " * (p - a) + "^"
            pd = "YES" if p > 0 and seq[p] == seq[p - 1] else "no"
            cd = "YES" if p > 0 and cipher[p] == cipher[p - 1] else "no"
            print("b%-2d %4d d=%+d  %s %s  p=%-3s c=%-3s" % (b, p, d, pt, mark, pd, cd))
        print()

print("\nsame test on the whole reading: how many positions have a plaintext doublet, and how many of them is a repair?")
pd_pos = [p for p in range(1, len(seq)) if seq[p] == seq[p - 1]]
print("plaintext doublets %d (%d), repairs %d"
      % (len(pd_pos), pd_pos, sum(hi - lo for spans in repairs.values() for lo, hi, _d in spans)))
cd_pos = [p for p in range(1, len(cipher)) if cipher[p] == cipher[p - 1]]
print("ciphertext doublets %d (%s)" % (len(cd_pos), cd_pos))
json.dump({"plaintext_doublets": pd_pos, "ciphertext_doublets": cd_pos},
          open(os.path.join(HERE, "lane_662_trigger.json"), "w"), indent=1)
print("wrote lane_662_trigger.json")
