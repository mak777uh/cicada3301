"""Page boundaries: does the key phase restart where the tier's pages break?

Fifteen blocks hash exactly and four do not, and the four resist every path-level repair inside themselves.  That pattern is
not what a misplaced skip looks like - it is what a *discontinuity* looks like: if the encoder restarted the key at a page
boundary, every block after that boundary carries a constant phase offset, and a continuous phase is wrong from the boundary
until something else re-aligns it.

Tier 1 is eight pages of 214-272 printed runes, so this is testable directly.  The search walks the page breaks in order and,
at each, tries every phase offset 0..7 for everything after it, keeping the offset only if it buys committed blocks:

    shift the ciphertext-space phase array at the break by d, rebuild the plaintext, count committed 100-rune blocks matched

If the tier restarts its key per page, this recovers the per-page phases and the count jumps above 15; if not, the count stays
and the hypothesis dies for the price of one command.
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
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)

# ciphertext-space phase array, with the repair pairs of lane_628 already applied
ph_full = phi.copy()
plain_pos = {int(s): i for i, s in enumerate(src)}      # ciphertext index -> plaintext index
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    start_ct = int(src[lo + i1])
    stop_ct = int(src[min(lo + i2, len(src) - 1)])
    ph_full[start_ct:stop_ct] = (ph_full[start_ct:stop_ct] + s1) % 8


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def plain_of(ph_ct):
    return (full[src] - key[ph_ct[src] % 8]) % N


def hits_of(seq):
    return [b // 100 for b in range(0, len(seq), 100)
            if hashlib.sha256(ser(seq[b:b + 100]).encode()).hexdigest() in slots]


seq = plain_of(ph_full)
base = hits_of(seq)
print("start: %d of %d blocks %s" % (len(base), (len(seq) + 99) // 100, base))

# page breaks in printed-rune space
pos, breaks = 0, []
for ch in txt:
    if ch in gp.RUNE_TO_IDX:
        pos += 1
    elif ch == "%":
        breaks.append(pos)
print("page breaks at printed runes:", breaks)

chosen = []
for br in breaks:
    cur_hits = len(hits_of(plain_of(ph_full)))
    best = None
    for d in range(1, 8):
        trial = ph_full.copy()
        trial[br:] = (trial[br:] + d) % 8
        h = hits_of(plain_of(trial))
        if best is None or len(h) > best[0]:
            best = (len(h), d, h)
    if best and best[0] > cur_hits:
        ph_full[br:] = (ph_full[br:] + best[1]) % 8
        chosen.append((int(br), int(best[1]), int(best[0])))
        print("  break %4d: shift %+d -> %d blocks %s" % (br, best[1], best[0], best[2]))
    else:
        print("  break %4d: no shift buys blocks (best %s vs %d)" % (br, best[0] if best else "-", cur_hits))

seq = plain_of(ph_full)
final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s, %d runes"
      % (len(final), (len(seq) + 99) // 100, final, whole, len(seq)))
out = os.path.join(C20, "tier1_read_lane633.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane633_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
np.save(os.path.join(HERE, "lane_633_phase.npy"), ph_full)
json.dump({"hits": final, "chosen": chosen, "whole": bool(whole), "artifact": out, "breaks": breaks},
          open(os.path.join(HERE, "lane_633_page_phase.json"), "w"), indent=1)
print("wrote lane_633_page_phase.json")
