"""Is tier 1 one passage, or a collage of passages - one per page?

Everything so far assumed the whole tier continues the passage it opens ("was expounding a recondite matter to us").  That
assumption is what made the alignment drift: the book cursor has to travel 231 runes to keep finding matches, and only 79
printed Fs could plausibly account for it.  But tier 1 is *eight pages*, and a collage - each page a different excerpt of the
same book - would produce exactly the observed signature: beading along one passage, drift that grows, and a steady 20-30%
of runes that no single contiguous window can explain.

Test: take the decoder's reading of each page separately and vote every 8-rune window of it against the whole 133 699-rune
transliterated book.  One global passage means every page votes near the same offset, advancing steadily.  A collage means
eight different peaks.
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

N, F, K = 29, 0, 8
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
book = translit(body)
a_off = "".join("%02d" % v for v in book).find(
    "".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
name = max(cells, key=lambda k: cells[k]["per_window"])
kb = np.asarray(cells[name]["key"], dtype=np.int64)
L = cells[name]["length"]
rec = (core - kb[np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64) % L]) % N

# page boundaries from the tier file: '%' separates pages
pos = 0
bounds = [0]
for ch in txt:
    if ch in gp.RUNE_TO_IDX:
        pos += 1
    elif ch == "%":
        bounds.append(pos)
bounds.append(int(len(full)))
pages = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1) if bounds[i + 1] - bounds[i] > 50]
print("tier 1: %d printed runes in %d pages: %s" % (len(full), len(pages), [b - a for a, b in pages]))

index = {}
for b in range(len(book) - K + 1):
    index.setdefault(tuple(book[b:b + K].tolist()), []).append(b)

rows = []
for p, (s, e) in enumerate(pages):
    c0 = int((full[:s] != F).sum())
    c1 = int((full[:e] != F).sum())
    page = rec[c0:c1]
    votes = Counter()
    for i in range(len(page) - K + 1):
        for b in index.get(tuple(page[i:i + K].tolist()), ()):
            votes[b - i] += 1
    top = votes.most_common(3)
    expected = a_off + c0
    rows.append({"page": p + 1, "core_start": c0, "len": int(c1 - c0), "top": [int(t[0]) for t in top],
                 "votes": [int(t[1]) for t in top], "expected_if_continuous": int(expected)})
    print("page %d (core %4d..%4d, %3d runes): top offsets %s with %s votes; continuous would sit near %d"
          % (p + 1, c0, c1, c1 - c0, [t[0] for t in top], [t[1] for t in top], expected))

json.dump(rows, open(os.path.join(HERE, "lane_616_pages_collage.json"), "w"), indent=1)
print("wrote lane_616_pages_collage.json")
