"""Lane 589: the whole body as one stream - the periodic search that continuity allows and no lane has run.

Every periodic read in this map has been per block: strip the interrupters, decode a ~250-rune core, judge it against a
plant of that size.  That is forced if each page starts its own key, but K-STAT-19 concluded the opposite - that the
stream runs continuously across the body - and if it does, then the ladder's per-block reads have been searching with
about 1/50 of the data they could have, and the parameters they had to fit per cell were fitted to a fiftieth of the
evidence.

Continuity also makes the problem well posed in a way the per-block reads are not.  If the key has period L and runs
continuously, the key index of a rune is its position in the book, so the phase at any page is whatever the book's runes
before it sum to - a fixed unknown, and a rotation of the key.  A climb at period L over the concatenated body searches
every rotation at once, because a rotated key is just another key.  So no phase has to be enumerated and no offset has to
be pre-registered.

What runs, per length L: the body concatenated with the interrupters stripped, decoded by the batched climb at period L;
and a plant of exactly the body's length - natural text enciphered the book's way, interrupters and retry filter
included - decoded by the same climb, certified through the decoder's own phase path and used as the bar.  The null is
the same climb on an independent-key plant of the body's length, whose per-window score is what a wrong key reaches on
12 441 runes.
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
import pscreen  # noqa: E402
import lane_520_families as l520  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402
from lane_533_sparse_align import climb_batch  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or "lane_589_continuous_periodic.json")
LENGTHS = tuple(int(x) for x in os.environ.get("LP_LENGTHS", "2,3,4,5,6,7,8,9,10").split(","))
RESTARTS = int(os.environ.get("LP_RESTARTS") or 32)
P_RETRY = 0.82


def body_core():
    pages = l520.pages_ct()
    return np.asarray([int(v) for p in sorted(pages) for v in pages[p] if int(v) != F], dtype=np.int64)


def plaintext(n):
    t = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")
    t = t[t != F]
    while len(t) < n:
        t = np.concatenate([t, t])
    return np.asarray(t[:n], dtype=np.int64)


def encipher_book_way(pt, L, rng):
    key = rng.integers(0, N, size=L)
    ct, prev, j = [], None, 0
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and rng.random() < P_RETRY:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        j += 1
    return np.asarray(ct, dtype=np.int64)


def main():
    t0 = time.time()
    QLOG = pscreen.mixture()
    out = json.load(open(OUT)) if os.path.exists(OUT) else {"restarts": RESTARTS, "cells": {}}
    core = body_core()
    n = len(core)
    out["runes"] = int(n)
    print("body core %d runes as one stream, %d restarts" % (n, RESTARTS), flush=True)
    pt = plaintext(n)
    rng = np.random.default_rng(589)

    for L in LENGTHS:
        tag = "L%d" % L
        if tag in out["cells"]:
            continue
        # the bar: a plant of the body's own length, built the book's way
        ct = encipher_book_way(pt, L, rng)
        val, key = climb_batch(ct, L, QLOG, restarts=RESTARTS, seed=589 + L)
        kb = np.asarray(key, dtype=np.int64)
        _v, phi, _k = decode_align(ct, kb, QLOG)
        cert = float(np.mean((ct - kb[np.asarray(phi) % L]) % N == pt))
        bar = float(val) / max(1, n - 3)
        # the null: an independent-key plant of the same length through the same climb
        ks = rng.integers(0, N, size=n)
        ct_null = (pt + ks) % N
        vn, kn = climb_batch(ct_null, L, QLOG, restarts=RESTARTS, seed=990 + L)
        null = float(vn) / max(1, n - 3)
        # the body
        vb, keyb = climb_batch(core, L, QLOG, restarts=RESTARTS, seed=890 + L)
        per = float(vb) / max(1, n - 3)
        # A bar is only a bar if the climb could tell it from the null plant at all.  Positional recovery against the
        # planted text is the wrong test here, because the retry filter shifts the phase and a recovered key that is
        # right about every rune can still be scored against the wrong ones; what has to hold is that the plant's own
        # score separates from the independent-key plant's by a margin no near miss reaches.
        sep = bar - null
        measured = bool(sep >= 1.0)
        out["cells"][tag] = dict(length=L, runes=int(n), restarts=RESTARTS,
                                 bar_per_window=round(bar, 4), bar_recovery=round(cert, 4),
                                 null_per_window=round(null, 4), body_per_window=round(per, 4),
                                 bar_minus_null=round(sep, 4), measured=measured,
                                 gap=round(bar - per, 4) if measured else None,
                                 hit=bool(measured and bar - per <= 0.05),
                                 seconds=round(time.time() - t0, 1))
        print("L=%-2d bar %.4f (recovery %.4f) null %.4f body %.4f %s%s (%.0fs)"
              % (L, bar, cert, null, per,
                 ("gap %+.4f" % (bar - per)) if measured
                 else "UNMEASURED - the climb could not separate its plant from the null (%.2f nats)" % sep,
                 "  HIT" if (measured and bar - per <= 0.05) else "", time.time() - t0),
              flush=True)
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    cells = list(out["cells"].values())
    meas = [c for c in cells if c.get("measured")]
    out["summary"] = dict(cells=len(cells), measured=len(meas), unmeasured=len(cells) - len(meas),
                          hits=sum(1 for c in cells if c["hit"]),
                          gap_min=round(min([c["gap"] for c in meas]), 4) if meas else None,
                          bar_minus_null_min=round(min(c["bar_minus_null"] for c in cells), 4),
                          gap_median=round(float(np.median([c["gap"] for c in meas])), 4) if meas else None,
                          bar_min_recovery=round(min(c["bar_recovery"] for c in cells), 4),
                          runes=int(n))
    out["verdict"] = ("the body read as one %d-rune stream at %d restarts: %d periods, %d measured, %d unmeasured, "
                      "%d hits, closest gap %s, plant recovery %.4f to %.4f"
                      % (n, RESTARTS, len(cells), out["summary"]["measured"], out["summary"]["unmeasured"],
                         out["summary"]["hits"], out["summary"]["gap_min"],
                         out["summary"]["bar_min_recovery"], max(c["bar_recovery"] for c in cells)))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
