"""A real decoder for the tail: in-domain language model, beam search over the key phase.

The earlier attempts used the book's prose or the LP2 corpus as the model, and both are out of domain for this text.  We now
have eighteen blocks of *verified* plaintext - 1800 runes of exactly this text - so the model can be trained on the thing it
is being asked to judge.  Build quadgrams from those 1800 runes, then search the tail: at each position the state is the key
phase, the score is the quadgram log-probability, and leaving the phase costs a penalty.  Keep the best five thousand complete
paths and hash each; a correct path is the tail.
"""
import hashlib
import json
import math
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
for lo_p, hi_p, d in ((202, 205, -1), (206, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

seq = (cipher - key[ph % 8]) % N
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N

# in-domain model: quadgram counts over the eighteen verified blocks
train = seq[:1800]
cnt = np.full(N ** 4, 0.5)
idx = train[:-3] * N ** 3 + train[1:-2] * N ** 2 + train[2:-1] * N + train[3:]
np.add.at(cnt, idx, 1.0)
model = np.log(cnt / cnt.sum())
print("in-domain quadgrams from %d verified runes, %d distinct" % (len(train), int((cnt > 0.5).sum())), flush=True)

lo = 1800
c = cipher[lo:].astype(np.int64)
p0 = ph[lo:].astype(np.int64)
L = len(c)
CAND = np.asarray([[int((c[i] - key[(p0[i] + d) % 8]) % N) for d in range(8)] for i in range(L)], dtype=np.int64)
context = list(seq[max(0, lo - 3):lo])
BEAM = 4000
PEN = float(os.environ.get("PEN", "2.0"))

beams = [(0.0, [], context[:])]
for i in range(L):
    cand = []
    for sc, path, ctx in beams:
        for d in range(8):
            v = int(CAND[i, d])
            q = model[ctx[-3] * N ** 3 + ctx[-2] * N ** 2 + ctx[-1] * N + v]
            pen = 0.0 if (not path or path[-1] == d) else PEN
            cand.append((sc + q - pen, path + [d], (ctx + [v])[-4:]))
    cand.sort(key=lambda x: -x[0])
    beams = cand[:BEAM]
    if i % 10 == 0:
        print("  position %d, best %.1f, beam %d" % (i, beams[0][0], len(beams)), flush=True)

hits = []
seen = set()
for sc, path, ctx in beams:
    runes = tuple(int(CAND[i, d]) for i, d in enumerate(path))
    if runes in seen:
        continue
    seen.add(runes)
    body = "".join("%02d" % int(x) for x in runes)
    if hashlib.sha256(body.encode()).hexdigest() in slots:
        hits.append(("".join(gp.IDX_TO_TRANS[int(x)] for x in runes), sc))
        print("HIT score %.1f: %s" % (sc, hits[-1][0]), flush=True)
print("hashed %d distinct paths, hits %d" % (len(seen), len(hits)), flush=True)
json.dump({"paths": len(seen), "hits": hits},
          open(os.path.join(HERE, "lane_682_tail_beam.json"), "w"), indent=1)
print("wrote lane_682_tail_beam.json")
