"""Refine the tier-1 read: sweep the decoder's priors and the key rotation, and hash every variant against the commitments.

The read is visibly English - "WAS EXPOUNDING A ... MATTER TO US ... PALE FACE WAS FLUSHED AND BURNT FIRE BRIGHTLY AND THE
SOFT RADIANCE OF THE INCANDESCENT ..." - at -11.58 nats per window, yet no 100-rune block matches.  A block matches only if
all hundred runes are right, so a handful of wrong repair decisions would produce exactly this: readable, and nothing
credited.

So this sweeps the two priors the decoder carries (the F probability and the drop probability) and every rotation of the
climbed key, and hashes both commitment conventions for each variant.  Any matched block is partial credit under the
benchmark's own rules and would confirm the read is exact in that block.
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
OUT = os.path.join(HERE, "lane_594_c20_refine.json")

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
tiers = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(tiers["block_hashes_padded"])
whole_target = tiers["plaintext_sha256"]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]


def ser(idx):
    return "".join("%02d" % int(v) for v in idx)


def score_variant(idx):
    h = hashlib.sha256(ser(idx).encode()).hexdigest()
    blocks = [hashlib.sha256(ser(idx[i:i + 100]).encode()).hexdigest() for i in range(0, len(idx), 100)]
    return h == whole_target, sum(b in slots for b in blocks), len(blocks)


def interleave(rec):
    out, k = [], 0
    for v in full:
        if v == F:
            out.append(F)
        else:
            out.append(int(rec[k]))
            k += 1
    return np.asarray(out, dtype=np.int64)


best = {"blocks": -1}
results = []
for name in sorted(d["cells"], key=lambda k: -d["cells"][k]["per_window"])[:3]:
    L = d["cells"][name]["length"]
    kb = np.asarray(d["cells"][name]["key"], dtype=np.int64)
    for p_f in (0.020, 0.028, 0.036, 0.045, 0.055):
        for p_drop in (0.020, 0.028, 0.036, 0.045):
            _v, phi, _k = decode_align(core, kb, QLOG, p_f=p_f, p_drop=p_drop)
            phi = np.asarray(phi, dtype=np.int64)
            for r in range(L):
                rec = (core - kb[(phi + r) % L]) % N
                for tag, seq in (("stripped", rec), ("interleaved", interleave(rec))):
                    whole, nb, nblk = score_variant(seq)
                    results.append(dict(cell=name, L=L, p_f=p_f, p_drop=p_drop, rot=r, tag=tag,
                                        blocks=nb, of=nblk, whole=bool(whole)))
                    if nb > best["blocks"] or (nb == best["blocks"] and whole and not best.get("whole")):
                        best = dict(results[-1])
                    if nb:
                        print("MATCH %s rot %d %s: %d/%d blocks, whole %s (p_f %.3f p_drop %.3f)"
                              % (name, r, tag, nb, nblk, whole, p_f, p_drop), flush=True)
print("best:", best)
json.dump({"results": results, "best": best, "cells": list(d["cells"])}, open(OUT, "w"), indent=2, sort_keys=True)
