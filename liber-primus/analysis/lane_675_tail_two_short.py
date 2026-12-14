"""Two runes short of the book: enumerate the pair of deletions that would explain the tail.

The sentence after WHAT is eighty-three runes in the book, and the tail is eighty-two once its leading T is counted, so the
plaintext is the book's own sentence with exactly two runes missing - and possibly letters changed elsewhere.  Two deletions
is three and a half thousand candidates; two deletions plus one substitution is eight million.  Both are cheap, and neither
was reachable from the decryption side because they are not key steps at all.
"""
import hashlib
import itertools
import json
import os
import re
import sys
import time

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
        words.append((m.group(0).upper(), tuple(rs)))

start = None
for i in range(len(words) - 10):
    if words[i][0] == "WHAT" and words[i + 1][0] == "IS" and words[i + 2][0] == "MEANT":
        start = i
        break
seq = []
for k in range(start + 1, min(start + 40, len(words))):
    seq.append(words[k][1])
    if len(seq) > 3 and words[k][0] == "IT":
        break
passage = [r for w in seq for r in w]
print("passage %d runes after WHAT" % len(passage))
print("passage text: %s" % "".join(gp.IDX_TO_TRANS[int(r)] for r in passage))

T = tr_word("T")                                       # the tail's leading rune, last of WHAT
base = np.asarray([int(x) for x in (list(T) + passage)], dtype=np.int64)
print("base %d runes, need 82 -> drop 2" % len(base))
B = {v: "%02d" % v for v in range(29)}


def hsh(vals):
    return hashlib.sha256("".join(B[int(x)] for x in vals).encode()).hexdigest()


out = {"base": len(base), "two_del": None, "del_sub": None, "found": None}
t0 = time.time()
found = None
L = len(base)
for i, j in itertools.combinations(range(L), 2):
    cand = "".join(B[int(x)] for x in np.delete(base, [i, j]))
    if hashlib.sha256(cand.encode()).hexdigest() in slots:
        found = ("two deletions", i, j)
        break
print("two deletions: %s (%d hashes, %.0f s)" % (found, L * (L - 1) // 2, time.time() - t0), flush=True)
out["two_del"] = str(found)

if found is None:
    t1 = time.time()
    tried = 0
    for i, j in itertools.combinations(range(L), 2):
        short = np.delete(base, [i, j])
        s = "".join(B[int(x)] for x in short)
        for p in range(len(short)):
            for v in range(29):
                if v == int(short[p]):
                    continue
                tried += 1
                if hashlib.sha256((s[:2 * p] + B[v] + s[2 * p + 2:]).encode()).hexdigest() in slots:
                    found = ("two deletions + substitution", i, j, p, v)
                    break
            if found:
                break
        if found:
            break
    print("deletions plus one substitution: %s (%d hashes, %.0f s)"
          % (found, tried, time.time() - t1), flush=True)
    out["del_sub"] = str(found)

    if found:
        out["found"] = "".join(gp.IDX_TO_TRANS[int(x)] for x in short)

json.dump(out, open(os.path.join(HERE, "lane_675_tail_two_short.json"), "w"), indent=1)
print("wrote lane_675_tail_two_short.json")
