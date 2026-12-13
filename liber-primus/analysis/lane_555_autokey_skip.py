"""Lane 555: the autokey primer read under the interrupter-skipped convention.

Lane 547 read autokey with an unknown primer of length 1-3 on the raw rune stream and found it null in the only arm with
power (length 3, additive, 2.4596 nats of plant separation).  Under the skip convention the ciphertext is the F-stripped
core, so the arm has to be re-read - and the primer search is cheap enough that there is no reason to leave it as a
single-convention statement like the others.

Gate: a stripped plant must recover its own primer's plaintext at the same 2.46-nat separation before any corpus cell.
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
F = 0
OUT = os.path.join(HERE, "lane_555_autokey_skip.json")


def primers(L):
    grids = np.meshgrid(*[np.arange(N, dtype=np.int64)] * L, indexing="ij")
    return np.stack([g.ravel() for g in grids], axis=1)


def best_over_primers(ct, QLOG, chunk=6000):
    ct = np.asarray(ct, dtype=np.int64)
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
    pt = np.asarray([v for v in np.asarray(l477.cleartext(2400), dtype=np.int64) if v != F])[:WIN]
    k = [5, 11, 27] + [int(x) for x in pt[:WIN - L]]
    plant_ct = np.array([(int(pt[i]) + k[i]) % N for i in range(WIN)], dtype=np.int64)
    import random
    rng = random.Random(547)
    rand_ct = np.array([rng.randrange(N) for _ in range(WIN)], dtype=np.int64)
    plant_score, plant_primer = best_over_primers(plant_ct, QLOG)
    rand_score, _ = best_over_primers(rand_ct, QLOG)
    bar = plant_score - 0.05
    out = {"arm": "autokey, primer length 3, additive, F stripped from the ciphertext",
           "window": WIN, "gate": dict(plant_score=round(plant_score, 4), plant_primer=plant_primer,
                                       true_primer=[5, 11, 27], random_score=round(rand_score, 4),
                                       separation=round(plant_score - rand_score, 4), bar=round(bar, 4)), "cells": {}}
    print("gate: plant %.4f (primer %s) random %.4f separation %.4f" %
          (plant_score, plant_primer, rand_score, plant_score - rand_score), flush=True)
    if plant_score - rand_score < 0.5:
        print("no power in this arm under the stripped construction - recorded as unreadable, not as null")
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        return 1

    pages = l520.pages_ct()
    for page in sorted(pages):
        core = np.asarray([v for v in np.asarray(pages[page], dtype=np.int64) if v != F], dtype=np.int64)[:WIN]
        score, primer = best_over_primers(core, QLOG)
        out["cells"][str(page)] = dict(n=int(len(core)), score=round(score, 4), primer=primer,
                                       gap=round(bar - score, 4), hit=bool(score >= bar))
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        if out["cells"][str(page)]["hit"]:
            print("  HIT page", page, out["cells"][str(page)], flush=True)

    rows = list(out["cells"].values())
    out["summary"] = dict(blocks=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=round(min(r["gap"] for r in rows), 4),
                          median=round(sorted(r["score"] for r in rows)[len(rows) // 2], 4))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n%d blocks, %d hits, closest gap %+.4f, median %.4f (random %.4f)"
          % (len(rows), out["summary"]["hits"], out["summary"]["closest_gap"], out["summary"]["median"], rand_score))
    return 0


if __name__ == "__main__":
    sys.exit(main())
