"""Tail: every triple of key-supplied corrections, anywhere in the eighty-two runes.

The earlier key-step sweep covered the ten runes the word trie flags; block 4 taught that the wrong rune can sit inside a word
the dictionary accepts, so the restriction may have hidden the answer.  At every position only eight plaintext runes are
reachable - one per key index - so a triple anywhere costs 88 560 subsets times 512 value triples, 45 million hashes, which is
minutes rather than weeks.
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
for lo_p, hi_p, d in ((202, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

lo = 1800
c = cipher[lo:].astype(np.int64)
p0 = ph[lo:].astype(np.int64)
L = len(c)
cur = (c - key[p0 % 8]) % N
CANDS = [[int((c[i] - key[(p0[i] + d) % 8]) % N) for d in range(8)] for i in range(L)]
B = {v: b"%02d" % v for v in range(N)}
s0 = bytearray("".join("%02d" % int(x) for x in cur).encode())
print("tail %d runes" % L, flush=True)


def hsh(ba):
    return hashlib.sha256(bytes(ba)).hexdigest()


hit = None
t0 = time.time()
tried = 0
for combo in itertools.combinations(range(L), 3):
    a, b, cc = combo
    alts = [[(i, v) for v in CANDS[i] if v != cur[i]] for i in combo]
    for v1, v2, v3 in itertools.product(*[[v for _i, v in alts[0]], [v for _i, v in alts[1]],
                                          [v for _i, v in alts[2]]]):
        ba = bytearray(s0)
        ba[2 * a:2 * a + 2] = B[v1]
        ba[2 * b:2 * b + 2] = B[v2]
        ba[2 * cc:2 * cc + 2] = B[v3]
        tried += 1
        if hsh(ba) in slots:
            hit = (combo, (v1, v2, v3))
            break
    if hit:
        break
print("triples with key values: %s (%d hashes, %.0f s)" % (hit, tried, time.time() - t0), flush=True)
json.dump({"hit": str(hit), "tried": tried},
          open(os.path.join(HERE, "lane_672_tail_triples_all.json"), "w"), indent=1)
print("wrote lane_672_tail_triples_all.json")
