"""The prose arm at trigram: one more burn dimension of state, and the question is whether the prose null becomes publishable.

`K-INST-415` left the prose arm at 0.387 recovery, which reads prose but cannot make the true key the single best of 41, so no negative
drawn on that arm may be published. The numeric arm, at 0.9815, may. This lane closes the gap if it can be closed cheaply.

The state grows by exactly one dimension. With a periodic stream the plaintext at i is p_i = (c_i - k_{i+r}) mod 29, so a trigram needs
p_{i-1} and p_{i-2}, which are functions of the residue and of the last *two* burn counts:

    p_{i-1} = (c_{i-1} - k_{i-1+r-b_i}) mod 29
    p_{i-2} = (c_{i-2} - k_{i-2+r-b_i-b_{i-1}}) mod 29

so the state becomes (r, b_prev) - 40 x (BURN+1) - and the emission at i is Q3[p_{i-2}, p_{i-1}, p_i]. The model is a trigram interpolated
with its own bigram (0.8 / 0.2), which is what makes it usable on a 60 000-rune reference without falling into zeros.

Measured on a 3 000-rune prefix so that the cost stays honest: the same plants as lanes 909-911, the same suppression 0.807, the same
decoy family as the bar, and the three models of increasing order compared on the same ciphertexts.

    python3 analysis/lane_913_prose_trigram.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_913_prose_trigram.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402
from lane_911_register_bigram import (N, PERIOD, benford_list, encipher,  # noqa: E402
                                      numeric_bigram, transliterate)

L_PREFIX = 3000
BURN = 2
DECOYS = 12


def prose_bigram(sample):
    counts = np.full((N, N), 0.2)
    a = np.asarray(sample)
    for x, y in zip(a[:-1], a[1:]):
        counts[x, y] += 1.0
    return counts / counts.sum(axis=1, keepdims=True)


def prose_trigram(sample, Q2):
    counts = np.full((N, N, N), 0.05)
    a = np.asarray(sample)
    for x, y, z in zip(a[:-2], a[1:-1], a[2:]):
        counts[x, y, z] += 1.0
    P3 = counts / counts.sum(axis=2, keepdims=True)
    return 0.8 * P3 + 0.2 * Q2[None, :, :]


def viterbi_trigram(ct, stream, Q3, burn=BURN):
    """State (r, b_prev): the residue and the burn count that produced the previous symbol."""
    L = len(stream)
    ct = np.asarray(ct)
    st = np.asarray(stream)
    n = len(ct)
    idx = np.arange(L)
    neg = -1e18
    logQ3 = np.log(Q3)
    # the first position has no history: use the marginal of the model row
    flat = np.log(np.maximum(Q3.reshape(N * N, N).mean(axis=1), 1e-12)).reshape(N, N)
    p0 = (ct[0] - st[idx]) % N
    score = np.full((L, burn + 1), neg)
    score[:, 0] = flat[0, p0]
    ptr = np.zeros((n, L, burn + 1), dtype=np.int8)
    for i in range(1, n):
        new = np.full((L, burn + 1), neg)
        arg = np.zeros((L, burn + 1), dtype=np.int8)
        p_now = (ct[i] - st[(i + idx) % L]) % N
        for b in range(burn + 1):
            p_prev = (ct[i - 1] - st[((i - 1) + (idx - b) % L) % L]) % N
            for bp in range(burn + 1):
                if i >= 2:
                    p_prev2 = (ct[i - 2] - st[((i - 2) + (idx - b - bp) % L) % L]) % N
                    em = logQ3[p_prev2, p_prev, p_now]
                else:
                    em = flat[p_prev, p_now]

                cand = np.roll(score[:, bp], b) + em
                take = cand > new[:, b]
                new[:, b] = np.where(take, cand, new[:, b])
                arg[:, b] = np.where(take, bp, arg[:, b])
        score = new
        ptr[i] = arg
    r, b = np.unravel_index(int(np.argmax(score)), score.shape)
    total = float(score[r, b])
    out = [0] * n
    bstates = np.zeros(n, dtype=np.int64)
    bstates[n - 1] = b
    for i in range(n - 1, -1, -1):
        out[i] = int((ct[i] - st[(i + r) % L]) % N)
        if i:
            bp = int(ptr[i][r][bstates[i]])
            r = (r - bstates[i]) % L
            bstates[i - 1] = bp
    return total / n, out


def recovery(dec, plain):
    return float(np.mean(np.asarray(dec) == np.asarray(plain)))


def main():
    rng = random.Random(3301)
    corpus, _ = load()
    ref = transliterate(60000)
    Q2 = prose_bigram(ref)
    Q3 = prose_trigram(ref, Q2)
    Qn = numeric_bigram()

    true_stream = [rng.randrange(N) for _ in range(PERIOD)]
    arms = {}
    for name, plain in (("numeric", benford_list(L_PREFIX, random.Random(11))),
                        ("prose", transliterate(L_PREFIX))):
        ct = encipher(plain, true_stream, random.Random(3301))
        s3, d3 = viterbi_trigram(ct, true_stream, Q3)
        decoys = []
        for _ in range(DECOYS):
            s = [rng.randrange(N) for _ in range(PERIOD)]
            a, _ = viterbi_trigram(ct, s, Q3)
            decoys.append(a)
        decoys = np.asarray(decoys)
        arms[name] = {"recovery_trigram": recovery(d3, plain), "score": s3,
                      "decoy_mean": float(decoys.mean()), "decoy_sd": float(decoys.std()),
                      "decoy_max": float(decoys.max()),
                      "rank_of_true_key": int((decoys > s3).sum()) + 1,
                      "z": float((s3 - decoys.mean()) / decoys.std())}

    result = {
        "prefix": L_PREFIX, "burn": BURN, "decoys": DECOYS,
        "plants": arms,
        "note": ("The trigram is interpolated with its own bigram so that a 60 000-rune reference does not fall into zeros. Measured on a "
                 "3 000-rune prefix; recovery is quoted for that prefix, not for the corpus. The state is (residue, previous burn count), "
                 "which is what a second order of plaintext history costs."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    for name in ("numeric", "prose"):
        a = arms[name]
        print("%-8s trigram recovery %.3f | score %+.4f  decoys mean %+.4f sd %.4f max %+.4f | rank %d  z %+.2f"
              % (name, a["recovery_trigram"], a["score"], a["decoy_mean"], a["decoy_sd"], a["decoy_max"],
                 a["rank_of_true_key"], a["z"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
