"""Close the loop: read the key phase off the book, and ask whether one monotone path explains the tier.

The difflib blocks where the decode equals the book are the only positions where the plaintext is known.  At those
positions the key is forced: K_i = (ciphertext_i - book_g) mod 29.  If the tier was enciphered with the period-8 key plus
occasional key-skips, then every forced K_i must be a value of that key, and the phase s_i (the key index) must be
non-decreasing as i grows, incrementing only at the skips.

So: extract the forced key at every matched position, report the key alphabet, and test monotonicity of the phase.  A
clean answer here settles which half of the tier is mechanism and which half is noise - and it decides whether the
committed hash, which is over the plaintext, is reachable at all.
"""
import difflib
import json
import os
import sys
from collections import Counter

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
pairs = []
for blk in sm.get_matching_blocks():
    for t in range(blk.size):
        pairs.append((blk.a + t, blk.b + t))
pairs = np.asarray(pairs, dtype=np.int64)
i_s, g_s = pairs[:, 0], pairs[:, 1]
forced = (core[i_s] - book[g_s]) % N
print("matched positions %d of %d" % (len(pairs), len(core)))
print("forced key values:", Counter(forced.tolist()).most_common(12))

key = list(json.load(open(os.path.join(HERE, "lane_610_phase_diag.json")))["key"]) if os.path.exists(
    os.path.join(HERE, "lane_610_phase_diag.json")) else kb.tolist()
kv = kb.tolist()
print("decoder key alphabet: %s" % kv)
in_alpha = np.isin(forced, kv)
print("forced key values inside the decoder's key alphabet: %d / %d = %.3f"
      % (int(in_alpha.sum()), len(forced), float(in_alpha.mean())))
phase = np.full(len(forced), -1, dtype=np.int64)
for s in range(L):
    phase[(forced == kb[s]) & (phase < 0)] = s
# a forced value that equals several key runes is rare (the 8 key runes are distinct), so phase is well defined
print("phase classes: %s" % Counter(phase[phase >= 0].tolist()).most_common())
mono = (np.diff(phase[phase >= 0]) >= 0)
print("phase monotone over the matched positions: %s (%d decreases of %d steps)"
      % (bool(mono.all()), int((~mono).sum()), len(mono)))
# how does the phase move in i?  report the phase after each 100-run matched position
step = max(1, len(phase) // 12)
print("phase at matched positions every %d:" % step, phase[::step].tolist())

out = {"matched": int(len(pairs)), "in_alpha": float(in_alpha.mean()),
       "phase_monotone": bool(mono.all()), "decreases": int((~mono).sum()),
       "forced_key_top": Counter(forced.tolist()).most_common(8)}
json.dump(out, open(os.path.join(HERE, "lane_612_forced_key.json"), "w"), indent=1, default=str)
print("wrote lane_612_forced_key.json")
