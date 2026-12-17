"""Lane 965 - is the exclusion an artefact of the one repair rate the corpus implies?

`K-STAT-99`..`K-STAT-101` exclude autokey-with-repair at lags 1-3 with the repair
rate fixed at 2.78 per cent of positions - the value the corpus's own doublet
deficit forces. That is the right rate for the encoder the corpus's statistics
describe, and it is also the obvious objection: the exclusion only covers an
encoder that chose that rate.

The exact decoder makes the answer cheap. The rate enters one line of the score
(`log(1-r)` if the chain holds, `log(r/28)` if the position was repaired), so the
same 900-cell pass can be repeated over a grid of rates. For each rate the test is
matched: a plant encoded with that rate and decoded with it must be recovered
before the corpus reading means anything at that rate.

    python analysis/lane_965_rate_grid.py
"""

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_965_rate_grid.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402
import lane_960_exact_map as E  # noqa: E402

N = 29
SEED = 20260108
RATES = (0.005, 0.010, 0.015, 0.020, 0.0278, 0.040, 0.060, 0.100, 0.200, 0.400, 0.807)


def encode_at(plant, d, rate, rng):
    """c = p + p_{i-d}, then rewrite a fraction `rate` of positions with a fresh rune"""
    key = np.concatenate([np.zeros(d, dtype=np.int64), plant[:-d]])
    c = (plant + key) % N
    hits = rng.random(len(c)) < rate              # `rate` is the fraction of positions rewritten
    for i in np.nonzero(hits)[0]:
        if i == 0:
            continue
        v = int(rng.integers(0, N - 1))
        c[i] = v + (v >= c[i - 1])
    return c


def main():
    rng = np.random.default_rng(SEED)
    bl = D.author_blocks()
    ext = D.external_runes()
    names = list(bl)
    lm = D.LM().fit([(ext, 1.0)] + [(bl[k], 32.0) for k in names]).finish()
    corpus = np.asarray(cc.load()[0], dtype=np.int64)
    english = np.resize(np.concatenate([bl["solved_pages"], bl["front_plain"], bl["tail_parable"]]),
                        len(corpus))
    d = 1
    print("rate grid at lag 1; each cell is matched - plant encoded at r, decoded at r", flush=True)
    rows = []
    for r in RATES:
        truth = english[:1200]
        c = encode_at(truth, d, r, rng)
        rec, st = E.viterbi_map(c, d, 1, lm, r, truth=truth)
        ref = lm.score(rec)[1]
        out, st2 = E.viterbi_map(corpus, d, 1, lm, r)
        tgt = lm.score(out)[1]
        head = "".join(cc.RUNES[t] for t in out[:40])
        rows.append({"rate": r, "reference": round(ref, 3), "agreement": st["agreement"],
                     "target": round(tgt, 3), "gap": round(tgt - ref, 3),
                     "seconds": st2["seconds"], "head": head})
        print("  r=%.3f  plant recovered at %.3f agreement -> %+.3f   corpus %+.3f   gap %+.3f"
              % (r, st["agreement"], ref, tgt, tgt - ref), flush=True)

    worst = max(rows, key=lambda x: x["gap"])
    print("\nbest cell for the corpus: rate %.3f, gap %+.3f (a member needs gap ~0)" % (
        worst["rate"], worst["gap"]))
    res = {"lane": "965", "lag": d, "rates": list(RATES), "rows": rows,
           "best_gap": worst["gap"], "best_rate": worst["rate"]}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("artifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
