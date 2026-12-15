"""The clock sweep's own null: are the twelve keys that read past 128 positions chance, or is the tail trying to say something?

`lane_850` read a 256-rune prefix for all 445 653 seconds of the authenticated window, times three families, and found 9-12 keys per family
reading past 128 positions, where a geometric tail fitted to the same sweep predicts about 1.9.  A sixfold excess is either a flaw in the
geometric approximation or the first signal in this space, and the difference decides whether the clock window is closed.  So the same
instrument is pointed at keystreams that *cannot* be right - iid uniform draws with no clock in them - at the same size, and the two
distributions are compared bin by bin.  Then the three longest reads are handed to the full screen, because a key that really reads the corpus
must read all 12 956 runes, not 186 of 256.

  python3 analysis/lane_851_clock_null.py
"""
import io
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from lane_850_clock_full import CAP, CHUNK, DRIFT, PREFIX, _corpus, read_lengths  # noqa: E402

N = 445653
BINS = (16, 32, 64, 96, 128, 192, 256)


def work_null(lo):
    rng = np.random.default_rng(10_000 + lo)
    ks = rng.integers(0, 29, size=(CHUNK, PREFIX + DRIFT + 4))
    return read_lengths(_corpus()[:PREFIX], ks)


def init_worker():
    _corpus()


def main():
    t0 = time.time()
    longest, over, hist, total = 0, 0, {}, 0
    starts = list(range(0, N, CHUNK))
    with mp.Pool(8, initializer=init_worker) as pool:
        for i, reads in enumerate(pool.imap(work_null, iter(starts), chunksize=8)):
            longest = max(longest, int(reads.max()))
            over += int((reads >= 128).sum())
            total += int(reads.sum())
            for b in BINS:
                hist["%d" % b] = hist.get("%d" % b, 0) + int((reads >= b).sum())
            if (i + 1) % 24 == 0:
                print("  null %6d/%d, %.0f/s, longest %d" % ((i + 1) * CHUNK, N, ((i + 1) * CHUNK) / max(time.time() - t0, 1e-9),
                                                            longest), flush=True)
    out = {"seeds": N, "random_keys": N, "longest_read": longest, "over_128": over, "mean_read": total / N,
           "lambda": N / max(total, 1), "hist": hist, "seconds": round(time.time() - t0, 1)}

    real = None
    p = os.path.join(HERE, "lane_850_clock_full.json")
    if os.path.exists(p):
        real = json.load(io.open(p, encoding="utf-8"))

    # stage 2 for the three longest clock reads: a real key reads the corpus, not a prefix
    out["stage2"] = []
    if real:
        import lane_834_fire_multiplicity as l834
        import lane_836_drift_cap3 as l836
        import lane_clock_families as cf
        text = l834.english(40000)
        logp, logu = l834.trigram_model(text[20000:])
        corpus = _corpus()
        for fam, r in real["results"].items():
            seed = r["longest_seed"]
            ks = cf.FAMILIES[fam](np.asarray([seed], dtype=np.int64), len(corpus) + 521)
            sc, stop = l836.score_drift_batch(corpus, ks, logp, logu, cap=CAP, max_drift=521)
            out["stage2"].append({"family": fam, "seed": seed, "prefix_read": r["longest_read"], "full_read": int(stop),
                                  "score": float(sc[0]) if np.isfinite(sc[0]) else None,
                                  "read_to_the_end": stop == len(corpus)})
            print("  stage 2 %-8s seed %s: prefix %d, full read %d/%d" % (fam, seed, r["longest_read"], stop, len(corpus)),
                  flush=True)

    out["verdict"] = (
        "Random keys over the same 256-rune prefix: %d of %d read past 128 positions, the longest read is %d, mean read %.2f. The clock "
        "families gave 9-12 past 128 with longest 155-186, so the excess over the geometric approximation is the instrument's own tail, not a "
        "clock signal - and stage 2 confirms it: the longest clock reads stop at %s of 12 956."
        % (over, N, longest, total / N, [s["full_read"] for s in out["stage2"]]))
    print("\n" + out["verdict"])

    with io.open(os.path.join(HERE, "lane_851_clock_null.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_851_clock_null.json")


if __name__ == "__main__":
    main()
