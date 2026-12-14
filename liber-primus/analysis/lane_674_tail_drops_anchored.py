"""The tail as a word-drop puzzle, anchored on what we already know is correct.

Block 17 ends with "really is this wha" while the book has "really this is" - the plaintext really is edited, exactly as
COMMITMENTS.json says.  So the tail is the book's sentence after WHAT minus some whole words, and only that.  The known
prefix pins where it starts, the printed stream pins that it is eighty-two runes long, so the only freedom is which words
were dropped: sum the word lengths, keep the combinations that leave eighty-two, and hash each.  Adjacent word swaps are run
on top because the prefix itself shows one.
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
    return tuple(out)


raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw[raw.find("*** START OF THIS PROJECT GUTENBERG"):raw.find("*** END OF THIS PROJECT GUTENBERG")]
words = []
for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", body):
    rs = tr_word(m.group(0))
    if rs:
        words.append((m.group(0), tuple(rs)))

# locate the sentence: "what is meant by the fourth dimension ... they mean it"
key_words = [w.upper() for w, _ in words]
start = None
for i in range(len(words) - 10):
    if key_words[i] == "What" .upper() and key_words[i + 1] == "IS" and key_words[i + 2] == "MEANT":
        start = i
        break
print("sentence starts at word %d" % start if start is not None else "sentence not found")
seq = []
for k in range(start + 1, min(start + 40, len(words))):
    seq.append(words[k][0].upper())
    if k > start + 3 and seq[-1] in ("IT", "IT."):
        break
print("words after WHAT: %s" % " ".join(seq))
segs = [tuple(r for r in words[start + 1 + i][1]) for i in range(len(seq))]
lengths = [len(s) for s in segs]
natural = sum(lengths)
TARGET = 82
need = natural - TARGET
print("natural %d runes, must drop %d" % (natural, need))


def hsh(runes):
    return hashlib.sha256("".join("%02d" % int(x) for x in runes).encode()).hexdigest()


found = []
count = 0


def dfs(i, dropped, keep):
    global count
    if dropped > need:
        return
    if i == len(segs):
        if dropped == need:
            runes = [r for j in keep for r in segs[j]]
            count += 1
            if hsh(runes) in slots:
                found.append("".join(gp.IDX_TO_TRANS[int(r)] for r in runes))
                print("HIT: %s" % found[-1], flush=True)
        return
    dfs(i + 1, dropped, keep + [i])
    dfs(i + 1, dropped + lengths[i], keep)


out = {"natural": natural, "need": need, "words": seq}
if need < 0:
    print("nothing to drop")
else:
    dfs(0, 0, [])
    print("drop patterns %d, hits %d" % (count, len(found)))

    if not found:
        base = count
        for i in range(len(segs) - 1):
            save = segs[:]
            segs[i], segs[i + 1] = segs[i + 1], segs[i]
            dfs(0, 0, [])
            segs[:] = save
        print("with adjacent swaps: %d patterns, hits %d" % (count - base, len(found)))

out["patterns"] = count
out["found"] = found
json.dump(out, open(os.path.join(HERE, "lane_674_tail_drops_anchored.json"), "w"), indent=1)
print("wrote lane_674_tail_drops_anchored.json")
