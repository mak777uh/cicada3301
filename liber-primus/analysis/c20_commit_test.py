"""Test the two commitment conventions on the recovered tier-1 plaintext: with the spliced F kept and stripped.

The decode reads as English - the climb found the key - while the checker credits none of the 19 blocks.  The difference
has to be a convention, and there are only two: the committed string is the runes the construction enciphered (F stripped)
or the runes it printed (F spliced back in at the recorded positions).  Both are hashed here against the published block
set, which also holds the decoys, so a match cannot be an accident of the test.
"""
import hashlib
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
d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
tiers = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]
t1 = tiers["1"]
committed_blocks = set(t1["block_hashes_padded"])
committed_whole = t1["plaintext_sha256"]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
print("printed runes %d (committed %d), commit says plaintext_sha256 %s"
      % (len(full), t1["printed_runes"], committed_whole[:16]))

cells = d["cells"]
best = max(cells.items(), key=lambda kv: kv[1]["per_window"])
L = cells[best[0]]["length"]
kb = np.asarray(cells[best[0]]["key"], dtype=np.int64)
print("using %s (L=%d, per window %.4f)" % (best[0], L, cells[best[0]]["per_window"]))


def hashes(seq):
    s = "".join("%02d" % int(v) for v in seq)
    whole = hashlib.sha256(s.encode()).hexdigest()
    blocks = []
    for b in range(0, len(seq), 100):
        chunk = "".join("%02d" % int(v) for v in seq[b:b + 100])
        blocks.append(hashlib.sha256(chunk.encode()).hexdigest())
    return whole, blocks, sum(1 for h in blocks if h in committed_blocks)


# variant A: F stripped from the ciphertext, plaintext read on the core
core = full[full != F]
_v, phi, _k = decode_align(core, kb, QLOG)
phi = np.asarray(phi, dtype=np.int64)
rec = (core - kb[phi % L]) % N
whole_a, blocks_a, hits_a = hashes(rec)
print("A  F-stripped plaintext: %d runes, whole %s, blocks matched %d/%d"
      % (len(rec), "MATCH" if whole_a == committed_whole else "no", hits_a, len(blocks_a)))

# variant B: the F runes are part of the printed plaintext - interleave the recovered runes with index 0 where the
# ciphertext carries F, which reproduces the printed length exactly
out = []
k = 0
for v in full:
    if v == F:
        out.append(F)
    else:
        out.append(int(rec[k]))
        k += 1
out = np.asarray(out, dtype=np.int64)
whole_b, blocks_b, hits_b = hashes(out)
print("B  F-interleaved plaintext: %d runes, whole %s, blocks matched %d/%d"
      % (len(out), "MATCH" if whole_b == committed_whole else "no", hits_b, len(blocks_b)))
if hits_b:
    print("   matching block indices:", [i for i, h in enumerate(blocks_b) if h in committed_blocks])
if hits_a:
    print("   matching block indices (A):", [i for i, h in enumerate(blocks_a) if h in committed_blocks])
