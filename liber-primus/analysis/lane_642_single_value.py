"""Single-rune value errors: the class every earlier search could not express.

All the repairs so far assume the *phase path* is what is wrong inside a block.  But a plaintext rune can also be wrong
while the phase is right - if one ciphertext rune is not the rune the encoder used (a transcription slip, or an interrupter
that was read as a rune and produced a lone wrong value).  Then exactly one rune of the block is wrong and the path is fine,
which is why a path search never sees it.

That class is small enough to enumerate exhaustively: for each of the 100 positions in a failing block, try all 29 rune
values, rebuild the checker's serialization and hash.  2 900 candidates per block, no heuristic in the loop.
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
cipher = full[src]
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base = hits_of(seq)
nb = (len(seq) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d, failing %s" % (len(base), nb, bad))

fixed = {}
for b in bad:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    block = seq[lo:hi]
    base_s = ser(block)
    found = None
    for i in range(len(block)):
        head, tail = base_s[:2 * i], base_s[2 * i + 2:]
        for v in range(N):
            if v == int(block[i]):
                continue
            if hashlib.sha256((head + "%02d" % v + tail).encode()).hexdigest() in slots:
                found = (i, int(block[i]), v)
                break
        if found:
            break
    if found:
        i, old, new = found
        seq[lo + i] = new
        fixed[b] = [int(i), old, new]
        print("  block %2d FIXED: rune %d %d -> %d" % (b, i, old, new))
    else:
        print("  block %2d: no single-rune value fixes it (2900 tried)" % b)

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane642.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane642_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": fixed, "whole": bool(whole), "artifact": out},
          open(os.path.join(HERE, "lane_642_single_value.json"), "w"), indent=1)
print("wrote lane_642_single_value.json")
