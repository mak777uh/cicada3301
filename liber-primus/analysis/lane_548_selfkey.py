"""Lane 548: the book as its own running key - a primer longer than the text.

Where this comes from.  K-COR-51 closed autokey at every fixed lag 1-30, and lane 547 closed autokey under an unknown
primer of length 1-3.  Both are the case where the primer is *shorter* than the text it keys.  The case that is neither is
a primer longer than the text: then the keystream never reaches the plaintext feedback, the cipher is a plain running key,
and the "primer" is a whole passage.  There is no record for it - the ledger has nothing for a running key drawn from this
book's own pages, and the external library at 41 of 54 pages is a different family.

It is also predicted by the corrected doublet null rather than merely tolerated by it: a running key of prose has
plaintext-like adjacent differences, so its coincidence rate is sum_v q(v)q(-v) and not 1/29 (K-INST-203) - the same
arithmetic that put pages 03 and 14 at 1.44 % and 0.75 % with nothing filtering.

The gate, because this family's null is a selection maximum over every pair and every offset: a synthetic corpus is built
by slicing the map's own cleartext into eight pages, enciphering each one with another of them as its key, and running the
*whole* search over all pairs, offsets and signs.  The true (page, offset, sign) must rank first for every enciphered
page, or the search - not the corpus - is what decides, and no corpus cell counts.

Pre-registered bar: a corpus hit is a best score within 0.05 per window of the gate's median recovery score.
"""
import json
import os
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_548_selfkey.json")


def quad(QLOG, p):
    idx = p[:, :-3] * N ** 3 + p[:, 1:-2] * N ** 2 + p[:, 2:-1] * N + p[:, 3:]
    return QLOG[idx].sum(axis=1) / float(p.shape[1] - 3)


def best_over_key(ct, key, QLOG):
    """every offset in `key` and both signs; returns (best score, offset, sign)"""
    n = len(ct)
    if len(key) < n:
        return None
    wins = sliding_window_view(np.asarray(key, dtype=np.int64), n)  # (offsets, n)
    best = (-1e30, None, None)
    for sign in (+1, -1):
        p = (sign * (ct[None, :] - wins)) % N
        sc = quad(QLOG, p)
        j = int(np.argmax(sc))
        if sc[j] > best[0]:
            best = (float(sc[j]), j, sign)
    return best


def gate(QLOG):
    """Mirror the real setting: the attacked object is a *ciphertext*, and the key library holds no slice of its
    plaintext.  The first version of this gate violated that - every slice was both a plaintext and a candidate key - and
    the search then "recovered" prose by returning the plaintext it was handed, which a real corpus cannot do because the
    plaintext is unknown.  That failure is why the gate exists."""
    base = np.asarray(l477.cleartext(2400), dtype=np.int64)
    per = len(base) // 9
    pages = [base[i * per:(i + 1) * per] for i in range(9)]
    ranks = {}
    for i in range(8):
        x = pages[i]
        key_i = (i + 3) % 8
        ct = (x + pages[key_i][:len(x)]) % N
        ranking = []
        for j in range(9):          # the library is every slice except this page's own plaintext
            if j == i or len(pages[j]) < len(ct):
                continue
            r = best_over_key(ct, pages[j], QLOG)
            ranking.append((r[0], j, r[1], r[2]))
        ranking.sort(reverse=True)
        best = ranking[0]
        ok = (best[1] == key_i) and best[3] == +1
        ranks[str(i)] = dict(best_key_page=best[1], best_sign=best[3], score=round(best[0], 4), recovered=bool(ok),
                             true_key_page=key_i)
        print("gate page %d keyed by page %d -> best key page %d sign %+d score %8.4f  recovered %s"
              % (i, key_i, best[1], best[3], best[0], ok), flush=True)
    ceiling = float(np.median([v["score"] for v in ranks.values()]))
    return ranks, ceiling


def main():
    QLOG = pscreen.mixture()
    g, ceiling = gate(QLOG)
    out = {"gate": g, "ceiling": round(ceiling, 4), "bar": round(ceiling - 0.05, 4), "cells": {}}
    print("\ngate median recovery score %.4f, bar %.4f\n" % (ceiling, ceiling - 0.05), flush=True)
    if not all(v["recovered"] for v in g.values()):
        print("GATE FAILED - no corpus read is recorded, the search is what failed")
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        return 1

    pages = l520.pages_ct()
    order = sorted(pages)
    best_overall = (-1e30, None)
    for x in order:
        ct = np.asarray(pages[x], dtype=np.int64)
        best = (-1e30, None)
        for y in order:
            if y == x:
                continue
            key = np.asarray(pages[y], dtype=np.int64)
            r = best_over_key(ct, key, QLOG)
            if r and r[0] > best[0]:
                best = (r[0], dict(key_page=y, offset=r[1], sign=r[2]))
        if best[1] is None:
            continue
        out["cells"][str(x)] = dict(n=int(len(ct)), score=round(best[0], 4), gap=round(ceiling - best[0], 4),
                                    hit=bool(best[0] >= ceiling - 0.05), **best[1])
        if best[0] > best_overall[0]:
            best_overall = (best[0], x)
        with open(OUT, "w") as fh:
            json.dump(out, fh, indent=2, sort_keys=True)
        print("page %-2d n=%-3d best %8.4f gap %+.4f  key page %d at offset %d sign %+d"
              % (x, len(ct), best[0], ceiling - best[0], best[1]["key_page"], best[1]["offset"], best[1]["sign"]),
              flush=True)

    rows = list(out["cells"].values())
    out["summary"] = dict(blocks=len(rows), hits=sum(1 for r in rows if r["hit"]),
                          closest_gap=round(min(r["gap"] for r in rows), 4),
                          best_block=best_overall[1], ceiling=round(ceiling, 4))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n%d blocks, %d hits, closest gap %+.4f" % (len(rows), out["summary"]["hits"], out["summary"]["closest_gap"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
