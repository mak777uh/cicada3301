"""Read the phase off the book, position by position, then hash: the last route to the four failing blocks.

Everything tried so far searched the path without knowing what the plaintext should say.  But the plaintext is a public book
in a lightly edited form, so at most positions the plaintext rune is *known*, and the phase is then forced:

    p = ciphertext - key[phase]      and      p = book rune        =>        key[phase] = ciphertext - book rune

Eight candidate phases, one of which is implied wherever the book gives the rune.  So the phase path inside a failing block
can be *read* instead of searched: align the current reading to the book, and at every position keep the phases that the book
allows; then fit a monotone path whose steps are 1-3 key symbols, and hash the block.

Book errors (their "light edits") show up as positions with no allowed phase, which the path fit ignores; a wrong reading
cannot survive at all, because no monotone path would exist.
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
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))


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


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
book = translit(body)
a_off = "".join("%02d" % v for v in book).find(
    "".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
key = np.asarray(json.load(open(os.path.join(HERE, "lane_626_polish_blocks.json")))["key"], dtype=np.int64)
_s, phi, kind = decode_align(full, key, QLOG, p_f=0.005, p_drop=0.01)
keep = np.asarray([k != "F" for k in kind])
src = np.flatnonzero(keep)
cipher = full[src]


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(seq):
    return [b // 100 for b in range(0, len(seq), 100)
            if hashlib.sha256(ser(seq[b:b + 100]).encode()).hexdigest() in slots]


ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N
base = hits_of(seq)
print("start: %d blocks %s" % (len(base), base))

# align the reading to the book with the gated DP (cursor may travel), then read the phase the book allows
D, dpen = 300, 8
W = 2 * D + 1
neg = -10 ** 9
best = np.full((8, W), neg, dtype=np.int64)
best[0, D] = 0
back = np.zeros((len(cipher), 8, W), dtype=np.int8)
deltas = np.arange(W) - D
PAY, PEN_S = 10, 6
for i in range(len(cipher)):
    c = int(cipher[i])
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
gpath = np.zeros(len(cipher), dtype=np.int64)
for i in range(len(cipher) - 1, -1, -1):
    gpath[i] = i + a_off + d - D
    mv = int(back[i, s, d])
    if mv == 1:
        s = (s - 1) % 8
    elif mv == 2:
        d -= 1
    elif mv == 3:
        d += 1
ok = (gpath >= 0) & (gpath < len(book))
book_rune = np.where(ok, book[np.clip(gpath, 0, len(book) - 1)], -1)

nb = (len(seq) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("failing blocks:", bad)


def phase_options(i):
    """Phases consistent with the book at position i (empty when the book disagrees with every phase)."""
    if book_rune[i] < 0:
        return []
    want = (cipher[i] - book_rune[i]) % N
    return [p for p in range(8) if int(key[p]) == want]


fixed = {}
for b in bad:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    opts = [phase_options(i) for i in range(lo, hi)]
    # Viterbi over phases with steps 1..3, scored by book agreement; predecessors kept per step
    dp = {p: (1 if p in opts[0] else 0) for p in range(8)}
    preds = []
    for i in range(lo + 1, hi):
        nd, pred = {}, {}
        for p in range(8):
            bestv, bestprev = -1, None
            for step in (1, 2, 3):
                prev = (p - step) % 8
                if prev not in dp:
                    continue
                v = dp[prev] + (1 if p in opts[i - lo] else 0)
                if v > bestv:
                    bestv, bestprev = v, prev
            if bestprev is not None:
                nd[p] = bestv
                pred[p] = bestprev
        dp = nd
        preds.append(pred)
    if not dp:
        print("  block %2d: no admissible path" % b)
        continue
    endp = max(dp, key=lambda p: dp[p])
    print("  block %2d: book-supported positions %d of %d, best path covers %d"
          % (b, sum(1 for o in opts if o), hi - lo, dp[endp]))
    path = [endp]
    for pred in reversed(preds):
        path.append(pred[path[-1]])
    path.reverse()
    if len(path) != hi - lo:
        print("    (backtrack length %d, skipped)" % len(path))
        continue
    cand_seq = (cipher[lo:hi] - key[np.asarray(path) % 8]) % N
    if hashlib.sha256(ser(cand_seq).encode()).hexdigest() in slots:
        seq[lo:hi] = cand_seq
        fixed[b] = True
        print("    FIXED: the book-derived path hashes")
    else:
        print("    the book-derived path does not hash (%d of its runes differ from the current reading)"
              % int((cand_seq != seq[lo:hi]).sum()))

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane634.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": sorted(fixed), "whole": bool(whole), "artifact": out},
          open(os.path.join(HERE, "lane_634_book_phase.json"), "w"), indent=1)
print("wrote lane_634_book_phase.json")
