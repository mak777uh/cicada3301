"""The register screen pointed at a family with a prior: streams from the puzzle's own numbers, read as a number list and as prose.

`lane_911` built a two-armed screen - a numeric bigram and a prose bigram, both carried by the same residue DP - and calibrated it on plants
(0.9815 and 0.3865 recovery, mismatched arms 0.0686 and 0.0602). A screen that has only been pointed at random keys has measured itself and
nothing else. This lane points it at a family that carries a prior: period-40 streams built from the integers the puzzle itself printed and
from the phrases its own text repeats, through three generator conventions (Mersenne Twister, Python's Mersenne, SHA-256 expansion).

The question the family asks is narrow on purpose: under any of those streams, does LP2 decode to a number list, or to bigram-readable prose,
at a level the plant's decoys do not reach? The bar is the plant's, and the numeric arm's power is the one that was measured at 0.98, so a
positive here would be read with the numeric arm and a negative is stated only for that arm - the prose arm's 0.387 is not enough to carry
a negative of its own (`K-INST-415`).

    python3 analysis/lane_912_sacred_seed_screen.py
"""
import hashlib
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_912_sacred_seed_screen.json")
sys.path.insert(0, HERE)
from corpus_canonical import load  # noqa: E402
from lane_911_register_bigram import (N, PERIOD, numeric_bigram, prose_bigram, transliterate,  # noqa: E402
                                      viterbi, recovery, read)

SEEDS = sorted({3301, 1033, 29, 23, 137, 418, 666, 93, 31, 156, 777, 220, 284, 509, 503, 79, 41, 17, 13, 761,
                359, 834, 12956, 2012, 2013, 2014, 242, 65537, 845145127,
                3301 * 1033, 3301 * 509, 3301 * 503, 509 * 503, 17 * 29 * 3301})


def stream(kind, seed, n=PERIOD):
    if kind == "mt":
        r = np.random.RandomState(seed % (2 ** 32))
        return [int(x) for x in r.randint(0, N, n)]
    if kind == "py":
        r = random.Random(seed)
        return [r.randrange(N) for _ in range(n)]
    if kind == "sha":
        h = hashlib.sha256(str(seed).encode()).digest()
        return [b % N for b in (h * (n // len(h) + 1))[:n]]
    raise ValueError(kind)


def main():
    corpus, _ = load()
    Q_num = numeric_bigram()
    Q_pro = prose_bigram(transliterate(60000))
    ref = json.load(io.open(os.path.join(HERE, "lane_911_register_bigram.json"), encoding="utf-8"))
    bar = ref["bar"]

    rows = []
    for seed in SEEDS:
        for kind in ("mt", "py", "sha"):
            s = stream(kind, seed)
            a, da = viterbi(corpus, s, Q_num)
            b, db = viterbi(corpus, s, Q_pro)
            rows.append({"seed": seed, "kind": kind, "delta": a - b, "numeric_score": a, "prose_score": b,
                         "prose_read": read(db, Q_pro)})

    deltas = np.asarray([r["delta"] for r in rows])
    prose_reads = np.asarray([r["prose_read"] for r in rows])
    best = max(rows, key=lambda r: r["delta"])

    # what a family of this size produces by chance, from the key-to-key spread itself (order statistics of the maximum)
    mu, sd = float(deltas.mean()), float(deltas.std())
    expected_max = mu + sd * 2.53  # E[max] of 102 normal draws
    best_z = (deltas.max() - mu) / sd

    result = {
        "n_keys": len(rows), "seeds": SEEDS, "kinds": ["mt", "py", "sha"],
        "delta_max": float(deltas.max()), "delta_mean": mu, "delta_sd": sd,
        "prose_read_max": float(prose_reads.max()), "prose_read_mean": float(prose_reads.mean()),
        "bar": bar, "best": best,
        "beats_bar": bool(deltas.max() > bar),
        "expected_family_max": expected_max,
        "best_z_against_family": best_z,
        "plant_power": {"numeric": ref["plants"]["numeric"]["recovery_numeric_model"],
                        "prose": ref["plants"]["prose"]["recovery_prose_model"]},
        "note": ("Period-40 streams from the puzzle's own integers through three conventions. The largest delta is read against what a "
                 "family of the same size produces by chance (mu + 2.53 sd, the expected maximum of 102 draws) rather than against the "
                 "smallest number in the table, and the prose arm's 0.387 recovery does not license a negative of its own, so prose_read "
                 "is context rather than a test."),
    }
    json.dump(result, open(OUT, "w"), indent=1)

    print("keys %d  delta max %+.4f (seed %s, %s)  mean %+.4f sd %.4f  bar %+.4f -> %s"
          % (len(rows), deltas.max(), best["seed"], best["kind"], deltas.mean(), deltas.std(), bar,
             "BEATS BAR" if deltas.max() > bar else "noise"))
    print("prose-read max %+.4f mean %+.4f" % (prose_reads.max(), prose_reads.mean()))
    print("best z against its own family %+.2f; a family this size reaches %+.4f by chance (mu + 2.53 sd)"
          % (best_z, expected_max))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
