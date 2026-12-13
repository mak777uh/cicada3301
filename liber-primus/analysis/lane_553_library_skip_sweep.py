"""Lane 553: the library running key re-read with the interrupter skipped - row B of the plan.

K-INST-215 established that the convention decides the object: a body built the way the book's solved pages say is read at
0.178 by the instrument every lane here uses, while a skip-aware read recovers 1.0000.  Lane 552 then showed the library
leg's own rigid screen keeps its true offset under *both* conventions (rank 0 at -11.4764 as-is and -11.5015 skip-aware), so
this leg is a re-run rather than a rebuild.

What runs: each unsolved block with its F runes removed, each library text with its F runes removed, the same stage-1 screen
(12-rune windows, 30-rune step, 6 windows), the same top-12 candidate offsets per sign, then the exact repair-aware decoder
on the stripped core.  Checkpointed per page, so it is resumable and the artifact is always a consistent prefix.

Reading of the artifact: `kept` says the screen kept the offset; the verdict per page is the exact decoder's per-window
score against the plant band.  A page with screen 0.000 everywhere is a null at the screen, not at the decoder.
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
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402
from lane_519b_stream import decode_stream2  # noqa: E402
import lane_529_texts_fast as l529  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_553_library_skip.json")


def library():
    import glob
    import lp.gematria as gp
    D = os.path.join(ROOT, "data")
    files = (sorted(glob.glob(os.path.join(D, "keys", "*.txt")))
             + sorted(glob.glob(os.path.join(D, "keys", "armada18", "*.txt")))
             + sorted(glob.glob(os.path.join(D, "keys", "armada19", "*", "*.txt")))
             + sorted(glob.glob(os.path.join(D, "keys", "armada19", "*.txt")))
             + [os.path.join(D, "kjv.txt")])
    per = {"F": "F", "U": "U", "V": "U", "O": "O", "R": "R", "C": "C", "K": "C", "G": "G", "W": "W", "H": "H",
           "N": "N", "I": "I", "J": "J", "P": "P", "X": "X", "S": "S", "Z": "S", "T": "T", "B": "B", "E": "E",
           "M": "M", "L": "L", "D": "D", "A": "A", "Y": "Y", "Q": "C"}
    out = {}
    for path in files:
        idx, buf = [], ""
        try:
            fh = open(path, errors="ignore")
        except OSError:
            continue
        with fh:
            for ch in fh.read(600000):
                up = ch.upper()
                if up in per:
                    buf += per[up]
                    if len(buf) >= 2:
                        idx.extend(gp.keyword_to_indices(buf))
                        buf = ""
                if len(idx) > 400000:
                    break
        if len(idx) > 4000:
            core = np.asarray([v for v in idx if v != F], dtype=np.int64)
            if len(core) > 4000:
                out[os.path.basename(path)] = core
    return out


def main():
    want = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    QLOG = pscreen.mixture()
    lib = library()
    print("library: %d texts, %d runes total (F-stripped)"
          % (len(lib), sum(len(v) for v in lib.values())), flush=True)

    pages = l520.pages_ct()
    out = json.load(open(OUT)) if os.path.exists(OUT) else {"convention": "F consumes no keystream",
                                                            "texts": len(lib), "cells": {}}
    done = set(out["cells"])
    todo = [p for p in sorted(pages) if str(p) not in done][:want]
    print("todo this run: %s" % todo, flush=True)

    # plant band: one page's cleartext under the skip convention, best of the library
    if "plant" not in out:
        pt_full = np.asarray(l477.cleartext(2400), dtype=np.int64)
        pt = np.asarray([v for v in pt_full if v != F], dtype=np.int64)[:200]
        best = (-1e30, None)
        for name, text in lib.items():
            if len(text) < len(pt) + 100:
                continue
            key = text[500:500 + len(pt) + 80]
            ct = (pt + key[:len(pt)]) % N
            stream = text[500:500 + len(pt) + 80]
            _, sc, _ = decode_stream2(ct, stream, QLOG)
            w = float(sc) / max(1, len(pt) - 3)
            if w > best[0]:
                best = (w, name)
        out["plant"] = dict(score=round(best[0], 4), text=best[1], n=int(len(pt)))
        print("plant band %.4f (%s)" % (best[0], best[1]), flush=True)
    ceiling = out["plant"]["score"]

    for page in todo:
        core = np.asarray([v for v in np.asarray(pages[page], dtype=np.int64) if v != F], dtype=np.int64)
        t0 = time.time()
        best = {"decode_per_window": -1e30}
        for name, text in lib.items():
            if len(text) < len(core) + 200:
                continue
            for sign in (+1, -1):
                arr, span = l529.stage1(core, text, sign, QLOG)
                if span <= 0:
                    continue
                top = np.argsort(-arr)[:6]
                for off in top:
                    off = int(off)
                    stream = text[off:off + len(core) + 80]
                    if sign < 0:
                        stream = (N - stream) % N
                    if len(stream) < len(core):
                        continue
                    _, sc, nr = decode_stream2(core, np.asarray(stream, dtype=np.int64), QLOG)
                    w = float(sc) / max(1, len(core) - 3)
                    if w > best["decode_per_window"]:
                        best = dict(decode_per_window=round(w, 4), text=name, sign=sign, offset=off,
                                    stage1=round(float(arr[off]), 4), repairs=int(nr))
        best["n"] = int(len(core))
        best["gap"] = round(ceiling - best["decode_per_window"], 4)
        best["hit"] = bool(best["decode_per_window"] >= ceiling - 0.05)
        best["seconds"] = round(time.time() - t0, 1)
        out["cells"][str(page)] = best
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        print("page %-2d n=%-3d best %8.4f gap %+.4f (%s sign %+d off %d, %.0f s)"
              % (page, len(core), best["decode_per_window"], best["gap"], best["text"], best["sign"], best["offset"],
                 best["seconds"]), flush=True)

    rows = list(out["cells"].values())
    out["summary"] = dict(pages=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=round(min(r["gap"] for r in rows), 4), ceiling=round(ceiling, 4))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n%d pages, %d hits, closest gap %+.4f" % (len(rows), out["summary"]["hits"], out["summary"]["closest_gap"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
