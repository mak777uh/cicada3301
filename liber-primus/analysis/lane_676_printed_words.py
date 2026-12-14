"""The printed stream keeps its spaces, so the plaintext's word lengths are known.

tier1.txt is not a bare rune string: it carries '-' between words, '/' between lines, '.' for a full stop and '%' for a
paragraph mark, 579 such characters that every earlier sweep threw away.  If the printer preserved the plaintext's spacing -
and there is no reason for it not to - then each printed word is a plaintext word of known length, which is a constraint no
search so far used.  This reads the tail with its word boundaries, shows what our decryption makes of each word, and reports
which words are not words.
"""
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
    return tuple(out)


_raw = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
_body = _raw[_raw.find("*** START OF THIS PROJECT GUTENBERG"):_raw.find("*** END OF THIS PROJECT GUTENBERG")]
freq = Counter(tr_word(m.group(0).replace("'", "")) for m in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?", _body))
freq = Counter({w: c for w, c in freq.items() if w})

# word chunks of the printed stream, keeping separators
raw = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
chunks = []          # (kind, text) where kind is 'runes', 'space', 'line', 'stop', 'para'
cur = []
for ch in raw:
    if ch in gp.RUNE_TO_IDX:
        cur.append(ch)
    else:
        if cur:
            chunks.append(("runes", "".join(cur)))
            cur = []
        if ch == "-":
            chunks.append(("space", ch))
        elif ch == "/":
            chunks.append(("line", ch))
        elif ch == ".":
            chunks.append(("stop", ch))
        elif ch == "%":
            chunks.append(("para", ch))
if cur:
    chunks.append(("runes", "".join(cur)))

words = [c[1] for c in chunks if c[0] == "runes"]
total = sum(len(w) for w in words)
print("printed words %d, runes %d" % (len(words), total))
print("last words: %s" % " ".join(words[-20:]))

# the reading, to see what each word decodes to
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

R = gp.IDX_TO_TRANS
print("\nlast printed words, decrypted:")
pos = 0
rows = []
for w in words:
    n = len(w)
    if keep[pos:pos + n].all():
        chunk = seq[pos:pos + n]
    else:
        chunk = None
    pos += n
    if pos > len(seq) - 200:
        txtw = "".join(R[int(v)] for v in chunk) if chunk is not None else "<interrupter inside>"
        in_dict = ""
        if chunk is not None:
            tup = tuple(int(v) for v in chunk)
            in_dict = "in book-vocab" if tup in freq else "NOT a word"
        rows.append((n, w, txtw, in_dict))
for n, w, txtw, ind in rows:
    print("  %2d runes  %-12s  %s" % (n, txtw, ind))
json.dump([{"len": n, "plain": t, "note": i} for n, _w, t, i in rows],
          open(os.path.join(HERE, "lane_676_printed_words.json"), "w"), indent=1)
print("\nwrote lane_676_printed_words.json")
