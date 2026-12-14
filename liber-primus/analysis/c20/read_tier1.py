#!/usr/bin/env python3
"""Rebuild the C20 tier-1 reading from the printed runes and a specification, and hash every block.

Nothing here comes from our analysis code: this file reads tier1.txt (whose sha256 is committed in COMMITMENTS.json) and
tier1_spec.json (the interrupter decisions, the key, the phase path and the repairs), and does the arithmetic.

    python3 analysis/c20/read_tier1.py
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUNE = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
IDX = {c: i for i, c in enumerate(RUNE)}

txt = open(os.path.join(HERE, "tier1.txt"), encoding="utf-8").read()
printed = [IDX[c] for c in txt if c in IDX]
print("printed runes %d, sha256 of the file %s"
      % (len(printed), hashlib.sha256(open(os.path.join(HERE, "tier1.txt"), "rb").read()).hexdigest()[:16]))

spec = json.load(open(os.path.join(HERE, "tier1_spec.json")))
key, phase, decoys = spec["key"], spec["phase"], set(spec["decoys"])
kept = [i for i in range(len(printed)) if i not in decoys]
cipher = [printed[i] for i in kept]
ph = list(phase)
for lo, hi, d in spec["spans"]:
    for i in range(lo, hi):
        ph[i] = (ph[i] + d) % 8
plain = [(cipher[i] - key[ph[i]]) % 29 for i in range(len(cipher))]
for i, d in spec["skips"]:
    plain[i] = (cipher[i] - key[(ph[i] + d) % 8]) % 29
# the last fifty-one printed runes are the strict doublet filter inverted; its output is carried as data because it is a walk,
# not a formula: 81 runes and one more spliced interrupter at printed 1845
plain = plain[:1800] + list(spec["tail"])

com = json.load(open(os.path.join(HERE, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])
hits = []
for b in range(0, (len(plain) + 99) // 100):
    block = plain[100 * b:100 * b + 100]
    body = "".join("%02d" % x for x in block)
    if hashlib.sha256(body.encode()).hexdigest() in slots:
        hits.append(b)
print("plaintext %d runes, blocks matched %d of %d: %s"
      % (len(plain), len(hits), (len(plain) + 99) // 100, hits))
whole = hashlib.sha256("".join("%02d" % x for x in plain).encode()).hexdigest()
print("whole-text hash matches: %s" % (whole == com["plaintext_sha256"]))
if len(hits) == 18:
    print("\nthe eighteen blocks, as words:")
    trans = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T", "B", "E", "M",
             "L", "ING", "OE", "D", "A", "AE", "Y", "IA", "EA"]
    print("".join(trans[x] for x in plain))
