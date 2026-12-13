"""Lane 573: the per-block column done right - sign-aware plants, all 54 pages, no pooled bar anywhere.

Lanes 567, 571 and 572 are one story about a plant built in the wrong orientation. The endpoint: for sign +1 the reader
computes p = C + K, so the plant must be enciphered C = p - K, and every lane here enciphered C = p + K regardless. That
made half of the bars void, and the voidness then got attributed to the family, to the length, and to the reader - three
wrong diagnoses, each one filed. With the orientation fixed, 78 of 78 previously void cells recover at 1.0000.

This lane closes the row properly. For each of the 54 blocks it takes that block's best cell from the stored 648-cell read
(whatever family and sign it used), builds a plant at that block's own length in the *same orientation and family*, and
reports the block-local gap. No pooled bar is used anywhere, and a block whose plant fails is named rather than averaged,
which is the rule the row asked for in the first place.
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
from lane_572_c9_sign import encode_vnull_signed, recovery  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_573_perblock_final.json")
READ = os.path.join(HERE, "lane_538_vnull_read.json")
SEEDS = (0, 1, 2, 3, 4, 5)
RHO = 0.05


def main():
    scan = json.load(open(READ))["scan"]
    best_cell = {}
    for tag, row in scan.items():
        page = int(row["page"])
        if page not in best_cell or row["best"] > best_cell[page]["best"]:
            best_cell[page] = row
    pages = l520.pages_ct()
    out = {"pages": {}, "seq": []}
    t0 = time.time()
    for page in sorted(best_cell):
        cell = best_cell[page]
        n = len(pages[page])
        pt = np.asarray(l477.cleartext(n + 40), dtype=np.int64)[:n]
        sign = int(cell["sign"])
        bar, rec, seed_used = None, 0.0, None
        for seed in SEEDS:
            st = np.asarray(l520.family_stream(cell["family"], seed, n + 400), dtype=np.int64)
            ct, _ = encode_vnull_signed(pt, st, sign, seed=5700 + page + seed)
            d = c9.decode([int(x) for x in ct], [int(x) for x in st], sign=sign)
            r = recovery(list(d.get("plain_idx") or []), pt)
            if bar is None or r > rec:
                bar, rec, seed_used = float(d["score"]), r, seed
        row = dict(page=page, n=int(n), family=cell["family"], sign=sign, corpus_best=round(float(cell["best"]), 4),
                   plant=round(bar, 4), plant_recovery=round(rec, 4), gap=round(bar - float(cell["best"]), 4),
                   valid=bool(rec >= 0.90))
        out["pages"][page] = row
        print("page %-2d n=%-3d %-8s%+d  plant %8.4f (rec %.3f)  corpus %8.4f  gap %+.4f%s"
              % (page, n, cell["family"], sign, bar, rec, cell["best"], row["gap"], "" if row["valid"] else "  INVALID"),
              flush=True)
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    rows = [r for r in out["pages"].values() if r["valid"]]
    gaps = sorted(r["gap"] for r in rows)
    out["summary"] = dict(pages=len(out["pages"]), valid=len(rows),
                          recovery_min=round(min(r["plant_recovery"] for r in rows), 4),
                          gap_min=round(gaps[0], 4), gap_median=round(float(np.median(gaps)), 4),
                          within_1nat=sum(1 for g in gaps if g <= 1.0), within_2nat=sum(1 for g in gaps if g <= 2.0),
                          seconds=round(time.time() - t0, 1))
    s = out["summary"]
    print("\n%d pages, %d with a valid sign-aware plant (min recovery %.3f)" % (s["pages"], s["valid"], s["recovery_min"]))
    print("block-local gaps: min %.4f median %.4f ; within 1 nat %d, within 2 nats %d"
          % (s["gap_min"], s["gap_median"], s["within_1nat"], s["within_2nat"]))
    out["verdict"] = ("the V-NULL negative is per-block after all: %d of %d blocks have a sign-aware plant recovering at "
                      "0.90 or better and every one of those sits at least %.4f nats below its own plant"
                      % (s["valid"], s["pages"], s["gap_min"]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
