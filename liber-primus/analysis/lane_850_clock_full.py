"""P4-CLOCK, the symbol reading, swept whole: how far does each of the 1 336 959 clock keys read?

The plan's top row has never been read end to end, and the earlier price (3.25 h serial) assumed the only usable statistic was a full decode per
key.  It is not.  The screen carries a hard constraint that costs nothing to check: **every printed rune must decode into the 26-letter
alphabet**, at every position, allowing at most `cap` repairs per position and a bounded drift.  A wrong key meets that constraint at
(26/29)^L of its positions, so it dies fast - and the whole space can be measured by *how far each key reads* rather than by what it scores.

That makes the sweep cheap enough to be exact.  For a random keystream the read length is geometric with about 0.103 failure per position, so
over 1 336 959 keys the longest read expected by chance is around 140 positions; a right key reads all 12 956.  This lane therefore reads a
256-rune prefix for every second in the authenticated window, records the longest read and the count above a stated bar, and hands any
survivor to the full screen - with plants proving that a correct key reads the prefix and the corpus.

  python3 analysis/lane_850_clock_full.py [--workers 8] [--limit N]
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
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

STAMP_LO, STAMP_HI = 1356827461, 1357273113
FAMILIES = ("mt", "drand48", "sha256")
PREFIX = 256
CAP = 3
DRIFT = 64
CHUNK = 512
BAR = 128

_G = {}


def _corpus():
    import corpus_canonical as cc
    if "corpus" not in _G:
        runes, _ = cc.load()
        _G["corpus"] = np.asarray(runes, dtype=np.int64)
    return _G["corpus"]


def read_lengths(ct, ks, cap=CAP, drift=DRIFT):
    """Per key: how many positions it reads before some position cannot decode into a letter under any legal repair."""
    K = ks.shape[0]
    L = len(ct)
    D = drift
    arr = np.asarray(ct, dtype=np.int64)
    state = np.zeros((K, D + 1), dtype=bool)
    for off in range(D + 1):
        p = (arr[0] - ks[:, off]) % 29
        state[:, off] = off == 0            # a read starts aligned: no repair can precede the first rune
        state[:, off] &= p < 26
    alive = state.any(axis=1)
    dead_at = np.where(alive, L, 0)
    for i in range(1, L):
        new = np.zeros((K, D + 1), dtype=bool)
        for k in range(cap + 1):
            if k:
                src = np.zeros((K, D + 1), dtype=bool)
                src[:, k:] = state[:, :D + 1 - k]
            else:
                src = state
            p = (arr[i] - ks[:, i + np.arange(D + 1)]) % 29
            ok = src & (p < 26)
            if k:
                # the repaired positions must have printed the previous rune: c_(i-1) == p + k_(i+off-m) for m = 1..k
                for m in range(1, k + 1):
                    idx = i + np.arange(D + 1) - m
                    ok &= ((p + ks[:, np.clip(idx, 0, None)]) % 29 == arr[i - 1]) | ~src
            new |= ok
        still = new.any(axis=1)
        newly = alive & ~still
        dead_at[newly] = i
        state = new
        alive = still
        if not alive.any():
            break
    return dead_at


def work(seeds):
    import lane_clock_families as cf
    corpus = _corpus()[:PREFIX]
    ks = cf.FAMILIES[_G["fam"]](np.asarray(seeds, dtype=np.int64), PREFIX + DRIFT + 4)
    return read_lengths(corpus, ks)


def init_worker(fam):
    _G["fam"] = fam
    _corpus()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    import multiprocessing as mp
    import lane_834_fire_multiplicity as l834
    import lane_836_drift_cap3 as l836
    import lane_clock_families as cf
    from lane_841_keytext_clean import l836_k816_encode

    corpus = _corpus()
    seeds = np.arange(STAMP_LO, STAMP_HI + 1, dtype=np.int64)
    if args.limit:
        seeds = seeds[:args.limit]
    print("window %d..%d = %d seconds | prefix %d, cap %d, drift %d, bar %d | %d workers"
          % (STAMP_LO, STAMP_HI, len(seeds), PREFIX, CAP, DRIFT, BAR, args.workers), flush=True)

    out = {"window": [STAMP_LO, STAMP_HI], "seeds": int(len(seeds)), "prefix": PREFIX, "cap": CAP, "drift": DRIFT,
           "bar": BAR, "limit": args.limit, "note_longest_read_formula": "expected longest read is ln(keys)/lambda, with lambda measured from the sweep itself",
           "results": {}, "plants": {}, "survivors": []}

    rng = np.random.default_rng(23)
    plain = None
    for fam in FAMILIES:
        t0 = time.time()
        if plain is None:
            plain = l834.english(len(corpus))
            text = l834.english(40000)
            logp, logu = l834.trigram_model(text[20000:])

        plant_seed = int(rng.integers(STAMP_LO, STAMP_LO + 500))
        ks_plant = cf.FAMILIES[fam](np.asarray([plant_seed], dtype=np.int64), len(corpus) + 521)
        ct, fires = l836_k816_encode(plain, list(ks_plant[0]), seed=9700, supp=0.807)
        ct = np.asarray(ct, dtype=np.int64)
        pread = int(read_lengths(ct[:PREFIX], ks_plant[:, :PREFIX + DRIFT + 4])[0])
        sc, stop = l836.score_drift_batch(ct, ks_plant, logp, logu, cap=CAP, max_drift=521)
        out["plants"][fam] = {"seed": plant_seed, "fires": fires, "prefix_read": pread,
                              "full_read": int(stop), "read_to_the_end": stop == len(corpus)}
        print("  plant %-8s seed %d: fires %d, reads prefix %d/%d, full %d/%d"
              % (fam, plant_seed, fires, pread, PREFIX, stop, len(corpus)), flush=True)

        chunks = [seeds[i:i + CHUNK] for i in range(0, len(seeds), CHUNK)]
        longest, longest_seed, over_bar = 0, None, 0
        total_read = 0
        hist = {}
        with mp.Pool(args.workers, initializer=init_worker, initargs=(fam,)) as pool:
            for i, reads in enumerate(pool.imap(work, iter(chunks), chunksize=8)):
                m = int(reads.max())
                if m > longest:
                    longest = m
                    longest_seed = int(chunks[i][int(np.argmax(reads))])
                over_bar += int((reads >= BAR).sum())
                total_read += int(reads.sum())
                for k in (16, 32, 64, 96, 128, 192, 256):
                    hist["%d" % k] = hist.get("%d" % k, 0) + int((reads >= k).sum())
                if (i + 1) % 128 == 0:
                    print("   %s %7d/%d seeds, %.0f/s, longest read %d"
                          % (fam, (i + 1) * CHUNK, len(seeds), ((i + 1) * CHUNK) / max(time.time() - t0, 1e-9),
                             longest), flush=True)
        lam = len(seeds) / max(total_read, 1)
        out["results"][fam] = {"longest_read": longest, "longest_seed": longest_seed, "over_bar": over_bar,
                               "mean_read": total_read / max(len(seeds), 1), "lambda": lam,
                               "expected_longest_read": float(np.log(len(seeds)) / lam) if lam > 0 else None,
                               "expected_over_bar": float(len(seeds) * np.exp(-lam * BAR)),
                               "hist": hist, "seconds": round(time.time() - t0, 1)}
        print("  %s done %.1f s: longest read %d at seed %s, %d keys over %d"
              % (fam, time.time() - t0, longest, longest_seed, over_bar, BAR), flush=True)

    with io.open(os.path.join(HERE, "lane_850_clock_full.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_850_clock_full.json")


if __name__ == "__main__":
    main()
