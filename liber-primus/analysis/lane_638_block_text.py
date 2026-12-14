"""Look at the four failing blocks as text, next to the book, and score them.

Every repair family has failed on blocks 2, 4, 9 and 18, so before trying another one it is worth seeing what the reading
actually looks like there.  Three possibilities want different responses:

  * readable English, a few runes off -> the phase path is right and something local is wrong;
  * readable but not the book's words -> their light edit is heavier in these blocks than assumed;
  * garbage -> our reading is broken in these blocks and no repair inside the block will help.

Prints each failing block transliterated, the book's own text for the same span, the quadgram score of the block, and the
number of runes it shares with the book.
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
from lp import score as _score  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
Q = _score.default()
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


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
book = translit(body)
a_off = "".join("%02d" % v for v in book).find(
    "".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
cipher = full[src]
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N

for b in (0, 2, 4, 9, 18):
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    chunk = seq[lo:hi]
    text = "".join(gp.IDX_TO_TRANS[int(v)] for v in chunk)
    bspan = book[a_off + lo:a_off + hi]
    btext = "".join(gp.IDX_TO_TRANS[int(v)] for v in bspan)
    same = int((chunk == bspan).sum())
    print("\nblock %2d  score %6.3f  shares %3d of %3d runes with the book" % (b, Q.score_norm(text), same, len(chunk)))
    print("  ours:", text)
    print("  book:", btext)
