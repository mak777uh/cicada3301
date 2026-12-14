"""Majority-vote the tier-1 key out of the readable text, then decrypt with it and hash.

If the decoded text is right at nearly every position, the key rune at phase j is simply c[i] - p[i] and the *majority* of
those votes over the ~226 positions that share phase j is the key, because the errors are a small minority. This is the
standard crib-majority trick and it does not depend on the climb at all - only on the text being right about most
positions, which the reading already showed.
"""
import hashlib
import json
import os
import sys
from collections import Counter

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
OUT = os.path.join(HERE, "lane_597_c20_majority.json")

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


results = []
for name in sorted(d["cells"], key=lambda k: -d["cells"][k]["per_window"])[:4]:
    L = d["cells"][name]["length"]
    kb = np.asarray(d["cells"][name]["key"], dtype=np.int64)
    for p_f, p_drop in ((0.028, 0.036), (0.020, 0.020), (0.036, 0.045)):
        _v, phi, _k = decode_align(core, kb, QLOG, p_f=p_f, p_drop=p_drop)
        phi = np.asarray(phi, dtype=np.int64)
        rec = (core - kb[phi % L]) % N
        for r in range(L):
            ph = (phi + r) % L
            key = np.zeros(L, dtype=np.int64)
            votes = []
            for j in range(L):
                c = Counter(int(v) for v, pj in zip((core - rec) % N, ph) if int(pj) == j)
                key[j] = c.most_common(1)[0][0]
                votes.append(c.most_common(1)[0][1] / max(1, sum(c.values())))
            dec = (core - key[ph]) % N
            whole, nb, nblk = check(dec)
            results.append(dict(cell=name, L=L, rot=r, p_f=p_f, p_drop=p_drop, blocks=int(nb), of=int(nblk),
                                whole=bool(whole), vote_strength=round(float(np.mean(votes)), 4),
                                key=[int(v) for v in key]))
            if whole or nb:
                print("MATCH cell %s L=%d rot %d p_f %.3f: %d/%d blocks, whole %s, vote %.3f, key %s"
                      % (name, L, r, p_f, nb, nblk, whole, float(np.mean(votes)), key.tolist()), flush=True)
best = max(results, key=lambda x: (x["whole"], x["blocks"]))
print("best:", {k: best[k] for k in ("cell", "L", "rot", "blocks", "of", "whole", "vote_strength", "key")})
json.dump({"best": best, "results": results[:200]}, open(OUT, "w"), indent=2, sort_keys=True)
