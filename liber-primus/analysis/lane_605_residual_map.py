"""Do the decode's residuals sit on the ciphertext's F nulls, or are they spread at random?

lane_604b measured 92.04% rune-level agreement of the tier-1 decode with Wells ch. I: 52 replaced and 92 deleted runes
plus about 100 crib runes the decode does not have.  Two readings fit that equally well on paper, and they lead to
opposite conclusions:

  * our model is wrong in a structured way - most likely at the 79 printed F runes, which are nulls and whose handling
    is the one part of the construction we have to guess.  Then the errors cluster near those positions, and the tier is
    recoverable;
  * the benchmark's plaintext is an edited Wells text ("plaintext you cannot find"), and the residuals are theirs.
    Then the errors are spread uniformly and no decoder can hash the tier.

So: map every residual to a ciphertext index, then look at its distance to the nearest printed F null.  A random residual
sits ~12 runes from a null on average; a null-handling error sits at distance 0 or 1.
"""
import difflib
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
anchor = translit("was expounding a recondite matter to us")
a_off = "".join("%02d" % v for v in crib).find("".join("%02d" % v for v in anchor)) // 2

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
best = max(cells.items(), key=lambda kv: kv[1]["per_window"])
L = cells[best[0]]["length"]
kb = np.asarray(cells[best[0]]["key"], dtype=np.int64)
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
nulls_printed = np.flatnonzero(full == F)
core = full[full != F]
rec = (core - kb[np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64) % L]) % N
# core index at which each printed null sits
null_core = nulls_printed - np.arange(len(nulls_printed))

span = crib[a_off:a_off + len(core) + 60]
sm = difflib.SequenceMatcher(a=rec.tolist(), b=span.tolist(), autojunk=False)
err_idx = []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        continue
    err_idx.extend(range(i1, min(i2, len(core))))
err_idx = np.asarray(sorted(set(err_idx)), dtype=np.int64)
print("residual positions: %d of %d core runes (%.1f%%)" % (len(err_idx), len(core), 100.0 * len(err_idx) / len(core)))

dist = np.abs(err_idx[:, None] - null_core[None, :]).min(axis=1)
print("distance to nearest printed F null, residuals:", np.bincount(dist)[:8].tolist(), "(0..7)")
print("mean distance %.2f, median %.1f" % (dist.mean(), float(np.median(dist))))
rng = np.random.default_rng(0)
rand = rng.integers(0, len(core), size=20000)
rd = np.abs(rand[:, None] - null_core[None, :]).min(axis=1)
print("the same for 20000 random positions:", np.bincount(rd)[:8].tolist(), "mean %.2f" % rd.mean())
print("share of residuals within 2 of a null: %.3f (random %.3f)"
      % (float((dist <= 2).mean()), float((rd <= 2).mean())))

# the doublets: does a residual coincide with an adjacent equal pair in the ciphertext?
dbl = np.flatnonzero(core[1:] == core[:-1]) + 1
print("ciphertext doublets: %d; residuals landing on one: %d (expected %.1f)"
      % (len(dbl), int(np.isin(err_idx, dbl).sum()), len(err_idx) * len(dbl) / len(core)))

json.dump({"residuals": int(len(err_idx)),
           "dist_hist": np.bincount(dist)[:8].tolist(),
           "random_dist_hist": np.bincount(rd)[:8].tolist(),
           "within2": float((dist <= 2).mean()), "random_within2": float((rd <= 2).mean()),
           "doublet_hits": int(np.isin(err_idx, dbl).sum()), "doublets": int(len(dbl))},
          open(os.path.join(HERE, "lane_605_residual_map.json"), "w"), indent=1)
print("wrote lane_605_residual_map.json")
