"""The staged screen, built correctly this time, and the correction of the claim it supersedes.

`K-INST-432` said sequential screening could not accelerate the seed sweep, on the strength of a separation of about 0.1 nats per rune. That
figure was an artefact of the instrument, not a property of the model: `lane_927` derived its boundary from the null's own 1e-4 quantile on raw
sums while using drift caps far below what each window needs, so its plant sat inside the noise and its boundary was unreachable early. Measured
with the tree's own `score_batch` and a drift cap matched to the window - 3 sigma of 0.0288 n plus 6 - the picture is different:

    window  cap   plant    rival mean   rival 99.9th   boundary   survivors at the boundary
      40     9   -3.323     -4.928        -3.888        -3.606     0.025 %
      80    10   -3.265     -4.889        -4.186        -3.725     0.0000 %
     120    11   -3.156     -4.864        -4.285        -3.721     0.0000 %
     200    13   -2.872     -4.835        -4.428        -3.650     0.0000 %

So a single forty-rune stage with a boundary placed between the plant and the null's 99.9th percentile kills all but one candidate in four
thousand, and keeps the plant. The boundary is derived, not tuned: midpoint between the plant's score and the null quantile, both measured on
this corpus with this decoder.

This lane builds the cascade on that basis - stages of 40, 120 and 400 runes, each with its own matched drift cap and its own derived boundary -
and measures what it actually costs. The plant goes through every stage before anything is believed.

    python analysis/lane_930_cascade.py --family mt-randint --seeds 200000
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
OUT = os.path.join(HERE, "lane_930_cascade.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import rune_model, score_batch, solved_runes  # noqa: E402
from lane_926_seed_sweep import make_streams  # noqa: E402

N = 29
S = 0.8129
STAGES = [40, 120, 400]
READ_BAR = -3.2


def cap_for(w):
    return int(3 * np.sqrt(0.0288 * w)) + 6


def build_plant(w, seed=4242):
    key = np.random.RandomState(seed).randint(0, N, size=w + 320).astype(np.int64)
    pt = np.asarray(solved_runes(), dtype=np.int64)
    rng = np.random.default_rng(seed)
    out = np.empty(w, dtype=np.int64)
    j = 0
    for i in range(w):
        c = int((pt[i % len(pt)] + key[j]) % N)
        while i > 0 and c == int(out[i - 1]) and rng.random() < S:
            j += 1
            c = int((pt[i % len(pt)] + key[j]) % N)
        out[i] = c
        j += 1
    return key, out


def calibrate(ct, logp, logu, sims=4000):
    """Plant score and a boundary between it and the null's 99.9th percentile, per stage."""
    out = []
    for w in STAGES:
        cap = cap_for(w)
        key, pct = build_plant(w)
        plant = float(score_batch(pct, key[None, :w + cap], logp, logu, cap=2, max_drift=cap)[0]) / w
        rivals = np.array([np.random.RandomState(3_000_000 + t).randint(0, N, size=w + 320) for t in range(sims)],
                          dtype=np.int64)
        rs = score_batch(pct, rivals[:, :w + cap], logp, logu, cap=2, max_drift=cap) / w
        q = float(np.quantile(rs, 0.999))
        out.append({"w": w, "cap": cap, "plant": plant, "null_mean": float(rs.mean()), "null_q999": q,
                    "boundary": (plant + q) / 2.0, "plant_clears": bool(plant > (plant + q) / 2.0)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="mt-randint")
    ap.add_argument("--seeds", type=int, default=200000)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--batch", type=int, default=20000)
    args = ap.parse_args()

    runes, _ = cc.load()
    ct = np.asarray(runes, dtype=np.int64)
    logp, logu = rune_model()
    stages = calibrate(ct, logp, logu)
    if not all(s["plant_clears"] for s in stages):
        print("PLANT FAILS A STAGE:", stages)
        raise SystemExit(1)

    tested = 0
    alive_counts = [0] * len(stages)
    best = {"score": -np.inf, "seed": None}
    t0 = time.time()
    seeds = np.arange(args.start, args.start + args.seeds)
    for b in range(0, len(seeds), args.batch):
        chunk = seeds[b:b + args.batch]
        ks = make_streams(args.family, chunk, max(STAGES) + 320)
        idx = np.arange(len(chunk))
        for si, st in enumerate(stages):
            if idx.size == 0:
                break
            w, cap = st["w"], st["cap"]
            v = score_batch(ct[:w], ks[idx][:, :w + cap], logp, logu, cap=2, max_drift=cap) / w
            if si == 0:
                j = int(np.argmax(v))
                if float(v[j]) > best["score"]:
                    best = {"score": float(v[j]), "seed": int(chunk[idx[j]])}
            keep = v > st["boundary"]
            alive_counts[si] += int(keep.sum())
            idx = idx[keep]
        tested += len(chunk)
    elapsed = time.time() - t0
    rate = tested / elapsed if elapsed else 0.0

    result = {"family": args.family, "seeds_tested": tested, "start": args.start, "stages": stages,
              "alive_after_each_stage": alive_counts, "elapsed_s": round(elapsed, 2),
              "seeds_per_second": round(rate, 1), "fixed_screen_rate": 761,
              "speedup_vs_fixed": round(rate / 761.0, 2) if rate else None,
              "best_first_stage": best, "read_bar": READ_BAR,
              "projection_days_2_pow_32": round(2 ** 32 / rate / 86400, 2) if rate else None,
              "projection_days_2_pow_40": round(2 ** 40 / rate / 86400, 1) if rate else None,
              "note": "boundaries are the midpoint between the built plant's score and the null's 99.9th percentile, both measured on "
                      "this corpus with this decoder at each stage's own drift cap; a plant that failed any stage would abort the run"}
    json.dump(result, open(OUT, "w"), indent=1)
    print("stages: " + " | ".join("w%d cap%d plant %+.3f boundary %+.3f" % (s["w"], s["cap"], s["plant"], s["boundary"])
                                  for s in stages))
    print("%s: %d seeds in %.1f s = %.0f seeds/s (%.1fx the fixed screen); alive after each stage %s"
          % (args.family, tested, elapsed, rate, rate / 761.0, alive_counts))
    print("projection: 2^32 = %.2f days, 2^40 = %.0f days"
          % (result["projection_days_2_pow_32"] or -1, result["projection_days_2_pow_40"] or -1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
