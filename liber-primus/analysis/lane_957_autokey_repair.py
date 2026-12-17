"""Lane 957 - can this ledger see autokey composed with the repair rule? A power measurement.

`K-STAT-58` excludes autokey by enumeration and `K-STAT-64` admits the gap: the
screens have *no measured power* against autokey composed with the repair rule,
because that composition has never been planted. A class that has not been
planted cannot be excluded, only hoped about.

This lane plants it. The plaintext is an order-2 Markov sample trained on the
runes of known English in this book - the solved pages plus the front matter's
plain stretches (lanes 952) - which is the same plant family the map uses
elsewhere. Six autokey variants are encoded (key = earlier plaintext at lag 1, 2
or 3, both signs), each followed by the repair rule that keeps length and pulls
the adjacent-repeat rate down to the corpus's own 86 in 12 955:

    c_i = p_i + p_{i-d}        then       if c_i == c_{i-1}: replace c_i with a
                                          fresh symbol, keeping the doublet with
                                          probability q chosen so the rate matches

Two questions come out of it, and both matter more than the number of negatives
in the ledger:

1. **Detectability.** Does such a plant still look different from the corpus on
   the statistics the corpus satisfies - the step distribution, the doublet rate,
   the flat monogram? If it does, the corpus excludes the class. If it does not,
   the class is invisible to this tree and must be recorded open rather than
   excluded.
2. **Decoder power.** For a decoder that knows the construction there are only 29
   candidates - guess the first key rune and the rest follows. Does the true
   candidate win? If it does not, no screen in this ledger could have found such
   a page even if it were there.

    python analysis/lane_957_autokey_repair.py
"""

import json
import os
import sys

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc
import lane_934_word_anchored_decode as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_957_autokey_repair.json")
N = 29
SEED = 20260101
TARGET_DOUBLET = 86 / 12955      # the corpus's own rate


def known_english():
    """The runes of known English in this book: the solved pages plus the front matter's plain stretch."""
    import tempfile
    solved = np.asarray(L.solved_runes(), dtype=np.int64)
    master_txt = open(os.path.join(tempfile.gettempdir(), "lp_master_15933.txt"), encoding="utf-8").read()
    m = np.array([cc.IDX[c] for c in master_txt if c in cc.IDX], dtype=np.int64)
    return np.concatenate([solved, m[1600:2400]])


def markov_sample(seed_runes, n, rng, order=2):
    counts = {}
    for i in range(len(seed_runes) - order):
        key = tuple(seed_runes[i:i + order])
        counts.setdefault(key, np.zeros(N))
        counts[key][seed_runes[i + order]] += 1
    keys = list(counts)
    probs = {k: (v + 0.5) / (v + 0.5).sum() for k, v in counts.items()}
    start = seed_runes[rng.integers(0, len(seed_runes) - order)]
    out = np.empty(n, dtype=np.int64)
    ctx = [start, seed_runes[order]]
    for i in range(n):
        key = (ctx[-2], ctx[-1])
        p = probs.get(key, np.full(N, 1.0 / N))
        v = int(rng.choice(N, p=p))
        out[i] = v
        ctx.append(v)
    return out


def repair(c, q, rng):
    """keep length, and pull the adjacent-repeat rate down to the corpus's own"""
    out = c.copy()
    for i in range(1, len(out)):
        if out[i] == out[i - 1] and rng.random() > q:
            v = int(rng.integers(0, N - 1))
            out[i] = v + (v >= out[i - 1])
    return out


def stats(a):
    counts = np.bincount(a, minlength=N)
    n = len(a)
    monogram = float(((counts - n / N) ** 2 / (n / N)).sum())
    steps = np.diff(a) % N
    scounts = np.bincount(steps, minlength=N)
    step_chi2 = float(((scounts - len(steps) / N) ** 2 / (len(steps) / N)).sum())
    dbl = float((a[1:] == a[:-1]).mean())
    ioc = float((counts * (counts - 1)).sum() / (n * (n - 1))) * N
    return {"monogram_chi2": round(monogram, 1), "step_chi2": round(step_chi2, 1),
            "doublet_rate": round(dbl, 5), "ioc_x29": round(ioc, 4)}


def autokey_decode(c, d, sign):
    """29 candidates: guess the first d key runes from the plaintext's own start."""
    best = []
    for guess in range(N):
        p = np.empty(len(c), dtype=np.int64)
        p[:d] = guess
        for i in range(d, len(c)):
            p[i] = (c[i] - sign * p[i - d]) % N
        best.append((L.score(p, L.unigram()), guess, p))
    best.sort(key=lambda t: -t[0])
    return best


def main():
    rng = np.random.default_rng(SEED)
    eng = known_english()
    print("known English in the book: %d runes (solved pages + front matter plain stretch)" % len(eng))
    plant = markov_sample(eng, 12956, rng)
    print("plant plaintext: %d runes, score %.3f" % (len(plant), L.score(plant, L.unigram())))

    runes, _ = cc.load()
    corpus = np.asarray(runes, dtype=np.int64)
    base = stats(corpus)
    print("\ncorpus: monogram chi2 %.1f, step chi2 %.1f, doublets %.5f, IoCx29 %.4f" % (
        base["monogram_chi2"], base["step_chi2"], base["doublet_rate"], base["ioc_x29"]))

    # the repair probability that puts a random keystream at the corpus's doublet rate
    q = TARGET_DOUBLET * N
    rows = []
    for d in (1, 2, 3):
        for sign in (1, -1):
            key = np.concatenate([np.zeros(d, dtype=np.int64), plant[:-d]])
            c = (plant + sign * key) % N
            cr = repair(c, q, rng)
            st = stats(cr)
            dec = autokey_decode(cr, d, sign)
            true_rank = None
            top_score = dec[0][0]
            # the true start of the plaintext is plant[:d]; find the candidate matching it
            for rank, (s, guess, p) in enumerate(dec):
                if np.array_equal(p[:d], plant[:d]):
                    true_rank = rank
                    break
            agree = None
            if true_rank is not None:
                agree = float((dec[true_rank][2] == plant).mean())
            rows.append({"lag": d, "sign": sign, "stats": st,
                         "decode_best": round(top_score, 3),
                         "decode_true_rank": true_rank,
                         "decode_true_agreement": round(agree, 3) if agree is not None else None})
            print("  autokey lag %d sign %+d + repair: step chi2 %6.1f, doublets %.5f, monogram %5.1f | "
                  "decode best %.3f, true candidate rank %s, agreement %s" % (
                      d, sign, st["step_chi2"], st["doublet_rate"], st["monogram_chi2"],
                      top_score, true_rank, ("%.3f" % agree) if agree is not None else "-"))

    # how far the plants are from the corpus, in the statistics the corpus satisfies
    print("\nis the class visible? (corpus: step chi2 %.1f, doublets %.5f, monogram %.1f)" % (
        base["step_chi2"], base["doublet_rate"], base["monogram_chi2"]))
    for r in rows:
        dstep = abs(r["stats"]["step_chi2"] - base["step_chi2"])
        rows_visible = dstep > 3 * np.sqrt(2 * N)
        r["visible_on_step_profile"] = bool(rows_visible)
    visible = sum(1 for r in rows if r["visible_on_step_profile"])
    print("  plants distinguishable from the corpus on the step profile: %d of %d" % (visible, len(rows)))
    print("  decoder recovers the true plaintext in %d of %d plants" % (
        sum(1 for r in rows if r["decode_true_rank"] == 0), len(rows)))

    # how far the *family* sits from the corpus: 60 plants per variant, both signs at lags 1 and 2
    print("family envelopes over 60 plants per variant (corpus: monogram %.1f, step %.1f):" % (
        base["monogram_chi2"], base["step_chi2"]))
    fam = []
    for d, sign in ((1, 1), (1, -1), (2, 1), (2, -1), (3, 1), (4, 1)):
        vals, steps_ = [], []
        for _ in range(60):
            pl = markov_sample(eng, 12956, rng)
            key = np.concatenate([np.zeros(d, dtype=np.int64), pl[:-d]])
            cr = repair((pl + sign * key) % N, q, rng)
            st = stats(cr)
            vals.append(st["monogram_chi2"])
            steps_.append(st["step_chi2"])
        vals = np.asarray(vals)
        steps_ = np.asarray(steps_)
        z_mono = float((base["monogram_chi2"] - vals.mean()) / vals.std())
        z_step = float((base["step_chi2"] - steps_.mean()) / steps_.std())
        fam.append({"lag": d, "sign": sign, "monogram_mean": round(float(vals.mean()), 1),
                    "monogram_sd": round(float(vals.std()), 1), "z_monogram": round(z_mono, 2),
                    "step_mean": round(float(steps_.mean()), 1), "step_sd": round(float(steps_.std()), 1),
                    "z_step": round(z_step, 2)})
        print("   lag %d sign %+d: monogram %.1f +- %.1f (corpus %+.1f sigma), step %.1f +- %.1f (%+.1f sigma)" % (
            d, sign, vals.mean(), vals.std(), z_mono, steps_.mean(), steps_.std(), z_step))

    res = {"lane": "957", "families": fam,
           "plant_runes": int(len(plant)), "repair_q": round(float(q), 4),
           "corpus": base, "plants": rows, "visible_on_step_profile": int(visible)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
