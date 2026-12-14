"""Drift-decoder driver: one variant, one tier, one period per invocation, results appended as they land.

lane_696 runs every configuration in one process and does not fit a command timeout, so the same search is driven here one
cell at a time.  Each cell is written to analysis/lane_697_drift.jsonl the moment it finishes, so a killed run still keeps
its finished cells, and every cell carries the plant score measured for its own variant and period.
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
import lp.gematria as gp  # noqa: E402
from lane_696_drift import climb, hits, trace  # noqa: E402

N, M = 29, 36
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))


def rune_text(name):
    return gp.runes_to_indices(open(os.path.join(C20, name), encoding="utf-8").read())


def cell(tier, variant, period, plants=2):
    mod, space = (N, False) if variant == "V-DELETE" else (M, True)
    C = rune_text("tier%s.txt" % tier)
    slots = set(com["tiers"][tier]["block_hashes_padded"])
    t0 = time.time()

    # power for this exact cell: the same climb on a plant built from tier 1's read plaintext
    P = rune_text("tier1_read_full.txt")
    rng = np.random.default_rng(period * 7 + (0 if variant == "V-DELETE" else 1))
    Kp = [int(x) for x in rng.integers(0, mod, size=period)]
    if variant == "V-DELETE":
        out, j, cp = [], 0, None
        for p in P:
            while (p + Kp[j % period]) % N == cp:
                j += 1
            cp = (p + Kp[j % period]) % N
            out.append(cp)
            j += 1
        keep = rng.random(len(out)) >= 0.187
        Cp = [c for c, k in zip(out, keep) if k]
        truth = [p for p, k in zip(P, keep) if k]
    else:
        words = open(os.path.join(C20, "tier1_read_full_latin.txt"), encoding="utf-8").read().split()
        SP = []
        for w in words:
            SP.extend(gp.keyword_to_indices(w))
            SP.append(N)
        out, j, cp = [], 0, None
        for p in SP:
            while (p + Kp[j % period]) % M == cp:
                j += 1
            cp = (p + Kp[j % period]) % M
            out.append(cp)
            j += 1
        Cp = [c for c in out if c < N]
        truth = [p for p, c in zip(SP, out) if c < N and p < N]
    sc_p, Kf_p = climb(Cp, period, mod, space)
    pl_p = [x for x in trace(Cp, Kf_p, mod, space) if x < N]
    agree = sum(1 for a, b in zip(pl_p, truth) if a == b) / max(1, min(len(pl_p), len(truth)))
    t1 = time.time()

    sc, Kf = climb(C, period, mod, space)
    plain = trace(C, Kf, mod, space)
    h = hits(plain, slots)
    rec = {"tier": tier, "variant": variant, "period": period,
           "plant": {"score": sc_p, "agreement": agree, "printed": len(Cp), "plaintext": len(truth)},
           "real": {"score": sc, "key": Kf, "hits": h, "runes": len(plain)},
           "seconds": {"plant": round(t1 - t0, 1), "real": round(time.time() - t1, 1)}}
    with open(os.path.join(HERE, "lane_697_drift.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print("tier %s %s p%d: plant %.3f (agree %.2f) | real %.3f | hits %s | %ds"
          % (tier, variant, period, sc_p, agree, sc, h, rec["seconds"]["plant"] + rec["seconds"]["real"]), flush=True)


if __name__ == "__main__":
    tier, variant, period = sys.argv[1], sys.argv[2], int(sys.argv[3])
    cell(tier, variant, period)
