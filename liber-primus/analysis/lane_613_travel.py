"""Let the book cursor travel: how much of tier 1 does "book + period-8 key" explain, against a null?

The drift measured by the gated DP (+234 runes by the end) exceeded the 79 printed Fs that could account for it, which
suggests the plaintext is shorter than the book - but that DP was pinned to a cursor range of three runes, so its drift was
a bound, not a measurement.  This one lets the cursor travel up to 300 runes each way, which is enough to express "the
plaintext is the book with runes missing", and it is run three times:

  real    - the ciphertext against Wells at the anchor;
  shift   - the same ciphertext against the same book 6 000 runes later (nothing in common);
  permute - the same ciphertext against a shuffled copy of the passage (same rune statistics, no order).

The last two are the null: whatever a wandering cursor can harvest from unrelated text is the accidental ceiling, and only
the excess over it is explanation.  One shift costs less than one match, so the null is not free - it has to be measured.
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
book_all = translit(body)
a_off = "".join("%02d" % v for v in book_all).find(
    "".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]


def fit(cipher, book, start, D=300, dpen=8, want_path=False):
    W = 2 * D + 1
    neg = -10 ** 9
    best = np.full((8, W), neg, dtype=np.int64)
    best[0, D] = 0
    back = np.zeros((len(cipher), 8, W), dtype=np.int8)
    deltas = np.arange(W) - D
    for i in range(len(cipher)):
        c = int(cipher[i])
        gidx = i + start + deltas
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
            kidx = (i + deltas + s) % 8
            nxt[s] += np.where(ok & (r == KEY[kidx]), PAY, 0)
        best = nxt
    s, d = np.unravel_index(int(best.argmax()), best.shape)
    matches, skips, shifts, drift = 0, 0, 0, []
    for i in range(len(cipher) - 1, -1, -1):
        c = int(cipher[i])
        g = i + start + d - D
        if 0 <= g < len(book) and ((c - int(book[g])) % N) == KEY[(i + (d - D) + s) % 8]:
            matches += 1
        drift.append((i + d - D) - i)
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
    drift.reverse()
    out = {"frac": matches / len(cipher), "matches": matches, "skips": skips, "shifts": shifts}
    if want_path:
        out["drift_at"] = {str(k): int(drift[k]) for k in (0, 200, 400, 800, 1200, 1600, len(cipher) - 1)}
    return out


rng = np.random.default_rng(7)
results = {}
for name, book, start in (
        ("real", book_all, a_off),
        ("shift6000", book_all, a_off + 6000),
        ("permute", rng.permutation(book_all), a_off + 60)):
    for dpen in (8, 20):
        key = "%s_dpen%d" % (name, dpen)
        results[key] = fit(core, book, start, dpen=dpen, want_path=(name == "real" and dpen == 8))
        r = results[key]
        print("%-12s dpen %2d: explained %.4f (%d/%d), skips %4d, shifts %4d %s"
              % (name, dpen, r["frac"], r["matches"], len(core), r["skips"], r["shifts"],
                 r.get("drift_at", "")))
json.dump(results, open(os.path.join(HERE, "lane_613_travel.json"), "w"), indent=1, default=str)
print("wrote lane_613_travel.json")
