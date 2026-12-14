"""Ask the right question: is the tail a subsequence of the book passage within the eight values the key allows?

Every earlier tail sweep assumed the phase is smooth - one span, two spans, three - but the phase path that reproduces the
first eighteen blocks is not smooth at all: decode_align puts fifty extra key steps into it, so at each position the plaintext
can be any of eight runes and no smoothness argument applies.  What does constrain the tail is the book: the plaintext is the
book's sentence with words dropped, so it should be a subsequence of the passage, and every position's letter must be one the
key can actually supply.  Both conditions together are a matching problem, and a match that consumes the whole tail is a
candidate whose hash settles it.
"""
import hashlib
import itertools
import json
import os
import re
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
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))


def tr_word(w):
    out, up, i = [], w.upper(), 0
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
    return tuple(out)


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
words = []
for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body):
    rs = tr_word(m.group(0))
    if rs:
        words.append((m.group(0).upper(), tuple(rs)))
start = None
for i in range(len(words) - 10):
    if words[i][0] == "WHAT" and words[i + 1][0] == "IS" and words[i + 2][0] == "MEANT":
        start = i
        break
seq = []
for k in range(start + 1, min(start + 40, len(words))):
    seq.append(words[k][1])
    if len(seq) > 3 and words[k][0] == "IT":
        break
passage = list(tr_word("T")) + [r for w in seq for r in w]
print("passage %d runes from the T of WHAT" % len(passage), flush=True)

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
cipher = full[keep]
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
for lo_p, hi_p, d in ((202, 208, -1), (428, 429, 1), (461, 465, 1)):
    ph[lo_p:hi_p] = (ph[lo_p:hi_p] + d) % 8

lo = 1800
c = cipher[lo:].astype(np.int64)
p0 = ph[lo:].astype(np.int64)
L = len(c)
CANDS = [set(int((c[i] - key[(p0[i] + d) % 8]) % N) for d in range(8)) for i in range(L)]
print("tail %d runes, %d passage runes" % (L, len(passage)), flush=True)

# DP: match tail position i to passage position j, allowing skips in the passage and up to MMIS substitutions
MMIS = 3
INF = 10 ** 9
best = np.full((len(passage) + 1, L + 1), INF, dtype=np.int32)
best[0, 0] = 0
choice = np.full((len(passage) + 1, L + 1), -1, dtype=np.int8)
for j in range(1, len(passage) + 1):
    best[j, 0] = 0
    for i in range(1, L + 1):
        v = best[j - 1, i]                       # skip this passage rune
        cst = 0 if passage[j - 1] in CANDS[i - 1] else 1
        w = best[j - 1, i - 1] + cst             # match it
        if w < v:
            v = w
            choice[j, i] = 1
        if v < best[j, i]:
            best[j, i] = v
        else:
            choice[j, i] = 0
score = best[len(passage), L]
print("minimal substitutions for a full-length match: %s" % ("impossible" if score >= INF else score), flush=True)
if score < INF:
    i, j = L, len(passage)
    runes = []
    while i > 0:
        if choice[j, i] == 1:
            runes.append(passage[j - 1])
            i -= 1
            j -= 1
        else:
            j -= 1
    runes.reverse()
    s = "".join("%02d" % int(x) for x in runes)
    got = hashlib.sha256(s.encode()).hexdigest()
    print("subsequence candidate: %s" % "".join(gp.IDX_TO_TRANS[int(x)] for x in runes), flush=True)
    print("hash in slots: %s" % (got in slots), flush=True)
    json.dump({"score": int(score), "text": "".join(gp.IDX_TO_TRANS[int(x)] for x in runes),
               "hit": got in slots}, open(os.path.join(HERE, "lane_678_tail_subseq.json"), "w"), indent=1)
else:
    json.dump({"score": None}, open(os.path.join(HERE, "lane_678_tail_subseq.json"), "w"), indent=1)
print("wrote lane_678_tail_subseq.json")
