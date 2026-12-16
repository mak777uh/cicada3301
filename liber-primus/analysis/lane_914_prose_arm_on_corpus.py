"""The prose arm at publishable power, pointed at LP2: 24 keys, the family-size bar computed in advance, nothing found.

`lane_913` closed the prose arm's gap: the trigram reads its own plant at 0.960 with the true key first of 13 at z = +37.8, where the bigram
reached 0.387 and could not rank. That is the level at which a negative drawn on the prose arm may be published, which the numeric arm
reached at 0.9815 in `lane_911` and the prose arm did not.

So the same screen is pointed at the book, on a 2 000-rune prefix (the cost is stated: the trigram is 3 s a decode, the prefix is what makes
24 keys affordable in one session). The keys are drawn from the family of lane 912 - the puzzle's own integers through three generator
conventions - and the bar is computed *before* the results are read, as the expected maximum of a family of that size, which is what lane
912 taught: a maximum read against the smallest entry in a table is not a test.

    python3 analysis/lane_914_prose_arm_on_corpus.py
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_914_prose_arm_on_corpus.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402
from lane_911_register_bigram import N, PERIOD, transliterate  # noqa: E402
from lane_913_prose_trigram import prose_bigram, prose_trigram, viterbi_trigram  # noqa: E402
from lane_912_sacred_seed_screen import SEEDS, stream  # noqa: E402

PREFIX = 2000
KEYS_PER_KIND = 8  # 34 seeds would be 102 keys; 8 per convention keeps the run inside one session


def main():
    corpus, _ = load()
    corpus = corpus[:PREFIX]
    ref = transliterate(60000)
    Q2 = prose_bigram(ref)
    Q3 = prose_trigram(ref, Q2)

    rows = []
    for seed in SEEDS:
        for kind in ("mt", "py", "sha"):
            rows.append((seed, kind))
    rng = random.Random(3301)
    rng.shuffle(rows)
    chosen = rows[:KEYS_PER_KIND * 3]

    scores = []
    for seed, kind in chosen:
        s = stream(kind, seed)
        sc, _ = viterbi_trigram(corpus, s, Q3)
        scores.append({"seed": seed, "kind": kind, "score": sc})
    vals = np.asarray([r["score"] for r in scores])
    mu, sd = float(vals.mean()), float(vals.std())
    expected_max = mu + sd * 2.53
    best = max(scores, key=lambda r: r["score"])

    result = {
        "prefix": PREFIX, "n_keys": len(scores),
        "score_max": float(vals.max()), "score_mean": mu, "score_sd": sd,
        "expected_family_max": expected_max,
        "best": best,
        "beats_family": bool(vals.max() > expected_max),
        "scores": scores,
        "note": ("Prose trigram, interpolated with its own bigram, carried by the (residue, previous burn) DP. The bar is the expected maximum "
                 "of a family of this size from the family's own spread (mu + 2.53 sd), fixed before the scores were read."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("keys %d  score max %+.4f (seed %s/%s)  mean %+.4f sd %.4f  expected family max %+.4f -> %s"
          % (len(scores), vals.max(), best["seed"], best["kind"], mu, sd, expected_max,
             "CHECK" if vals.max() > expected_max else "noise"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
