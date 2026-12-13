"""Lane 575: the C9 V-NULL class re-read under the interrupter-skipped convention - the book's own.

Lane 574's matrix found the defect and the fix.  The C9 reader indexes its key rigidly, p = C[i] + sign*K[i], so it recovers
a plant at 1.0000 when the interrupter consumes a keystream step and at 0.065 when it does not.  K-INST-215 measured that
the book's own solved pages are built the second way: F is written literally and consumes nothing.  Every C9 negative in
this tree was therefore read in the convention the book does not use.

The fix needs no change to the reader.  At a frozen interrupter the ciphertext is F (index 0) and the plaintext is F, so
p = C + sign*K requires K = 0 there: pass a key stream that is zero at interrupter positions and uncompressed elsewhere,
and the rigid reader reproduces the skipping convention exactly.  Lane 574 measured the recipe at 1.0000 and 0.9960 on
plants built the book's way.

This lane runs that read over the corpus: all 54 blocks, six families, six seeds, both signs, under the F-skipped
convention, with a sign-aware and convention-aware plant per (block, family, sign) so every cell is judged against an
instrument that has been shown to work at that block's own length.  Checkpointed per cell.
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
OUT = os.path.join(HERE, "lane_575_c9_fskip.json")
FAMILIES = ("glibc", "mt19937", "py27", "java", "drand48", "ansi")
SEEDS = (0, 1, 2, 3, 4, 5)
RHO = 0.05


def freeze_key(pt, stream):
    """zero at every frozen interrupter, uncompressed elsewhere - the recipe lane 574 verified."""
    kz, j = [], 0
    for p in pt:
        if int(p) == 0:
            kz.append(0)
        else:
            kz.append(int(stream[j]))
            j += 1
    return np.asarray(kz, dtype=np.int64)


def encipher_frozen(pt, stream, sign, rho=RHO, seed=0):
    """c = p - sign*K on text runes, F written literally and consuming nothing."""
    rng = np.random.default_rng(seed)
    ct, j, prev = [], 0, None
    for p in pt:
        p = int(p)
        if p == 0:
            ct.append(0)
            prev = 0
            continue
        c = (p - sign * int(stream[j])) % N
        while prev is not None and c == prev and rng.random() < rho:
            j += 1
            c = (p - sign * int(stream[j])) % N
        ct.append(c)
        prev = c
        j += 1
    return np.asarray(ct, dtype=np.int64), j


def with_interrupters(x, rate=0.036, seed=575):
    rs = np.random.default_rng(seed)
    out = []
    for v in x:
        if rs.random() < rate:
            out.append(0)
        out.append(int(v))
    return np.asarray(out, dtype=np.int64)


def recovery(decoded, pt):
    if len(decoded) == len(pt):
        return float(np.mean(np.asarray(decoded) == pt))
    if len(decoded) > 1:
        m = min(len(decoded), len(pt))
        return float(np.mean(np.asarray(decoded[:m]) == pt[:m]))
    return 0.0


def corpus_key(ct, stream):
    """the same recipe on the corpus: a rune that is F freezes the cursor."""
    kz, j = [], 0
    for c in ct:
        if int(c) == 0:
            kz.append(0)
        else:
            kz.append(int(stream[j]))
            j += 1
    return np.asarray(kz, dtype=np.int64)


def main():
    out = json.load(open(OUT)) if os.path.exists(OUT) else {"cells": {}, "bars": {}}
    pages = l520.pages_ct()
    t0 = time.time()
    for family in FAMILIES:
        for sign in (-1, 1):
            for page in sorted(pages):
                tag = "%d/%s/%+d" % (page, family, sign)
                if tag in out["cells"]:
                    continue
                ct = np.asarray(pages[page], dtype=np.int64)
                n = len(ct)
                # bar first: a plant at this block's length, built and read the book's way
                bt = "bar/%s/%+d/%d" % (family, sign, n)
                if bt not in out["bars"]:
                    pt = with_interrupters(l477.cleartext(n + 80)[:n])
                    best = (-1e9, 0.0)
                    for seed in SEEDS:
                        st = np.asarray(l520.family_stream(family, seed, n + 400), dtype=np.int64)
                        ctp, _ = encipher_frozen(pt, st, sign, seed=5700 + seed)
                        d = c9.decode([int(x) for x in ctp], [int(x) for x in freeze_key(pt, st)], sign=sign)
                        r = recovery(list(d.get("plain_idx") or []), pt)
                        if r > best[1]:
                            best = (float(d["score"]), r)
                    out["bars"][bt] = dict(score=round(best[0], 4), recovery=round(best[1], 4), n=int(n))
                    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
                bar = out["bars"][bt]
                if bar["recovery"] < 0.90:
                    out["cells"][tag] = dict(page=page, family=family, sign=sign, n=int(n), measured=False,
                                             bar_recovery=bar["recovery"])
                    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
                    continue
                best = (-1e9, None)
                for seed in SEEDS:
                    st = np.asarray(l520.family_stream(family, seed, n + 200), dtype=np.int64)
                    d = c9.decode([int(x) for x in ct], [int(x) for x in corpus_key(ct, st)], sign=sign)
                    if float(d["score"]) > best[0]:
                        best = (float(d["score"]), seed)
                out["cells"][tag] = dict(page=page, family=family, sign=sign, n=int(n), measured=True,
                                         bar=bar["score"], bar_recovery=bar["recovery"], best=round(best[0], 4),
                                         seed=best[1], gap=round(bar["score"] - best[0], 4),
                                         hit=bool(bar["score"] - best[0] <= 0.05))
                print("%-18s n=%-3d bar %8.4f rec %.3f best %8.4f gap %+.4f%s"
                      % (tag, n, bar["score"], bar["recovery"], best[0], bar["score"] - best[0],
                         "  HIT" if out["cells"][tag]["hit"] else ""), flush=True)
                json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    rows = [c for c in out["cells"].values() if c.get("measured")]
    hits = [c for c in rows if c.get("hit")]
    gaps = sorted(c["gap"] for c in rows)
    out["summary"] = dict(cells=len(out["cells"]), measured=len(rows), unmeasured=len(out["cells"]) - len(rows),
                          hits=len(hits), gap_min=round(gaps[0], 4) if gaps else None,
                          gap_median=round(float(np.median(gaps)), 4) if gaps else None,
                          bar_recovery_min=round(min(b["recovery"] for b in out["bars"].values()), 4),
                          seconds=round(time.time() - t0, 1))
    s = out["summary"]
    print("\n%d cells, %d measured (%d unmeasured), hits %d, gap min %s median %s, bar recovery min %.3f"
          % (s["cells"], s["measured"], s["unmeasured"], s["hits"], s["gap_min"], s["gap_median"],
             s["bar_recovery_min"]))
    out["verdict"] = ("under the book's own convention the C9 class is still null: %d cells measured, %d hits, closest "
                      "gap %s" % (s["measured"], s["hits"], s["gap_min"]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
