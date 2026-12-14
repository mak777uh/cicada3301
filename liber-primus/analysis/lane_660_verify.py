"""Independent check: rebuild the whole reading from the printed text and hash all nineteen blocks.

This does not read the sweep's in-memory state.  It rebuilds the plaintext from analysis/c20/tier1.txt with the interrupter
decisions, the phase path, the four recorded pair repairs, the two block-9 key skips and the two excursions just found, then
prints every block hash and the count.  If the excursions are real, nineteen blocks minus the tail match.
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

# recorded pair repairs (canceling excursions found earlier)
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8

EXCURSIONS = [(0, 200 + 2, 200 + 5, -1), (0, 200 + 6, 200 + 8, -1),
              (0, 400 + 28, 400 + 29, 1), (0, 400 + 61, 400 + 65, 1)]
for _b, lo_p, hi_p, d in EXCURSIONS:
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

seq = (cipher - key[ph]) % N
# the two block-9 key skips are single-position key steps, applied after the phase is fixed
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N


def ser(v):
    return "".join("%02d" % int(x) for x in v)


n = len(seq)
nb = (n + 99) // 100
hit, miss = [], []
for b in range(nb):
    body = ser(seq[b * 100:min(n, b * 100 + 100)])
    if b == nb - 1 and len(body) < 200:
        body = body + "00" * (100 - len(seq[b * 100:]))
    if hashlib.sha256(body.encode()).hexdigest() in slots:
        hit.append(b)
    else:
        miss.append(b)
print("blocks matched %d of %d: %s" % (len(hit), nb, hit))
print("blocks missing %s" % miss)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("whole-text hash %s" % whole)
open(os.path.join(C20, "tier1_read_lane660.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane660_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote tier1_read_lane660.txt (+ latin)")
for b in hit:
    lo = b * 100
    print("  %2d: %s" % (b, "".join(gp.IDX_TO_TRANS[int(v)] for v in seq[lo:lo + 100])))
json.dump({"hits": hit, "missing": miss, "whole": bool(whole)},
          open(os.path.join(HERE, "lane_660_verify.json"), "w"), indent=1)
