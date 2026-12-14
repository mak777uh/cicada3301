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
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or "lane_577_ladder_fskip.json")
LENGTHS = tuple(int(x) for x in os.environ.get("LP_LENGTHS", "6,8,12").split(","))
RESTARTS = int(os.environ.get("LP_RESTARTS") or 128)
RATE_F = 0.036



def bucket(n):
    """core-length bucket, so a short block is never judged against a long plant."""
    for lo, hi in ((0, 150), (150, 200), (200, 250), (250, 10 ** 6)):
        if lo <= n < hi:
            return "%d_%d" % (lo, min(hi, 300))
    return "250_300"


def bucket_len(name):
    lo, hi = name.split("_")
    return (int(lo) + int(hi)) // 2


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
        # the bar is per core-length bucket.  A single bar at the median core length is the pooled-bar mistake again: on
        # the first run of this lane a 117-rune block was judged against a 255-rune plant, scored 0.43 nats *above* it and
        # was reported as a hit.  Shorter blocks score higher per window in this instrument, so the bar has to match.
        buckets = {}
        for page, core in cores.items():
            buckets.setdefault(bucket(len(core)), []).append(page)
        for name in sorted(buckets):
            btag = "bar/L%d/%s" % (L, name)
            if btag in res:
                continue
            nbar = bucket_len(name)
            rs = np.random.default_rng(7000 + L + len(name))
            pt = np.asarray(l477.cleartext(nbar + 60)[:nbar], dtype=np.int64).copy()
            pt[pt == F] = 1
            # the plant must be of the kind the climb searches for: a *periodic* key of length L, not a generator stream
            pk = rs.integers(0, N, size=L)
            ks = np.asarray([int(pk[i % L]) for i in range(nbar)], dtype=np.int64)
            ct = (pt + ks) % N
            t0 = time.time()
            val, key = climb_batch(ct, L, QLOG, restarts=RESTARTS, seed=90 + L)
            # a bar is only a bar if the climb actually found the planted key.  Without this check the plant's score can sit
            # below the true plaintext's, and a corpus block that beats it looks like a hit - which is what produced eight
            # apparent hits at lengths 10 to 12 before the certification was added.
            # certify by decrypting, not by comparing keys: a periodic key is defined up to rotation, so a recovered key
            # that is a rotation of the planted one decrypts perfectly and matches at position 0 % of the time.  The first
            # version compared key arrays and voided bars that had in fact recovered.
            # certify against the plaintext's own gold score.  Comparing keys fails because a periodic key is defined up to
            # rotation; decrypting with the recovered key fails because the decoder's answer carries a phase path, and
            # ignoring the path mismatches at every position where a skip occurred.  The gold score is what a plant can
            # achieve and nothing else can exceed it, so the climb reached the plant exactly when val >= gold.
            # certify through the decoder's own phase path.  Three attempts failed before this one: comparing key arrays
            # fails because a periodic key is defined up to rotation, decrypting with a flat key fails because the answer
            # carries a phase path, and demanding the climb reach the plaintext's gold score fails because the climb is a
            # local search at a fixed budget and lands a fraction of a nat short even when it has effectively recovered.
            # What matters for a bar is that the plant comes back at the planted positions, measured the reader's way.
            _v, phi_b, _k = decode_align(ct, np.asarray(key, dtype=np.int64), QLOG)
            kb = np.asarray(key, dtype=np.int64)
            rec_b = (ct - kb[np.asarray(phi_b) % L]) % N
            cert = float(np.mean(rec_b == pt))
            res[btag] = dict(core=int(nbar), score=round(float(val), 2), key_recovery=round(cert, 4),
                             per_window=round(float(val) / max(1, nbar - 3), 4), seconds=round(time.time() - t0, 1))
            print("arm B  bar L=%-2d bucket %-8s core %d score %9.2f plant recovery %.4f (%.0fs)"
                  % (L, name, nbar, val, cert, time.time() - t0), flush=True)
            json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        for page, core in sorted(cores.items()):
            tag = "L%d/%d" % (L, page)
            if tag in res:
                continue
            barcell = res["bar/L%d/%s" % (L, bucket(len(core)))]
            if barcell.get("key_recovery", 0.0) < 0.999:
                res[tag] = dict(page=int(page), length=L, core=int(len(core)), measured=False,
                                bar_key_recovery=barcell.get("key_recovery"))
                json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
                continue
            bar = barcell["per_window"]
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
    measured = [r for r in rows if r.get("measured", True) and "gap" in r]
    if measured:
        gaps = sorted(r["gap"] for r in measured)
        out["summary"] = dict(cells=len(rows), measured=len(measured), unmeasured=len(rows) - len(measured),
                              hits=sum(1 for r in measured if r["hit"]),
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
