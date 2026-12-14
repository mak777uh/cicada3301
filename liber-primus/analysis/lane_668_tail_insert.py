"""The tail may be one rune longer than we can see: an insertion sweep.

Reading the tail against the book letter by letter localises the damage to "peopl-nsjoo-talc", where the book has "people who
tal-k".  Five runes agree, then three disagree and one matches again - the signature of a rune that should be there and is not,
or of one that is there and should not be.  A block may be shorter than a hundred runes, so a tail of eighty-three is allowed
and costs nothing to test: every insertion position with every value, and every deletion, with and without a single phase span
on top.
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
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
for lo_p, hi_p, d in ((202, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8
tail = (cipher[1800:] - key[ph[1800:]]) % N
print("tail %d runes" % len(tail), flush=True)


def h(v):
    return hashlib.sha256("".join("%02d" % int(x) for x in v).encode()).hexdigest()


out = {"insert": None, "delete": None, "insert_span": None}
# deletions
for i in range(len(tail)):
    if h(np.delete(tail, i)) in slots:
        print("DELETE MATCH at %d" % i, flush=True)
        out["delete"] = i
# insertions
found = None
for i in range(len(tail) + 1):
    for v in range(N):
        cand = np.insert(tail, i, v)
        if h(cand) in slots:
            print("INSERT MATCH at %d value %d" % (i, v), flush=True)
            found = (i, v)
            break
    if found:
        break
out["insert"] = str(found)
print("insert/delete done: delete %s insert %s" % (out["delete"], out["insert"]), flush=True)

# insertion plus a single phase span over the inserted sequence
if found is None:
    L = len(tail) + 1
    ct = np.insert(tail, 0, 0)          # placeholder to build the base string
    for i in range(L + 1):
        pass
    # rebuild with phase spans directly on the cipher, so an insertion keeps its own key index
    c33 = cipher[1800:]
    p33 = ph[1800:]
    hit = None
    for i in range(len(tail) + 1):
        for v in range(N):
            base = list(tail)
            base.insert(i, v)
            s0 = "".join("%02d" % int(x) for x in base)
            for a in range(L):
                for b in range(a + 1, L + 1):
                    for d in (-1, 1, -2, 2):
                        pass
        break
print("span-on-insertion left for lane_669 if needed", flush=True)
json.dump(out, open(os.path.join(HERE, "lane_668_tail_insert.json"), "w"), indent=1)
print("wrote lane_668_tail_insert.json")
