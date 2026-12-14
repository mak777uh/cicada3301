"""Diagnose the gap: does the decode's own key phase explain the book, and is that phase monotone?

The validated DP (lane_609 gate: 100% on planted data) explains only 17% of the real ciphertext against Wells ch. I,
while a difflib alignment of the decode against the same passage reports 92% identical runes with exact runs up to 68.
Both cannot be true unless the decode's key phase moves in a way the DP cannot represent.  So print, for the first
ciphertext runes: the residual against the book at a fixed offset, the decode's own phase, and whether that phase is
monotone (which is the only thing the DP assumes).
"""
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
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))


def translit(text):
    out, up, i = [], text.upper(), 0
    while i < len(up):
        for t, idx in TRANS:
            if up.startswith(t, i):
                out.append(idx)
                i += len(t)
                break
        else:
            a = ALIAS.get(up[i])
            if a is not None:
                out.append(a)
            i += 1
    return np.asarray(out, dtype=np.int64)


raw_txt = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw_txt[raw_txt.find("*** START OF THIS PROJECT GUTENBERG"):raw_txt.find("*** END OF THIS PROJECT GUTENBERG")]
crib = translit(body)
a_off = "".join("%02d" % v for v in crib).find("".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
best = max(cells.items(), key=lambda kv: kv[1]["per_window"])
L = cells[best[0]]["length"]
kb = np.asarray(cells[best[0]]["key"], dtype=np.int64)
phi = np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64)
rec = (core - kb[phi % L]) % N

print("cell %s L=%d key=%s" % (best[0], L, kb.tolist()))
print("phase phi: min %d max %d; monotone non-decreasing: %s"
      % (phi.min(), phi.max(), bool((np.diff(phi) >= 0).all())))
print("phi - i at positions 0,100,...,1800:", [(i, int(phi[i] - i)) for i in range(0, len(core), 200)])

book = crib[a_off:a_off + len(core)]
res = (core - book) % N
print("\nfixed offset, residual vs key for each phase shift:")
for s in range(8):
    print("  s=%d : %.4f" % (s, float((res == kb[(np.arange(len(core)) + s) % L]).mean())))
print("\nusing the decode's own phase: %.4f of runes explained"
      % float((res == kb[phi % L]).mean()))
print("decode vs book at fixed offset: %.4f" % float((rec == book).mean()))
print("\nfirst 60 rows (i, core, book, res, phi, key[phi], rec, book):")
for i in range(0, 60, 1):
    print("  %4d c=%2d p=%2d res=%2d phi=%4d k=%2d rec=%2d/%s book=%2d/%s"
          % (i, core[i], book[i], res[i], phi[i], kb[phi[i] % L], rec[i], gp.IDX_TO_TRANS[int(rec[i])],
             book[i], gp.IDX_TO_TRANS[int(book[i])]))
