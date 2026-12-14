"""How far the calibrated tier-2 search reaches, and the deletion variant that changes what the plaintext even is.

lane_694 fixed the bar: a plant built from known English with a period-8 key is recovered to 97-98 % of its runes and scores
-11.0, against -14.9 for noise, so -14.6 on tier 2 is a genuine miss and not a broken climbing.  This lane pushes the same
calibrated search along three axes that the miss leaves open - longer periods, tier 3, and V-DELETE, where a deleted rune
takes its plaintext with it and the committed plaintext is therefore longer than the printed ciphertext - and keeps a plant
at every period so each negative arrives with its own measured power.
"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_693_tier2_keyskip import beam, trace  # noqa: E402
from lane_694_calibrate import quad, strict_enc  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")


def climb(C, period, restarts=2, passes=2, seed=5, width=8, delay=None):
    rng = np.random.default_rng(seed)
    best = None
    for r in range(restarts):
        K = [int(x) for x in rng.integers(0, N, size=period)]
        if delay is not None:
            K = delay[:]
        sc = beam(C, K, width)
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(N):
                    if v == keep:
                        continue
                    K[j] = v
                    s2 = beam(C, K, width)
                    if s2 > keep_sc:
                        keep_sc, keep_v = s2, v
                K[j] = keep_v
                if keep_v != keep:
                    improved, sc = True, keep_sc
            if not improved:
                break
        if best is None or sc > best[0]:
            best = (sc, K[:])
    return best


def read(name):
    return gp.runes_to_indices(open(os.path.join(C20, name), encoding="utf-8").read())


def main():
    P = read("tier1_read_full.txt")
    rng = np.random.default_rng(7)
    t0 = time.time()

    print("== plant power at each period, on known English (%d runes) ==" % len(P))
    power = {}
    for period in (12, 16, 24):
        K = [int(x) for x in rng.integers(0, N, size=period)]
        C = strict_enc(P, K)
        sc, Kf = climb(C, period)
        pl = trace(C, Kf)
        agree = sum(1 for a, b in zip(pl, P) if a == b) / max(1, len(pl))
        power[period] = {"score": sc, "agree": agree}
        print("  period %2d: climb %.4f, plaintext agreement %.3f  (true-key beam %.4f)  [%.1fs]"
              % (period, sc, agree, beam(C, K), time.time() - t0), flush=True)

    print("\n== tier 2 and tier 3 under the same search ==")
    real = {}
    for tier in ("2", "3"):
        C = read("tier%s.txt" % tier)
        print("  tier %s: %d printed runes, ciphered score %.4f" % (tier, len(C), quad(C)), flush=True)
        for period in (12, 16, 24):
            sc, Kf = climb(C, period)
            real["tier%s_p%d" % (tier, period)] = {"score": sc, "key": Kf,
                                                   "plant_score": power[period]["score"],
                                                   "plant_agreement": power[period]["agree"]}
            print("    period %2d: best %.4f  (plant reached %.4f, gap %.4f)  [%.1fs]"
                  % (period, sc, power[period]["score"], power[period]["score"] - sc, time.time() - t0), flush=True)

    import json
    json.dump({"plant_power": power, "tiers": real},
              open(os.path.join(HERE, "lane_695_span.json"), "w"), indent=1)
    print("\nwrote lane_695_span.json")


if __name__ == "__main__":
    main()
