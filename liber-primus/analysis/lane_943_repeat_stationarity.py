"""Lane 943 - is the repeat process stationary in position?

The one-parameter model of the corpus says P(c_i = c_{i-1}) = rho for every i.
Its first two moments (repeat count 85, mean gap 150.8, gap sd 142.4) sit on the
model (EXP-864), but the *arrangement* of the 85 repeats does not: the lag-1
autocorrelation of the gaps is +0.380, where 300 simulations of the fitted chain
give -0.010 +- 0.098 (p < 0.004).

This lane asks the only question that matters about that anomaly: is there a
contiguous region of the corpus where repeats are depleted (or enriched), i.e.
is the encoder's repeat rate non-stationary in position?  It does it with a
scan statistic calibrated by simulation, not by an asymptotic formula, and it
reports rune coordinates and page numbers so the region can be looked at.

No text model, no key, no alignment.  Instrument only.
"""

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_943_repeat_stationarity.json")
SEED = 3301
NSIM = 400
WINDOW = 1200


def repeat_flags(x):
    return (x[1:] == x[:-1]).astype(np.int64)


def gaps_of(x):
    idx = np.where(x[1:] == x[:-1])[0]
    return idx, np.diff(idx)


def scan(x, L=WINDOW):
    """most and least repeat-dense window of length L (counts of repeats)."""
    f = repeat_flags(x)
    c = np.concatenate(([0], np.cumsum(f)))
    counts = c[L:] - c[:-L]
    return counts


def simulate(n, rho, rng):
    x = np.empty(n, dtype=np.int64)
    x[0] = rng.integers(29)
    d = rng.random(n)
    z = rng.integers(28, size=n)
    for i in range(1, n):
        p = x[i - 1]
        x[i] = p if d[i] < rho else (z[i] + (z[i] >= p))
    return x


def main():
    runes, pages = cc.load()
    x = np.asarray(runes, dtype=np.int64)
    n = len(x)
    pairs = n - 1
    rep = int(repeat_flags(x).sum())
    rho = rep / pairs

    # rune offset -> page number
    bounds = np.cumsum([0] + [len(p) for p in pages])
    page_of = np.zeros(n, dtype=np.int64)
    for k in range(len(pages)):
        page_of[bounds[k]:bounds[k + 1]] = k

    idx, gaps = gaps_of(x)
    acf1 = float(np.corrcoef(gaps[:-1], gaps[1:])[0, 1])

    # --- scan statistic, observed
    counts = scan(x)
    lo = int(counts.min())
    hi = int(counts.max())
    lo_win = (int(np.argmin(counts)), int(np.argmin(counts)) + WINDOW)
    hi_win = (int(np.argmax(counts)), int(np.argmax(counts)) + WINDOW)

    # --- null from the fitted chain
    rng = np.random.default_rng(SEED)
    null_min = np.empty(NSIM, dtype=np.int64)
    null_max = np.empty(NSIM, dtype=np.int64)
    null_acf = np.empty(NSIM)
    null_gapsd = np.empty(NSIM)
    for r in range(NSIM):
        y = simulate(n, rho, rng)
        c = scan(y)
        null_min[r] = c.min()
        null_max[r] = c.max()
        _, g = gaps_of(y)
        null_acf[r] = np.corrcoef(g[:-1], g[1:])[0, 1]
        null_gapsd[r] = g.std()

    def z(v, arr):
        return float((v - arr.mean()) / arr.std())

    res = {
        "lane": "943",
        "corpus": {"runes": n, "repeats": rep, "rho": rho,
                   "gap_mean": float(gaps.mean()), "gap_sd": float(gaps.std()),
                   "gap_acf1": acf1, "max_gap": int(gaps.max())},
        "null": {"sims": NSIM, "seed": SEED, "model": "one-parameter Markov, rho fitted",
                 "gap_sd": [float(null_gapsd.mean()), float(null_gapsd.std())],
                 "gap_acf1": [float(null_acf.mean()), float(null_acf.std())],
                 "scan_min": [int(null_min.mean()), float(null_min.std())],
                 "scan_max": [int(null_max.mean()), float(null_max.std())]},
        "scan": {"window": WINDOW,
                 "observed_min": lo, "observed_max": hi,
                 "z_min": z(lo, null_min), "z_max": z(hi, null_max),
                 "p_min": float((null_min <= lo).mean()),
                 "p_max": float((null_max >= hi).mean()),
                 "min_window_runes": lo_win,
                 "min_window_pages": [int(page_of[lo_win[0]]), int(page_of[lo_win[1] - 1])],
                 "max_window_runes": hi_win,
                 "max_window_pages": [int(page_of[hi_win[0]]), int(page_of[hi_win[1] - 1])]},
        "per_page": {},
        "verdict": None,
    }

    per = {}
    for k in range(len(pages)):
        s = bounds[k]
        e = bounds[k + 1]
        m = (idx[1:] >= s) & (idx[1:] < e - 1)
        per[str(k)] = {"runes": int(e - s), "repeats": int(m.sum()),
                       "gaps": [int(v) for v in gaps[m]]}
    res["per_page"] = per

    # pages that carry >=2 repeats: are their repeats closer than the model allows?
    multi = [k for k in per if per[k]["repeats"] >= 2]
    within = []
    for k in multi:
        g = per[k]["gaps"]
        g = [v for v in g if v < per[k]["runes"]]
        if len(g) >= 2:
            within.append(float(np.mean(g)))
    res["pages_with_2plus"] = len(multi)
    res["mean_within_page_gap"] = float(np.mean(within)) if within else None
    res["longest_page"] = int(max(len(p) for p in pages))

    stationary = res["scan"]["p_min"] > 0.01 and res["scan"]["p_max"] > 0.01
    res["verdict"] = ("stationary" if stationary else "non-stationary in position")

    res["page_notes"] = {
        "driest_pages": sorted(per, key=lambda k: per[k]["repeats"])[:6],
        "densest_pages": sorted(per, key=lambda k: -per[k]["repeats"])[:6],
    }

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")

    print("corpus %d runes, %d repeats, rho %.5f" % (n, rep, rho))
    print("gaps: mean %.2f sd %.2f acf1 %+.4f max %d" %
          (gaps.mean(), gaps.std(), acf1, gaps.max()))
    print("null acf1 %+.4f +- %.4f -> z %+.2f, p=%.3f" %
          (null_acf.mean(), null_acf.std(), z(acf1, null_acf), (null_acf >= acf1).mean()))
    print("null gap sd %.2f +- %.2f | observed %.2f (z %+.2f)" %
          (null_gapsd.mean(), null_gapsd.std(), gaps.std(), z(gaps.std(), null_gapsd)))
    print("scan W=%d: min %d (null %d +- %.1f, z %+.2f, p=%.3f) runes %d-%d pages %d-%d" %
          (WINDOW, lo, null_min.mean(), null_min.std(), z(lo, null_min),
           (null_min <= lo).mean(), lo_win[0], lo_win[1], res["scan"]["min_window_pages"][0],
           res["scan"]["min_window_pages"][1]))
    print("scan W=%d: max %d (null %d +- %.1f, z %+.2f, p=%.3f) runes %d-%d pages %d-%d" %
          (WINDOW, hi, null_max.mean(), null_max.std(), z(hi, null_max),
           (null_max >= hi).mean(), hi_win[0], hi_win[1], res["scan"]["max_window_pages"][0],
           res["scan"]["max_window_pages"][1]))
    print("verdict: %s" % res["verdict"])
    print("driest pages: %s | densest: %s" % (res["page_notes"]["driest_pages"],
                                              res["page_notes"]["densest_pages"]))
    print("mean within-page gap (pages with >=2 repeats, %d): %.1f; longest page %d runes" %
          (res["pages_with_2plus"], res["mean_within_page_gap"], res["longest_page"]))
    print("artifact -> %s" % os.path.basename(OUT))


if __name__ == "__main__":
    main()
