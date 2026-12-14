"""Inspect the one cell of the sealed tier that read at plaintext level: length 25 at 1 024 restarts."""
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

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
top = sorted(cells.items(), key=lambda kv: -kv[1]["per_window"])[:4]
print("top cells:", [(k, v["per_window"]) for k, v in top])

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
idx = [gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX]
core = np.asarray(idx, dtype=np.int64)
core = core[core != F]

for name, cell in top[:2]:
    L = cell["length"]
    kb = np.asarray(cell["key"], dtype=np.int64)
    _v, phi, _k = decode_align(core, kb, QLOG)
    phi = np.asarray(phi, dtype=np.int64)
    rec = (core - kb[phi % L]) % N
    # transliterate the recovered runes for a reading, and report the longest run of a plausible English signal
    latin = "".join(gp.RUNE_TO_TRANS.get(gp.IDX_TO_RUNE[int(r)], "?") for r in rec)
    hist = {v: int(np.sum(rec == v)) for v in range(N)}
    print("\n%s (L=%d, per window %.4f): first 300 letters\n%s" % (name, L, cell["per_window"], latin[:300]))
    print("rune histogram (top 6):", sorted(hist.items(), key=lambda kv: -kv[1])[:6])
