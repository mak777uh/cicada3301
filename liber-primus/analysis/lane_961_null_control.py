"""Lane 961 - what the exact decoder's number means: the class's floor, not just its target.

Lane 960 gives the corpus a score under the exact MAP decoder for autokey with
repair. A score alone is not a verdict: it needs a floor and a reference, measured
with the same instrument and the same letter model.

    reference   a real page that *is* in the class - a plant built from the book's
                own English, encoded with the construction and decoded back. Its
                score is what a genuine member of the class produces, and lane 960
                already shows the decoder returns that page at 98-99.9 per cent
                agreement, so the reference is not hypothetical.
    floor       a ciphertext that is *not* in the class, decoded as if it were:
                uniform random runes, and real English runes treated as ciphertext.
                Whatever the class-decoder prints from these is the score of "no
                signal at all", and the two families bracket it.
    target      the corpus, at the same lags.

A class is excluded honestly when the target sits with the floor and away from the
reference, *given* a decoder with measured recovery power. That is the shape of
this lane, and it is the only form of exclusion this ledger accepts for a class it
could not previously see.

    python analysis/lane_961_null_control.py
"""

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_961_null_control.json")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import corpus_canonical as cc  # noqa: E402
import lane_958_map_decoder as D  # noqa: E402
import lane_960_exact_map as E  # noqa: E402

N = 29
SEED = 20260105


def main():
    rng = np.random.default_rng(SEED)
    bl = D.author_blocks()
    ext = D.external_runes()
    names = list(bl)
    weight = 32.0
    lm = D.LM().fit([(ext, 1.0)] + [(bl[k], weight) for k in names]).finish()
    q = D.CORPUS_DOUBLET * N
    rate = (1.0 / N) * (1.0 - q)
    corpus = np.asarray(cc.load()[0], dtype=np.int64)
    english = np.concatenate([bl["solved_pages"], bl["front_plain"], bl["tail_parable"]])
    english = np.resize(english, len(corpus))
    calib = float(np.mean([lm.score(bl[k])[1] for k in names]))
    print("letter model calibration on the book's English: %.3f nats/rune (uniform %.3f)"
          % (calib, -math.log(N)))

    rows = []
    for d in (1, 2):
        # reference: the class's own members, three of them, encoded and decoded
        for t in range(3):
            truth = english[t * 1200:(t + 1) * 1200]
            c = D.encode(truth, d, 1, q, rng)
            rec, st = E.viterbi_map(c, d, 1, lm, rate, truth=truth)
            ref = lm.score(rec)[1]
            rows.append({"kind": "reference (recovered plant)", "lag": d, "draw": t,
                         "agreement": st["agreement"], "lm_nats_per_rune": round(ref, 3)})
            print("  d=%d reference %d: recovered at %.4f agreement, LM %+.3f" % (
                d, t, st["agreement"], ref))

        # floors: not in the class, decoded as if it were, five draws each
        for label, make in (("floor: uniform random", lambda: rng.integers(0, N, len(corpus))),
                            ("floor: English as ciphertext", lambda: english)):
            for t in range(5):
                out, st2 = E.viterbi_map(make(), d, 1, lm, rate)
                sc = lm.score(out)[1]
                rows.append({"kind": label, "lag": d, "draw": t,
                             "lm_nats_per_rune": round(sc, 3),
                             "head": "".join(cc.RUNES[t2] for t2 in out[:40])})
                print("  d=%d %-28s draw %d LM %+.3f" % (d, label, t, sc))

        out, st3 = E.viterbi_map(corpus, d, 1, lm, rate)
        sc = lm.score(out)[1]
        rows.append({"kind": "target (corpus)", "lag": d, "lm_nats_per_rune": round(sc, 3),
                     "head": "".join(cc.RUNES[t] for t in out[:40])})
        print("  d=%d %-28s LM %+.3f" % (d, "target: corpus", sc))

    # the verdict, computed rather than asserted
    verdict = {}
    for d in (1, 2):
        ref = [r["lm_nats_per_rune"] for r in rows if r["lag"] == d and r["kind"].startswith("reference")][0]
        floor = [r["lm_nats_per_rune"] for r in rows if r["lag"] == d and r["kind"].startswith("floor")]
        tgt = [r["lm_nats_per_rune"] for r in rows if r["lag"] == d and r["kind"].startswith("target")][0]
        verdict[d] = {"reference": ref, "floor_mean": round(float(np.mean(floor)), 3),
                      "target": tgt,
                      "target_minus_reference": round(float(tgt - ref), 3),
                      "target_minus_floor": round(float(tgt - np.mean(floor)), 3)}
        print("\nd=%d target is %+.3f from the class reference and %+.3f from the floor" % (
            d, tgt - ref, tgt - np.mean(floor)))

    res = {"lane": "961", "calibration": round(calib, 3), "uniform": round(-math.log(N), 3),
           "rows": rows, "verdict": verdict}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
