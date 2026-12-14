"""Polish the tier-1 read: fix single-rune errors by quadgram on the decoded text, then hash.

The read is readable English at -11.58 nats per window and no 100-rune block matches, which is what a handful of wrong
runes produces - a block needs all hundred right.  If the errors are isolated positions rather than a broken phase, a
per-position quadgram pass over the decoded rune string should repair them without touching the key, and the hash will say
whether it did.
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
OUT = os.path.join(HERE, "lane_595_c20_polish.json")

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
tiers = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(tiers["block_hashes_padded"])
whole_target = tiers["plaintext_sha256"]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]


def ser(idx):
    return "".join("%02d" % int(v) for v in idx)


def score_variant(seq):
    a = np.asarray(seq, dtype=np.int64)
    h = hashlib.sha256(ser(a).encode()).hexdigest()
    blocks = [hashlib.sha256(ser(a[i:i + 100]).encode()).hexdigest() for i in range(0, len(a), 100)]
    return h == whole_target, sum(b in slots for b in blocks), len(blocks)


def quad(x, i):
    """pscreen builds its index with the oldest rune in the N**3 slot"""
    return QLOG[int(x[i - 3]) * N ** 3 + int(x[i - 2]) * N ** 2 + int(x[i - 1]) * N + int(x[i])]


def polish(x, passes=4, alphabet=range(1, N)):
    x = np.asarray(x, dtype=np.int64).copy()
    n = len(x)
    for p in range(passes):
        changed = 0
        for i in range(3, n):
            best, bv = int(x[i]), quad(x, i)
            for v in alphabet:
                if v == x[i]:
                    continue
                x[i] = v
                s = quad(x, i)
                if s > bv:
                    best, bv = v, s
            if int(x[i]) != best:
                changed += 1
            x[i] = best
        print("  pass %d: %d positions changed" % (p + 1, changed), flush=True)
        if not changed:
            break
    return x


best = {"blocks": -1}
for name in sorted(d["cells"], key=lambda k: -d["cells"][k]["per_window"])[:2]:
    L = d["cells"][name]["length"]
    kb = np.asarray(d["cells"][name]["key"], dtype=np.int64)
    _v, phi, _k = decode_align(core, kb, QLOG)
    phi = np.asarray(phi, dtype=np.int64)
    for r in range(L):
        rec = (core - kb[(phi + r) % L]) % N
        whole0, nb0, nblk = score_variant(rec)
        pol = polish(rec)
        whole1, nb1, _ = score_variant(pol)
        print("%s rot %d: before %d/%d blocks, after polish %d/%d, whole %s"
              % (name, r, nb0, nblk, nb1, nblk, whole1), flush=True)
        for tag, nb, wh, seq in (("raw", nb0, whole0, rec), ("polished", nb1, whole1, pol)):
            if nb > best["blocks"] or wh:
                best = dict(cell=name, L=L, rot=r, tag=tag, blocks=int(nb), of=int(nblk), whole=bool(wh))
json.dump({"best": best}, open(OUT, "w"), indent=2, sort_keys=True)
print("best:", best)
