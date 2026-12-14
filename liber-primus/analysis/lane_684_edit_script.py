"""Measure the edits: which words the maker dropped and swapped in the eighteen verified blocks, and whether it is periodic.

COMMITMENTS.json says the plaintexts are the book with word drops and adjacent swaps.  In the eighteen verified blocks the
plaintext is known, so the edit script is measurable rather than guessable: align plaintext to the book at rune level, then
read off deletions, insertions and transpositions with their distances.  If the maker dropped words on a schedule, the
schedule is visible here and can be applied to the one block we cannot read.
"""
import json
import os
import re
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

C20 = os.path.join(HERE, "c20")
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))


def tr_word(w):
    out, up, i = [], w.upper(), 0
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
    return out


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
words = [m.group(0).upper() for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body)]
book = [r for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body) for r in tr_word(m.group(0))]

plain = [gp.RUNE_TO_IDX[c] for c in open(os.path.join(C20, "tier1_read_lane660.txt"), encoding="utf-8").read().strip()
         if c in gp.RUNE_TO_IDX]
known = plain[:1800]
print("known plaintext %d runes, book %d runes, %d words" % (len(known), len(book), len(words)))

# locate the passage by matching the first 60 known runes
off = None
best, bestq = -1, None
probe = known[200:260]
for q in range(len(book) - 70):
    sc = sum(1 for a, b in zip(book[q:q + 60], probe) if a == b)
    if sc > best:
        best, bestq = sc, q
if best >= 30:
    off = bestq - 200
print("passage offset %s (best probe %d/60)" % (off, best))

import difflib  # noqa: E402
win = book[off:off + 2600] if off is not None else book[:2600]
sm = difflib.SequenceMatcher(a=known, b=win, autojunk=False)
ops = sm.get_opcodes()
dels = [o for o in ops if o[0] in ("delete", "replace")]
ins = [o for o in ops if o[0] in ("insert", "replace")]
print("\nedit blocks: %d, of which carry a deletion %d and an insertion %d" % (len(ops), len(dels), len(ins)))
total_del = sum(o[2] - o[1] for o in dels)
total_ins = sum(o[4] - o[3] for o in ins)
print("runes deleted from the book %d, inserted %d, net %+d" % (total_del, total_ins, total_ins - total_del))

spans = [(o[1], o[2] - o[1], o[4] - o[3]) for o in ops if o[0] == "replace"]
print("\nreplacements (book runes -> plaintext runes), first 25:")
for s in spans[:25]:
    print("  at plaintext %4d: %2d -> %2d" % s)
lens_del = Counter(o[2] - o[1] for o in dels)
lens_ins = Counter(o[4] - o[3] for o in ins)
print("\ndeletion lengths %s" % dict(lens_del))
print("insertion lengths %s" % dict(lens_ins))
gaps = [b[1] - a[1] for a, b in zip(dels, dels[1:])]
print("gaps between edits %s" % gaps[:40])
print("gap histogram %s" % dict(Counter(gaps).most_common(10)))
json.dump({"ops": [list(o) for o in ops], "offset": off, "dels": len(dels), "ins": len(ins),
           "total_del": total_del, "total_ins": total_ins, "gaps": gaps},
          open(os.path.join(HERE, "lane_684_edit_script.json"), "w"), indent=1)
print("\nwrote lane_684_edit_script.json")
