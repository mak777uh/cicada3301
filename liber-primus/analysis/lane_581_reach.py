"""Lane 581: how far the periodic ladder actually reaches at a given restart budget.

The ladder's nulls at lengths 6 to 18 are nulls of one instrument at one budget.  Extending it to a longer keyword - a
phrase rather than a word - needs a number first: at what (length, block length, restart budget) does the climb still
recover a plant it was given?  Below that point a corpus null measures the budget, not the corpus, and the lane has to say
so instead of counting the cell as coverage.

What runs: for one length per process, plants are built the way the lane judges them - clear text with the interrupters
stripped, enciphered with a periodic key of that length - then the same batched climb is asked to recover them at each
restart budget and each core-length bucket.  Certification is through the decoder's own phase path, because a periodic
key is defined up to rotation.

Usage:  LP_L=19 LP_RESTARTS=128,512,2048 python3 analysis/lane_581_reach.py
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import pscreen  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402
from lane_533_sparse_align import climb_batch  # noqa: E402

N = 29
F = 0
L = int(os.environ.get("LP_L") or 19)
RESTARTS = tuple(int(x) for x in (os.environ.get("LP_RESTARTS") or "128").split(","))
CORES = tuple(int(x) for x in (os.environ.get("LP_CORES") or "75,175,233,275").split(","))
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or ("lane_581_reach_L%d.json" % L))


def plant(n, L, seed):
    rs = np.random.default_rng(seed)
    pt = np.asarray(l477.cleartext(n + 60)[:n], dtype=np.int64).copy()
    pt[pt == F] = 1
    key = rs.integers(0, N, size=L)
    ks = np.asarray([int(key[i % L]) for i in range(n)], dtype=np.int64)
    return pt, np.asarray(key, dtype=np.int64), (pt + ks) % N


def main():
    QLOG = pscreen.mixture()
    out = json.load(open(OUT)) if os.path.exists(OUT) else {"length": L, "cells": {}}
    for n in CORES:
        pt, key, ct = plant(n, L, 5800 + n)
        for restarts in RESTARTS:
            tag = "L%d/%d/%d" % (L, n, restarts)
            if tag in out["cells"]:
                continue
            t0 = time.time()
            val, rec = climb_batch(ct, L, QLOG, restarts=restarts, seed=81 + n)
            kb = np.asarray(rec, dtype=np.int64)
            _v, phi, _k = decode_align(ct, kb, QLOG)
            cert = float(np.mean((ct - kb[np.asarray(phi) % L]) % N == pt))
            out["cells"][tag] = dict(core=n, restarts=restarts, score=round(float(val), 2),
                                     plant_recovery=round(cert, 4), recovered=bool(cert >= 0.999),
                                     seconds=round(time.time() - t0, 1))
            print("L=%-2d core %-3d restarts %-4d score %9.2f recovery %.4f %s (%.0fs)"
                  % (L, n, restarts, val, cert, "RECOVERED" if cert >= 0.999 else "not recovered",
                     time.time() - t0), flush=True)
            json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    cells = out["cells"]
    out["reach"] = {str(r): min(n for (ll, n, rr) in [tuple(map(int, k.split("/"))) for k in cells]
                                if rr == r and cells["L%d/%d/%d" % (ll, n, rr)]["recovered"])
                    for r in RESTARTS
                    if any(cells[k]["recovered"] for k in cells if int(k.split("/")[2]) == r)}
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("length %d reach (shortest core recovered) by restarts: %s" % (L, out["reach"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
