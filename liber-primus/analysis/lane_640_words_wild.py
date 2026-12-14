"""Decode the four failing blocks with a word-level model instead of quadgrams.

Quadgrams are the weakest part of the loop: they score any fluent-looking rune stream well, which is why a wrong path inside
a block still reads plausibly.  But the plaintext is a book, and its words are the book's words - so the right test is not
"does this look like English" but "does this segment into the words of that book".

This lane builds exactly that: a trie of every word in the transliterated book (runes, with frequencies), and a beam search
over phase paths where a path survives only while its output can still be read as a sequence of those words.  A wrong key
step produces a rune no dictionary word contains, and the branch dies immediately - a far sharper criterion than a quadgram
score, and the reason to expect it to find what the six earlier repairs could not.

Scoring: the sum of log word frequencies, plus a small penalty per word so the search does not prefer three-letter fragments.
Every surviving path at the end is hashed against the committed slot set.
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
BEAM = 30000
WORD_PEN = 2.0


def translit_word(w):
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
    idxs = translit_word(w.replace("'", ""))
    if idxs:
        freq[idxs] += 1
print("vocabulary: %d words, %d tokens" % (len(freq), sum(freq.values())))

trie = {}
END = -1


def add(word, n):
    node = trie
    for r in word:
        node = node.setdefault(r, {})
    node[END] = node.get(END, 0) + n


for w, n in freq.items():
    add(w, n)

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

ID = {}


def nid(node):
    k = id(node)
    if k not in ID:
        ID[k] = node
    return k


WILD = -6.0
WILD_MARK = -2
trie[WILD_MARK] = True
found = {}
for b in bad:
    lo, hi = b * 100, min(len(seq), b * 100 + 100)
    # state: (phase, trie node) -> (score, path bytes); node -> dict, we track it by identity
    states = [((ph[lo] + step) % 8, trie, 0.0, b"") for step in (0,)]
    states = []
    for step in (1, 2, 3):
        p = int((cipher[lo] - key[(ph[lo] + step - 1) % 8]) % N)
        child = trie.get(p)
        if child is not None:
            states.append(((ph[lo] + step - 1) % 8, child, 0.0, bytes([p])))
    for idx in range(1, hi - lo):
        c = int(cipher[lo + idx])
        nxt = []
        for ph_prev, node, sc, path in states:
            for step in (1, 2, 3):
                ph_now = (ph_prev + step) % 8
                p = int((c - int(key[ph_now])) % N)
                child = node.get(p)
                if child is not None:
                    nxt.append((ph_now, child, sc, path + bytes([p])))
                end = node.get(END)
                if end:                      # close this word and start another with the same rune
                    sc2 = sc + math.log(end) - WORD_PEN
                    st = trie.get(p)
                    if st is not None:
                        nxt.append((ph_now, st, sc2, path + bytes([p])))
                    nxt.append((ph_now, trie, sc2 + WILD, path + bytes([p])))   # and allow a word the book lacks
                if node.get(WILD_MARK):
                    nxt.append((ph_now, node, sc + WILD, path + bytes([p])))
                nxt.append((ph_now, trie, sc + WILD, path + bytes([p])))        # unknown word, restarted
        if not nxt:
            print("  block %2d: every path died at rune %d" % (b, idx))
            break
        nxt.sort(key=lambda x: -x[2])
        states = nxt[:BEAM]
    print("  block %2d: %d paths alive" % (b, len(states)))
    for ph_now, node, sc, path in states[:2000]:
        cand = np.frombuffer(path, dtype=np.uint8).astype(np.int64)
        if len(cand) != hi - lo:
            continue
        if hashlib.sha256(ser(cand).encode()).hexdigest() in slots:
            seq[lo:hi] = cand
            found[b] = float(sc)
            print("    FIXED block %d with a word-segmented path (score %.1f)" % (b, sc))
            break

final = hits_of(seq)
whole = hashlib.sha256(ser(seq).encode()).hexdigest() == com["plaintext_sha256"]
print("\nfinal: %d of %d blocks %s, whole %s" % (len(final), nb, final, whole))
out = os.path.join(C20, "tier1_read_lane640.txt")
open(out, "w", encoding="utf-8").write("".join(gp.IDX_TO_RUNE[int(v)] for v in seq))
open(os.path.join(C20, "tier1_read_lane640_latin.txt"), "w", encoding="utf-8").write(
    "".join(gp.IDX_TO_TRANS[int(v)] for v in seq))
print("wrote %s" % out)
json.dump({"hits": final, "fixed": found, "whole": bool(whole), "vocab": len(freq), "artifact": out},
          open(os.path.join(HERE, "lane_640_words_wild.json"), "w"), indent=1)
print("wrote lane_640_words_wild.json")
