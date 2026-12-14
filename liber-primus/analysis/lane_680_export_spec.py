"""Export the tier-1 reading as data plus a forty-line reader, so the eighteen blocks can be checked without our stack.

A result that can only be reproduced by running the program that produced it is not reproducible.  So the phase path, the
interrupter decisions, the repairs and the key are written out as plain JSON next to the printed runes, and analysis/c20/
read_tier1.py rebuilds the plaintext from that file alone - no decoder, no language model, no imports beyond hashlib and json.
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
from lane_503_em_climb import decode_align  # noqa: E402

N = 29
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
ph = phi[keep].copy()
base_phase = [int(x) for x in ph]          # before any repair: the reader applies the spans itself

spans = []
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    spans.append([lo + i1, lo + i2, int(s1)])
for lo_p, hi_p, d in ((202, 205, -1), (206, 208, -1), (428, 429, 1), (461, 465, 1)):
    spans.append([lo_p, hi_p, int(d)])

# the two block-9 repairs are single-position key steps, expressed here as a span of one rune after the phase array
skips = [[900 + 12, 1], [900 + 46, 1]]

decoys = sorted(int(p) for p in np.flatnonzero(full == 0))
# which printed interrupters are decoys: the seven that the reading drops
kept = np.flatnonzero(keep)
dropped = sorted(set(range(len(full))) - set(int(x) for x in kept))

spec = dict(tier=1, block_size=100, key=[int(x) for x in key], phase=base_phase,
            spans=spans, skips=skips, decoys=dropped, printed_runes=int(len(full)), phase_base=base_phase,
            serialization="rune index 0-28 as two ASCII digits, concatenated, no separators; sha256 hex of each 100-rune block")
json.dump(spec, open(os.path.join(C20, "tier1_spec.json"), "w"), indent=0)
print("wrote c20/tier1_spec.json: %d printed runes, %d decoys %s, %d spans, phase length %d"
      % (len(full), len(dropped), dropped, len(spans), len(ph)))
