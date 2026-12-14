"""Why exactly these four blocks? Look at what they contain that the others do not.

Fifteen blocks hash and four do not, and every error class a decoder can reach has been excluded.  That leaves the
possibility that the four are not *wrong* but *different*: they contain the ciphertext features the generator handles by a
convention we do not know.  The two candidates are exactly the two features the construction is documented to have -
spliced F interrupters and the doublet filter - so this lane maps both onto block indices:

  * where do the 22 adjacent-equal pairs in the ciphertext fall?
  * where do the 79 printed F runes fall, and which of them are in the seven slots our model nulls?
  * where do the plaintext's own doublets fall, and do any of the four blocks contain one?

If the four failing blocks are precisely the blocks holding a doublet or an interrupter, the residue is a convention and
the search was never going to find it.  If they are scattered at random, the explanation is something else.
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
from lane_503_em_climb import decode_align  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]["1"]
slots = set(com["block_hashes_padded"])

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
nb = (len(seq) + 99) // 100


def ser(v):
    return "".join("%02d" % int(x) for x in v)


base = [b // 100 for b in range(0, len(seq), 100)
        if hashlib.sha256(ser(seq[b:b + 100]).encode()).hexdigest() in slots]
good = set(base)
bad = [b for b in range(nb) if b not in good]
print("good blocks %s" % sorted(good))
print("bad  blocks %s" % bad)

# ciphertext doublets, in printed-rune space and in plaintext-index space
dbl_printed = [int(i) for i in np.flatnonzero(full[1:] == full[:-1]) + 1]
plain_of = {int(p): int(np.searchsorted(src, p)) for p in range(len(full))}
rows = []
for p in dbl_printed:
    j = plain_of.get(p - 1)
    rows.append((p, None if j is None else j, None if j is None else j // 100))
print("\nciphertext doublets: %d" % len(dbl_printed))
inside_bad = [r for r in rows if r[2] is not None and r[2] in bad]
print("  in bad blocks: %d of %d -> %s" % (len(inside_bad), len(rows), [(r[0], r[2]) for r in inside_bad]))
from collections import Counter
print("  per block:", sorted(Counter(r[2] for r in rows).items()))

# printed F runes: which blocks hold them
f_positions = [i for i in np.flatnonzero(full == F)]
null_cipher = [int(p) for p, k in zip(np.flatnonzero(keep == False), kind) if k == "F"]
blocks_with_f = Counter(int(np.searchsorted(src, p)) // 100 for p in f_positions if p in plain_of and plain_of[p] < len(seq))
print("\nprinted F runes per block:", sorted(blocks_with_f.items()))
nulls = [p for p in f_positions if kind[int(p)] == "F"]
print("nulls at printed positions %s -> blocks %s"
      % (nulls, [ (plain_of[p] // 100) if p in plain_of else None for p in nulls]))

# plaintext's own doublets
p_dbl = [int(i) for i in np.flatnonzero(seq[1:] == seq[:-1]) + 1]
print("\nplaintext doublets: %d, blocks %s" % (len(p_dbl), sorted(Counter(i // 100 for i in p_dbl).items())))

summary = {
    "good": sorted(good), "bad": bad,
    "ciphertext_doublets": len(dbl_printed),
    "doublets_in_bad": [[r[0], r[2]] for r in inside_bad],
    "doublets_per_block": sorted((int(k) if k is not None else -1, v) for k, v in Counter(r[2] for r in rows).items()),
    "printed_F_per_block": sorted(blocks_with_f.items()),
    "nulls": [int(x) for x in nulls],
    "plaintext_doublets": [[int(i), int(i // 100)] for i in p_dbl],
}
json.dump(summary, open(os.path.join(HERE, "lane_646_block_features.json"), "w"), indent=1)
print("\nwrote lane_646_block_features.json")
