"""What kind of difference is there between the tier-1 decode and the Wells crib?

The benchmark's own checker says the plaintext is "plaintext you cannot find", so the tier text is not a verbatim public
book excerpt - yet the decode reads as Wells ch. I.  The remaining question is the shape of the difference, because that
decides whether crossing tier 1 is possible at all:

  * scattered single-rune substitutions at a low rate -> the plaintext is the book with noise; unrecoverable.
  * whole-word rewording (missing short words, changed letters inside words) -> a rewritten text; also unrecoverable.
  * long exact stretches with breaks at isolated points -> those breaks are OUR model's phase errors, and the tier is
    recoverable by fixing the mechanism.

So: gapped alignment of the decode against the crib, then a census of equal / replace / insert / delete, with the
longest exact run and the sample edits printed.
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
nof = translit(body)
# keep the F runes: the plaintext keeps its own Fs, only 79 printed nulls are interlopers
anchor = translit("was expounding a recondite matter to us")
a_s = "".join("%02d" % v for v in anchor)
a_off = "".join("%02d" % v for v in nof).find(a_s) // 2
print("anchor in the F-stripped crib: rune %d" % a_off)

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
best = max(cells.items(), key=lambda kv: kv[1]["per_window"])
L = cells[best[0]]["length"]
kb = np.asarray(cells[best[0]]["key"], dtype=np.int64)
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
rec = (core - kb[np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64) % L]) % N

span = nof[a_off:a_off + 2300]
sm = difflib.SequenceMatcher(a=rec.tolist(), b=span.tolist(), autojunk=False)
census = {"equal": 0, "replace": 0, "delete": 0, "insert": 0}
runs, examples = [], []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    census[tag] += (i2 - i1) if tag in ("equal", "replace", "delete") else (j2 - j1)
    if tag == "equal":
        runs.append(i2 - i1)
    elif len(examples) < 14:
        examples.append((tag, gp.indices_to_translit(rec[i1:min(i2, i1 + 14)], ""),
                         gp.indices_to_translit(span[j1:min(j2, j1 + 14)], "")))
tot = len(rec)
print("census over %d decode runes: %s" % (tot, census))
print("equal fraction %.4f; longest exact run %d" % (census["equal"] / tot, max(runs) if runs else 0))
print("exact runs >= 8: %d, >= 16: %d, >= 32: %d" % (sum(1 for r in runs if r >= 8),
                                                      sum(1 for r in runs if r >= 16),
                                                      sum(1 for r in runs if r >= 32)))
print("sample edits (decode -> crib):")
for tag, a, b in examples:
    print("  %-8s %-18s -> %s" % (tag, a, b))
print("\ndecode:", gp.indices_to_translit(rec[:200], ""))
print("crib  :", gp.indices_to_translit(span[:200], ""))

json.dump({"anchor": int(a_off), "census": census, "equal_frac": census["equal"] / tot,
           "longest_run": int(max(runs)) if runs else 0},
          open(os.path.join(HERE, "lane_604b_edit_census_raw.json"), "w"), indent=1)
