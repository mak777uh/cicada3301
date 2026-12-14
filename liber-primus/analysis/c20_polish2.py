"""Fix the polish: decide the quadgram orientation on the text itself, then repair single runes and hash.

Lane 595's polish rewrote 1 807 of 1 810 positions, which is not a text being repaired but an index being read backwards.
Two orientations are possible for a four-rune window and the map has met this before (lane 519b's comment on pscreen's
index): the ambiguous part is which end of the window goes in the N^3 slot. Rather than reason about it, score a string
already known to be English under both and keep the one that reads better.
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
OUT = os.path.join(HERE, "lane_596_c20_polish2.json")

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
tiers = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(tiers["block_hashes_padded"])
whole_target = tiers["plaintext_sha256"]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]


def ser(a):
    return "".join("%02d" % int(v) for v in a)


def check(a):
    a = np.asarray(a, dtype=np.int64)
    h = hashlib.sha256(ser(a).encode()).hexdigest()
    blocks = [hashlib.sha256(ser(a[i:i + 100]).encode()).hexdigest() for i in range(0, len(a), 100)]
    return h == whole_target, sum(b in slots for b in blocks), len(blocks)


def score_orient(x, orient):
    """mean quadgram log-probability of a rune string under one window orientation"""
    x = np.asarray(x, dtype=np.int64)
    tot = 0.0
    for i in range(3, len(x)):
        a, b, c2, d4 = int(x[i - 3]), int(x[i - 2]), int(x[i - 1]), int(x[i])
        idx = (a * N ** 3 + b * N ** 2 + c2 * N + d4) if orient == "abc" else (d4 * N ** 3 + c2 * N ** 2 + b * N + a)
        tot += float(QLOG[idx])
    return tot / max(1, len(x) - 3)


cell = max(d["cells"].items(), key=lambda kv: kv[1]["per_window"])
L = d["cells"][cell[0]]["length"]
kb = np.asarray(d["cells"][cell[0]]["key"], dtype=np.int64)
_v, phi, _k = decode_align(core, kb, QLOG)
phi = np.asarray(phi, dtype=np.int64)
rec = (core - kb[phi % L]) % N
print("cell %s L=%d per window %.4f" % (cell[0], L, cell[1]["per_window"]))
for o in ("abc", "newest_first"):
    print("  orientation %-13s mean quadgram %.4f" % (o, score_orient(rec, o)))
orient = max(("abc", "newest_first"), key=lambda o: score_orient(rec, o))
print("using orientation", orient)


def quad(x, i):
    a, b, c2, d4 = int(x[i - 3]), int(x[i - 2]), int(x[i - 1]), int(x[i])
    idx = (a * N ** 3 + b * N ** 2 + c2 * N + d4) if orient == "abc" else (d4 * N ** 3 + c2 * N ** 2 + b * N + a)
    return float(QLOG[idx])


best = {"blocks": -1}
x = np.asarray(rec, dtype=np.int64).copy()
for p in range(6):
    changed = 0
    for i in range(3, len(x)):
        keep, bv = int(x[i]), quad(x, i)
        for v in range(N):
            if v == x[i]:
                continue
            x[i] = v
            s = quad(x, i)
            if s > bv:
                keep, bv = v, s
        if int(x[i]) != keep:
            changed += 1
        x[i] = keep
    whole, nb, nblk = check(x)
    print("pass %d: %d changed, blocks %d/%d, whole %s" % (p + 1, changed, nb, nblk, whole), flush=True)
    best = dict(blocks=int(nb), of=int(nblk), whole=bool(whole), pass_no=p + 1)
    if whole:
        out = dict(best=best, plaintext=[int(v) for v in x])
        json.dump(out, open(OUT, "w"), indent=2)
        print("FULL MATCH")
        break
    if not changed:
        break
json.dump({"best": best}, open(OUT, "w"), indent=2, sort_keys=True)
print("best:", best)
