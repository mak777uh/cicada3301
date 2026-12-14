"""Exact-fit DP, corrected: the key phase wraps, and the crib cursor may not wander for free.

lane_607 let both the phase counter stop at 8 skips and the cursor drift at a cost of 1, so it "aligned" the text to
itself wherever a coincidence paid 10 - the 30% it reported is the accidental rate, not a measurement.  Two fixes:

  * the key phase is modular: a skip takes phase p -> p+1 (mod 8), so any number of skips is reachable;
  * a cursor move costs enough (CURSOR_PEN) that it is only worth making where a real insertion/deletion sits; the run
    with the cursor pinned at 0 is reported first, since that is the strict "the plaintext is this very passage" model.

Reported: the fraction of ciphertext runes explained as plaintext + key under the best admissible path, i.e. the ceiling
any mechanism of this family can reach against the book.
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
PAY, SKIP_PEN = 10, 6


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


def fit(cipher, key, dmove, dpen, start_delta=0):
    """DP over (phase 0..7, delta in [-dmove, dmove]); delta changes cost dpen."""
    D = 2 * dmove + 1
    best = np.full((8, D), -10 ** 9, dtype=np.int64)
    best[0, dmove + start_delta] = 0
    back = np.zeros((len(cipher), 8, D), dtype=np.int8)
    for i in range(len(cipher)):
        c = int(cipher[i])
        gidx = i + a_off + np.arange(D) - dmove
        ok = (gidx >= 0) & (gidx < len(crib))
        p = np.where(ok, crib[np.clip(gidx, 0, len(crib) - 1)], 0)
        match = np.empty((8, D), dtype=np.int64)
        for s in range(8):
            k = key[(i + s) % 8]
            match[s] = np.where(ok & (((c - p) % N) == k), PAY, 0)
        prev = best
        stay = prev.copy()
        skip = np.empty_like(prev)
        skip[0] = prev[7] - SKIP_PEN
        skip[1:] = prev[:-1] - SKIP_PEN
        cands = [stay, skip]
        if dmove:
            dm = np.full_like(prev, -10 ** 9)
            dm[:, 1:] = prev[:, :-1] - dpen
            dp_ = np.full_like(prev, -10 ** 9)
            dp_[:, :-1] = prev[:, 1:] - dpen
            cands += [dm, dp_]
        cand = np.stack(cands)
        back[i] = cand.argmax(axis=0)
        best = cand.max(axis=0) + match
    s, d = np.unravel_index(int(best.argmax()), best.shape)
    score = int(best[s, d])
    matches = skips = shifts = 0
    for i in range(len(cipher) - 1, -1, -1):
        c = int(cipher[i])
        g = i + a_off + d - dmove
        if 0 <= g < len(crib) and ((c - int(crib[g])) % N) == key[(i + s) % 8]:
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
    return {"matches": matches, "frac": matches / len(cipher), "skips": skips,
            "shifts": shifts, "score": score, "end_delta": int(d) - dmove}


core = full[full != F]
out = {}
for sig in (1, -1):
    key = [(-v) % N if sig < 0 else v for v in KEY]
    for name, cin in (("printed1889", full), ("core1810", core)):
        for dmove, dpen in ((0, 0), (2, 40)):
            r = fit(cin, key, dmove, dpen)
            tag = "%s_sign%+d_d%d" % (name, sig, dmove)
            out[tag] = r
            print("%-22s matches %4d/%4d = %.4f  skips %4d  shifts %4d  end_delta %d"
                  % (tag, r["matches"], len(cin), r["frac"], r["skips"], r["shifts"], r["end_delta"]))

json.dump(out, open(os.path.join(HERE, "lane_607b_exact_fit.json"), "w"), indent=1)
print("wrote lane_607b_exact_fit.json")
