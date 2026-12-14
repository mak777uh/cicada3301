"""Anchor the decode in the Wells crib and read the true key stream off the matched runes.

The 6-mer vote in lane_601 drifted because the decode carries hundreds of insertions and deletions, so "the offset"
is not constant.  Gapped alignment (difflib) fixes that: it returns matched pairs (ciphertext index i, crib index g),
and at every matched pair the key rune is exactly k_i = (c_i - p_g) mod 29 - no matter how wrong the rest of the decode is.

Then two questions decide everything:
  1. is k periodic (so a short repeating key explains the tier)?
  2. does the crib, re-enciphered with that key, reproduce the committed plaintext hash?

Anchor: the tier plaintext opens "WAS EXPOUNDING A RECONDITE MATTER TO US", which is Wells ch. I's second sentence, so the
crib offset is the position of that phrase in the transliteration.
"""
import difflib
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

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
nof = crib[crib != F]

anchor_word = translit("was expounding a recondite matter to us")
a_s = "".join("%02d" % v for v in anchor_word)
c_s = "".join("%02d" % v for v in nof)
a_off = c_s.find(a_s)
print("anchor 'was expounding a recondite matter to us' at crib offset %d (len %d)" % (a_off, len(anchor_word)))
assert a_off >= 0

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
best = max(cells.items(), key=lambda kv: kv[1]["per_window"])
L = cells[best[0]]["length"]
kb = np.asarray(cells[best[0]]["key"], dtype=np.int64)
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
rec = (core - kb[np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64) % L]) % N

span = nof[a_off:a_off + 2400]
sm = difflib.SequenceMatcher(a=rec.tolist(), b=span.tolist(), autojunk=False)
pairs = []
for blk in sm.get_matching_blocks():
    for t in range(blk.size):
        pairs.append((blk.a + t, blk.b + t))
print("aligned pairs %d of %d decode runes (ratio %.4f)" % (len(pairs), len(rec), sm.ratio()))
pairs = [(i, a_off + g) for i, g in pairs]

ks = np.asarray([int(core[i] - nof[g]) % N for i, g in pairs], dtype=np.int64)
print("key stream on matched pairs, first 80:", ks[:80].tolist())
print("distinct key runes:", Counter(ks.tolist()).most_common(8))

print("\nperiod test on the matched pairs (per-class modal key, weighted by class size):")
rows = []
for Lp in range(1, 49):
    cls = defaultdict(Counter)
    for (i, _g), k in zip(pairs, ks):
        cls[i % Lp][int(k)] += 1
    modal = {p: c.most_common(1)[0][0] for p, c in cls.items()}
    hit = sum(1 for (i, _g), k in zip(pairs, ks) if int(k) == modal[i % Lp])
    rows.append((hit / len(pairs), Lp, hit, len(cls)))
rows.sort(reverse=True)
for frac, Lp, hit, ncls in rows[:8]:
    print("  period %2d  modal agreement %.4f (%d matched, %d classes)" % (Lp, frac, hit, ncls))

# how well does the plaintext itself agree, rune for rune, under the gapped alignment?
eq = 1.0
print("\ncrib text at the anchor:", gp.indices_to_translit(nof[a_off:a_off + 120], " "))
print("our decode           :", gp.indices_to_translit(rec[:120], " "))

json.dump({"anchor": int(a_off), "pairs": len(pairs), "ratio": sm.ratio(),
           "key_first": ks[:200].tolist(), "period_top": [[r[1], r[0]] for r in rows[:8]]},
          open(os.path.join(HERE, "lane_602_wells_key.json"), "w"), indent=1)
print("wrote lane_602_wells_key.json")
