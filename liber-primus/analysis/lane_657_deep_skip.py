"""Push the validated key-skip model past four: five and six skips, and mixed signs at four.

The control proved that a repair is one position using the neighbouring key value, so a block is a subset of positions and
nothing else.  Four skips are already excluded; five is 75 million subsets per hundred-rune block and six is 27-32 million
for the short tail, which a few minutes of hashing covers.  Mixed signs at four are covered here too, since the earlier
sweep used the plus sign alone past three.
"""
import hashlib
import itertools
import json
import os
import sys
import time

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
REC = os.path.join(HERE, "lane_657_deep_skip.json")

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
cipher = full[keep]
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N
n = len(seq)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def h(b):
    return hashlib.sha256(bytes(b)).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100]).encode()) in slots]


base = hits_of(seq)
nb = (n + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d blocks, failing %s" % (len(base), nb, bad), flush=True)
out = {"hits": base, "sweeps": []}


def series(b):
    lo, hi = b * 100, min(n, b * 100 + 100)
    c = cipher[lo:hi].astype(np.int64)
    p0 = ph[lo:hi].astype(np.int64)
    return {d: (c - key[(p0 + d) % 8]) % N for d in (-1, 0, 1)}


def run(blk, k, signs):
    lo, hi = blk * 100, min(n, blk * 100 + 100)
    L = hi - lo
    sr = series(blk)
    s0 = ser(sr[0]).encode()
    alts = {s: [b"%02d" % sr[s[0]][i] for i in range(L)] for s in signs}
    t0 = time.time()
    tried = 0
    hit = None
    pos = itertools.combinations(range(L), k)
    for combo in pos:
        for sign in signs:
            sg = alts[sign]
            ba = bytearray(s0)
            for i in combo:
                ba[2 * i:2 * i + 2] = sg[i]
            tried += 1
            if h(ba) in slots:
                hit = (combo, sign)
                break
        if hit:
            break
    dt = time.time() - t0
    rec = {"block": blk, "k": k, "signs": [list(s) for s in signs], "tried": tried, "seconds": round(dt, 1),
           "hit": str(hit) if hit else None}
    out["sweeps"].append(rec)
    json.dump(out, open(REC, "w"), indent=1)
    print("block %2d k=%d signs %s: %d hashes in %.0f s -> %s"
          % (blk, k, signs, tried, dt, hit), flush=True)
    if hit:
        for i, s in zip(hit[0], hit[1]):
            seq[lo + i] = sr[s][i]
    return hit


PLUS = ((1,),)
MINUS = ((-1,))
BOTH4 = [c for c in itertools.product((1, -1), repeat=4)]
for blk in bad:
    L = min(n, blk * 100 + 100) - blk * 100
    run(blk, 4, BOTH4)
    if L >= 5:
        run(blk, 5, PLUS + MINUS)
    if 6 <= L <= 85:
        run(blk, 6, PLUS + MINUS)
    print("-- block %d done --" % blk, flush=True)

final = hits_of(seq)
whole = h(ser(seq).encode()) == com["plaintext_sha256"]
print("\nfinal %d of %d blocks %s, whole %s" % (len(final), nb, final, whole), flush=True)
open(os.path.join(C20, "tier1_read_lane657.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
out["final"] = {"hits": final, "whole": bool(whole)}
json.dump(out, open(REC, "w"), indent=1)
print("wrote lane_657_deep_skip.json", flush=True)
