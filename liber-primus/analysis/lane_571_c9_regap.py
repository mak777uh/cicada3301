"""Lane 571: close the C9 coverage gap by changing the family, not the reader.

K-INST-228 measured the per-block plant column and found the negative covers 28 of 54 blocks: on the other 26 the reader
does not recover its own plant under the family that produced that block's best cell.  The cause is the family and not the
length - ansi 8 of 15 void, drand48 9 of 12, py27 4 of 6, against java 1 of 8, glibc 2 of 7, mt19937 2 of 6 - so the gap
is closable without touching the reader: read the void blocks with the families where the reader demonstrably has power.

What this lane does, per void block, with a plant at that block's own length and family for every cell:

    families   java, glibc, mt19937 - the three with measured power at page length
    signs      both
    seeds      0-5, the read's own set
    bar        each cell is judged against a plant of the same family at the same length, decoded with the same reader,
               and a cell whose own plant does not recover at 0.90 is reported as unmeasured rather than as a null

That last rule is the whole point: it forbids the pooled bar that made 26 unmeasured cells look judged.

Checkpointed per cell, so the artifact is a consistent prefix and a timeout costs nothing.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LP = os.path.dirname(HERE)
ROOT = os.path.dirname(LP)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(LP, "src"))
sys.path.insert(0, os.path.join(ROOT, "challenges", "examples"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import c9_vnull_luxia as c9  # noqa: E402
from lane_538_vnull_read import encode_vnull  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_571_c9_regap.json")
READ = os.path.join(HERE, "lane_538_vnull_read.json")
GAPS = os.path.join(HERE, "lane_567_perblock_plant.json")
FAMILIES = ("java", "glibc", "mt19937")
SEEDS = (0, 1, 2, 3, 4, 5)
RHO = 0.05


def plant_bar(family, sign, n, rs_seed):
    """a plant at this length and family; returns (score, recovery) with the best seed - enciphered and decoded alike."""
    pt = np.asarray(l477.cleartext(n + 40), dtype=np.int64)[:n]
    best = (-1e9, 0.0)
    for seed in SEEDS:
        st = np.asarray(l520.family_stream(family, seed, n + 400), dtype=np.int64)
        ct, _ = encode_vnull(pt, st, rho=RHO, seed=rs_seed + seed)
        d = c9.decode([int(x) for x in ct], [int(x) for x in st], sign=sign)
        sc = float(d["score"])
        pidx = list(d.get("plain_idx") or [])
        rec = 0.0
        if len(pidx) == len(pt):
            rec = float(np.mean(np.asarray(pidx) == pt))
        elif len(pidx) > 1:
            m = min(len(pidx), len(pt))
            rec = float(np.mean(np.asarray(pidx[:m]) == pt[:m]))
        if sc > best[0]:
            best = (sc, rec)
    return best


def main():
    out = json.load(open(OUT)) if os.path.exists(OUT) else {"cells": {}}
    gaps = json.load(open(GAPS))
    void = sorted(int(p) for p, r in gaps["pages"].items() if not r["bar_valid"])
    all_pages = l520.pages_ct()
    print("void blocks: %d %s" % (len(void), void), flush=True)
    t0 = time.time()
    for page in void:
        ct = np.asarray(all_pages[page], dtype=np.int64)
        n = len(ct)
        for family in FAMILIES:
            for sign in (-1, 1):
                tag = "%d/%s/%+d" % (page, family, sign)
                if tag in out["cells"]:
                    continue
                bar, rec = plant_bar(family, sign, n, 5700 + page)
                if rec < 0.90:
                    out["cells"][tag] = dict(page=page, family=family, sign=sign, n=int(n), bar=round(bar, 4),
                                             bar_recovery=round(rec, 4), best=None, measured=False)
                    print("%-18s n=%-3d bar %8.4f rec %.3f  BAR VOID" % (tag, n, bar, rec), flush=True)
                    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
                    continue
                best = (-1e9, None)
                for seed in SEEDS:
                    st = [int(x) for x in l520.family_stream(family, seed, n + 200)]
                    d = c9.decode([int(x) for x in ct], st, sign=sign)
                    if float(d["score"]) > best[0]:
                        best = (float(d["score"]), seed)
                gap = round(bar - best[0], 4)
                out["cells"][tag] = dict(page=page, family=family, sign=sign, n=int(n), bar=round(bar, 4),
                                         bar_recovery=round(rec, 4), best=round(best[0], 4), seed=best[1],
                                         gap=gap, measured=True, hit=bool(gap <= 0.05))
                print("%-18s n=%-3d bar %8.4f rec %.3f  best %8.4f  gap %+.4f"
                      % (tag, n, bar, rec, best[0], gap), flush=True)
                json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    cells = list(out["cells"].values())
    measured = [c for c in cells if c["measured"]]
    hits = [c for c in measured if c["hit"]]
    covered = sorted({c["page"] for c in measured})
    out["summary"] = dict(cells=len(cells), measured=len(measured), void=len(cells) - len(measured),
                          pages_covered=len(covered), pages=len(void), hits=len(hits),
                          gap_min=round(min((c["gap"] for c in measured), default=0), 4),
                          gap_median=round(float(np.median([c["gap"] for c in measured])), 4) if measured else None,
                          seconds=round(time.time() - t0, 1))
    s = out["summary"]
    print("\n%d cells, %d measured, %d still void; %d of %d gap blocks now have a measured read"
          % (s["cells"], s["measured"], s["void"], s["pages_covered"], s["pages"]))
    print("gap min %.4f median %s ; hits %d" % (s["gap_min"], s["gap_median"], s["hits"]))
    out["verdict"] = ("the gap narrows: %d of %d previously unmeasured blocks now have a read against their own plant, "
                      "closest gap %.4f, %d hits" % (s["pages_covered"], s["pages"], s["gap_min"], s["hits"]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
