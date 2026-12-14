"""Two beam searches that hash *every* surviving path, including the key step nobody tried: zero.

Two gaps in everything tried so far, and both are free to close:

  * every search assumed the key advances by at least one symbol per rune.  A step of *zero* - the key standing still for a
    rune - is a different family, and the tier has 79 printed F runes that are exactly that (nulls that do not advance the
    key).  The model already nulls seven of them; if one of the four failing blocks contains a null the model read as a real
    rune, the phase is off from there on, and no amount of +1/+2 search can reach it.
  * the word-level beam hashed only its top 2 000 paths and the quadgram beam only its top 2 000.  Paths that score badly
    under a wrong language model are exactly the ones worth testing against the hash.

So: quadgram beam and word-trie beam, both with steps {0, 1, 2, 3}, both hashing every path that survives.  The committed
block hash is the only judge.
"""
import hashlib
import json
import math
import os
import re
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
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
STEPS = (0, 1, 2, 3)
BEAM_Q = 40000
BEAM_W = 40000
WILD = -6.0
WILD_MARK = -2
WORD_PEN = 2.0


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
    return tuple(out)


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
freq = Counter()
for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", body):
    idxs = tr_word(w.replace("'", ""))
    if idxs:
        freq[idxs] += 1
trie = {}
END = -1
for w, n in freq.items():
    node = trie
    for r in w:
        node = node.setdefault(r, {})
    node[END] = node.get(END, 0) + n
trie[WILD_MARK] = True
print("vocabulary %d words" % len(freq))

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
print("start %d of %d, failing %s" % (len(base), nb, bad))


def quadgram_paths(lo, hi, start_phase):
    beam = []
    for st in STEPS:
        p = int((cipher[lo] - key[(start_phase + st) % 8]) % N)
        beam.append((0.0, (start_phase + st) % 8, (0, 0, p), bytes([p])))
    for idx in range(1, hi - lo):
        c = int(cipher[lo + idx])
        cand = []
        for sc, ph_prev, (r1, r2, r3), path in beam:
            for st in STEPS:
                ph_now = (ph_prev + st) % 8
                p = int((c - int(key[ph_now])) % N)
                cand.append((sc + float(QLOG[r1 * N ** 3 + r2 * N ** 2 + r3 * N + p]), ph_now, (r2, r3, p),
                             path + bytes([p])))
        cand.sort(key=lambda x: -x[0])
        beam = cand[:BEAM_Q]
    return [path for _sc, _ph, _last, path in beam]


def word_paths(lo, hi, start_phase):
    beam = []
    for st in STEPS:
        p = int((cipher[lo] - key[(start_phase + st) % 8]) % N)
        node = trie.get(p)
        beam.append(((start_phase + st) % 8, node if node else trie, 0.0 if node else WILD, bytes([p])))
    for idx in range(1, hi - lo):
        c = int(cipher[lo + idx])
        nxt = []
        for ph_prev, node, sc, path in beam:
            for st in STEPS:
                ph_now = (ph_prev + st) % 8
                p = int((c - int(key[ph_now])) % N)
                child = node.get(p)
                if child is not None:
                    nxt.append((ph_now, child, sc, path + bytes([p])))
                end = node.get(END)
                if end:
                    sc2 = sc + math.log(end) - WORD_PEN
                    st_node = trie.get(p)
                    nxt.append((ph_now, st_node if st_node else trie,
                                sc2 if st_node else sc2 + WILD, path + bytes([p])))
                nxt.append((ph_now, trie, sc + WILD, path + bytes([p])))
        if not nxt:
            break
        nxt.sort(key=lambda x: -x[2])
        beam = nxt[:BEAM_W]
    return [path for _ph, _node, _sc, path in beam]


fixed = {}
for b in bad:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    start_phase = int(ph[lo])
    tried = 0
    for name, gen in (("quad", quadgram_paths), ("word", word_paths)):
        paths = gen(lo, hi, start_phase)
        print("  block %2d %s: %d paths" % (b, name, len(paths)))
        for path in paths:
            cand = np.frombuffer(path, dtype=np.uint8).astype(np.int64)
            if len(cand) != hi - lo:
                continue
            tried += 1
            if hashlib.sha256(ser(cand).encode()).hexdigest() in slots:
                seq[lo:hi] = cand
                fixed[b] = name
                print("    *** block %d FIXED by the %s beam (step 0 allowed)" % (b, name))
                break
        if b in fixed:
            break
    if b not in fixed:
        print("  block %2d: %d paths hashed, none matches" % (b, tried))

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane641.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane641_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": fixed, "whole": bool(whole), "artifact": out},
          open(os.path.join(HERE, "lane_641_step0.json"), "w"), indent=1)
print("wrote lane_641_step0.json")
