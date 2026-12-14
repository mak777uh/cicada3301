"""The decisive fit: does the tier-1 ciphertext match Wells ch. I under *some* key-skip path?

Everything so far measured the decode under one fixed assumption (F stripped, period-8 key, greedy repair).  The
published commitments rule out the book verbatim under both plausible window lengths, which leaves two readings that a
fixed-assumption decode cannot separate: our mechanism is ~8% wrong, or the benchmark's plaintext is an edited Wells
text.  The crib gives the one thing the corpus never had - an external reference - so this lane asks the question
directly instead of through English-likeness:

    does there exist a monotone alignment of the ciphertext onto Wells ch. I, a per-rune key advance (0 or 1 extra
    steps, a key-skip), and a small drift of the crib cursor, such that nearly every ciphertext rune equals
    plaintext + key?

That is a shortest-path problem over states (i, s, delta): i the ciphertext index, s the number of key-skips taken so
far (0..7, since the key is period 8), delta = crib position - i.  Every match pays 10, every change of s or delta costs
1, so a path only detours if the detour buys matches.  If the plaintext really is the book, the optimum matches ~100%;
if it is an edited text, it stalls at the decode's current rate and the residual stays unexplained by any mechanism.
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

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
KEY = [4, 10, 6, 3, 20, 23, 19, 24]
DMAX = 60
PEN = 1
PAY = 10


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
a_off = "".join("%02d" % v for v in crib).find("".join("%02d" % v for v in anchor)) // 2

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)


def fit(cipher, label, base, key, span_from, span_to):
    """DP over (i, s, delta); returns (best score, matches, path stats)."""
    g0 = span_from  # crib cursor at i = 0 is span_from + delta
    best = np.full((8, 2 * DMAX + 1), -10 ** 9, dtype=np.int64)
    best[0 if base == 0 else 0, DMAX] = 0
    back = np.zeros((len(cipher), 8, 2 * DMAX + 1), dtype=np.int8)  # packed move
    for i in range(len(cipher)):
        c = int(cipher[i])
        gidx = i + span_from + (np.arange(2 * DMAX + 1) - DMAX)
        ok_g = (gidx >= 0) & (gidx < span_to)
        p = np.where(ok_g, crib[np.clip(gidx, 0, len(crib) - 1)], -1)
        # match table per (s, delta): residual equals key[(i + s) % 8]
        ph = (i + np.arange(8)) % 8
        match = np.zeros((8, 2 * DMAX + 1), dtype=np.int64)
        for s in range(8):
            k = key[int(ph[s])]
            match[s] = np.where(ok_g & (p >= 0) & (((c - p) % N) == k), PAY, 0)
        # s may stay or increase by 1; delta may stay or shift by +-1
        prev = best
        shifted = np.full_like(prev, -10 ** 9)
        shifted[1:, :] = prev[:-1, :] - PEN                     # s + 1
        stay = prev.copy()
        dm = np.full_like(prev, -10 ** 9)
        dm[:, 1:] = prev[:, :-1] - PEN                          # delta + 1
        dp_ = np.full_like(prev, -10 ** 9)
        dp_[:, :-1] = prev[:, 1:] - PEN                         # delta - 1
        cand = np.stack([stay, shifted, dm, dp_])               # 4 x 8 x D
        choice = cand.argmax(axis=0)
        best = cand.max(axis=0) + match
        back[i] = choice
    flat = int(best.argmax())
    s_end, d_end = np.unravel_index(flat, best.shape)
    score = int(best[s_end, d_end])
    # walk back
    s, d = int(s_end), int(d_end)
    matches = 0
    skips = 0
    shifts = 0
    for i in range(len(cipher) - 1, -1, -1):
        c = int(cipher[i])
        g = i + span_from + d - DMAX
        if 0 <= g < len(crib) and ((c - int(crib[g])) % N) == key[(i + s) % 8]:
            matches += 1
        mv = int(back[i, s, d])
        if mv == 1:
            s -= 1
            skips += 1
        elif mv == 2:
            d -= 1
            shifts += 1
        elif mv == 3:
            d += 1
            shifts += 1
    print("%-26s matches %4d / %d = %.4f   key-skips %4d   cursor shifts %4d"
          % (label, matches, len(cipher), matches / len(cipher), skips, shifts))
    return matches / len(cipher), skips, shifts


core = full[full != F]
span_from, span_to = a_off - DMAX, a_off + 2600
res = {}
for sig in (1, -1):
    key = [(-v) % N if sig < 0 else v for v in KEY]
    for lbl, cin in (("1889 printed", full), ("1810 F-stripped", core)):
        for rot in range(0, 8, 4):
            k2 = key[rot:] + key[:rot]
            r = fit(cin, "%s sign%+d rot%d" % (lbl, sig, rot), 0, k2, span_from, span_to)
            res["%s_sign%d_rot%d" % (lbl, sig, rot)] = r
json.dump(res, open(os.path.join(HERE, "lane_607_exact_fit.json"), "w"), indent=1)
print("wrote lane_607_exact_fit.json")
