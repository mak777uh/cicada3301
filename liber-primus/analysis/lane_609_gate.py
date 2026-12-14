"""Validation gate for the exact-fit DP, then the real measurement.

The project's own rule (ARMADA doctrine) is that a decoder is worthless until it is shown to recover a planted truth it
was not told.  lane_607b's DP reported 12-15% explained runes against the book, which is either the truth about the
benchmark's plaintext or a bug; those two readings are indistinguishable without a planted control.

So: encrypt a known stretch of the book with the period-8 key, plant 3% key-skips and a start offset, then run the very
same DP.  If it recovers ~100% of the runes at the planted offset and phase, the machinery is sound and the low score on
the real tier-1 ciphertext is a statement about the plaintext.  If it does not, nothing it says about the real file counts.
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
KEY = np.asarray([4, 10, 6, 3, 20, 23, 19, 24], dtype=np.int64)
PAY, PEN_S, PEN_D = 10, 6, 40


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


def fit(cipher, key, start, D=3, dpen=PEN_D):
    """DP over (phase, delta); crib cursor at i is start + delta. Returns (frac, skips, shifts)."""
    W = 2 * D + 1
    best = np.full((8, W), -10 ** 9, dtype=np.int64)
    best[0, D] = 0
    back = np.zeros((len(cipher), 8, W), dtype=np.int8)
    for i in range(len(cipher)):
        c = int(cipher[i])
        gidx = i + start + np.arange(W) - D
        ok = (gidx >= 0) & (gidx < len(crib))
        p = np.where(ok, crib[np.clip(gidx, 0, len(crib) - 1)], 0)
        prev = best
        stay = prev
        skip = np.full_like(prev, -10 ** 9)
        skip[1:] = prev[:-1] - PEN_S
        skip[0] = prev[7] - PEN_S
        dm = np.full_like(prev, -10 ** 9)
        dm[:, 1:] = prev[:, :-1] - dpen
        dp_ = np.full_like(prev, -10 ** 9)
        dp_[:, :-1] = prev[:, 1:] - dpen
        cand = np.stack([stay, skip, dm, dp_])
        back[i] = cand.argmax(axis=0)
        nxt = cand.max(axis=0)
        for s2 in range(8):
            # phase follows the PLAINTEXT index, which is i + delta, not i
            kidx = (i + (np.arange(W) - D) + s2) % 8
            k = key[kidx]
            nxt[s2] += np.where(ok & (((c - p) % N) == k), PAY, 0)
        best = nxt
    s, d = np.unravel_index(int(best.argmax()), best.shape)
    matches = skips = shifts = 0
    for i in range(len(cipher) - 1, -1, -1):
        c = int(cipher[i])
        g = i + start + d - D
        if 0 <= g < len(crib) and ((c - int(crib[g])) % N) == key[(i + (d - D) + s) % 8]:
            matches += 1
        mv = int(back[i, s, d])
        if mv == 1:
            s = (s - 1) % 8
            skips += 1
        elif mv == 2:
            d -= 1
            shifts += 1
        elif mv == 3:
            d += 1
            shifts += 1
    return matches / len(cipher), matches, skips, shifts


# ---- gate: plant 3% key-skips into a known passage and demand near-perfect recovery ----
rng = np.random.default_rng(3301)
L = 800
plant_off = a_off + 40
P = crib[plant_off:plant_off + L]
C = np.empty(L, dtype=np.int64)
phase = 0
planted = 0
for i, p in enumerate(P):
    C[i] = (p + KEY[(i + phase) % 8]) % N
    if rng.random() < 0.03:
        phase += 1
        planted += 1
frac, m, sk, sh = fit(C, KEY, plant_off)
print("GATE  planted skips %d, offset %d -> explained %.4f (%d/%d), skips found %d, shifts %d"
      % (planted, plant_off, frac, m, L, sk, sh))

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
out = {"gate": {"planted_skips": int(planted), "frac": frac, "skips": sk, "shifts": sh}}
for name, cin in (("printed", full), ("core", core)):
    frac, m, sk, sh = fit(cin, KEY, a_off)
    out[name] = {"frac": frac, "matches": m, "skips": sk, "shifts": sh}
    print("REAL  %-8s explained %.4f (%d/%d), skips %d, shifts %d" % (name, frac, m, len(cin), sk, sh))
json.dump(out, open(os.path.join(HERE, "lane_609_gate.json"), "w"), indent=1)
print("wrote lane_609_gate.json")
