"""Read the filter's rule off the confident runs, instead of guessing it.

The book gives the plaintext at the positions where the decode agrees with it, and there the key is forced: k_i =
cipher_i - book_{g(i)}.  Inside a long run of such positions our model's phase must be constant-modulo-8, and the run
boundaries are exactly where something happened - a skip, or one of the benchmark's edits.  So the filter's rule can be
read rather than searched:

  * inside every confident run, check the key is one fixed rotation of the eight runes and no skip occurred;
  * at every boundary between runs, ask whether the phase advanced by the number of runes consumed (no skip) or by one
    more (a skip), and whether a ciphertext doublet sits at that boundary.

If skips line up with ciphertext doublets, the filter is the output-doublet rule and its exact probability is measurable
from how many doublets went suppressed.  If they do not, the filter compares something else and the boundaries say what.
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

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
KEY = [20, 23, 19, 24, 4, 10, 6, 3]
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
key = np.asarray(KEY, dtype=np.int64)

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
    skip = np.full_like(prev, neg)
    skip[1:] = prev[:-1] - PEN_S
    skip[0] = prev[7] - PEN_S
    dm = np.full_like(prev, neg)
    dm[:, 1:] = prev[:, :-1] - dpen
    dp_ = np.full_like(prev, neg)
    dp_[:, :-1] = prev[:, 1:] - dpen
    cand = np.stack([prev, skip, dm, dp_])
    back[i] = cand.argmax(axis=0)
    nxt = cand.max(axis=0)
    for s in range(8):
        nxt[s] += np.where(ok & (r == key[(i + deltas + s) % 8]), PAY, 0)
    best = nxt

s, d = np.unravel_index(int(best.argmax()), best.shape)
gpath = np.zeros(len(core), dtype=np.int64)
for i in range(len(core) - 1, -1, -1):
    gpath[i] = i + a_off + d - D
    mv = int(back[i, s, d])
    if mv == 1:
        s = (s - 1) % 8
    elif mv == 2:
        d -= 1
    elif mv == 3:
        d += 1

gp_ok = (gpath >= 0) & (gpath < len(book))
matched = np.zeros(len(core), dtype=bool)
matched[gp_ok] = (core[gp_ok] - book[gpath[gp_ok]]) % N == key[(np.arange(len(core)) + gpath - np.arange(len(core)))[gp_ok] % 8] if False else False
# a position is explained when cipher - book equals a key rune (phase to be read from the run)
resid = np.full(len(core), -1, dtype=np.int64)
resid[gp_ok] = (core[gp_ok] - book[gpath[gp_ok]]) % N
matched = np.isin(resid, key)
print("positions explained by any key rune: %d of %d (%.3f)" % (matched.sum(), len(core), matched.mean()))

runs, start = [], None
for i, m in enumerate(matched):
    if m and start is None:
        start = i
    elif not m and start is not None:
        runs.append((start, i))
        start = None
if start is not None:
    runs.append((start, len(core)))
long_runs = [r for r in runs if r[1] - r[0] >= 12]
print("runs: %d total, %d of length >= 12, longest %d" % (len(runs), len(long_runs), max(r[1] - r[0] for r in runs)))

# inside each long run: is the residual one fixed rotation of the key cycle?
clean = 0
for a, b in long_runs:
    phases = [KEY.index(int(resid[i])) for i in range(a, b)]
    ok = all((phases[t] - phases[0]) % 8 == t % 8 for t in range(len(phases)))
    clean += int(ok)
print("long runs whose key advances exactly one step per rune: %d / %d" % (clean, len(long_runs)))

# boundaries between consecutive long runs
bounds = []
for (a1, b1), (a2, b2) in zip(long_runs, long_runs[1:]):
    di = a2 - b1
    dg = int(gpath[a2] - gpath[b1 - 1])
    ph1 = KEY.index(int(resid[b1 - 1]))
    ph2 = KEY.index(int(resid[a2]))
    step = (ph2 - ph1) % 8
    dbl = [(b1 + t) for t in range(di) if b1 + t - 1 >= 0 and core[b1 + t] == core[b1 + t - 1]]
    bounds.append({"gap_i": int(di), "gap_g": int(dg), "phase_step": int(step), "doublets_in_gap": dbl})
print("\nfirst 12 boundaries (gap in ciphertext, gap in book, phase step, ciphertext doublets inside the gap):")
for b in bounds[:12]:
    print("  %s" % b)
steps = Counter(b["phase_step"] for b in bounds)
print("phase step distribution at boundaries:", steps.most_common())
withdbl = sum(1 for b in bounds if b["doublets_in_gap"])
print("boundaries with a ciphertext doublet inside the gap: %d of %d; phase step 2 there: %d"
      % (withdbl, len(bounds),
         sum(1 for b in bounds if b["doublets_in_gap"] and b["phase_step"] == 2)))
json.dump({"explained": float(matched.mean()), "runs": len(runs), "long_runs": len(long_runs),
           "clean_runs": clean, "bounds": bounds[:80], "steps": steps.most_common()},
          open(os.path.join(HERE, "lane_621_filter_rule.json"), "w"), indent=1)
print("wrote lane_621_filter_rule.json")
