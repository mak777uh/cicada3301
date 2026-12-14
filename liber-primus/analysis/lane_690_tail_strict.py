"""Strict-filter inversion of the tail alone, started from the state our eighteen verified blocks leave behind.

The filter is _strict() from challenges/c11_alt_constructions.py: for each plaintext rune, key symbols are spent until the
cipher symbol differs from the previous one.  Inverting it over the whole tier with our key gives no matching block, which
says our key is a good description of a different phase model rather than the generator's key.  But the first eighteen blocks
are certain, so the filter's state - key index and previous cipher rune - is known at plaintext 1800.  From there the tail is
a short walk with at most three moves per rune, and the block hash is the judge.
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

sys.setrecursionlimit(20000)
N = 29
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = {bytes.fromhex(x) for x in com["block_hashes_padded"]}
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
K = [int(x) for x in key]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
for lo_p, hi_p, d in ((202, 205, -1), (206, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8
cipher = full[keep]

j0, cp0 = int(ph[1800]) % 8, int(cipher[1799])
print("state at plaintext 1800: key index %d, previous cipher rune %d" % (j0, cp0), flush=True)

# printed positions that remain (the tail is printed[1807:] given seven splices before 1800)
tail_printed = full[1807:]
print("tail printed %d runes" % len(tail_printed), flush=True)

found = []


def walk(i, j, cp, out, dropped):
    if i == len(tail_printed):
        body = "".join("%02d" % int(x) for x in out)
        ok = hashlib.sha256(body.encode()).digest() in slots
        found.append((list(out), dropped, ok))
        return
    v = int(tail_printed[i])
    p = (v - K[j % 8]) % N
    out.append(p)
    walk(i + 1, (j + 1) % 8, v, out, dropped)
    out.pop()
    if cp is not None:
        p2 = (cp - K[j % 8]) % N
        if (p2 + K[(j + 1) % 8]) % N == v:
            out.append(p2)
            walk(i + 1, (j + 2) % 8, v, out, dropped)
            out.pop()
    if v == 0:
        walk(i + 1, j, cp, out, dropped + 1)


walk(0, j0, cp0, [], 0)
print("strict-filter tails: %d, of which hashing: %s" % (len(found), sum(1 for f in found if f[2])), flush=True)
seen = set()
for out, dropped, ok in found:
    t = tuple(out)
    if t in seen:
        continue
    seen.add(t)
    if ok:
        print("HIT: %d runes, %d dropped: %s" % (len(out), dropped,
              "".join(gp.IDX_TO_RUNE[int(x)] for x in out)), flush=True)
print("distinct tails %d" % len(seen), flush=True)
texts = ["".join(gp.IDX_TO_TRANS[int(x)] for x in f[0]) for f in found][:5]
for t in texts:
    print("  candidate: %s" % t, flush=True)
json.dump({"count": len(found), "hits": int(sum(1 for f in found if f[2])), "candidates": texts},
          open(os.path.join(HERE, "lane_690_tail_strict.json"), "w"), indent=1)
print("wrote lane_690_tail_strict.json")
