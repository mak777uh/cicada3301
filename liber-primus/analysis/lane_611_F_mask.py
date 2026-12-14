"""Are the 79 printed F runes the plaintext's own F letters, printed unencrypted?

The alignment evidence says the decode sits progressively behind the book (drift 0 at the start, +96 by rune 836), i.e. we
are deleting roughly one plaintext rune per printed F and the plaintext is longer than our F-stripped core.  Two mechanisms
produce exactly that signature:

  mask    - the F rune stands where a plaintext rune stands, printed as-is instead of enciphered.  Then every printed F
            sits on a real F of the book ("of", "fire", "flushed"), and the book's F positions must line up 79 for 79.
  null    - the F rune is an inserted interrupter with no plaintext behind it.  Then the printed Fs sit on arbitrary
            letters, and about 2.7 of 79 would land on an F by chance.

The book has the answer, so: map every printed F to its book position through the decode/book alignment and count how many
land on an F.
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
a_off = "".join("%02d" % v for v in crib).find("".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
name = max(cells, key=lambda k: cells[k]["per_window"])
kb = np.asarray(cells[name]["key"], dtype=np.int64)
L = cells[name]["length"]
phi = np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64)
rec = (core - kb[phi % L]) % N

book = crib[a_off:a_off + len(core) + 660]
sm = difflib.SequenceMatcher(a=rec.tolist(), b=book.tolist(), autojunk=False)
decode_to_book = {}
for blk in sm.get_matching_blocks():
    for t in range(blk.size):
        decode_to_book[blk.a + t] = blk.b + t
keys = np.asarray(sorted(decode_to_book), dtype=np.int64)
vals = np.asarray([decode_to_book[k] for k in keys], dtype=np.int64)

f_printed = np.flatnonzero(full == F)
core_pos = f_printed - np.arange(len(f_printed))  # core index of the rune that follows each printed F
nearest = np.clip(np.searchsorted(keys, core_pos), 0, len(keys) - 1)
book_pos = vals[nearest] + (core_pos - keys[nearest])
ok = (book_pos >= 0) & (book_pos < len(book))
book_val = np.where(ok, book[np.clip(book_pos, 0, len(book) - 1)], -1)
hits = int(((book_val == F) & ok).sum())
exp = len(f_printed) * float((book == F).mean())
print("printed F runes: %d; mapped onto a book F: %d (chance %.1f)" % (len(f_printed), hits, exp))
print("book F share %.3f; drift of the mapping at core 0/400/800/1200: %s"
      % (float((book == F).mean()),
         [int(decode_to_book[min(k, keys[-1])] - min(k, keys[-1])) for k in (0, 400, 800, 1200)]))

# how much of the plaintext the decode is short by, from the drift at the end of the alignment
print("final drift: %d runes (decode index %d -> book index %d)"
      % (int(decode_to_book[keys[-1]] - keys[-1]), int(keys[-1]), int(vals[-1])))
out = {"printed_F": int(len(f_printed)), "on_book_F": hits, "chance": exp,
       "final_drift": int(vals[-1] - keys[-1]),
       "book_F_share": float((book == F).mean())}
json.dump(out, open(os.path.join(HERE, "lane_611_F_mask.json"), "w"), indent=1)
print("wrote lane_611_F_mask.json")
