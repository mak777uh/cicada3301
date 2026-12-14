"""Read the tier as printed: are the F runes enciphered, with only a few acting as interrupters?

Decoding the 1 810-rune core (all F runes stripped as interrupters) reads at -4.494 score_norm and says "RPONITE", "GREY
SHONE EES".  Decoding all 1 889 printed runes, letting the model decide which F runes are interrupters, reads at -4.442 and
says "RECONDITE", "GREY SHONE EYES", "AND HIS USUALLY PALE FACE" - i.e. the disagreements with the book *shrink*.  The model
chose only 9 interrupters out of the 79 printed F runes, so the standing convention (all 79 are nulls) was deleting 70 real
plaintext runes.

This lane pins that down: score, agreement with the book, block hashes, and how the two readings differ.
"""
import difflib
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
from lp import score as _score  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
Q = _score.default()
C20 = os.path.join(HERE, "c20")
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]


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


raw_txt = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw_txt[raw_txt.find("*** START OF THIS PROJECT GUTENBERG"):raw_txt.find("*** END OF THIS PROJECT GUTENBERG")]
book = translit(body)
a_off = "".join("%02d" % v for v in book).find(
    "".join("%02d" % v for v in translit("was expounding a recondite matter to us"))) // 2
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]

d = json.load(open(os.path.join(HERE, "lane_618_tier1_r1024.json")))
cells = d["cells"]
name = max(cells, key=lambda k: cells[k]["per_window"])
kb = np.asarray(cells[name]["key"], dtype=np.int64)


def run(cipher, label):
    _s, phi, kind = decode_align(cipher, kb, QLOG)
    plain = (cipher - kb[phi]) % N
    keep = np.asarray([k != "F" for k in kind])
    text = "".join(gp.IDX_TO_TRANS[int(v)] for v, k in zip(plain, kind) if k != "F")
    seq = plain[keep]
    slots = set(com["1"]["block_hashes_padded"])
    hits = [b // 100 for b in range(0, len(seq) - 99, 100)
            if hashlib.sha256("".join("%02d" % int(v) for v in seq[b:b + 100]).encode()).hexdigest() in slots]
    whole = hashlib.sha256("".join("%02d" % int(v) for v in seq).encode()).hexdigest() == com["1"]["plaintext_sha256"]
    sm = difflib.SequenceMatcher(a=seq.tolist(), b=book[a_off:a_off + len(seq) + 400].tolist(), autojunk=False)
    longest = max((b.size for b in sm.get_matching_blocks()), default=0)
    print("%-12s score_norm %.3f  runes %d  interrupters %d  skips %d  book longest run %d  whole %s blocks %d"
          % (label, Q.score_norm(text), len(seq), sum(1 for k in kind if k == "F"),
             sum(1 for k in kind if k == "double"), longest, whole, len(hits)))
    print("   ", text[:120])
    return dict(label=label, score=float(Q.score_norm(text)), runes=int(len(seq)),
                interrupters=int(sum(1 for k in kind if k == "F")),
                skips=int(sum(1 for k in kind if k == "double")), longest_book_run=int(longest),
                whole=bool(whole), blocks=hits)


rows = [run(core, "core 1810"), run(full, "printed 1889")]
json.dump(rows, open(os.path.join(HERE, "lane_623_printed_read.json"), "w"), indent=1)
print("wrote lane_623_printed_read.json")
