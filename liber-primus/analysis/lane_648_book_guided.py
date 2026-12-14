"""Align the whole reading against the book rune-by-rune, so the book itself localises the errors.

The word dictionary can only flag a wrong rune when it destroys a word; a wrong rune inside a real word hides.  The book does
not hide it: the tier-1 plaintext is a continuous passage of Wells, so every rune has an expected value from the book.  This
aligns the 1882-rune reading against the book with a full rune-level DP (no word difflib, no phase forcing), prints the
differing positions inside each failing block with both letters, and then enumerates substitutions at exactly those positions.
"""
import difflib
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
    return out


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
book = np.asarray([r for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body) for r in tr_word(m.group(0))],
                  dtype=np.int64)
print("book %d runes" % len(book))

reading_path = os.path.join(C20, "tier1_read_lane631.txt")
rd = np.asarray([gp.RUNE_TO_IDX[ch] for ch in open(reading_path, encoding="utf-8").read().strip()
                 if ch in gp.RUNE_TO_IDX], dtype=np.int64)
n = len(rd)
print("reading %d runes" % n)


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base = hits_of(rd)
nb = (n + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start %d of %d, failing %s" % (len(base), nb, bad))

# locate the passage: the reading is contiguous in the book, so score every offset on a 150-rune probe
probe = rd[50:200]
best, best_off = -1, 0
for off in range(0, len(book) - 2100):
    sc = int((book[off:off + 150] == probe).sum())
    if sc > best:
        best, best_off = sc, off
print("best probe offset %d with %d/150" % (best_off, best))

win_lo = max(0, best_off - 120)
win = book[win_lo:min(len(book), best_off + n + 200)]
m = len(win)

# rune-level DP: match +1, mismatch -1, gap -2
MATCH, MIS, GAP = 1.0, -1.0, -2.0
S = np.full((n + 1, m + 1), -1e18, dtype=np.float32)
S[0, :] = GAP * np.arange(m + 1)
S[:, 0] = GAP * np.arange(n + 1)
eq = rd[:, None] == win[None, :]
for i in range(1, n + 1):
    prev, cur = S[i - 1], S[i]
    diag = prev[:-1] + np.where(eq[i - 1], MATCH, MIS)
    cur[1:] = diag
    np.maximum(cur[1:], prev[1:] + GAP, out=cur[1:])
    np.maximum(cur[1:], cur[:-1] + GAP, out=cur[1:])
print("DP score %.1f" % S[n, m])

# traceback
i, j, map_ = n, m, {}
while i > 0 and j > 0:
    cur = S[i, j]
    if abs(cur - (S[i - 1, j - 1] + (MATCH if eq[i - 1, j - 1] else MIS))) < 1e-4:
        map_[i - 1] = j - 1
        i, j = i - 1, j - 1
    elif abs(cur - (S[i - 1, j] + GAP)) < 1e-4:
        i -= 1
    else:
        j -= 1
print("aligned %d of %d reading runes" % (len(map_), n))

disagree = [p for p, q in map_.items() if rd[p] != win[q]]
print("disagreements %d (%.1f%%)" % (len(disagree), 100.0 * len(disagree) / max(1, len(map_))))

RUNE = gp.IDX_TO_RUNE
for b in bad:
    lo, hi = b * 100, min(n, b * 100 + 100)
    bad_pos = [p for p in disagree if lo <= p < hi]
    print("\n== block %d, %d disagreement runes" % (b, len(bad_pos)))
    print("   reading: %s" % "".join(RUNE[int(v)] for v in rd[lo:hi]))
    buf = []
    for p in range(lo, hi):
        if p in map_:
            buf.append(RUNE[int(win[map_[p]])] if rd[p] == win[map_[p]] else "[" + RUNE[int(win[map_[p]])] + "]")
        else:
            buf.append("_")
    print("   book   : %s" % "".join(buf))
    print("   offs   : %s" % " ".join(str(p - lo) for p in bad_pos))

# enumerate substitutions at the disagreement positions (singles, pairs, triples)
fixed = {}
for b in bad:
    lo, hi = b * 100, min(n, b * 100 + 100)
    cand = [p - lo for p in disagree if lo <= p < hi] or list(range(hi - lo))
    block = rd[lo:hi].copy()
    s0 = ser(block)
    hit, tried = None, 0
    for t in cand:
        head, tail = s0[:2 * t], s0[2 * t + 2:]
        for v in range(29):
            if v == int(block[t]):
                continue
            tried += 1
            if hashlib.sha256((head + "%02d" % v + tail).encode()).hexdigest() in slots:
                block[t] = v
                hit = block.copy()
                break
        if hit is not None:
            break
    if hit is None:
        for t1, t2 in itertools.combinations(cand, 2):
            for v1 in range(29):
                if v1 == int(block[t1]):
                    continue
                c1 = block.copy()
                c1[t1] = v1
                for v2 in range(29):
                    if v2 == int(block[t2]):
                        continue
                    c1[t2] = v2
                    tried += 1
                    if hashlib.sha256(ser(c1).encode()).hexdigest() in slots:
                        hit = c1.copy()
                        break
                if hit is not None:
                    break
            if hit is not None:
                break
    if hit is None and len(cand) <= 8:
        for combo in itertools.combinations(cand, 3):
            for vals in itertools.product(range(29), repeat=3):
                c1 = block.copy()
                for k in range(3):
                    c1[combo[k]] = vals[k]
                tried += 1
                if hashlib.sha256(ser(c1).encode()).hexdigest() in slots:
                    hit = c1.copy()
                    break
            if hit is not None:
                break
    if hit is not None:
        rd[lo:hi] = hit
        fixed[b] = tried
        print("== block %d FIXED after %d hash tests" % (b, tried))
    else:
        print("== block %d: book-guided singles/pairs/triples negative (%d hash tests)" % (b, tried))

final = hits_of(rd)
whole = hashlib.sha256(ser(rd).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
json.dump({"hits": final, "fixed": fixed, "whole": bool(whole), "disagree": len(disagree)},
          open(os.path.join(HERE, "lane_648_book_guided.json"), "w"), indent=1)
