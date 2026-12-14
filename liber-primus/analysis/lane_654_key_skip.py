"""The repair is a one-position key skip: at some positions the generator used the next key value and carried on.

Both repairs that opened block 9 differ from the reading by exactly one step of the key cycle (offset 12 needs -6, which is
-(k[5]-k[4]); offset 46 needs +12, which is -(k[0]-k[7])).  A single-position skip leaves the phase untouched, so it is
self-correcting: the plaintext differs at that position only.  That makes the search deterministic - per position there are
two alternatives, not twenty-eight - so subsets of up to five positions can be hashed.

The search first reproduces the known block-9 repair as a control, then sweeps blocks 2, 4 and 18.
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
fixes = json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"]
for b, fx in fixes.items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N
print("reading %d, key %s" % (len(seq), list(map(int, key))))


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def h(b):
    return hashlib.sha256(bytes(b)).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100]).encode()) in slots]


base = hits_of(seq)
nb = (len(seq) + 99) // 100
print("start %d of %d blocks %s" % (len(base), nb, base))
out = {"hits": base, "finds": {}}


def series(b):
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    c = cipher[lo:hi].astype(np.int64)
    p0 = ph[lo:hi].astype(np.int64)
    return {d: (c - key[(p0 + d) % 8]) % N for d in (-2, -1, 0, 1, 2)}


def sweep(b, kmax=4, signs=((1,), (-1,))):
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    L = hi - lo
    sr = series(b)
    s0 = ser(sr[0]).encode()
    decided = {}
    for k in range(1, kmax + 1):
        signlist = signs if k <= 3 else ((1,),)
        tried = 0
        for combo in itertools.combinations(range(L), k):
            for sign in signlist:
                ba = bytearray(s0)
                for i in combo:
                    ba[2 * i:2 * i + 2] = b"%02d" % sr[sign[0]][i]
                tried += 1
                if h(ba) in slots:
                    return combo, sign, tried
        print("    block %2d k=%d (%s): %d hashes, no hit" % (b, k, ",".join(str(s) for s in signlist), tried))
        decided[k] = tried
    return None, None, sum(decided.values())


# control: block 9 must be found as a two-position skip
cb, cs, ct = sweep(9, kmax=3)
print("control block 9: %s signs %s after %d hashes" % (cb, cs, ct))
out["control"] = {"combo": str(cb), "signs": str(cs)}

for b in (2, 4, 18):
    combo, sign, tried = sweep(b, kmax=4)
    print("block %2d: %s signs %s (%d hashes)" % (b, combo, sign, tried))
    out["finds"][str(b)] = {"combo": str(combo), "signs": str(sign), "tried": tried}
    if combo is not None:
        lo = b * 100
        sr = series(b)
        for i in combo:
            seq[lo + i] = sr[sign[0]][i]

final = hits_of(seq)
whole = h(ser(seq).encode()) == com["plaintext_sha256"]
print("\nfinal %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
open(os.path.join(C20, "tier1_read_lane654.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
json.dump(out, open(os.path.join(HERE, "lane_654_key_skip.json"), "w"), indent=1)
print("wrote lane_654_key_skip.json and tier1_read_lane654.txt")
