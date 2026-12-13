"""Lane 576: is the periodic ladder blind to the interrupter convention, as the stream decoder was?

K-INST-215 measured that the instrument every lane uses reads a plant built the book's way - F written literally and
consuming no keystream - at 0.178, while a skip-aware read recovers 1.0000.  The generator families, the library, the prose
pool, the block-as-key pairing, the deck and the autokey primer were all re-read under the correct convention because of it.
The periodic ladder - lengths six to eighteen, the largest single body of nulls in this map - was not.

So the ladder carries a question its own numbers cannot answer, and this lane asks it the same way C9's was asked: put a
plant of known construction through the ladder's own instrument and see whether the instrument can recover it.  If it can,
every ladder null stands under both conventions and the row closes.  If it cannot, then lengths six to eighteen say
something about a cipher the book may not have used, and the ladder needs the same re-read the generator grid got.

The instrument is `lane_503_em_climb.decode_align`, which builds P = ct - key and searches a phase path over a periodic key
with skip and drop steps.  Its own model already contains a skip of the key cursor, which is a different thing from an
interrupter that freezes the cursor, and the point of the test is precisely to see whether its model covers this one.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import pscreen  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_576_ladder_convention.json")
LEN = 240
RATE_F = 0.036


def main():
    QLOG = pscreen.mixture()
    rs = np.random.default_rng(576)
    base = np.asarray(l477.cleartext(LEN + 60), dtype=np.int64)[:LEN].copy()
    base[base == F] = 1          # keep the core free of F, so an interrupter position is unambiguous
    mask = rs.random(LEN) < RATE_F
    pt_core = np.asarray([int(v) for v, m in zip(base, mask) if not m], dtype=np.int64)
    n_core = len(pt_core)
    print("plant: %d runes, %d interrupters (%.3f), %d enciphered positions"
          % (LEN, int(mask.sum()), mask.mean(), n_core))

    out = {"plant": dict(runes=LEN, interrupters=int(mask.sum()), core=int(n_core)), "cells": {}}
    for L in (6, 8, 12):
        key = rs.integers(0, N, size=L)
        ks = np.asarray([int(key[i % L]) for i in range(n_core)], dtype=np.int64)
        # the book's way: the key cursor freezes at an interrupter
        ct_core = (pt_core + ks) % N
        ct_full = []
        j = 0
        for m in mask:
            if m:
                ct_full.append(F)
            else:
                ct_full.append(int(ct_core[j]))
                j += 1
        ct_full = np.asarray(ct_full, dtype=np.int64)
        val, phi, kinds = decode_align(ct_full, key, QLOG)
        phi = np.asarray(phi)
        rec = (ct_full - key[phi % L]) % N
        keep = [not m for m in mask]
        hits = tot = 0
        for i, k in enumerate(keep):
            if not k:
                continue
            tot += 1
            hits += int(rec[i] == pt_core[len([1 for m2 in keep[:i] if not m2]) - 1])
        rec_skip = hits / float(max(1, tot))

        # the other convention: the key advances on F too, which is what every ladder lane assumes
        ks2 = np.asarray([int(key[i % L]) for i in range(LEN)], dtype=np.int64)
        ct_consume = (base + ks2) % N
        val2, phi2, kinds2 = decode_align(ct_consume, key, QLOG)
        rec2 = (ct_consume - key[np.asarray(phi2) % L]) % N
        rec_consume = float(np.mean(rec2 == base))

        cell = dict(length=L, score_skip=round(float(val), 4), score_consume=round(float(val2), 4),
                    recovery_skip_convention=round(rec_skip, 4), recovery_consume_convention=round(rec_consume, 4))
        out["cells"]["L%d" % L] = cell
        print("L=%-2d book's convention: recovery %.4f (score %.2f) | consuming: recovery %.4f (score %.2f)"
              % (L, rec_skip, val, rec_consume, val2))

    worst = min(c["recovery_skip_convention"] for c in out["cells"].values())
    best = max(c["recovery_consume_convention"] for c in out["cells"].values())
    out["recovery_skip_min"] = worst
    out["recovery_consume_max"] = best
    out["ladder_blind"] = bool(worst < 0.90)
    print("\nbook's convention minimum recovery %.4f ; consuming maximum %.4f" % (worst, best))
    out["verdict"] = ("the ladder is blind to the interrupter convention, so its nulls are conditional on the consuming "
                      "convention" if out["ladder_blind"] else
                      "the ladder reads both conventions, so its nulls stand under either")
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
