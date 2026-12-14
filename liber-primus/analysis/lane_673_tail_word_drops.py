"""The tail as a word-drop puzzle: the plaintext is the book passage minus whole words, so enumerate the drops.

COMMITMENTS.json says the plaintexts are lightly edited public-domain English with word drops and adjacent swaps.  The tail
reads as the same sentence as the book but shorter - by a handful of runes - which is what word drops do.  So instead of
guessing key phases, take the book's own passage, delete whole words in every combination that leaves exactly the length the
printed stream allows, and hash each result.  Adjacent word swaps preserve length and are applied on top.
"""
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
words = []
for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body):
    rs = tr_word(m.group(0))
    if rs:
        words.append((m.group(0), tuple(rs)))
book = tuple(r for _w, rs in words for r in rs)
print("book %d runes, %d words" % (len(book), len(words)))

anchor = []
for w in ("REALLY", "IS", "THIS", "WHAT", "IS"):
    anchor.extend(tr_word(w))
anchor = tuple(anchor)
pos = -1
for q in range(0, len(book) - len(anchor)):
    if book[q:q + len(anchor)] == anchor:
        pos = q
        break
print("anchor %d runes found at %d" % (len(anchor), pos) if pos >= 0 else "anchor NOT found")
# index of the final T of WHAT
tail_start = pos + len(anchor) if pos >= 0 else None
if pos >= 0:
    # anchor ends with "...WHATIS"; the tail starts at the T of WHAT, i.e. back up over "IS" + "T"
    tail_start = pos + len(anchor) - 3     # skip "TIS"? see print below
    print("anchor runes %s" % "".join(gp.IDX_TO_RUNE[int(x)] for x in anchor))

# walk words from the anchor to the end of the sentence that ends with "it"
wi = 0
acc = 0
while wi < len(words) and acc < pos:
    acc += len(words[wi][1])
    wi += 1
start_word = wi
seq = []
for k in range(start_word, min(start_word + 211, len(words))):
    seq.append(words[k])
    if len(seq) > 3 and words[k][0].upper().strip("'") == "IT":
        break
print("passage words: %s" % " ".join(w[0] for w in seq))
natural = [r for _w, rs in seq for r in rs]
print("passage length %d runes" % len(natural))

TARGET = 82          # the tail length the decoys allow
head = 0
# align: drop leading runes until the remaining suffix can be 82 long
for start in range(0, len(natural) - TARGET + 1):
    pass

# enumerate word subsets to drop so that the kept runes equal TARGET
lengths = [len(w[1]) for w in seq]
total = sum(lengths)
need = total - TARGET
print("total %d, must drop %d runes" % (total, need))
if need < 0:
    print("passage shorter than the target: nothing to enumerate")
    sys.exit(0)

out = {"natural": total, "need": need, "hits": []}
segs = [[r for r in w[1]] for w in seq]
found = []
count = 0


def emit(keep):
    global count
    runes = [r for i in keep for r in segs[i]]
    if len(runes) != TARGET:
        return
    s = "".join("%02d" % int(x) for x in runes)
    count += 1
    if hashlib.sha256(s.encode()).hexdigest() in slots:
        found.append("".join(gp.IDX_TO_TRANS[int(x)] for x in runes))
        print("HIT: %s" % found[-1], flush=True)


def dfs(i, dropped, keep):
    if dropped > need:
        return
    if i == len(segs):
        if dropped == need:
            emit(keep)
        return
    dfs(i + 1, dropped, keep + [i])                      # keep the word
    dfs(i + 1, dropped + lengths[i], keep)               # drop the word


dfs(0, 0, [])
print("subsets of the right length: %d, hits %d" % (count, len(found)))
out["subsets"] = count
out["found"] = found

# adjacent word swaps on top of each drop pattern would multiply the count; do them only if nothing was found
if not found:
    count2 = 0
    swaps = 0
    for i in range(len(seq) - 1):
        # swap two neighbouring words, then enumerate drops again
        swapped = list(segs)
        swapped[i], swapped[i + 1] = segs[i + 1], segs[i]
        lens = [lengths[i + 1], lengths[i]] if False else lengths
        save = segs[:]
        segs[:] = swapped
        dfs(0, 0, [])
        segs[:] = save
        swaps += 1
    print("with adjacent swaps: %d patterns, hits %d" % (count - out["subsets"], len(found)))

json.dump(out, open(os.path.join(HERE, "lane_673_tail_word_drops.json"), "w"), indent=1)
print("wrote lane_673_tail_word_drops.json")
