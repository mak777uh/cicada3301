"""Retest the crib against the commitment without assuming the F runes are nulls.

lane_600 hashed 1810-rune windows of the crib (the ciphertext minus its 79 F runes) and found nothing.  But 79 F runes in
1889 printed runes is about the 1-in-29 rate a random rune hits F, so the Fs need not be nulls at all: if they are
ordinary enciphered runes, the plaintext is 1889 runes long, our 1810-rune core silently drops 79 real plaintext runes,
and every crib window we hashed was the wrong length.

So: hash every 100-rune window of the transliterated book once, then for each 1889-rune window check its 19 block
positions against the published slot set (19 real + 11 decoys), plus the whole-window hash.  A hit here would mean the
tier-1 plaintext is the book verbatim and that the F-is-a-null assumption was the only thing in the way.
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

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]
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


def ser(seq):
    return "".join("%02d" % int(v) for v in seq)


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


raw_txt = open(os.path.join(C20, "wells.txt"), encoding="utf-8").read()
body = raw_txt[raw_txt.find("*** START OF THIS PROJECT GUTENBERG"):raw_txt.find("*** END OF THIS PROJECT GUTENBERG")]
crib = translit(body)
codes = ser(crib)
n = len(crib)
print("crib runes %d; tier1 printed %d -> %d blocks"
      % (n, com["1"]["printed_runes"], (com["1"]["printed_runes"] + 99) // 100))

h100 = [sha(codes[2 * b:2 * (b + 100)]) for b in range(n - 100 + 1)]
slots = {t: set(com[t]["block_hashes_padded"]) for t in ("1", "2", "3")}
whole = {t: com[t]["plaintext_sha256"] for t in ("1", "2", "3")}

report = {}
for tier_len in (1889, 1810):
    nb = (tier_len + 99) // 100
    res = {}
    for t in ("1", "2", "3"):
        full_hits, block_hits = [], []
        for b in range(0, n - tier_len + 1):
            if sha(codes[2 * b:2 * (b + tier_len)]) == whole[t]:
                full_hits.append(b)
            for m in range(nb):
                off = b + 100 * m
                if off > n - 100:
                    break
                if h100[off] in slots[t]:
                    block_hits.append((b, m))
        res[t] = {"full": full_hits, "blocks": block_hits[:12], "nblocks": len(block_hits)}
        print("tier %s, window %d: full %s, block hits %d %s"
              % (t, tier_len, full_hits, len(block_hits), block_hits[:5]))
    report["window_%d" % tier_len] = res

json.dump(report, open(os.path.join(HERE, "lane_606_crib_len1889.json"), "w"), indent=1)
print("wrote lane_606_crib_len1889.json")

# tail block of a 1889-rune window is 89 runes; check those too
tails = {}
slots1 = slots["1"]
for b in range(0, n - 89 + 1):
    if sha(codes[2 * b:2 * (b + 89)]) in slots1:
        tails.setdefault(sha(codes[2 * b:2 * (b + 89)]), b)
print("89-rune windows hitting a tier-1 slot:", tails)
