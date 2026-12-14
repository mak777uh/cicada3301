"""The strict filter: decrypt deterministically instead of guessing repairs.

Their challenge text says tier 1 is a "periodic-keyword Vigenere, run through the LP2 doublet filter, with F interrupters",
and the parts they keep secret are the keyword and "the exact filter".  Our decoder treats a repair as a statistical
decision, which leaves ~8% of runes wrong - and a wrong repair costs every rune after it inside a block, so no block
matches.

But the filter has a deterministic reading, the one their own campaign calls key-skip: advance the key symbol while the
candidate output would equal the previous output, then emit.  Under that rule decryption has no free choices at all: the
ciphertext itself says where a skip happened, because a skip is the only way an output can repeat the previous output.
So this lane decrypts strictly:

    j advances by one per rune; if the ciphertext rune equals the previous ciphertext rune, the encoder must have skipped,
    so j advances twice - and the skipped symbol is then checked, not chosen: p + k[j-1] must equal the previous output.

If the keyword we climbed is right and the filter is this one, the result is the plaintext, and the hash says so.  All
eight rotations, both signs, and both interrupter conventions are tried, and every variant is hashed.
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
import pscreen  # noqa: E402
from lp import score as _score  # noqa: E402

N, F = 29, 0
C20 = os.path.join(HERE, "c20")
Q = _score.default()
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]
KEY = np.asarray([20, 23, 19, 24, 4, 10, 6, 3], dtype=np.int64)

txt = open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read()
full = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
core = full[full != F]


def strict_decrypt(cipher, key, sign=1, start=0):
    """Decrypt under the strict doublet filter. Returns (plain, j_end, violations)."""
    L = len(key)
    out, j, prev, viol = [], start, None, 0
    ci = cipher.tolist()
    for c in ci:
        p = (c - sign * int(key[j % L])) % N
        if prev is not None and c == prev:
            # the encoder must have skipped one key symbol: verify it produced the previous output
            j2 = j + 1
            p2 = (c - sign * int(key[j2 % L])) % N
            if (p2 + sign * int(key[j % L])) % N != prev:
                viol += 1
            else:
                j = j2
                p = p2
        out.append(p % N)
        j += 1
        prev = c
    return np.asarray(out, dtype=np.int64), j, viol


def test(seq, label, tier="1"):
    seq = np.asarray(seq, dtype=np.int64)
    s = "".join("%02d" % int(v) for v in seq)
    slots = set(com[tier]["block_hashes_padded"])
    hits = [b // 100 for b in range(0, len(seq) - 99, 100)
            if hashlib.sha256("".join("%02d" % int(v) for v in seq[b:b + 100]).encode()).hexdigest() in slots]
    whole = hashlib.sha256(s.encode()).hexdigest() == com[tier]["plaintext_sha256"]
    print("%-40s %4d runes  whole %-5s blocks %d %s" % (label, len(seq), "MATCH" if whole else "no", len(hits),
                                                        hits[:5]))
    return dict(whole=bool(whole), blocks=hits)


rows = []
for sign in (1, -1):
    for rot in range(8):
        key = np.roll(KEY, -rot)
        for name, cin in (("core1810", core), ("printed1889", full)):
            plain, j_end, viol = strict_decrypt(cin, key, sign=sign)
            score = Q.score_norm(gp.indices_to_translit(plain))
            label = "%s sig%+d rot%d viol%d sc%.2f" % (name, sign, rot, viol, score)
            r = test(plain, label)
            r.update(sign=sign, rot=int(rot), variant=name, violations=int(viol), score=float(score),
                     key_used=int(j_end))
            rows.append(r)

rows.sort(key=lambda r: -r["score"])
print("\nbest reads by quadgram:")
for r in rows[:4]:
    print("  %s sig%+d rot%d viol%d %.3f whole %s blocks %d"
          % (r["variant"], r["sign"], r["rot"], r["violations"], r["score"], r["whole"], len(r["blocks"])))

json.dump(rows, open(os.path.join(HERE, "lane_620_strict_filter.json"), "w"), indent=1)
print("wrote lane_620_strict_filter.json")
