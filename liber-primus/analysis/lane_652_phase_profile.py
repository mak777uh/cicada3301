"""A block that resists substitutions may be right in values and wrong in phase: test every two-jump phase profile.

The blocks that did open needed canceling +/-1 key-step excursions, so the surviving mechanism is a local shift of the key
phase.  That shift changes the plaintext of every rune it covers, which is why no substitution finds it.  This rebuilds the
phase path, then hashes every profile that is constant except at two positions, offsets -3..+3, ending either back at zero
(self-canceling, the family already seen) or at a nonzero offset.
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
cipher = full[keep]
ph = phi[keep].copy()
fixes = json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"]
for b, fx in fixes.items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
# the block 9 repair found by the book-guided sweep
BLOCK9 = {12: 24, 46: 6}
seq = (cipher - key[ph]) % N
for t, v in BLOCK9.items():
    seq[900 + t] = v
print("reading %d, phase path rebuilt" % len(seq))


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100])) in slots]


base = hits_of(seq)
nb = (len(seq) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d blocks, failing %s" % (len(base), nb, bad))
out = {"hits": base, "profiles": {}}

OFFS = [d for d in range(-3, 4) if d != 0]
for b in bad:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    L = hi - lo
    vals = seq[lo:hi].astype(np.int64)
    c = cipher[lo:hi].astype(np.int64)
    p0 = ph[lo:hi].astype(np.int64)
    s0 = ser(vals)
    # plaintext under a constant offset d
    pt = {d: ser((c - key[(p0 + d) % 8]) % N) for d in range(-3, 4)}
    hit, tried = None, 0
    for j1 in range(0, L):
        left = s0[:2 * j1]
        for d1 in OFFS:
            mid_head = pt[d1][2 * j1:]
            for j2 in range(j1, L + 1):
                for d2 in range(-3, 4):
                    if j2 == L and d2 != 0:
                        continue
                    tried += 1
                    mid = mid_head[:2 * (j2 - j1)]
                    cand = left + mid + (pt[d2][2 * j2:] if j2 < L else "")
                    if h(cand) in slots:
                        hit = (j1, d1, j2, d2)
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            break
    print("block %2d: two-jump phase profile %s (%d hashes)" % (b, hit, tried))
    out["profiles"][str(b)] = {"hit": str(hit), "tried": tried}
    if hit is not None:
        j1, d1, j2, d2 = hit
        vals[:j1] = (c[:j1] - key[(p0[:j1]) % 8]) % N
        vals[j1:] = (c[j1:] - key[(p0[j1:] + d1) % 8]) % N
        vals[j2:] = (c[j2:] - key[(p0[j2:] + d2) % 8]) % N
        seq[lo:hi] = vals

final = hits_of(seq)
whole = h(ser(seq)) == com["plaintext_sha256"]
print("\nfinal %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
open(os.path.join(C20, "tier1_read_lane652.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
json.dump(out, open(os.path.join(HERE, "lane_652_phase_profile.json"), "w"), indent=1)
print("wrote lane_652_phase_profile.json and tier1_read_lane652.txt")
