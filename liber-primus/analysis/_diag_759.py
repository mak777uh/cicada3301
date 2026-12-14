"""Sanity check before believing lane_759: does the true path exist, what does it score, and does a wider beam find it?

The plant is rebuilt here from scratch, because the key draws consume the same RNG the deletions do - reusing the returned key with a fresh
Random would give a different deletion pattern and a meaningless comparison.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis", "campaign18_skip"))
sys.path.insert(0, os.path.join(ROOT, "src"))
import skipdecode as sk  # noqa: E402
import lp.gematria as gp  # noqa: E402
import lane_759_vdelete_identifiability as L  # noqa: E402

depth, rate, seed = 60, 0.187, 2000
r = random.Random(seed)
P = gp.keyword_to_indices(L.PLAIN)[:depth]
K = [r.randrange(29) for _ in range(depth * 4 + 64)]
C, truth, accs = [], [], []
acc = 0
for p in P:
    acc += 1
    if r.random() < rate:
        continue
    accs.append(acc)
    C.append((p + K[acc]) % 29)
    truth.append(p)

# the truth must be recoverable from the ciphertext at the true key positions, or the decoder is being blamed for a broken plant
rebuilt = [(C[i] - K[accs[i]]) % 29 for i in range(len(C))]
print("printed %d of %d runes" % (len(C), depth))
print("plant self-consistent:", rebuilt == truth)
tl_true = sk.idx_to_trans(truth)
print("true translit score_norm: %.3f" % sk.Q.score_norm(tl_true))
print("true drifts (key advance beyond 1):", sorted(set(b - a - 1 for a, b in zip([0] + accs[:-1], accs))))

for bw in (200, 2000, 20000):
    res = L.decode(C, K, "drift", beam_w=bw)
    print("beam %6d  recovery %.3f  score %.3f" % (bw, L.recovery(truth, res["plain"]), res["score_norm"]))
