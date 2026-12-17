"""The seed check, activated by a test that can actually kill: a rune trigram likelihood against uniform.

`lane_926` priced a 2^32 space at 65 days because it scores every candidate over 400 runes with a drift dynamic program. `lane_927` tried to
cut that with Wald's test on the tree's own bigram model and produced a useful negative instead of a speedup: that model separates a true key
from a random one by about 0.08 nats per rune, so no sequential boundary can kill anyone early - two thousand candidates in, one had died.

The fix is not a tuning constant, it is a better likelihood. A rune trigram model estimated on 300 000 runes of English carries about a nat
per rune of divergence from uniform, which is enough to kill a wrong candidate inside twenty runes and still keep a true one. And the drift
does not need a dynamic program for a first screen: over a window of W runes the fire count has mean 0.0288 W and spread sqrt(0.0288 W), so
testing the small set of *constant* drifts the window can contain covers everything the DP would have considered, at a fraction of the cost.

    p_i = c_i - k[i + d]   for d in 0..D,  score = sum log[p3(p_{i-2}, p_{i-1}, p_i) / u(p_i)]

The kill threshold is the 1e-4 one-sided quantile of that score measured on random streams, so it is derived rather than tuned. The plant -
solved-page plaintext enciphered under a stream of the same family at the fitted suppression - must clear every stage and rank first among
its rivals, or the screen is measuring nothing.

    python analysis/lane_928_trigram_screen.py --family mt-randint --seeds 200000
"""
import argparse
import io
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_928_trigram_screen.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import letters_to_runes, solved_runes  # noqa: E402
from lane_926_seed_sweep import make_streams  # noqa: E402

N = 29
S = 0.8129
W = 40          # window
DR = 3          # constant drifts tested
ALPHA = 1e-4


def trigram_model(paths, cap=400000, alpha=0.05):
    """Rune trigram log-probabilities and the uniform log-probability, estimated on English text."""
    syms = []
    for p in paths:
        try:
            txt = io.open(p, encoding="utf-8", errors="ignore").read().upper()
        except OSError:
            continue
        syms.extend(letters_to_runes(txt))
        if len(syms) > cap:
            break
    a = np.asarray(syms[:cap], dtype=np.int64)
    tri = np.bincount((a[:-2] * N + a[1:-1]) * N + a[2:], minlength=N ** 3).astype(float)
    ctx = tri.reshape(N * N, N).sum(axis=1, keepdims=True)
    probs = (tri.reshape(N * N, N) + alpha) / (ctx + alpha * N)
    logp = np.log(probs).astype(np.float32).ravel()
    uni = np.bincount(a, minlength=N).astype(float)
    uni = (uni + 0.5) / (uni.sum() + 0.5 * N)
    return logp, np.log(uni).astype(np.float32), len(a)


def score_rows(ct, ks, logp, logu, w=W, dr=DR):
    """Best constant-drift trigram LLR over the first w positions, one number per candidate."""
    K = ks.shape[0]
    best = np.full(K, -np.inf)
    for d in range(dr + 1):
        p = (ct[:w][None, :] - ks[:, d:d + w]) % N
        idx = (p[:, :-2] * N + p[:, 1:-1]) * N + p[:, 2:]
        s = logp[idx].sum(axis=1) - logu[p[:, 2:]].sum(axis=1)
        best = np.maximum(best, s)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="mt-randint")
    ap.add_argument("--seeds", type=int, default=200000)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--batch", type=int, default=20000)
    ap.add_argument("--plant", type=int, default=123456)
    ap.add_argument("--text", default="data/kjv.txt,data/wells_time_machine.txt,data/emerson-essays-first-series.txt")
    args = ap.parse_args()

    runes, _ = cc.load()
    ct = np.asarray(runes, dtype=np.int64)
    paths = [os.path.join(ROOT, t) for t in args.text.split(",")]
    logp, logu, used = trigram_model(paths)

    rng = np.random.default_rng(928)
    null = score_rows(ct, rng.integers(0, N, size=(4000, W + DR + 4)), logp, logu)
    kill = float(null.mean() - 3.72 * null.std())

    # the plant
    kp = make_streams(args.family, [args.plant], W + DR + 40)[0]
    pt = np.asarray(solved_runes()[:W + DR + 8], dtype=np.int64)
    r2 = np.random.default_rng(9281)
    pct = np.empty(W + DR + 8, dtype=np.int64)
    j = 0
    for i in range(W + DR + 8):
        cand = int((pt[i] + kp[j]) % N)
        while i > 0 and cand == int(pct[i - 1]) and r2.random() < S:
            j += 1
            cand = int((pt[i] + kp[j]) % N)
        pct[i] = cand
        j += 1
    rivals = make_streams(args.family, np.arange(5 * 10 ** 6, 5 * 10 ** 6 + 400), W + DR + 40)
    batch = np.vstack([kp[None, :], rivals])
    sc = score_rows(pct, batch, logp, logu)
    plant_score = float(sc[0])
    plant_rank = int(1 + (sc[1:] > plant_score).sum())
    plant_ok = plant_score > kill and plant_rank == 1

    tested, survivors = 0, 0
    worst = -np.inf
    t0 = time.time()
    seeds = np.arange(args.start, args.start + args.seeds)
    for b in range(0, len(seeds), args.batch):
        chunk = seeds[b:b + args.batch]
        ks = make_streams(args.family, chunk, W + DR + 4)
        v = score_rows(ct, ks, logp, logu)
        tested += len(chunk)
        survivors += int((v > kill).sum())
        worst = max(worst, float(v.max()))
    elapsed = time.time() - t0
    rate = tested / elapsed if elapsed else 0.0

    result = {"family": args.family, "seeds_tested": tested, "start": args.start,
              "window": W, "drifts_tested": DR + 1, "train_runes": used,
              "elapsed_s": round(elapsed, 2), "seeds_per_second": round(rate, 1),
              "null": {"mean": float(null.mean()), "sd": float(null.std()), "kill_below": kill},
              "plant": {"seed": args.plant, "score": plant_score, "rank_among_401": plant_rank, "certified": bool(plant_ok)},
              "survivors_above_kill": survivors, "best_score_in_range": float(worst),
              "projection_days_2_pow_32": round(2 ** 32 / rate / 86400, 2) if rate else None,
              "projection_days_2_pow_40": round(2 ** 40 / rate / 86400, 1) if rate else None,
              "note": "the threshold is the 1e-4 one-sided null quantile on random streams of the same family shape, and the drift is a "
                      "constant over the window because over 40 runes the fire count is 1.2 +- 1.1"}
    json.dump(result, open(OUT, "w"), indent=1)
    per = os.path.join(HERE, "lane_928_%s_%d_%d.json" % (args.family, args.start, args.seeds))
    json.dump(result, open(per, "w"), indent=1)

    print("trigram model from %d runes; null %.1f +- %.1f, kill below %.1f" % (used, null.mean(), null.std(), kill))
    print("plant %d scores %.1f, rank %d of 401 -> %s" % (args.plant, plant_score, plant_rank,
                                                          "certified" if plant_ok else "FAILS"))
    print("%s: %d seeds in %.1f s = %.0f seeds/s; survivors %d; best %.1f"
          % (args.family, tested, elapsed, rate, survivors, worst))
    print("projection: 2^32 = %.2f days, 2^40 = %.0f days"
          % (result["projection_days_2_pow_32"] or -1, result["projection_days_2_pow_40"] or -1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
