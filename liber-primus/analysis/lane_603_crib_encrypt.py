"""Is the tier-1 plaintext the Wells crib verbatim, enciphered with the period-8 key?

The gapped alignment in lane_602 is tautological where it succeeds (a matched pair is by definition core - crib = key),
so this lane tests the hypothesis without reference to the decode: put the crib at the anchor, encrypt it with the
period-8 key (4,10,6,3,20,23,19,24) and compare rune by rune with the ciphertext.

Two things then become visible at once:
  * how far the two agree under the plain "same index, same phase" assumption;
  * whether the disagreements are isolated (repair/skip events that shift the phase from that point on) or scattered
    (the plaintext really is an edited text).

Also checks the F runes: if every ciphertext F sits on a crib F, then F is a literal plaintext rune, not an interrupter.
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

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
KEY = [4, 10, 6, 3, 20, 23, 19, 24]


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

anchor = translit("was expounding a recondite matter to us")
a_s = "".join("%02d" % v for v in anchor)
c_s = "".join("%02d" % v for v in crib)
a_off = c_s.find(a_s) // 2  # rune offset, not character offset
print("anchor rune offset %d" % a_off)
print("crib at anchor:", gp.indices_to_translit(crib[a_off:a_off + 90], " "))

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
print("ciphertext printed %d, core %d, F %d" % (len(full), len(core), int((full == F).sum())))

# ---- F positions: are they crib F runes? ---------------------------------------------------------
f_pos = np.flatnonzero(full == F)
crib_f = np.flatnonzero(crib[a_off:a_off + len(full)] == F)
print("first ciphertext F at %s; first crib F after anchor at %s" % (f_pos[:10].tolist(), crib_f[:10].tolist()))
hit = int(np.isin(f_pos, crib_f).sum())
print("ciphertext F positions that are crib F positions: %d / %d" % (hit, len(f_pos)))

# ---- encrypt the crib with the period-8 key and compare -------------------------------------------
key = np.asarray(KEY, dtype=np.int64)
for name, shifted in (("fill+i", (a_off + np.arange(len(core))) % 8),
                      ("fill0", np.arange(len(core)) % 8)):
    if shifted.max() > 7:
        continue
    enc = (crib[a_off:a_off + len(core)] + key[shifted]) % N
    same = int((enc == core).sum())
    print("%-6s agreement %d/%d = %.4f" % (name, same, len(core), same / len(core)))

enc = (crib[a_off:a_off + len(core)] + key[np.arange(len(core)) % 8]) % N
bad = np.flatnonzero(enc != core)
print("first 40 disagreements at:", bad[:40].tolist())
runs, prev = [], None
for b in bad.tolist():
    if prev is None or b != prev + 1:
        runs.append([b, 1])
    else:
        runs[-1][1] += 1
    prev = b
print("disagreement runs: %d, lengths %s" % (len(runs), [r[1] for r in runs[:40]]))
print("isolated single-run disagreements: %d" % sum(1 for r in runs if r[1] == 1))

# what the ciphertext actually is, at the disagreement positions
print("at disagreements: core vs crib+key")
for b in bad[:16]:
    print("  %4d core %2d  crib %2d + key %2d = %2d  (%s vs %s)"
          % (b, core[b], crib[a_off + b], key[b % 8], enc[b],
             gp.IDX_TO_TRANS[int(core[b])], gp.IDX_TO_TRANS[int(crib[a_off + b])]))

json.dump({"anchor": int(a_off),
           "agreement_fill0": float((((crib[a_off:a_off + len(core)] + key[np.arange(len(core)) % 8]) % N) == core).mean()),
           "disagreements": int(len(bad)), "runs": len(runs),
           "single_runs": int(sum(1 for r in runs if r[1] == 1)),
           "f_hits": int(hit), "f_total": int(len(f_pos))},
          open(os.path.join(HERE, "lane_603_crib_encrypt.json"), "w"), indent=1)
