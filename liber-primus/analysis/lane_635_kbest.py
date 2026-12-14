"""Enumerate every phase path that agrees with the book as well as the best one does, and hash them all.

lane_634 showed the book supports 82-87 of every failing block's 100 positions and that a monotone path can satisfy 79-86 of
them - so the path is nearly determined, and the freedom left is only at the positions where the benchmark's "light edits"
put a rune the book does not have.  The one path lane_634 picked did not hash; but there is no reason the *best* book path is
the true one, because "agrees with the book" counts their edits against us.

So keep the k-best paths per state in the Viterbi (k = 60), which preserves every path within a couple of disagreements of
the optimum, and hash each complete path's 100 runes.  The committed hash is the judge, not the book.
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
KEEP = 60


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
ph = phi[keep].copy()
for b, fx in json.load(open(os.path.join(HERE, "lane_628_two_repairs.json")))["pair_fixes"].items():
    if not fx:
        continue
    (i1, s1), (i2, _s2) = fx
    lo = int(b) * 100
    ph[lo + i1:lo + i2] = (ph[lo + i1:lo + i2] + s1) % 8
seq = (cipher - key[ph]) % N


def ser(v):
    return "".join("%02d" % int(x) for x in v)


def hits_of(s):
    return [b // 100 for b in range(0, len(s), 100)
            if hashlib.sha256(ser(s[b:b + 100]).encode()).hexdigest() in slots]


base = hits_of(seq)
nb = (len(seq) + 99) // 100
bad = [b for b in range(nb) if b not in base]
print("start: %d of %d blocks, failing %s" % (len(base), nb, bad))

# book alignment (gated DP, as in lane_634)
D, dpen, PAY, PEN_S = 300, 8, 10, 6
W = 2 * D + 1
neg = -10 ** 9
bestS = np.full((8, W), neg, dtype=np.int64)
bestS[0, D] = 0
back = np.zeros((len(cipher), 8, W), dtype=np.int8)
deltas = np.arange(W) - D
for i in range(len(cipher)):
    c = int(cipher[i])
    gidx = i + a_off + deltas
    ok = (gidx >= 0) & (gidx < len(book))
    p = np.where(ok, book[np.clip(gidx, 0, len(book) - 1)], 0)
    r = (c - p) % N
    prev = bestS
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
    bestS = nxt
s, d = np.unravel_index(int(bestS.argmax()), bestS.shape)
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


def options(i):
    if book_rune[i] < 0:
        return set(range(8))
    want = (cipher[i] - book_rune[i]) % N
    got = {p for p in range(8) if int(key[p]) == want}
    return got or set(range(8))          # no support -> any phase is allowed


found = {}
for b in bad:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    opts = [options(i) for i in range(lo, hi)]
    states = {p: [(0, [p])] for p in range(8)}          # score, path
    for i in range(lo + 1, hi):
        nxt = {}
        for p in range(8):
            cand = []
            for step in (1, 2, 3):
                prev = (p - step) % 8
                for sc, path in states.get(prev, ()):
                    cand.append((sc + (1 if p in opts[i - lo] else 0), path + [p]))
            if cand:
                cand.sort(key=lambda x: -x[0])
                nxt[p] = cand[:KEEP]
        states = nxt
    all_paths = [pp for v in states.values() for pp in v]
    all_paths.sort(key=lambda x: -x[0])
    top_score = all_paths[0][0]
    tried = 0
    hit = None
    for sc, path in all_paths:
        if sc < top_score - 2:
            continue
        cand_seq = (cipher[lo:hi] - key[np.asarray(path) % 8]) % N
        tried += 1
        if hashlib.sha256(ser(cand_seq).encode()).hexdigest() in slots:
            hit = (sc, cand_seq.copy())
            break
    if hit:
        seq[lo:hi] = hit[1]
        found[b] = hit[0]
        print("  block %2d FIXED: a path agreeing with the book at %d of %d positions hashes" % (b, hit[0], hi - lo))
    else:
        print("  block %2d: %d candidate paths hashed, top book agreement %d of %d" % (b, tried, top_score, hi - lo))

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane635.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane635_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": found, "whole": bool(whole), "artifact": out},
          open(os.path.join(HERE, "lane_635_kbest.json"), "w"), indent=1)
print("wrote lane_635_kbest.json")
