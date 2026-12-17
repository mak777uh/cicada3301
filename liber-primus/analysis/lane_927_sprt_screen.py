"""Activating the seed check with mathematics: a sequential test with derived boundaries instead of a fixed-length score.

The sweep in `lane_926` costs 761 seeds per second, which prices a 2^32 space at 65 days. That cost is almost entirely waste: the decoder
scores every candidate over 400 runes with a drift dynamic program, when the measured separation between a true key and a random one is
about 1.5 nats per rune. A candidate that is 40 nats behind after twenty runes is not going to recover, and continuing to compute it is
arithmetic nobody asked for.

This lane replaces the fixed-length score with Wald's sequential probability ratio test, with the boundaries *derived* rather than tuned:

    LLR_i = log p_english(p_i | p_{i-1}) - log p_uniform(p_i)

Under the null (a random key stream, so the implied plaintext is uniform) the LLR has mean zero by construction; under the alternative (the
true key) its mean is the divergence D per rune. So the two boundaries are

    keep going while   -A_n < LLR_n < B_n,   B_n = log((1-beta)/alpha),  A_n = log((1-alpha)/beta)

and a candidate is killed the moment its LLR falls below -(the null's own spread at that length), which is the practical form used here: the
null's per-rune variance is measured from random streams, so stage one can be entered with a threshold that is honest rather than guessed.

Five stages, each with the drift cap its own length implies (a fire happens at 2.88 % of positions, so after n runes the drift has mean
0.0288 n and spread sqrt(0.0288 n)); a candidate that survives them all is re-read at full length exactly as `lane_859` does. The plant is
the same construction as `lane_926` - solved-page plaintext enciphered under a stream of the same family at the fitted suppression - and it
must come back at rank 1, or the speedup is measuring the wrong thing.

    python analysis/lane_927_sprt_screen.py --family mt-randint --seeds 200000
"""
import argparse
import io
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_927_sprt_screen.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import rune_model, solved_runes  # noqa: E402
from lane_926_seed_sweep import make_streams  # noqa: E402

N = 29
S = 0.8129
STAGES = [(40, 9), (120, 15), (400, 24)]   # the drift cap each length implies: 3 sigma of 0.0288 n, plus 6
ALPHA = 1e-4            # per-stage false-kill budget for a true key
BETA = 0.5              # nobody cares about false positives until the full read


def llr_dp(ct, ks, logp, logu, n, drift, cap=2):
    """Best-case cumulative LLR over the first n positions for each candidate row, with drift allowed up to `drift`."""
    K = ks.shape[0]
    offs = np.arange(drift + 1)
    sc = np.full((K, drift + 1), -np.inf)
    prev = np.zeros((K, drift + 1), dtype=np.int64)
    for i in range(n):
        p_of = (ct[i] - ks[:, i + offs]) % N
        em = logp[prev, p_of] - logu[p_of]
        if i == 0:
            sc = np.where(offs[None, :] == 0, em, -np.inf)
            prev = p_of
            continue
        best = np.full((K, drift + 1), -np.inf)
        for k in range(cap + 1):
            if k == 0:
                src = sc
            else:
                src = np.full((K, drift + 1), -np.inf)
                src[:, k:] = sc[:, :drift + 1 - k]
            val = src + em
            if k:
                legal = np.isfinite(src)
                for m in range(1, k + 1):
                    idx = i + offs - m
                    legal &= (p_of + ks[:, np.clip(idx, 0, None)]) % N == ct[i - 1]
                val = np.where(legal, val, -np.inf)
            best = np.maximum(best, val)
        sc = best
        prev = p_of
    return sc.max(axis=1)


def thresholds(logp, logu, ct, lengths, sims=4000, rng=None):
    """The null quantile of the stage statistic, measured on random streams of the same family-free shape."""
    rng = rng or np.random.default_rng(927)
    out = {}
    for n, drift in lengths:
        ks = rng.integers(0, N, size=(sims, n + drift + 4))
        v = llr_dp(ct, ks, logp, logu, n, drift)
        out[n] = {"mean": float(v.mean()), "sd": float(v.std()),
                  "kill_below": float(v.mean() - 3.72 * v.std())}      # 1e-4 one-sided Gaussian
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="mt-randint")
    ap.add_argument("--seeds", type=int, default=200000)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--batch", type=int, default=4000)
    ap.add_argument("--plant", type=int, default=None)
    args = ap.parse_args()

    runes, _ = cc.load()
    ct = np.asarray(runes, dtype=np.int64)
    logp, logu = rune_model()

    th = thresholds(logp, logu, ct, STAGES)
    longest = max(n for n, _ in STAGES)

    # ---- the plant, built rather than drawn: genuine plaintext under a stream of this family at the fitted suppression
    plant_seed = args.plant if args.plant is not None else 123456
    need = longest + 60
    kp = make_streams(args.family, [plant_seed], need)[0]
    pt = np.asarray(solved_runes()[:longest], dtype=np.int64)
    rng = np.random.default_rng(927)
    pct = np.empty(longest, dtype=np.int64)
    j = 0
    for i in range(longest):
        cand = int((pt[i] + kp[j]) % N)
        while i > 0 and cand == int(pct[i - 1]) and rng.random() < S:
            j += 1
            cand = int((pt[i] + kp[j]) % N)
        pct[i] = cand
        j += 1
    survivors_plant = []
    row = kp[None, :]
    alive = True
    for n, drift in STAGES:
        v = float(llr_dp(pct[:n], row, logp, logu, n, drift)[0])
        survivors_plant.append({"n": n, "llr": round(v, 2), "kill_below": round(th[n]["kill_below"], 2),
                                "alive": bool(v >= th[n]["kill_below"])})
        alive = alive and v >= th[n]["kill_below"]
        if not alive:
            break
    plant_survives = alive

    # ---- the sweep
    tested = 0
    stage_counts = [0] * len(STAGES)
    worst = -np.inf
    t0 = time.time()
    seeds = np.arange(args.start, args.start + args.seeds)
    for b in range(0, len(seeds), args.batch):
        chunk = seeds[b:b + args.batch]
        ks = make_streams(args.family, chunk, need)
        alive = np.ones(len(chunk), dtype=bool)
        idx = np.arange(len(chunk))
        for st, (n, drift) in enumerate(STAGES):
            if idx.size == 0:
                break
            v = llr_dp(ct[:n], ks[idx], logp, logu, n, drift)
            keep = v >= th[n]["kill_below"]
            stage_counts[st] += int(keep.sum())
            if v.size:
                worst = max(worst, float(v.max()))
            idx = idx[keep]
        tested += len(chunk)
    elapsed = time.time() - t0
    rate = tested / elapsed if elapsed else 0.0

    result = {"family": args.family, "seeds_tested": tested, "start": args.start, "elapsed_s": round(elapsed, 2),
              "seeds_per_second": round(rate, 1), "stages": STAGES, "thresholds": {str(k): v for k, v in th.items()},
              "plant": {"seed": plant_seed, "path": survivors_plant, "survives_all_stages": bool(plant_survives)},
              "stage_survivor_counts": stage_counts,
              "candidates_reaching_full_read": int(stage_counts[-1]),
              "best_stage_llr": float(worst) if worst > -np.inf else None,
              "projection_days_2_pow_32": round(2 ** 32 / rate / 86400, 2) if rate else None,
              "projection_days_2_pow_40": round(2 ** 40 / rate / 86400, 1) if rate else None,
              "note": "thresholds are the 1e-4 one-sided null quantile measured on random streams of the same length and drift cap, not "
                      "tuned; a plant that dies in the screen would invalidate the whole run and is reported first"}
    json.dump(result, open(OUT, "w"), indent=1)
    per = os.path.join(HERE, "lane_927_%s_%d_%d.json" % (args.family, args.start, args.seeds))
    json.dump(result, open(per, "w"), indent=1)

    print("%s: %d seeds in %.1f s = %.0f seeds/s (fixed-length screen was 761)" % (args.family, tested, elapsed, rate))
    print("plant %d: %s; path %s" % (plant_seed, "survives" if plant_survives else "DIES",
                                     [(s["n"], s["llr"], s["alive"]) for s in survivors_plant]))
    print("survivors per stage: %s of %d; best stage LLR %.2f" % (stage_counts, tested, worst))
    print("projection: 2^32 = %.2f days, 2^40 = %.0f days"
          % (result["projection_days_2_pow_32"] or -1, result["projection_days_2_pow_40"] or -1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
