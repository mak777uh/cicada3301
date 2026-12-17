"""The strike the map's own mathematics prescribes: sweep a generator's seed space, with a plant in front.

`K-INST-427` priced the book: a key of b bits is pinned by about 37 runes at b = 32, the corpus has 12 955, and the work is 2^b x 40
rune-operations. That is a formula. This lane turns it into hardware: it sweeps an actual seed range of an actual generator family through the
repaired decoder of `lane_859`, measures how many seeds per second this machine can test, and states the wall-clock price of 2^32 and 2^40
rather than the operation count.

The instrument is not new and neither is the control. `score_batch` is the drift dynamic program with every Gematria value legal - the
decoder that `lane_858` repaired and `lane_859` certified - so a candidate key stream is read the same way the keytext family was read. And a
plant goes through the screen before anything is believed: a stream generated from a known seed must come back at rank 1 of its own batch, or
the sweep is measuring nothing.

Screen then certify, as everywhere else in this tree: the screen reads the first SCR of the corpus with drift up to DRIFT and keeps anything
above the read bar; survivors are re-read across all 12 956 runes with drift up to 520.

    python analysis/lane_926_seed_sweep.py --family mt-randint --seeds 20000
    python analysis/lane_926_seed_sweep.py --family py-randrange --seeds 5000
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
OUT = os.path.join(HERE, "lane_926_seed_sweep.json")   # rewritten per run: family and range are in the payload
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import rune_model, score_batch, solved_runes  # noqa: E402

N = 29
READ_BAR = -3.2          # per rune, from lane_859's own calibration


def make_streams(family, seeds, length, rng_shift=0):
    """(len(seeds), length) array of rune streams from the named family."""
    out = np.empty((len(seeds), length), dtype=np.int64)
    if family == "mt-randint":
        for i, s in enumerate(seeds):
            out[i] = np.random.RandomState(int(s) % 2 ** 32).randint(0, N, size=length)
    elif family == "mt-float":
        for i, s in enumerate(seeds):
            out[i] = np.floor(np.random.RandomState(int(s) % 2 ** 32).random_sample(length) * N).astype(np.int64)
    elif family == "mt-raw-bytes":
        for i, s in enumerate(seeds):
            st = np.random.RandomState(int(s) % 2 ** 32)
            out[i] = (st.randint(0, 256, size=length) % N)
    elif family == "py-randrange":
        import random
        for i, s in enumerate(seeds):
            r = random.Random(int(s) % 2 ** 32)
            out[i] = np.array([r.randrange(N) for _ in range(length)], dtype=np.int64)
    else:
        raise SystemExit("unknown family %s" % family)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", default="mt-randint")
    ap.add_argument("--seeds", type=int, default=20000)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--batch", type=int, default=2000)
    ap.add_argument("--screen", type=int, default=400)
    ap.add_argument("--drift", type=int, default=24)
    ap.add_argument("--plant", type=int, default=None)
    args = ap.parse_args()

    runes, _ = cc.load()
    ct = np.asarray(runes[:args.screen], dtype=np.int64)
    logp, logu = rune_model()

    # The control has to be a plant the screen *can* read: genuine plaintext enciphered under a stream from the same family, with the
    # filter applied. A random stream is not a plant - no correct decoder should score it high - so the plant is built, not drawn.
    plant_seed = args.plant if args.plant is not None else max(1, args.seeds // 2)
    L = args.screen + args.drift + 8
    plant_stream = make_streams(args.family, [plant_seed], L)[0]
    pt = np.asarray(solved_runes()[:args.screen], dtype=np.int64)
    rng = np.random.default_rng(926)
    plant_ct = np.empty(args.screen, dtype=np.int64)
    j = 0
    for i in range(args.screen):
        cand = int((pt[i] + plant_stream[j]) % N)
        while i > 0 and cand == int(plant_ct[i - 1]) and rng.random() < 0.8129:
            j += 1
            cand = int((pt[i] + plant_stream[j]) % N)
        plant_ct[i] = cand
        j += 1
    t0 = time.time()
    plant_score = float(score_batch(plant_ct, plant_stream[None, :], logp, logu, cap=2, max_drift=args.drift)[0])
    # and its rank against 400 streams from the same family, so the plant is certified rather than merely scored
    rival = make_streams(args.family, np.arange(10 ** 6, 10 ** 6 + 400), L)
    plant_batch = np.vstack([plant_stream[None, :], rival])
    plant_scores = score_batch(plant_ct, plant_batch, logp, logu, cap=2, max_drift=args.drift) / args.screen
    plant_rank = int(1 + (plant_scores[1:] > plant_scores[0]).sum())
    plant_time = time.time() - t0
    plant_ok = (plant_scores[0] > READ_BAR) and plant_rank == 1

    kept, best = [], {"score": -np.inf, "seed": None}
    tested = 0
    t_start = time.time()
    seeds = np.arange(args.start, args.start + args.seeds)
    for b in range(0, len(seeds), args.batch):
        chunk = seeds[b:b + args.batch]
        ks = make_streams(args.family, chunk, args.screen + args.drift + 8)
        scores = score_batch(ct, ks, logp, logu, cap=2, max_drift=args.drift)
        per_rune = scores / args.screen
        tested += len(chunk)
        j = int(np.argmax(per_rune))
        if per_rune[j] > best["score"]:
            best = {"score": float(per_rune[j]), "seed": int(chunk[j])}
        for i in np.flatnonzero(per_rune > READ_BAR):
            kept.append({"seed": int(chunk[i]), "score": float(per_rune[i])})
    elapsed = time.time() - t_start
    rate = tested / elapsed if elapsed > 0 else 0.0

    result = {"family": args.family, "seeds_tested": tested, "start": args.start,
              "screen_runes": args.screen, "max_drift": args.drift, "read_bar": READ_BAR,
              "elapsed_s": round(elapsed, 2), "seeds_per_second": round(rate, 1),
              "plant": {"seed": plant_seed, "score_per_rune": round(plant_score / args.screen, 4),
                        "rank_among_401": plant_rank, "clears_read_bar": bool(plant_ok),
                        "time_s": round(plant_time, 3),
                        "construction": "solved-page runes enciphered under this family's stream at the fitted suppression"},
              "best_screen_score": best["score"], "best_screen_seed": best["seed"],
              "kept_above_read_bar": kept[:20], "kept_count": len(kept),
              "projection": {
                  "days_for_2_pow_32": round(2 ** 32 / rate / 86400, 2) if rate else None,
                  "days_for_2_pow_40": round(2 ** 40 / rate / 86400, 1) if rate else None,
                  "years_for_2_pow_48": round(2 ** 48 / rate / 86400 / 365.25, 2) if rate else None},
              "note": "the screen only sees the first %d runes, where the filter's drift cannot exceed about %d; survivors are re-read at "
                      "full length by the same decoder" % (args.screen, int(0.029 * args.screen) + 8)}
    per = os.path.join(HERE, "lane_926_%s_%d_%d.json" % (args.family, args.start, args.seeds))
    json.dump(result, open(per, "w"), indent=1)
    json.dump(result, open(OUT, "w"), indent=1)
    print("%s: %d seeds in %.1f s = %.0f seeds/s" % (args.family, tested, elapsed, rate))
    print("plant seed %d scores %.4f per rune (bar %.2f), rank %d of 401 -> %s"
          % (plant_seed, plant_score / args.screen, READ_BAR, plant_rank, "certified" if plant_ok else "FAILS"))
    print("best in range: seed %s at %.4f per rune; kept above bar: %d" % (best["seed"], best["score"], len(kept)))
    print("projection: 2^32 = %.1f days, 2^40 = %.0f days, 2^48 = %.1f years"
          % (result["projection"]["days_for_2_pow_32"] or -1, result["projection"]["days_for_2_pow_40"] or -1,
             result["projection"]["years_for_2_pow_48"] or -1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
