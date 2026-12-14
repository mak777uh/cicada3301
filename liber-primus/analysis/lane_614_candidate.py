"""Harvest the alignment's own plaintext candidate and hash it.

lane_613 showed the tier-1 ciphertext is explained 77.8% by "book rune + period-8 key" under a cursor that may travel
(far above the 18.5-26.9% null), with the cursor ending 231 runes ahead - so the construction lost runes relative to the
book, and the book's contiguous text is not the plaintext.  That alignment nevertheless *proposes* a plaintext: the book
runes it chose, in order, once per ciphertext rune.  Two things are worth measuring about that proposal:

  * how far it agrees with the decoder's independent reading (two different routes to the same text, so agreement is
    evidence and disagreement is a map of where the mechanism is still wrong);
  * whether it hashes: the checker's finish line, and the only test that cannot be argued with.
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
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
KEY = np.asarray([20, 23, 19, 24, 4, 10, 6, 3], dtype=np.int64)
PAY, PEN_S = 10, 6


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
book = translit(body)
a_off = "".join("%02d" % v for v in book).find(
    "".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]

d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
name = max(cells, key=lambda k: cells[k]["per_window"])
kb = np.asarray(cells[name]["key"], dtype=np.int64)
L = cells[name]["length"]
rec = (core - kb[np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64) % L]) % N

D, dpen = 300, 8
W = 2 * D + 1
neg = -10 ** 9
best = np.full((8, W), neg, dtype=np.int64)
best[0, D] = 0
back = np.zeros((len(core), 8, W), dtype=np.int8)
deltas = np.arange(W) - D
for i in range(len(core)):
    c = int(core[i])
    gidx = i + a_off + deltas
    ok = (gidx >= 0) & (gidx < len(book))
    p = np.where(ok, book[np.clip(gidx, 0, len(book) - 1)], 0)
    r = (c - p) % N
    prev = best
    stay = prev
    skip = np.full_like(prev, neg)
    skip[1:] = prev[:-1] - PEN_S
    skip[0] = prev[7] - PEN_S
    dm = np.full_like(prev, neg)
    dm[:, 1:] = prev[:, :-1] - dpen
    dp_ = np.full_like(prev, neg)
    dp_[:, :-1] = prev[:, 1:] - dpen
    cand = np.stack([stay, skip, dm, dp_])
    back[i] = cand.argmax(axis=0)
    nxt = cand.max(axis=0)
    for s in range(8):
        nxt[s] += np.where(ok & (r == KEY[(i + deltas + s) % 8]), PAY, 0)
    best = nxt

s, d_ = np.unravel_index(int(best.argmax()), best.shape)
state = np.zeros(len(core), dtype=np.int64)   # book index chosen at each ciphertext position
phase = np.zeros(len(core), dtype=np.int64)
for i in range(len(core) - 1, -1, -1):
    state[i] = i + a_off + d_ - D
    phase[i] = (i + (d_ - D) + s) % 8
    mv = int(back[i, s, d_])
    if mv == 1:
        s = (s - 1) % 8
    elif mv == 2:
        d_ -= 1
    elif mv == 3:
        d_ += 1

cand_plain = book[np.clip(state, 0, len(book) - 1)]
agree = float((cand_plain == rec).mean())
print("alignment's plaintext vs the decoder's reading: %.4f agreement" % agree)
print("alignment :", gp.indices_to_translit(cand_plain[:120], ""))
print("decoder   :", gp.indices_to_translit(rec[:120], ""))

slots = set(json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]["block_hashes_padded"])
whole = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]["plaintext_sha256"]


def test(seq, label):
    s_ = "".join("%02d" % int(v) for v in seq)
    hits = 0
    for b in range(0, len(seq), 100):
        if hashlib.sha256("".join("%02d" % int(v) for v in seq[b:b + 100]).encode()).hexdigest() in slots:
            hits += 1
    print("%-24s %d runes, whole %s, blocks %d" %
          (label, len(seq), "MATCH" if hashlib.sha256(s_.encode()).hexdigest() == whole else "no", hits))
    return hits


hits = test(cand_plain, "alignment plaintext")
json.dump({"agree_with_decoder": agree, "block_hits": hits,
           "first": gp.indices_to_translit(cand_plain[:200], "")},
          open(os.path.join(HERE, "lane_614_candidate.json"), "w"), indent=1)
print("wrote lane_614_candidate.json")
