"""What exactly does the construction drop?  The deletion set, described.

The gated alignment says the tier-1 plaintext is the Wells passage with runes missing: the book cursor ends 231 runes ahead
while the ciphertext has only 79 spare printed runes.  If those deletions follow a rule, the plaintext can be regenerated
from the book and hashed; if they are arbitrary, the plaintext is private noise and no public text can ever reach the hash.

So describe the deleted runes: their values, whether they repeat the preceding rune (the project's own doublet-suppression
candidate), whether they are F, whether they clump, and where they sit modulo small numbers.
"""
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
chosen = np.zeros(len(core), dtype=np.int64)
for i in range(len(core) - 1, -1, -1):
    chosen[i] = i + a_off + d_ - D
    mv = int(back[i, s, d_])
    if mv == 1:
        s = (s - 1) % 8
    elif mv == 2:
        d_ -= 1
    elif mv == 3:
        d_ += 1

lo, hi = int(chosen[0]), int(chosen[-1])
used = set(int(x) for x in chosen)
skipped = [j for j in range(lo, hi + 1) if j not in used]
sk = np.asarray(skipped, dtype=np.int64)
vals = book[sk]
print("book span %d runes (%d..%d); chosen %d; skipped %d (%.1f%%)"
      % (hi - lo + 1, lo, hi, len(used), len(sk), 100.0 * len(sk) / (hi - lo + 1)))
print("skipped runes:", Counter(gp.IDX_TO_TRANS[int(v)] for v in vals).most_common(10))
print("share that repeat the previous book rune: %.3f (book baseline %.3f)"
      % (float((book[sk] == book[sk - 1]).mean()), float((book[lo + 1:hi + 1] == book[lo:hi]).mean())))
gaps = np.diff(sk)
print("gap between deletions: mean %.2f, share of consecutive deletions %.3f" % (gaps.mean(), float((gaps == 1).mean())))
for m in (2, 3, 4, 5, 7, 8, 9, 10, 12):
    h = np.bincount(sk % m, minlength=m)
    print("  mod %-2d histogram %s chi2 %.1f" % (m, h.tolist(), float(((h - h.mean()) ** 2 / h.mean()).sum())))

json.dump({"skipped": int(len(sk)), "span": [int(lo), int(hi)],
           "top": Counter(gp.IDX_TO_TRANS[int(v)] for v in vals).most_common(8),
           "repeat_prev": float((book[sk] == book[sk - 1]).mean())},
          open(os.path.join(HERE, "lane_615_deletions.json"), "w"), indent=1)
print("wrote lane_615_deletions.json")
