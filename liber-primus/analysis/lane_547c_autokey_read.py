"""Lane 547c: the autokey read on the one arm that has power, over every block.

Lane 547b measured where the instrument can see at all: with primer length 3 under the additive sign, a genuine autokey
plant separates from a uniform-random block by 2.46 nats per window, while primer lengths 1 and 2 separate by 0.02-0.04
and the subtractive sign by 0.04-0.10.  Those arms are not null results, they are instruments with no power, and they are
recorded as such.  The read is therefore the L=3 additive arm over all 54 blocks at 240 runes each, with the bar taken
from the plant's own selection maximum, exactly as in 547b.

Coverage stated up front: primer length above three is not read; the subtractive convention is not read; the window is the
first 240 runes of each block, not the block.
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
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402

N = 29
L, SIGN, WIN = 3, +1, 240
OUT = os.path.join(HERE, "lane_547_autokey_read.json")


def primers(L):
    grids = np.meshgrid(*[np.arange(N, dtype=np.int64)] * L, indexing="ij")
    return np.stack([g.ravel() for g in grids], axis=1)


def best_over_primers(ct, QLOG, chunk=6000):
    ct = np.asarray(ct, dtype=np.int64)[:WIN]
    n = len(ct)
    allp = primers(L)
    best = (-1e30, None)
    for start in range(0, allp.shape[0], chunk):
        pr = allp[start:start + chunk]
        m = pr.shape[0]
        p = np.empty((m, n), dtype=np.int64)
        p[:, :L] = (SIGN * (ct[:L][None, :] - pr)) % N
        for i in range(L, n):
            p[:, i] = (SIGN * (ct[i] - p[:, i - L])) % N
        idx = p[:, :-3] * N ** 3 + p[:, 1:-2] * N ** 2 + p[:, 2:-1] * N + p[:, 3:]
        sc = QLOG[idx].sum(axis=1) / float(n - 3)
        j = int(np.argmax(sc))
        if sc[j] > best[0]:
            best = (float(sc[j]), pr[j].tolist())
    return best


def main():
    QLOG = pscreen.mixture()
    pt = np.asarray(l477.cleartext(2400), dtype=np.int64)[:WIN]
    k = [5, 11, 27] + [int(x) for x in pt[:WIN - L]]
    plant_ct = np.array([(int(pt[i]) + k[i]) % N for i in range(WIN)], dtype=np.int64)
    import random
    rng = random.Random(547)
    rand_ct = np.array([rng.randrange(N) for _ in range(WIN)], dtype=np.int64)

    plant_score, plant_primer = best_over_primers(plant_ct, QLOG)
    rand_score, _ = best_over_primers(rand_ct, QLOG)
    bar = plant_score - 0.05
    out = {"arm": "autokey, primer length 3, additive", "window": WIN,
           "gate": dict(plant_score=round(plant_score, 4), plant_primer=plant_primer, true_primer=[5, 11, 27],
                        random_score=round(rand_score, 4), separation=round(plant_score - rand_score, 4),
                        bar=round(bar, 4)),
           "cells": {}}
    print("gate: plant %.4f (primer %s), random %.4f, separation %.4f, bar %.4f"
          % (plant_score, plant_primer, rand_score, plant_score - rand_score, bar), flush=True)

    pages = l520.pages_ct()
    res = out["cells"]
    for page in sorted(pages):
        score, primer = best_over_primers(np.asarray(pages[page], dtype=np.int64), QLOG)
        res[str(page)] = dict(score=round(score, 4), primer=primer, gap=round(bar - score, 4),
                              hit=bool(score >= bar), n=min(WIN, len(pages[page])))
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        if res[str(page)]["hit"]:
            print("  HIT page", page, res[str(page)], flush=True)

    rows = list(res.values())
    closest = min(rows, key=lambda r: r["gap"])
    out["summary"] = dict(blocks=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=closest["gap"], median_score=round(sorted(r["score"] for r in rows)[len(rows) // 2], 4),
                          random_score=round(rand_score, 4))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n%d blocks, %d hits, closest gap %+.4f, median score %.4f (random %.4f)"
          % (len(rows), out["summary"]["hits"], closest["gap"], out["summary"]["median_score"], rand_score))


if __name__ == "__main__":
    main()
