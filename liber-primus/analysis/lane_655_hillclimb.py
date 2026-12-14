"""Locate the remaining repairs by language model instead of enumeration.

The mechanism is settled: a repair changes one position's plaintext to whatever the next (or previous) key value gives, and
nothing else.  So each position has three candidates and the truth is English.  Enumeration already covers up to four such
changes; past that it is a language problem.  This hill-climbs each failing block under the quadgram mixture, with the
neighbouring runes as context, and hashes the result plus its whole single-position neighbourhood.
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
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N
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
print("start %d of %d blocks, failing %s" % (len(base), nb, bad))


def score_at(s, i):
    if i < 3:
        return 0.0
    a, b, c, d = (int(s[i - 3]), int(s[i - 2]), int(s[i - 1]), int(s[i]))
    return float(QLOG[a * N ** 3 + b * N ** 2 + c * N + d])


def block_score(s, a, b):
    return sum(score_at(s, i) for i in range(max(a, 3), b))


out = {"hits": base, "blocks": {}}
for blk in bad:
    lo, hi = blk * 100, min(n, blk * 100 + 100)
    cur = seq.copy()
    best = block_score(cur, lo, hi)
    for it in range(30):
        changed = 0
        for i in range(lo, hi):
            base_val = int(cur[i])
            p = int(ph[i])
            alts = [int(cipher[i] - key[(p + d) % 8]) % N for d in (1, -1, 2, -2)]
            keep_val, keep_sc = base_val, best
            for v in alts:
                if v == base_val:
                    continue
                trial = cur.copy()
                trial[i] = v
                sc = block_score(trial, lo, hi)
                if sc > keep_sc + 1e-9:
                    keep_val, keep_sc, seq[i] = v, sc, v
                    cur[i] = v
                    changed += 1
            best = block_score(cur, lo, hi)
        if not changed:
            break
    s = ser(seq[lo:hi]).encode()
    hit = h(s) in slots
    print("block %2d: hill-climb score %.1f, hit %s" % (blk, best, hit))
    if not hit:
        tried = 0
        found = None
        for i in range(hi - lo):
            p = int(ph[lo + i])
            for d in (1, -1, 2, -2):
                v = int(cipher[lo + i] - key[(p + d) % 8]) % N
                if v == int(seq[lo + i]):
                    continue
                ba = bytearray(s)
                ba[2 * i:2 * i + 2] = b"%02d" % v
                tried += 1
                if h(ba) in slots:
                    found = (i, d)
                    break
            if found:
                break
        print("  neighbourhood singles: %s (%d hashes)" % (found, tried))
    out["blocks"][str(blk)] = {"score": best, "hit": bool(hit)}

final = hits_of(seq)
print("\nfinal %d of %d blocks %s" % (len(final), nb, final))
print("reading text of the failing blocks:")
for blk in bad:
    lo, hi = blk * 100, min(n, blk * 100 + 100)
    print("  %2d: %s" % (blk, "".join(gp.IDX_TO_TRANS[int(v)] for v in seq[lo:hi])))
open(os.path.join(C20, "tier1_read_lane655.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
json.dump(out, open(os.path.join(HERE, "lane_655_hillclimb.json"), "w"), indent=1)
print("wrote lane_655_hillclimb.json")
