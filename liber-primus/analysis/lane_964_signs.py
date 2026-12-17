"""Lane 964 - the sign the exclusion forgot.

`K-STAT-99` excludes autokey-with-repair at lags 1 and 2, and every number behind
it was measured at one sign: c_i = p_i + p_{i-d}. The other sign is the same
class and the same decoder - c_i = p_i - p_{i-d}, i.e. alternating subtraction -
and it was never run. An exclusion that covers half of a two-element family is
exactly the kind of record this tree has been correcting all session, so it is
closed before anything else leans on it.

Same instrument, same letter model, same rate (the corpus's doublet rate fixes the
repair keep probability), three families per cell: the class's own plants, two
floors that are not in the class, and the corpus.

    python analysis/lane_964_signs.py            # lags 1-2, both signs (seconds)
    python analysis/lane_964_signs.py --lag3     # lag 3, both signs (minutes)
"""

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_964_signs.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402
import lane_960_exact_map as E  # noqa: E402

N = 29
SEED = 20260107


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lag3", action="store_true")
    args = ap.parse_args()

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
    calib = float(np.mean([lm.score(bl[k])[1] for k in names]))
    print("calibration %.3f nats/rune, uniform %.3f, rate %.4f" % (calib, -math.log(N), rate),
          flush=True)

    lags = (3,) if args.lag3 else (1, 2)
    rows = []
    for d in lags:
        for sign in (1, -1):
            # reference: two plants from the book's own prose
            refs = []
            for t in range(2):
                truth = english[t * 1200:(t + 1) * 1200]
                c = D.encode(truth, d, sign, q, rng)
                rec, st = E.viterbi_map(c, d, sign, lm, rate, truth=truth)
                refs.append((round(lm.score(rec)[1], 3), st["agreement"]))
            # floors: not in the class
            fl = []
            for label, stream in (("uniform", rng.integers(0, N, len(corpus))),
                                  ("english", english)):
                dec, st = E.viterbi_map(stream, d, sign, lm, rate)
                fl.append((label, round(lm.score(dec)[1], 3)))
            dec, st = E.viterbi_map(corpus, d, sign, lm, rate)
            tgt = round(lm.score(dec)[1], 3)
            row = {"lag": d, "sign": sign, "reference": refs, "floor": fl, "target": tgt,
                   "seconds": st["seconds"]}
            rows.append(row)
            print("  d=%d sign %+d  reference %s (agreement %s)  floor %s  target %+.3f"
                  % (d, sign, [r[0] for r in refs], [r[1] for r in refs], fl, tgt), flush=True)

    res = {"lane": "964", "calibration": round(calib, 3),
           "uniform": round(-math.log(N), 3), "repair_rate": round(float(rate), 5),
           "rows": rows}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
