"""Beam-search the phase path inside each failing block, and let the committed hash pick the winner.

The repair family that fixed four blocks - a canceling pair of phase shifts - is a hypothesis about *which* errors occur:
one skip sitting in the wrong place.  Blocks 2, 4, 9 and 18 resist it, so the hypothesis is replaced by a search over whole
paths.

The problem makes that search exact and small:

  * the phase entering a failing block is known, because the block before it hashes and therefore its path is right;
  * the phase leaving it is known too, from the repaired block that follows;
  * inside, every ciphertext rune gives plaintext = ciphertext - key[phase], and a skip only moves the phase, never the
    correspondence between ciphertext and plaintext.  So a candidate reading is a path of 100 phases with 3 choices a step
    (advance the key by 1, 2 or 3 symbols).

A beam keeps the 4 000 best paths under the quadgram model at every step - the language model is only a heuristic, the oracle
is the block hash - and then every surviving path's 100 runes are hashed against the committed slot set.  If the plaintext
inside the block is English (it is Wells), the true path scores well enough to stay in the beam.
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
BEAM = 12000

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (full[src] - key[ph]) % N


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base_hits = hits_of(seq)
nb = (len(seq) + 99) // 100
bad = [b for b in range(nb) if b not in base_hits]
print("base: %d of %d blocks, failing %s" % (len(base_hits), nb, bad))


def beam_block(b):
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    cipher = [int(c) for c in full[src[lo:hi]]]
    start = int(ph[lo])
    end = int(ph[hi]) if hi < len(seq) else None
    # each entry: (score, phase_after, last3 tuple, path bytes)
    beam = []
    for step in range(1, 9):
        p0 = (cipher[0] - int(key[(start + step - 1) % 8])) % N
        beam.append((0.0, (start + step - 1) % 8 + 1, (0, 0, p0), bytes([p0])))
    for idx in range(1, len(cipher)):
        c = cipher[idx]
        cand = []
        for sc, ph_prev, (r1, r2, r3), path in beam:
            for step in range(1, 9):
                ph_now = (ph_prev + step) % 8
                p = (c - int(key[ph_now])) % N
                nsc = sc + float(QLOG[r1 * N ** 3 + r2 * N ** 2 + r3 * N + p])
                cand.append((nsc, ph_now, (r2, r3, p), path + bytes([p])))
        cand.sort(key=lambda x: -x[0])
        beam = cand[:BEAM]
    found = []
    for sc, ph_now, _last, path in beam:
        if end is not None and (ph_now + 1) % 8 != end % 8:
            continue
        cand_seq = np.frombuffer(path, dtype=np.uint8).astype(np.int64)
        if len(cand_seq) != hi - lo:
            continue
        if hashlib.sha256(ser(cand_seq).encode()).hexdigest() in slots:
            found.append((b, float(sc), cand_seq.copy()))
    return found


fixed = {}
for b in bad:
    found = beam_block(b)
    if found:
        b0, sc, cand = found[0]
        lo = b0 * 100
        seq[lo:lo + len(cand)] = cand
        fixed[b] = sc
        print("  block %2d FIXED in the beam (score %.1f)" % (b, sc))
    else:
        print("  block %2d: no path in the beam hashes" % b)

hits = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s, %d runes"
      % (len(hits), (len(seq) + 99) // 100, hits, whole, len(seq)))
out = os.path.join(C20, "tier1_read_lane637.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane637_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": hits, "fixed": fixed, "whole": bool(whole), "artifact": out},
          open(os.path.join(HERE, "lane_637_beam8.json"), "w"), indent=1)
print("wrote lane_637_beam8.json")
