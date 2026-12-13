"""Lane 548c: the prose pool as one running key, so every block is readable.

Lane 548b read 32 of 54 blocks, because it required a single known plaintext to be at least as long as the block and the
longest is 266 runes.  The pool is 1 070 runes of the book's own prose in its own transliteration - the one key shape whose
adjacent differences are plaintext-like, which is what K-INST-203 says would reproduce a 0.70 % doublet rate without any
filter - so it is concatenated here and searched at every offset, which makes all 54 blocks readable.

Gate on this exact object: a synthetic block is built from the pool itself, enciphered by another region of the same
concatenation, and the read must return the true offset and sign.  The offset must be found, not merely a good score,
because a rigid running-key read over a long key has many offsets that score well on pure chance.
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
from lane_548_selfkey import best_over_key  # noqa: E402
from lane_548b_prose_keys import key_library  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_548c_prose_pool.json")


def main():
    QLOG = pscreen.mixture()
    lib = key_library()
    pool = np.concatenate([lib[k] for k in sorted(lib)])
    out = {"pool_len": int(len(pool)), "pool_pages": {str(k): int(len(v)) for k, v in lib.items()}, "cells": {}}
    print("prose pool %d runes from pages %s" % (len(pool), sorted(lib)), flush=True)

    # gate: encipher an EXTERNAL prose text with a region of the pool, then find that offset.
    # The plaintext must not be in the library: when it is, a rigid running-key decode can return prose by swapping the
    # two - p = c - plaintext gives the key back - and the gate "passes" on a solution a real block cannot have.
    from lane_545_doublet_fingerprint import english_key, norm, diffs, band  # noqa: E402
    ext = np.asarray(english_key(1500), dtype=np.int64)[1000:1200]
    QL = QLOG
    idx = ext[:-3] * N ** 3 + ext[1:-2] * N ** 2 + ext[2:-1] * N + ext[3:]
    print("gate plaintext (external prose): %d runes, score %.4f" % (len(ext), float(QL[idx].sum() / (len(ext) - 3))),
          flush=True)
    g = {}
    n_ct = len(ext)
    for key_off, sign in ((600, +1), (850, +1), (60, -1)):
        k = pool[key_off:key_off + n_ct]
        ct = (ext + k) % N if sign == +1 else (k - ext) % N   # the mirror convention is c = k - p, not p - k
        r = best_over_key(ct, pool, QLOG)
        ok = (r is not None and r[1] == key_off and r[2] == sign)
        g["pt_external/key%d/sign%+d" % (key_off, sign)] = dict(score=round(r[0], 4), offset=r[1], sign=r[2],
                                                                true_offset=key_off, true_sign=sign, recovered=bool(ok))
        print("gate ct key@%d sign%+d -> offset %s sign %+d score %8.4f  %s"
              % (key_off, sign, r[1], r[2], r[0], ok), flush=True)
    ceiling = float(np.median([v["score"] for v in g.values()]))
    out["gate"] = g
    out["ceiling"] = round(ceiling, 4)
    out["bar"] = round(ceiling - 0.05, 4)
    passed = all(v["recovered"] for v in g.values())
    out["gate_passed"] = bool(passed)
    print("\ngate %s, ceiling %.4f, bar %.4f\n" % ("passed" if passed else "FAILED", ceiling, ceiling - 0.05), flush=True)
    if not passed:
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        print("no corpus read recorded")
        return 1

    pages = l520.pages_ct()
    for page in sorted(pages):
        ct = np.asarray(pages[page], dtype=np.int64)
        r = best_over_key(ct, pool, QLOG)
        out["cells"][str(page)] = dict(n=int(len(ct)), score=round(r[0], 4), offset=r[1], sign=r[2],
                                       gap=round(ceiling - r[0], 4), hit=bool(r[0] >= ceiling - 0.05))
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        print("page %-2d n=%-3d best %8.4f gap %+.4f (pool offset %3d, sign %+d)"
              % (page, len(ct), r[0], ceiling - r[0], r[1], r[2]), flush=True)

    rows = list(out["cells"].values())
    out["summary"] = dict(blocks=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=round(min(r["gap"] for r in rows), 4), ceiling=round(ceiling, 4),
                          median=round(sorted(r["score"] for r in rows)[len(rows) // 2], 4))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n%d blocks, %d hits, closest gap %+.4f, median %.4f"
          % (len(rows), out["summary"]["hits"], out["summary"]["closest_gap"], out["summary"]["median"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
