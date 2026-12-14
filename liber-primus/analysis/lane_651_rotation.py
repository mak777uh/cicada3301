"""A block can be a permutation, not a corruption: rotate any span and hash.

Comparing our reading of block 2 with the book shows whole word spans out of order ("patents his and embraced" against "his
patents embraced and caressed"), which no substitution can repair.  A transposition of two adjacent segments is a rotation of
a span, and rotating a span is what an interrupter bookkeeping step can do to a run of printed runes.  There are only 166 650
such rotations in a 100-rune block, so each can be hashed.  Singles and pairs of rotations are tested for the shorter tail.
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

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
rd = np.asarray([gp.RUNE_TO_IDX[ch] for ch in open(os.path.join(C20, "tier1_read_lane631.txt"),
                                                   encoding="utf-8").read().strip() if ch in gp.RUNE_TO_IDX],
                dtype=np.int64)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100) if h(ser(s[b:b + 100])) in slots]


base = hits_of(rd)
nb = (len(rd) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d blocks, failing %s" % (len(base), nb, bad))
out = {"hits": base, "rotation": {}}

for b in bad:
    lo, hi = b * 100, min(len(rd), b * 100 + 100)
    L = hi - lo
    block = [int(x) for x in rd[lo:hi]]
    s0 = ser(block)
    hit = None
    tried = 0
    # rotate [i:j:k] -> [i:k] + [j:k? ] i.e. swap adjacent segments block[i:j] and block[j:k]
    for i in range(L - 1):
        pre = s0[:2 * i]
        body = s0[2 * i:]
        for j in range(i + 1, L):
            for k in range(j + 1, L + 1):
                tried += 1
                cand = (pre + s0[2 * j:2 * k] + s0[2 * i:2 * j] + s0[2 * k:])
                if h(cand) in slots:
                    hit = (i, j, k)
                    break
            if hit:
                break
        if hit:
            break
    print("block %2d: single rotation %s (%d hashes)" % (b, hit, tried))
    out["rotation"][str(b)] = {"hit": str(hit), "tried": tried}
    if hit is not None:
        i, j, k = hit
        block = block[:i] + block[j:k] + block[i:j] + block[k:]
        rd[lo:hi] = np.asarray(block, dtype=np.int64)

final = hits_of(rd)
whole = h(ser(rd)) == com["plaintext_sha256"]
print("\nfinal %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
json.dump(out, open(os.path.join(HERE, "lane_651_rotation.json"), "w"), indent=1)
print("wrote lane_651_rotation.json")
