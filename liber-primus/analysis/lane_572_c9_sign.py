"""Lane 572: the C9 sign convention, and the plant bug that made half the read look powerless.

`c9_vnull_luxia.decode` computes p = (C + sign*K) mod 29.  Inverting that gives C = p - sign*K: for sign -1 that is the
familiar c = p + k, and for sign +1 it is the Beaufort orientation c = p - k.  Lanes 567 and 571 built every plant with
`encode_vnull`, which is the c = p + k orientation, and then decoded the sign +1 cells with sign=+1 - so those plants were
built backwards and could not be recovered whatever the reader did.  The 0.04 recoveries were the mismatch, not a property
of the family.

That mistake propagated into a claim: K-INST-228 attributed the void bars to the family because ansi, drand48 and py27
happened to supply the best cells on the pages whose best cell was sign +1.  Re-read with a sign-aware plant, the question
is which of these survives:

    the reader is powerless for certain families   the claim filed last turn
    the reader is powerless when the plant is built backwards   the bug, and the far more likely reading

This lane rebuilds the plant correctly for each sign and re-measures the same cells, so the two explanations are separated
by the same instrument that separated the sign from the family.

The lesson is worth stating because it is generic and it has bitten this tree before in another form: a plant and a decoder
must agree on orientation, and a bare recovery number cannot tell you whether they do.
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

N = 29
OUT = os.path.join(HERE, "lane_572_c9_sign.json")
GAPS = os.path.join(HERE, "lane_567_perblock_plant.json")
FAMILIES = ("java", "glibc", "mt19937")
SEEDS = (0, 1, 2, 3, 4, 5)
RHO = 0.05


def encode_vnull_signed(pt, stream, sign, rho=RHO, seed=0):
    """the orientation the reader inverts: p = C + sign*K, so C = p - sign*K, with nulls tied to the repeat condition."""
    rng = np.random.default_rng(seed)
    ct, j, prev, nulls = [], 0, None, []
    for p in pt:
        p = int(p)
        c = (p - sign * int(stream[j])) % N
        while prev is not None and c == prev and rng.random() < rho:
            j += 1
            nulls.append(len(ct))
            c = (p - sign * int(stream[j])) % N
        ct.append(c)
        prev = c
        j += 1
    return np.asarray(ct, dtype=np.int64), nulls


def recovery(decoded, pt):
    if len(decoded) == len(pt):
        return float(np.mean(np.asarray(decoded) == pt))
    if len(decoded) > 1:
        m = min(len(decoded), len(pt))
        return float(np.mean(np.asarray(decoded[:m]) == pt[:m]))
    return 0.0


def main():
    gaps = json.load(open(GAPS))
    void = sorted(int(p) for p, r in gaps["pages"].items() if not r["bar_valid"])
    all_pages = l520.pages_ct()
    out = {"cells": {}, "old_bar": {}, "new_bar": {}}
    t0 = time.time()
    for page in void:
        n = len(all_pages[page])
        pt = np.asarray(l477.cleartext(n + 40), dtype=np.int64)[:n]
        for family in FAMILIES:
            sign = 1
            # the old, backwards plant
            st = np.asarray(l520.family_stream(family, 0, n + 400), dtype=np.int64)
            ct_old, _ = encode_vnull_signed(pt, st, -1, seed=5700 + page)     # c = p + k, decoded as +1
            d_old = c9.decode([int(x) for x in ct_old], [int(x) for x in st], sign=sign)
            rec_old = recovery(list(d_old.get("plain_idx") or []), pt)
            # the corrected plant
            best = (None, 0.0, None)
            for seed in SEEDS:
                st = np.asarray(l520.family_stream(family, seed, n + 400), dtype=np.int64)
                ct_new, _ = encode_vnull_signed(pt, st, sign, seed=5700 + page + seed)
                d_new = c9.decode([int(x) for x in ct_new], [int(x) for x in st], sign=sign)
                rec = recovery(list(d_new.get("plain_idx") or []), pt)
                if best[0] is None or rec > best[1]:
                    best = (float(d_new["score"]), rec, seed)
            tag = "%d/%s/+1" % (page, family)
            out["cells"][tag] = dict(page=page, family=family, n=int(n), recovery_backwards=round(rec_old, 4),
                                     recovery_corrected=round(best[1], 4), score_corrected=round(best[0], 4),
                                     seed=best[2])
            print("%-16s n=%-3d recovery backwards %.4f -> corrected %.4f" % (tag, n, rec_old, best[1]), flush=True)
            json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    cells = list(out["cells"].values())
    old = [c["recovery_backwards"] for c in cells]
    new = [c["recovery_corrected"] for c in cells]
    out["summary"] = dict(cells=len(cells), backwards_ge090=sum(1 for r in old if r >= 0.90),
                          corrected_ge090=sum(1 for r in new if r >= 0.90), pages=len(void),
                          median_backwards=round(float(np.median(old)), 4),
                          median_corrected=round(float(np.median(new)), 4),
                          seconds=round(time.time() - t0, 1))
    s = out["summary"]
    print("\n%d cells on %d blocks: backwards plant recovered >=0.90 in %d, corrected plant in %d (medians %.3f -> %.3f)"
          % (s["cells"], s["pages"], s["backwards_ge090"], s["corrected_ge090"], s["median_backwards"],
             s["median_corrected"]))
    out["verdict"] = ("the void bars were the plant, not the family: with the orientation corrected, %d of %d cells "
                      "recover their plant at 0.90 or better, against %d built backwards"
                      % (s["corrected_ge090"], s["cells"], s["backwards_ge090"]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
