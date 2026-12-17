"""Lane 966 - lag 3 at the second sign, lean: the one cell lane 964 never reached.

Lane 964 measured both signs at lags 1 and 2 (`K-STAT-100`) and then went to lag 3,
where each decode of the full corpus costs 5-8 minutes; under load it did not
finish. The lag-3 row does not need everything re-measured, because lane 962
already gives the lag-3 reference and both lag-3 floors at sign +1:

    class reference (recovered plant, 0.9975 agreement)   -2.056
    floor: uniform random runes                           -2.553
    floor: English as ciphertext                          -2.546
    target: the corpus, sign +1                           -2.536

What is missing is the corpus at sign -1, and one floor measured at that same sign
so the pairing is honest rather than borrowed. That is two decodes instead of five.

    python analysis/lane_966_sign_minus_lag3.py
"""

import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_966_sign_minus_lag3.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402
import lane_960_exact_map as E  # noqa: E402

N = 29
SEED = 20260109
D_LAG = 3
SIGN = -1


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
    out = {"lane": "966", "lag": D_LAG, "sign": SIGN, "repair_rate": round(float(rate), 5)}

    truth = english[:1200]
    c = D.encode(truth, D_LAG, SIGN, q, rng)
    rec, st = E.viterbi_map(c, D_LAG, SIGN, lm, rate, truth=truth)
    out["reference"] = {"lm_nats_per_rune": round(lm.score(rec)[1], 3),
                        "agreement": st["agreement"], "seconds": st["seconds"]}
    print("reference (plant recovered): %+.3f at %.4f agreement in %.0f s"
          % (out["reference"]["lm_nats_per_rune"], st["agreement"], st["seconds"]), flush=True)

    dec, st = E.viterbi_map(corpus, D_LAG, SIGN, lm, rate)
    out["target"] = {"lm_nats_per_rune": round(lm.score(dec)[1], 3), "seconds": st["seconds"],
                     "head": "".join(cc.RUNES[t] for t in dec[:50])}
    print("target (corpus, sign -1): %+.3f in %.0f s"
          % (out["target"]["lm_nats_per_rune"], st["seconds"]), flush=True)

    noise = rng.integers(0, N, len(corpus))
    dec, st = E.viterbi_map(noise, D_LAG, SIGN, lm, rate)
    out["floor_uniform"] = {"lm_nats_per_rune": round(lm.score(dec)[1], 3),
                            "seconds": st["seconds"]}
    print("floor (uniform random, sign -1): %+.3f in %.0f s"
          % (out["floor_uniform"]["lm_nats_per_rune"], st["seconds"]), flush=True)

    out["gap_to_reference"] = round(out["target"]["lm_nats_per_rune"]
                                    - out["reference"]["lm_nats_per_rune"], 3)
    out["gap_to_floor"] = round(out["target"]["lm_nats_per_rune"]
                               - out["floor_uniform"]["lm_nats_per_rune"], 3)
    print("target is %+.3f from the class and %+.3f from the floor (a member needs ~0 from the class)"
          % (out["gap_to_reference"], out["gap_to_floor"]), flush=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
