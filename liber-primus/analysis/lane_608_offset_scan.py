"""Where exactly does the ciphertext line up with the book, and at which phase?

The DP in lane_607b found only 12-15% explained runes, far below the 92% difflib agreement lane_604b measured, which means
one of the two offsets is not what the other assumed: difflib happily reports a leading insert, so its 92% does not pin the
plaintext's start to the anchor.  This scans the plain-text offset and the key phase directly and reports the best
(matches, offset, phase) - the honest numbers the DP needs.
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

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
KEY = np.asarray([4, 10, 6, 3, 20, 23, 19, 24], dtype=np.int64)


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
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]

print("anchor %d" % a_off)
best = []
for name, cin in (("core", core), ("printed", full)):
    for off in range(a_off - 120, a_off + 121):
        if off < 0 or off + len(cin) > len(crib):
            continue
        res = (cin - crib[off:off + len(cin)]) % N
        for s in range(8):
            k = KEY[(np.arange(len(cin)) + s) % 8]
            frac = float((res == k).mean())
            best.append((frac, name, off, s))
best.sort(reverse=True)
for frac, name, off, s in best[:8]:
    print("  %-7s offset %5d phase %d -> %.4f of runes explained" % (name, off, s, frac))
print("anchor-relative offset of the winner: %+d" % (best[0][2] - a_off))

json.dump({"best": [[b[0], b[1], b[2], b[3]] for b in best[:20]], "anchor": int(a_off)},
          open(os.path.join(HERE, "lane_608_offset_scan.json"), "w"), indent=1)
