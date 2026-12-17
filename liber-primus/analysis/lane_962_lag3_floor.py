"""Lane 962 - the floor at lag 3, so the lag-3 row of `K-STAT-98` is not an unpaired number.

Lane 961 measured the class's floor and reference at lags 1 and 2 and left lag 3
with a target score and nothing to compare it to. That is exactly the kind of
number this ledger has learned not to trust: a decoder with more freedom scores
fluent-looking output higher, so a lag-3 target of -2.536 means nothing until the
lag-3 floor is measured with the same instrument.

    python analysis/lane_962_lag3_floor.py
"""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_962_lag3_floor.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402
import lane_960_exact_map as E  # noqa: E402

N = 29
SEED = 20260106
D_LAG = 3


def main():
    rng = np.random.default_rng(SEED)
    bl = D.author_blocks()
    ext = D.external_runes()
    names = list(bl)
    lm = D.LM().fit([(ext, 1.0)] + [(bl[k], 32.0) for k in names]).finish()
    q = D.CORPUS_DOUBLET * N
    rate = (1.0 / N) * (1.0 - q)
    corpus = np.asarray(cc.load()[0], dtype=np.int64)
    english = np.resize(np.concatenate([bl["solved_pages"], bl["front_plain"], bl["tail_parable"]]),
                        len(corpus))

    out = {}
    # reference: a real page in the class
    truth = english[:1200]
    c = D.encode(truth, D_LAG, 1, q, rng)
    rec, st = E.viterbi_map(c, D_LAG, 1, lm, rate, truth=truth)
    out["reference"] = {"agreement": st["agreement"], "lm_nats_per_rune": round(lm.score(rec)[1], 3)}
    print("d=3 reference (recovered plant): agreement %.4f, LM %+.3f"
          % (st["agreement"], out["reference"]["lm_nats_per_rune"]), flush=True)

    # floor 1: uniform random runes of the corpus's length
    noise = rng.integers(0, N, len(corpus))
    dec, st = E.viterbi_map(noise, D_LAG, 1, lm, rate)
    out["floor_uniform"] = {"lm_nats_per_rune": round(lm.score(dec)[1], 3), "seconds": st["seconds"]}
    print("d=3 floor (uniform random, full length): LM %+.3f in %.1f s"
          % (out["floor_uniform"]["lm_nats_per_rune"], st["seconds"]), flush=True)

    # floor 2: real English treated as ciphertext
    dec, st = E.viterbi_map(english, D_LAG, 1, lm, rate)
    out["floor_english"] = {"lm_nats_per_rune": round(lm.score(dec)[1], 3), "seconds": st["seconds"]}
    print("d=3 floor (English as ciphertext): LM %+.3f in %.1f s"
          % (out["floor_english"]["lm_nats_per_rune"], st["seconds"]), flush=True)

    # the target, re-measured in this session so all three numbers come from one model
    dec, st = E.viterbi_map(corpus, D_LAG, 1, lm, rate)
    out["target"] = {"lm_nats_per_rune": round(lm.score(dec)[1], 3), "seconds": st["seconds"],
                     "head": "".join(cc.RUNES[t] for t in dec[:60])}
    print("d=3 target (corpus): LM %+.3f in %.1f s"
          % (out["target"]["lm_nats_per_rune"], st["seconds"]), flush=True)

    out["lane"] = "962"
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
