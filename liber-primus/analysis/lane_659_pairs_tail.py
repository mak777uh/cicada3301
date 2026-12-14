"""Close the gap: every two-rune value substitution in blocks 4 and 18 was never enumerated.

Only block 2 had its pair space swept (3 880 800 candidates).  Blocks 4 and 18 carry the same class and were left at singles,
so this runs the full pair enumeration for both, plus padding conventions for the short tail that were not tried: every
constant filler value and every ascending pattern.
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


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100])) in slots]


base = hits_of(seq)
nb = (n + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d blocks, failing %s" % (len(base), nb, bad), flush=True)
out = {"hits": base, "pairs": {}, "padding": {}}
ALTV = [b"%02d" % v for v in range(N)]

for blk in (4, 18):
    lo, hi = blk * 100, min(n, blk * 100 + 100)
    L = hi - lo
    s0 = ser(seq[lo:hi]).encode()
    t0 = time.time()
    hit = None
    tried = 0
    for i, j in itertools.combinations(range(L), 2):
        pre = s0[:2 * i]
        mid = s0[2 * i + 2:2 * j]
        suf = s0[2 * j + 2:]
        for v1 in range(N):
            hd = pre + ALTV[v1] + mid
            for v2 in range(N):
                tried += 1
                if h((hd + ALTV[v2] + suf).decode()) in slots:
                    hit = (i, j, v1, v2)
                    break
            if hit:
                break
        if hit:
            break
    print("block %2d pairs: %s (%d hashes, %.0f s)" % (blk, hit, tried, time.time() - t0), flush=True)
    out["pairs"][str(blk)] = {"hit": str(hit), "tried": tried}
    if hit:
        i, j, v1, v2 = hit
        seq[lo + i] = v1
        seq[lo + j] = v2

# padding conventions for the short tail
lo, hi = 1800, n
tail = seq[lo:hi]
body = ser(tail)
pads = {"const%d" % v: "".join("%02d" % v for _ in range(100 - len(tail))) for v in range(N)}
pads["asc"] = "".join("%02d" % (k % N) for k in range(100 - len(tail)))
pads["head"] = ser(seq[:100 - len(tail)])
pads["tailrev"] = ser(seq[::-1][:100 - len(tail)])
hit = None
for nm, pad in pads.items():
    hh = h(body + pad)
    out["padding"][nm] = hh[:16]
    if hh in slots:
        hit = nm
        print("TAIL MATCH with padding %s" % nm, flush=True)
print("padding conventions %d tested, match %s" % (len(pads), hit), flush=True)

final = hits_of(seq)
whole = h(ser(seq)) == com["plaintext_sha256"]
print("\nfinal %d of %d blocks %s, whole %s" % (len(final), nb, final, whole), flush=True)
out["final"] = {"hits": final, "whole": bool(whole)}
json.dump(out, open(os.path.join(HERE, "lane_659_pairs_tail.json"), "w"), indent=1)
print("wrote lane_659_pairs_tail.json", flush=True)
