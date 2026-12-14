"""Decisive test: is the C20 tier-1 plaintext the unedited Wells ch. I text?

The decode of tier 1 reads as H. G. Wells, "The Time Machine", chapter I.  If the benchmark's plaintext is that text
unedited, then its 100-rune block hashes are simply sha256 of the two-digit index strings of 100-rune windows of the
transliterated crib - and one of those windows must hit a committed hash.  The published block set holds 30 slots of
which 19 are real, so a hit cannot be a collision artefact.

Variants tried, because the construction may hash the printed runes (F kept) or the enciphered runes (F stripped):
  raw     - transliteration of the whole Gutenberg body, F kept
  noF     - the same with every F removed
Window lengths 100 (the bulk blocks) and 10 (the tail block of the 1810-rune core).

Second half: locate our own 1810-rune decode inside the crib and measure the agreement, which tells whether the
decode's residuals are our errors or the benchmark's edits.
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
from lane_503_em_climb import decode_align  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
committed = set(json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]["block_hashes_padded"])
whole_commit = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]["plaintext_sha256"]

letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALIAS = {"V": 1, "K": 5, "Z": 15, "Q": 5}
TRANS = sorted(((t, i) for i, (_, _, t, _) in enumerate(gp.GEMATRIA)), key=lambda x: -len(x[0]))


def translit(text):
    """Greedy longest-first transliteration, same rules as lp.gematria.keyword_to_indices."""
    out = []
    up = text.upper()
    i = 0
    while i < len(up):
        for t, idx in TRANS:
            if up.startswith(t, i):
                out.append(idx)
                i += len(t)
                break
        else:
            alias = ALIAS.get(up[i])
            if alias is not None:
                out.append(alias)
            i += 1
    return np.asarray(out, dtype=np.int64)


def windows(seq, w):
    """hash -> first offset, for every w-long window."""
    seen = {}
    for b in range(0, len(seq) - w + 1):
        s = "".join("%02d" % int(v) for v in seq[b:b + w])
        h = hashlib.sha256(s.encode()).hexdigest()
        if h in committed and h not in seen:
            seen[h] = b
    return seen


raw_txt = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw_txt[raw_txt.find("*** START OF THIS PROJECT GUTENBERG"):raw_txt.find("*** END OF THIS PROJECT GUTENBERG")]
crib = translit(body)
nof = crib[crib != F]
print("crib runes raw %d  noF %d" % (len(crib), len(nof)))

report = {"crib_runes_raw": int(len(crib)), "crib_runes_noF": int(len(nof)), "hits": {}}
for name, seq in (("raw", crib), ("noF", nof)):
    for w in (100, 10):
        hits = windows(seq, w)
        report["hits"]["%s_w%d" % (name, w)] = {h: int(b) for h, b in hits.items()}
        print("%-4s w=%-3d windows hit %d of %d committed" % (name, w, len(hits), len(committed)))

# whole-excerpt hash: every 1810-rune span of both variants
for name, seq in (("raw", crib), ("noF", nof)):
    found = []
    for b in range(0, len(seq) - 1810 + 1):
        s = "".join("%02d" % int(v) for v in seq[b:b + 1810])
        if hashlib.sha256(s.encode()).hexdigest() == whole_commit:
            found.append(b)
    report["hits"]["whole_%s" % name] = found
    print("whole 1810-rune %s spans matching plaintext_sha256: %s" % (name, found))

# ---- locate our decode in the crib -------------------------------------------------------------
d = json.load(open(os.path.join(HERE, "lane_592_c20_tier1_r1024.json")))
cells = d["cells"]
best = max(cells.items(), key=lambda kv: kv[1]["per_window"])
L = cells[best[0]]["length"]
kb = np.asarray(cells[best[0]]["key"], dtype=np.int64)
txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]
rec = (core - kb[np.asarray(decode_align(core, kb, QLOG)[1], dtype=np.int64) % L]) % N
print("decode: %s (L=%d), %d runes" % (best[0], L, len(rec)))

# seed search: the decode's opening 24 runes, allowing for its first errors
needle = rec[8:40].tolist()
n_s = "".join("%02d" % v for v in needle)
cands = []
for b in range(0, len(nof) - 32 + 1):
    if "".join("%02d" % int(v) for v in nof[b:b + 32]) == n_s:
        cands.append(b)
print("exact 32-rune seed of the decode found in crib at:", cands[:5], "count", len(cands))


def agree(a, b):
    if len(a) != len(b):
        return 0.0, 0
    same = int((a == b).sum())
    return same / max(1, len(a)), same


best_off, best_ratio = None, -1.0
if cands:
    off = cands[0] - 8
    for delta in range(-40, 41):
        o = off + delta
        if o < 0 or o + len(rec) > len(nof):
            continue
        r, same = agree(rec, nof[o:o + len(rec)])
        if r > best_ratio:
            best_off, best_ratio = o, r
    print("best offset %s agreement %.4f (%d/%d)" % (best_off, best_ratio, int(best_ratio * len(rec)), len(rec)))
    report["align_offset"] = int(best_off)
    report["align_agreement"] = best_ratio
    sm = difflib.SequenceMatcher(a=rec.tolist(), b=nof[best_off:best_off + len(rec) + 400].tolist(), autojunk=False)
    print("difflib ratio vs crib span %.4f" % sm.ratio())
    print("decode :", gp.indices_to_translit(rec[:120], " "))
    print("crib   :", gp.indices_to_translit(nof[best_off:best_off + 120], " "))

json.dump(report, open(os.path.join(HERE, "lane_600_wells_crib.json"), "w"), indent=1)
print("wrote lane_600_wells_crib.json")
