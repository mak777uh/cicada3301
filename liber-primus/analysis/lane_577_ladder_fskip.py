"""Lane 577: the periodic ladder re-read the way the book is built - strip the interrupters, decode the core.

K-INST-234 measured that the ladder's instrument cannot read a plant built the book's way: 0.0730, 0.0687 and 0.0687 at
lengths 6, 8 and 12 against 1.0000, 1.0000 and 0.9958 when the interrupter consumes a key step.  So lengths six to eighteen
- hundreds of lanes, the map's central statement about key length - hold under the consuming convention only, while
K-COR-73 says the solved pages use the other one.

This lane does the re-read in two arms.

  arm A  the recipe, on plants.  Strip the interrupters from the ciphertext, decode the 96.4 % core with the ladder's own
         instrument at the true key, and require recovery at 0.90 on the core before any corpus number is read.  A recipe
         that cannot recover a plant is not a recipe, which is the lesson three turns' worth of plants have now taught.

  arm B  the corpus.  The same strip, the batched climb of lane 533 (which reproduces lane 503 to the digit at a tenth of
         the cost), lengths 6, 8 and 12, every block, judged against a stripped-core plant at that block's own core length.

Both arms are checkpointed, and arm B is resumable per (length, block), so an interrupted run leaves a consistent prefix.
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
from lane_503_em_climb import decode_align  # noqa: E402
from lane_533_sparse_align import climb_batch  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_577_ladder_fskip.json")
LENGTHS = (6, 8, 12)
RESTARTS = int(os.environ.get("LP_RESTARTS") or 128)
RATE_F = 0.036


def strip(x):
    x = np.asarray(x, dtype=np.int64)
    return x[x != F], (x == F).astype(np.int8)


def arm_a(out, QLOG):
    res = out.setdefault("arm_a", {})
    rs = np.random.default_rng(577)
    LEN = 240
    base = np.asarray(l477.cleartext(LEN + 60), dtype=np.int64)[:LEN].copy()
    base[base == F] = 1
    mask = rs.random(LEN) < RATE_F
    core = np.asarray([int(v) for v, m in zip(base, mask) if not m], dtype=np.int64)
    for L in LENGTHS:
        key = rs.integers(0, N, size=L)
        ks = np.asarray([int(key[i % L]) for i in range(len(core))], dtype=np.int64)
        ct_core = (core + ks) % N
        val, phi, kinds = decode_align(ct_core, key, QLOG)
        rec = (ct_core - key[np.asarray(phi) % L]) % N
        r = float(np.mean(rec == core))
        # and the convention the ladder used to assume, on the same core, as a control
        ct_full = np.asarray(base, dtype=np.int64)
        ks2 = np.asarray([int(key[i % L]) for i in range(LEN)], dtype=np.int64)
        ct2 = (ct_full + ks2) % N
        val2, phi2, _ = decode_align(ct2, key, QLOG)
        r2 = float(np.mean((ct2 - key[np.asarray(phi2) % L]) % N == ct_full))
        res["L%d" % L] = dict(core=int(len(core)), recovery_stripped=round(r, 4), recovery_rigid=round(r2, 4))
        print("arm A  L=%-2d stripped core recovery %.4f | rigid control %.4f" % (L, r, r2), flush=True)
    out["arm_a_min"] = min(v["recovery_stripped"] for v in res.values())
    out["arm_b_required"] = bool(out["arm_a_min"] >= 0.90)
    print("arm A minimum %.4f -> arm B %s" % (out["arm_a_min"], "runs" if out["arm_b_required"] else "is void"),
          flush=True)


def arm_b(out, QLOG):
    res = out.setdefault("arm_b", {})
    pages = l520.pages_ct()
    cores = {}
    for page in sorted(pages):
        core, mask = strip(pages[page])
        if len(core) >= 60:
            cores[page] = core
    for L in LENGTHS:
        bar_tag = "bar/L%d" % L
        if bar_tag not in res:
            lens = sorted(len(c) for c in cores.values())
            nbar = lens[len(lens) // 2]
            rs = np.random.default_rng(7000 + L)
            pt = np.asarray(l477.cleartext(nbar + 60)[:nbar], dtype=np.int64).copy()
            pt[pt == F] = 1
            # the bar must be a plant of the kind the climb searches for: a *periodic* key of length L, not a generator
            # stream.  Building it from a generator made the bar worse than the corpus and turned three blocks into false
            # hits before the error was caught.
            pk = rs.integers(0, N, size=L)
            ks = np.asarray([int(pk[i % L]) for i in range(nbar)], dtype=np.int64)
            ct = (pt + ks) % N
            t0 = time.time()
            val, key = climb_batch(ct, L, QLOG, restarts=RESTARTS, seed=90 + L)
            res[bar_tag] = dict(core=int(nbar), score=round(float(val), 2),
                                per_window=round(float(val) / max(1, nbar - 3), 4), seconds=round(time.time() - t0, 1))
            print("arm B  bar L=%-2d core %d score %8.2f per window %8.4f (%.0fs)"
                  % (L, nbar, val, val / max(1, nbar - 3), time.time() - t0), flush=True)
            json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        bar = res[bar_tag]["per_window"]
        for page, core in sorted(cores.items()):
            tag = "L%d/%d" % (L, page)
            if tag in res:
                continue
            t0 = time.time()
            val, key = climb_batch(core, L, QLOG, restarts=RESTARTS, seed=5030 + page + 97 * L)
            per = float(val) / max(1, len(core) - 3)
            res[tag] = dict(page=int(page), length=L, core=int(len(core)), score=round(float(val), 2),
                            per_window=round(per, 4), gap=round(bar - per, 4), hit=bool(bar - per <= 0.05),
                            seconds=round(time.time() - t0, 1))
            print("arm B  L%-2d page %-2d core %-3d per window %8.4f gap %+.4f%s"
                  % (L, page, len(core), per, bar - per, "  HIT" if res[tag]["hit"] else ""), flush=True)
            json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    rows = [v for k, v in res.items() if "/" in k and "page" in v]
    if rows:
        gaps = sorted(r["gap"] for r in rows)
        out["summary"] = dict(cells=len(rows), hits=sum(1 for r in rows if r["hit"]),
                              gap_min=round(gaps[0], 4), gap_median=round(float(np.median(gaps)), 4))


def main():
    QLOG = pscreen.mixture()
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    arm_a(out, QLOG)
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    if out["arm_b_required"]:
        arm_b(out, QLOG)
    s = out.get("summary")
    if s:
        print("\n%d cells, %d hits, gap min %.4f median %.4f" % (s["cells"], s["hits"], s["gap_min"], s["gap_median"]))
    out["verdict"] = ("the ladder re-read under the book's convention: stripped-core recipe recovers plants at %.4f, and "
                      "%s" % (out["arm_a_min"],
                              ("the corpus reads %d cells with %d hits and a closest gap of %.4f"
                               % (s["cells"], s["hits"], s["gap_min"])) if s else "the corpus arm is still running"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
