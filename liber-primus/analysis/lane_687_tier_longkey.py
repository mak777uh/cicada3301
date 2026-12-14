"""Calibrate the climb, then try longer keys where a coordinate descent can still move.

What does this quadgram table give the text we know is right?  Without that number, -14.6 is meaningless.  Then the same
descent on periods 32 and 64: with a key that long the fit is nearly free, so a high score proves nothing - but a block hash
would, and that is the only thing being asked.
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import qscreen  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
tab = np.exp(qscreen.quad_table())
tab /= tab.sum()
logt = np.log(tab + 1e-12)


def score(plain):
    idx = plain[:-3] * N ** 3 + plain[1:-2] * N ** 2 + plain[2:-1] * N + plain[3:]
    return float(logt[idx].mean())


known = np.asarray([gp.RUNE_TO_IDX[c] for c in
                    open(os.path.join(C20, "tier1_read_lane660.txt"), encoding="utf-8").read().strip()
                    if c in gp.RUNE_TO_IDX], dtype=np.int64)
print("calibration: the eighteen verified blocks score %.4f" % score(known[:1800]), flush=True)

out = {"calibration": score(known[:1800])}


def climb(printed, period, restarts=3, seed=7):
    rng = np.random.default_rng(seed)
    best = None
    ph = np.arange(len(printed)) % period
    for r in range(restarts):
        key = rng.integers(0, N, size=period)
        plain = (printed - key[ph]) % N
        cur = score(plain)
        for it in range(3):
            improved = False
            for j in range(period):
                mask = ph == j
                base = printed[mask] % N
                keep = int(key[j])
                for v in range(N):
                    if v == keep:
                        continue
                    key[j] = v
                    plain[mask] = (base - v) % N
                    sc = score(plain)
                    if sc > cur + 1e-9:
                        cur, keep, improved = sc, v, True
                    else:
                        key[j] = keep
                        plain[mask] = (base - keep) % N
            if not improved:
                break
        if best is None or cur > best[0]:
            best = (cur, key.copy(), plain.copy())
    return best


for tier in ("2", "3"):
    slots = set(com["tiers"][tier]["block_hashes_padded"])
    txt = open(os.path.join(C20, "tier%s.txt" % tier), encoding="utf-8").read()
    printed = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
    for period in (32, 64):
        sc, key, plain = climb(printed, period)
        hits = []
        for b in range(0, (len(plain) + 99) // 100):
            body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
            if hashlib.sha256(body.encode()).hexdigest() in slots:
                hits.append(b)
        print("tier %s period %d: score %.4f, hits %s" % (tier, period, sc, hits), flush=True)
        print("  head: %s" % "".join(gp.IDX_TO_TRANS[int(x)] for x in plain[:80]), flush=True)
        out["tier%s_p%d" % (tier, period)] = {"score": sc, "hits": hits, "key": key.tolist()}
json.dump(out, open(os.path.join(HERE, "lane_687_tier_longkey.json"), "w"), indent=1)
print("wrote lane_687_tier_longkey.json")
