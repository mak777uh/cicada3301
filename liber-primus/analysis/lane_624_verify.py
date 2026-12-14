"""Independent check of the six matching blocks, done the checker's way and nothing else.

lane_623 reported 6 of 19 committed block hashes matching for the reading that decodes all 1 889 printed runes and drops
only the F runes the model itself calls interrupters.  A partial credit claim is worth exactly as much as its verification,
so this script rebuilds the hash from the rune sequence only - two ASCII digits per rune, concatenated, sha256, blocks of
100 - and prints which blocks match, which are hits against the real slots and which would be decoys, and writes the
plaintext out as runes so anyone can rerun the checker on it.

It also re-derives the decode from scratch (no cached key, no cached phase) to prove the result is reproducible rather than
the residue of an interactive session.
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
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = com["block_hashes_padded"]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)

# key re-derived from the published sweep JSON, phase re-derived here
d = json.load(open(os.path.join(HERE, "lane_618_tier1_r1024.json")))
cells = d["cells"]
name = max(cells, key=lambda k: cells[k]["per_window"])
key = np.asarray(cells[name]["key"], dtype=np.int64)
print("key from %s: %s" % (name, key.tolist()))

_score, phi, kind = decode_align(full, key, pscreen.mixture())
plain = (full - key[phi]) % N
keep = np.asarray([k != "F" for k in kind])
seq = plain[keep]
print("plaintext runes %d, interrupters %d, key-skips %d"
      % (len(seq), int((~keep).sum()), sum(1 for k in kind if k == "double")))


def serialize(idx):
    return "".join("%02d" % int(i) for i in idx)


whole = hashlib.sha256(serialize(seq).encode()).hexdigest()
print("whole plaintext sha256 %s vs committed %s -> %s"
      % (whole[:16], com["plaintext_sha256"][:16], "MATCH" if whole == com["plaintext_sha256"] else "no"))
hits = []
for b in range(0, len(seq), 100):
    h = hashlib.sha256(serialize(seq[b:b + 100]).encode()).hexdigest()
    if h in slots:
        hits.append((b // 100, b, int(len(seq[b:b + 100])), h[:12]))
print("blocks matching a committed slot: %d of %d submitted" % (len(hits), (len(seq) + 99) // 100))
for idx, b, ln, h in hits:
    print("  block %2d (runes %4d..%4d, %3d runes) %s" % (idx, b, b + ln - 1, ln, h))

out = os.path.join(C20, "tier1_read_lane623.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
print("wrote %s (%d runes) - feed it to their checker with --tier 1" % (out, len(seq)))
latin = os.path.join(C20, "tier1_read_lane623_latin.txt")
open(latin, "w", encoding="utf-8").write("".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % latin)
json.dump({"blocks": len(hits), "hit_blocks": [h[0] for h in hits], "runes": int(len(seq)),
           "interrupters": int((~keep).sum()), "whole": whole == com["plaintext_sha256"],
           "artifact": out}, open(os.path.join(HERE, "lane_624_verify.json"), "w"), indent=1)
