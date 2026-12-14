"""Locate the C20 tier-1 decode inside the Wells crib without requiring an exact seed.

The decode is readable but not exact, so an exact 32-rune seed finds nothing.  Instead every 6-rune window of the
decode votes for an offset (position in the crib minus position in the decode); the true offset collects hundreds of
votes even when a third of the runes are wrong, because a 6-mer survives an error rate e with probability (1-e)^6.
The winning offsets are then scored over the whole 1810-rune length, which answers the question that matters: is the
benchmark plaintext this book verbatim (agreement ~0.9), or an edited text that only reads like it (~0.6)?
"""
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

N, F, K = 29, 0, 6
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
nof = crib[crib != F]

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
best = max(cells.items(), key=lambda kv: kv[1]["per_window"])
L = cells[best[0]]["length"]
kb = np.asarray(cells[best[0]]["key"], dtype=np.int64)
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
rec = (core - kb[np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64) % L]) % N

index = {}
for b in range(len(nof) - K + 1):
    index.setdefault(tuple(nof[b:b + K].tolist()), []).append(b)

votes = Counter()
for i in range(len(rec) - K + 1):
    for b in index.get(tuple(rec[i:i + K].tolist()), ()):  # noqa: E501
        votes[b - i] += 1

print("crib noF %d runes; distinct 6-mers %d; decode %d runes" % (len(nof), len(index), len(rec)))
print("top voting offsets:", votes.most_common(6))

best_off, best_same = None, -1
for off, _v in votes.most_common(40):
    if off < 0 or off + len(rec) > len(nof):
        continue
    same = int((rec == nof[off:off + len(rec)]).sum())
    if same > best_same:
        best_off, best_same = off, same
print("best offset %s  agreement %.4f (%d/%d)" % (best_off, best_same, best_same, len(rec)))
if best_off is not None:
    print("decode:", gp.indices_to_translit(rec[:100], " "))
    print("crib  :", gp.indices_to_translit(nof[best_off:best_off + 100], " "))
    # per-position disagreement map, in 100-rune blocks
    eq = (rec == nof[best_off:best_off + len(rec)])
    for b in range(0, len(rec), 100):
        print("  block %2d agreement %.2f" % (b // 100, eq[b:b + 100].mean()))

json.dump({"crib_runes": int(len(nof)), "best_offset": None if best_off is None else int(best_off),
           "best_agreement": best_same / len(rec), "votes_top": votes.most_common(10)},
          open(os.path.join(HERE, "lane_601_wells_align.json"), "w"), indent=1)
