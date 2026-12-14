"""The one combination not yet tried: a tail of eighty-one runes with substitutions on top.

The challenge text says the tier-1 construction is a periodic-keyword Vigenere run through a doublet filter, with spliced F
interrupters that do not advance the key, and that the committed plaintext is the survivors if the construction discards
runes.  So an interrupter inside the tail would mean a plaintext rune was discarded there and the committed block is
eighty-one long, not eighty-two.  Lengths of eighty and eighty-one were hashed with phase spans, and eighty-two with
substitutions, but the two together were never swept: that is this file.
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
slots = {bytes.fromhex(x) for x in com["block_hashes_padded"]}
REC = os.path.join(HERE, "lane_688_tail_81_subs.json")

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
for lo_p, hi_p, d in ((202, 205, -1), (206, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

# the two printed interrupters after plaintext 1800, in printed coordinates
tail_f = [p for p in range(1800, len(full)) if full[p] == 0]
print("interrupters after plaintext 1800: %s" % tail_f, flush=True)

variants = {"82": []}
for p in tail_f:
    variants["81@%d" % p] = [p]
if len(tail_f) >= 2:
    variants["80"] = tail_f

out = {"variants": {}}
B = {v: b"%02d" % v for v in range(N)}
for name, drop in variants.items():
    keep2 = keep.copy()
    for p in drop:
        keep2[p] = False
    cip = full[keep2]
    phv = ph[:len(cip)]
    tail = (cip[1800:] - key[phv[1800:] % 8]) % N
    L = len(tail)
    s0 = bytearray("".join("%02d" % int(x) for x in tail).encode())
    CANDS = [[int((cip[1800 + i] - key[(phv[1800 + i] + d) % 8]) % N) for d in range(8)] for i in range(L)]
    print("\n%s: tail %d runes" % (name, L), flush=True)
    hit = None
    tried = 0
    t0 = time.time()
    # singles and pairs with any value
    for i in range(L):
        for v in range(N):
            if v == int(tail[i]):
                continue
            ba = bytearray(s0)
            ba[2 * i:2 * i + 2] = B[v]
            tried += 1
            if hashlib.sha256(bytes(ba)).digest() in slots:
                hit = ("single", i, v)
                break
        if hit:
            break
    if hit is None:
        for i, j in itertools.combinations(range(L), 2):
            for v1 in range(N):
                if v1 == int(tail[i]):
                    continue
                ba = bytearray(s0)
                ba[2 * i:2 * i + 2] = B[v1]
                for v2 in range(N):
                    if v2 == int(tail[j]):
                        continue
                    ba[2 * j:2 * j + 2] = B[v2]
                    tried += 1
                    if hashlib.sha256(bytes(ba)).digest() in slots:
                        hit = ("pair", i, j, v1, v2)
                        break
                if hit:
                    break
            if hit:
                break
    print("  singles+pairs: %s (%d hashes, %.0f s)" % (hit, tried, time.time() - t0), flush=True)
    if hit is None:
        t1 = time.time()
        for i, j, k in itertools.combinations(range(L), 3):
            for v1 in CANDS[i]:
                if v1 == int(tail[i]):
                    continue
                ba = bytearray(s0)
                ba[2 * i:2 * i + 2] = B[v1]
                for v2 in CANDS[j]:
                    if v2 == int(tail[j]):
                        continue
                    ba[2 * j:2 * j + 2] = B[v2]
                    for v3 in CANDS[k]:
                        if v3 == int(tail[k]):
                            continue
                        ba[2 * k:2 * k + 2] = B[v3]
                        tried += 1
                        if hashlib.sha256(bytes(ba)).digest() in slots:
                            hit = ("keytriple", i, j, k, v1, v2, v3)
                            break
                    if hit:
                        break
                if hit:
                    break
            if hit:
                break
        print("  key-value triples: %s (%d total hashes, %.0f s)" % (hit, tried, time.time() - t1), flush=True)
    out["variants"][name] = {"len": L, "hit": str(hit), "tried": tried}
    json.dump(out, open(REC, "w"), indent=1)
print("\nwrote lane_688_tail_81_subs.json")
