"""Read the tail as a table: for every wrecked rune, which key offset would make it match the book?

Each tail position has eight possible plaintext runes, one per key offset.  The book says which rune belongs there, so the
offset that reproduces the book letter is visible per position.  If a consistent offset covers the wrecked span, that is the
repair; if no offset matches, the rune is simply not the book's and the error is elsewhere.
"""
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
    return out


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
book = np.asarray([r for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body) for r in tr_word(m.group(0))],
                  dtype=np.int64)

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
seq = (cipher - key[ph]) % N
for _t in (12, 46):
    seq[900 + _t] = (cipher[900 + _t] - key[(ph[900 + _t] + 1) % 8]) % N

lo, hi = 1800, len(seq)
n = hi - lo
probe = seq[50:200]
best, best_off = -1, 0
for off in range(0, len(book) - 2100):
    sc = int((book[off:off + 150] == probe).sum())
    if sc > best:
        best, best_off = sc, off
print("book offset %d (probe %d/150)" % (best_off, best))
wl = max(0, best_off - 60)
win = book[wl:min(len(book), best_off + 2600)]
m = len(win)

# local alignment of the whole reading to the window, then read the tail rows
MATCH, MIS, GAP = 1.0, -1.0, -2.0
S = np.full((len(seq) + 1, m + 1), -1e18, dtype=np.float32)
S[0, :] = GAP * np.arange(m + 1)
S[:, 0] = GAP * np.arange(len(seq) + 1)
eq = seq[:, None] == win[None, :]
for i in range(1, len(seq) + 1):
    prev, cur = S[i - 1], S[i]
    cur[1:] = prev[:-1] + np.where(eq[i - 1], MATCH, MIS)
    np.maximum(cur[1:], prev[1:] + GAP, out=cur[1:])
    np.maximum(cur[1:], cur[:-1] + GAP, out=cur[1:])
i, j, map_ = len(seq), m, {}
while i > 0 and j > 0:
    cur = S[i, j]
    if abs(cur - (S[i - 1, j - 1] + (MATCH if eq[i - 1, j - 1] else MIS))) < 1e-4:
        map_[i - 1] = j - 1
        i, j = i - 1, j - 1
    elif abs(cur - (S[i - 1, j] + GAP)) < 1e-4:
        i -= 1
    else:
        j -= 1

R = gp.IDX_TO_RUNE
c = cipher[lo:hi].astype(np.int64)
p0 = ph[lo:hi].astype(np.int64)
print("\npos  ours book  offsets that reproduce the book   candits")
rows = []
for p in range(lo, hi):
    w = map_.get(p)
    if w is None:
        continue
    exp = int(win[w])
    cands = [(int(c[p - lo] - key[(p0[p - lo] + d) % 8]) % N, d) for d in range(-4, 5)]
    offs = [d for v, d in cands if v == exp]
    if int(seq[p]) != exp:
        rows.append((p - lo, int(seq[p]), exp, offs))
for r in rows:
    print("%3d  %s  %s  %s" % (r[0], R[r[1]], R[r[2]], r[3] if r[3] else "-- none in -4..4"))
print("\n%d of %d tail runes disagree with the book" % (len(rows), n))
json.dump({"rows": rows, "disagree": len(rows), "tail": n},
          open(os.path.join(HERE, "lane_666_tail_table.json"), "w"), indent=1)
print("wrote lane_666_tail_table.json")
