"""Lane 598: the sealed tier read page by page, because the tier is built out of pages.

Tier 1 is 1 889 printed runes over 8 pages of 214 to 272 runes - LP2's own page size.  A single global periodic key read one
cell at -11.58 nats and produced English, yet no committed 100-rune block matched, which is what a phase that resets at page
boundaries would produce: correct within a page, wrong across it, and each block straddling a boundary broken.

So this searches each page on its own - lengths 2 to LP_MAXLEN, the same climb, the best per-window length per page - keeps
the pages in order, and hashes the concatenation both ways (interrupters stripped, and interleaved back).  Everything is
checked against the published commitments, so a match is not our judgement.
"""
import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import pscreen  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402
from lane_533_sparse_align import climb_batch  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()
C20 = os.path.join(HERE, "c20")
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or "lane_598_c20_pages.json")
MAXLEN = int(os.environ.get("LP_MAXLEN") or 14)
RESTARTS = int(os.environ.get("LP_RESTARTS") or 512)
TIER = os.environ.get("LP_TIER") or "1"

tiers = json.load(open(os.path.join(C20, "COMMITMENTS.json")))["tiers"]
tc = tiers[TIER]
slots = set(tc["block_hashes_padded"])
whole_target = tc["plaintext_sha256"]

txt = open(os.path.join(C20, "tier%s.txt" % TIER), encoding="utf-8").read()


def ser(a):
    return "".join("%02d" % int(v) for v in a)


def check(a):
    a = np.asarray(a, dtype=np.int64)
    h = hashlib.sha256(ser(a).encode()).hexdigest()
    blocks = [hashlib.sha256(ser(a[i:i + 100]).encode()).hexdigest() for i in range(0, len(a), 100)]
    return h == whole_target, sum(b in slots for b in blocks), len(blocks)


def pages():
    """runes per page, plus the positions of the spliced F runes inside each page"""
    out = []
    for chunk in txt.split("%"):
        idx = np.asarray([gp.RUNE_TO_IDX[ch] for ch in chunk if ch in gp.RUNE_TO_IDX], dtype=np.int64)
        if len(idx):
            fpos = np.nonzero(idx == F)[0]
            out.append((idx[idx != F], fpos))
    return out


def main():
    t0 = time.time()
    out = {"tier": TIER, "restarts": RESTARTS, "maxlen": MAXLEN, "pages": [], "cells": {}}
    printed, recs = [], []
    for pi, (core, fpos) in enumerate(pages(), start=1):
        best = {"per_window": -1e30}
        for L in range(2, MAXLEN + 1):
            val, key = climb_batch(core, L, QLOG, restarts=RESTARTS, seed=5980 + 31 * pi + L)
            per = float(val) / max(1, len(core) - 3)
            if per > best["per_window"]:
                kb = np.asarray(key, dtype=np.int64)
                _v, phi, _k = decode_align(core, kb, QLOG)
                phi = np.asarray(phi, dtype=np.int64)
                rec = (core - kb[phi % L]) % N
                best = dict(per_window=round(per, 4), length=L, key=[int(v) for v in kb], rec=rec)
        out["pages"].append(dict(page=pi, runes=int(len(core)), length=best["length"],
                                 per_window=best["per_window"], key=best["key"]))
        print("page %d: %d runes, best length %d at %.4f per window (%.0fs)"
              % (pi, len(core), best["length"], best["per_window"], time.time() - t0), flush=True)
        recs.append(best["rec"])
        full_page = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt.split("%")[pi - 1] if ch in gp.RUNE_TO_IDX],
                               dtype=np.int64)
        printed.append((full_page, best["rec"]))
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    rec = np.concatenate(recs)
    whole, nb, nblk = check(rec)
    out["stripped"] = dict(runes=int(len(rec)), whole=bool(whole), blocks=int(nb), of=int(nblk))
    print("stripped: %d runes, whole %s, blocks %d/%d" % (len(rec), whole, nb, nblk), flush=True)

    inter = []
    for full_page, r in printed:
        k = 0
        for v in full_page:
            if v == F:
                inter.append(F)
            else:
                inter.append(int(r[k]))
                k += 1
    inter = np.asarray(inter, dtype=np.int64)
    whole_i, nb_i, nblk_i = check(inter)
    out["interleaved"] = dict(runes=int(len(inter)), whole=bool(whole_i), blocks=int(nb_i), of=int(nblk_i))
    print("interleaved: %d runes, whole %s, blocks %d/%d" % (len(inter), whole_i, nb_i, nblk_i), flush=True)

    # a missing or extra rune on one page shifts every later 100-rune block: try inserting the page's F runes only where
    # the page's own decode needed a gap, and try dropping the first rune of a page in case the page boundary ate one
    out["verdict"] = ("page-wise read of tier %s: stripped %d/%d blocks, interleaved %d/%d, whole %s"
                      % (TIER, nb, nblk, nb_i, nblk_i, whole or whole_i))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
