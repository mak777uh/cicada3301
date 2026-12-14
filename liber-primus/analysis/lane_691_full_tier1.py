"""Assemble the full tier-1 plaintext - 1800 verified runes plus the 81 the strict filter recovered - and check both hashes."""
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

N = 29
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
K = [int(x) for x in key]

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
for lo_p, hi_p, d in ((202, 205, -1), (206, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8
cipher = full[keep]
seq = (cipher - key[ph % 8]) % N
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N
head = [int(x) for x in seq[:1800]]

tail_printed = full[1807:]
j0, cp0 = int(ph[1800]) % 8, int(cipher[1799])
tails = []


def walk(i, j, cp, out, dropped):
    if i == len(tail_printed):
        tails.append((list(out), dropped))
        return
    v = int(tail_printed[i])
    p = (v - K[j % 8]) % N
    out.append(p)
    walk(i + 1, (j + 1) % 8, v, out, dropped)
    out.pop()
    if cp is not None:
        p2 = (cp - K[j % 8]) % N
        if (p2 + K[(j + 1) % 8]) % N == v:
            out.append(p2)
            walk(i + 1, (j + 2) % 8, v, out, dropped)
            out.pop()
    if v == 0:
        walk(i + 1, j, cp, out, dropped + 1)


walk(0, j0, cp0, [], 0)
print("candidate tails %d" % len(tails))

best = None
for t, dropped in tails:
    plain = head + list(t)
    body = "".join("%02d" % int(x) for x in plain)
    whole = hashlib.sha256(body.encode()).hexdigest()
    blocks = sum(1 for b in range((len(plain) + 99) // 100)
                 if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots)
    if best is None or blocks > best[0]:
        best = (blocks, len(plain), dropped, whole, plain)
print("best: %d blocks of %d, plaintext %d runes, %d dropped" % (best[0], (best[1] + 99) // 100, best[1], best[2]))
print("whole-text sha256  %s" % best[3])
print("committed sha256   %s" % com["plaintext_sha256"])
print("FULL MATCH: %s" % (best[3] == com["plaintext_sha256"]))
text = "".join(gp.IDX_TO_RUNE[int(x)] for x in best[4])
open(os.path.join(C20, "tier1_read_full.txt"), "w", encoding="utf-8").write(text)
latin = "".join(gp.IDX_TO_TRANS[int(x)] for x in best[4])
open(os.path.join(C20, "tier1_read_full_latin.txt"), "w", encoding="utf-8").write(latin)
print("wrote c20/tier1_read_full.txt (%d runes)" % len(best[4]))
print("\ntext:\n%s" % latin)
json.dump({"blocks": best[0], "len": best[1], "dropped": best[2], "whole": best[3] == com["plaintext_sha256"]},
          open(os.path.join(HERE, "lane_691_full_tier1.json"), "w"), indent=1)
