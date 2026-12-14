"""Blind key climb for tiers 2 and 3: the same instrument that found tier 1's key, applied where nothing is known.

Tier 1's period-eight key was found by climbing a language score, not by guessing.  Nothing says the other tiers share it,
but nothing says the construction differs either, and their commitments are the same shape.  So climb: fixed period, key
entries changed one at a time while the quadgram score of the decryption improves, from many random restarts, for periods
eight and sixteen.  Whatever it lands on gets hashed against that tier's own block set - the climb only proposes, the hash
decides.
"""
import hashlib
import json
import os
import sys
from collections import Counter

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
print("quadgram table ready", flush=True)


def score(plain):
    if len(plain) < 4:
        return -1e18
    idx = plain[:-3] * N ** 3 + plain[1:-2] * N ** 2 + plain[2:-1] * N + plain[3:]
    return float(logt[idx].mean())


def climb(printed, period, restarts=6, seed=1):
    rng = np.random.default_rng(seed)
    best = None
    for r in range(restarts):
        key = rng.integers(0, N, size=period)
        ph = np.arange(len(printed)) % period
        plain = (printed - key[ph]) % N
        cur = score(plain)
        for it in range(4):
            improved = False
            for j in range(period):
                mask = ph == j
                base = (printed[mask]) % N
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
        print("  restart %d: %.4f" % (r, cur), flush=True)
    return best


out = {}
for tier in ("2", "3"):
    meta = com["tiers"][tier]
    slots = set(meta["block_hashes_padded"])
    txt = open(os.path.join(C20, "tier%s.txt" % tier), encoding="utf-8").read()
    printed = np.asarray([gp.RUNE_TO_IDX[ch] for ch in txt if ch in gp.RUNE_TO_IDX], dtype=np.int64)
    print("\ntier %s: %d printed runes" % (tier, len(printed)), flush=True)
    rec = {}
    for period in (8, 16):
        sc, key, plain = climb(printed, period)
        hits = []
        for b in range(0, (len(plain) + 99) // 100):
            body = "".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100])
            if hashlib.sha256(body.encode()).hexdigest() in slots:
                hits.append(b)
        text = "".join(gp.IDX_TO_RUNE[int(x)] for x in plain)
        print("  period %d: score %.4f, hits %s, key %s" % (period, sc, hits, key.tolist()), flush=True)
        print("  first 120 runes: %s" % text[:120], flush=True)
        rec["period%d" % period] = {"score": sc, "key": key.tolist(), "hits": hits, "head": text[:400]}
    out[tier] = rec
json.dump(out, open(os.path.join(HERE, "lane_686_tier_climb.json"), "w"), indent=1)
print("\nwrote lane_686_tier_climb.json")
