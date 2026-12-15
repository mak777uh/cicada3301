"""What kind of second effect orders the doublets? A modulated suppression has a signature, and the corpus can confirm or refute it.

The last lane left the deficit as a one-statistic fit: the soft filter at supp 0.827 reproduces the corpus's doublet rate (z = +0.37) but its
gaps are serially independent (ac1 -0.01) where the corpus's are clustered (+0.384, 2.6-4.1 sigma). Something orders the doublets along the
book, and the cheapest thing that could is a suppression strength that itself varies by section - the same construction, with the one
parameter this project has always treated as global allowed to drift.

That hypothesis is testable rather than merely compatible, because a slowly varying rate leaves a second signature: the number of doublets
per window becomes over-dispersed relative to a constant rate. So the lane does the plant first. It generates streams in which supp varies
block to block with known spread (sigma 0.05 to 0.30 over 8, 16 and 32 blocks), measures the same two statistics the corpus offers - gap
autocorrelation and the index of dispersion over 32 windows - and asks which, if any, modulation reproduces the corpus's ac1. The
configurations with sigma > 0 are the plant: if ac1 does not rise with sigma, the detector has no power and the corpus's +0.384 is not
evidence of anything. Then, for the modulation that does reproduce ac1, the predicted dispersion is compared with the corpus's observed
dispersion - which is a prediction the fit was not allowed to see, and therefore a real test rather than a curve through one point.

A second, independent probe rides along because it costs the same data: are doublet positions uniform modulo a period? A key whose period L
forces repeats at fixed offsets from the plaintext's own repeats would put doublets at preferred residues; a filter with memory would not. The
statistic is the maximum chi-square over periods 2 to 40, compared with the same maximum under homogeneous streams so the search over 39
periods cannot manufacture a hit.

    python3 analysis/lane_770_doublet_regimes.py
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
import lp.gematria as gp  # noqa: E402
import lib_numchannel as nc  # noqa: E402

N = gp.N
LENGTH = 12956
SUPP0 = 0.827
SIGMAS = (0.0, 0.05, 0.10, 0.20, 0.30)
BLOCKS = (8, 16, 32)
REPS = 80
WINDOWS = 32
PERIODS = range(2, 41)
KJV = os.path.join(ROOT, "data", "kjv.txt")


def kjv_plain(target=LENGTH):
    out = []
    with open(KJV, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            for word in line.upper().split():
                word = "".join(ch for ch in word if "A" <= ch <= "Z")
                if word:
                    out.extend(gp.keyword_to_indices(word))
                if len(out) >= target:
                    return out[:target]
    return out


def soft_filter(plain, key, supp_of, rng):
    """the rig's rule, with the suppression strength read per position through supp_of(i)"""
    L = len(key)
    j = 0
    out = []
    prev = None
    for i, p in enumerate(plain):
        supp = supp_of(i)
        while True:
            c = (p + key[j % L]) % N
            if c == prev and rng.random() < supp:
                j += 1
                continue
            break
        out.append(c)
        prev = c
        j += 1
    return out


def doublet_positions(seq):
    return [i for i in range(1, len(seq)) if seq[i] == seq[i - 1]]


def ac1(xs):
    if len(xs) < 3:
        return 0.0
    m = statistics.mean(xs)
    v = statistics.pvariance(xs)
    if v == 0:
        return 0.0
    return sum((xs[i] - m) * (xs[i + 1] - m) for i in range(len(xs) - 1)) / ((len(xs) - 1) * v)


def dispersion(seq, pos, windows=WINDOWS):
    """index of dispersion of the per-window doublet count - 1.0 for a constant rate"""
    step = len(seq) / float(windows)
    counts = [0] * windows
    for p in pos:
        w = min(windows - 1, int(p / step))
        counts[w] += 1
    m = statistics.mean(counts)
    if m == 0:
        return 0.0
    return statistics.pvariance(counts) / m


def mod_chi2(pos, period, length):
    """chi-square of doublet positions modulo a period, against uniformity"""
    if not pos:
        return 0.0
    counts = [0] * period
    for p in pos:
        counts[p % period] += 1
    expected = len(pos) / float(period)
    return sum((c - expected) ** 2 / expected for c in counts)


def max_mod_chi2(pos, length):
    return max(mod_chi2(pos, p, length) for p in PERIODS), max(PERIODS, key=lambda p: mod_chi2(pos, p, length))


def stats_of(seq):
    pos = doublet_positions(seq)
    gaps = [pos[i] - pos[i - 1] for i in range(1, len(pos))]
    runes = {}
    for p in pos:
        runes[seq[p]] = runes.get(seq[p], 0) + 1
    mx, mx_p = max_mod_chi2(pos, len(seq))
    return {"doublets": len(pos), "rate": len(pos) / float(len(seq) - 1),
            "ac1": ac1(gaps) if gaps else 0.0,
            "dispersion": dispersion(seq, pos),
            "top_rune_share": max(runes.values()) / len(pos) if pos else 0.0,
            "max_mod_chi2": mx, "max_mod_period": mx_p}


def band(values):
    return statistics.mean(values), (statistics.pstdev(values) if len(values) > 1 else 0.0)


def main():
    corpus = nc.unsolved()
    c = stats_of(corpus)
    print("corpus: %d doublets, rate %.5f, ac1 %+.3f, dispersion@%d %.2f, top rune %.3f, max mod-chi2 %.1f at p=%d"
          % (c["doublets"], c["rate"], c["ac1"], WINDOWS, c["dispersion"], c["top_rune_share"],
             c["max_mod_chi2"], c["max_mod_period"]))
    plain = kjv_plain()
    out = {"corpus": c, "supp0": SUPP0, "sigmas": list(SIGMAS), "blocks": list(BLOCKS), "reps": REPS,
           "windows": WINDOWS, "periods": [min(PERIODS), max(PERIODS)], "cells": [], "verdict": ""}

    print("\n%-7s %-6s %7s %8s %9s %9s %8s" % ("sigma", "blocks", "rate", "ac1", "disp", "maxchi2", "p"))
    for sigma in SIGMAS:
        for blocks in BLOCKS:
            vals = {k: [] for k in ("rate", "ac1", "dispersion", "max_mod_chi2", "top_rune_share")}
            for r in range(REPS):
                rng = random.Random(70_000 + 1_000 * int(sigma * 100) + 10 * blocks + r)
                key = [rng.randrange(N) for _ in range(8)]
                # logit-free modulation: supp drifts block to block around SUPP0 with the requested spread, clipped to the unit interval
                draws = [rng.gauss(SUPP0, sigma) if sigma > 0 else SUPP0 for _ in range(blocks)]
                step = len(plain) / float(blocks)

                def supp_of(i, draws=draws, step=step, blocks=blocks):
                    b = min(blocks - 1, int(i / step))
                    return min(1.0, max(0.0, draws[b]))

                s = stats_of(soft_filter(plain, key, supp_of, rng))
                for k in vals:
                    vals[k].append(s[k])
            cell = {"sigma": sigma, "blocks": blocks}
            for k in vals:
                m, sd = band(vals[k])
                cell[k], cell[k + "_sd"] = m, sd
                cell[k + "_z"] = (c[k] - m) / sd if sd else 0.0
            out["cells"].append(cell)
            print("%-7.2f %-6d %7.5f %+8.3f %9.2f %9.1f %8d"
                  % (sigma, blocks, cell["rate"], cell["ac1"], cell["dispersion"], cell["max_mod_chi2"],
                     int(cell.get("max_mod_period", 0))))
    out["ac1_band_homogeneous"] = band([x["ac1"] for x in out["cells"] if x["sigma"] == 0.0])

    # Which modulation, if any, reproduces the corpus's ac1? The answer must be read together with the dispersion it predicts, because that
    # prediction was not fitted.
    target = c["ac1"]
    ranked = sorted(out["cells"], key=lambda x: abs(x["ac1"] - target))
    best = ranked[0]
    out["closest_ac1_cell"] = {k: best[k] for k in ("sigma", "blocks", "ac1", "ac1_sd", "ac1_z", "dispersion",
                                                    "dispersion_sd", "dispersion_z", "rate", "rate_z")}
    print("\nclosest ac1 cell: sigma %.2f over %d blocks -> ac1 %+.3f (corpus %+.3f, z %+.2f), and it predicts dispersion "
          "%.2f against the corpus's %.2f (z %+.2f)"
          % (best["sigma"], best["blocks"], best["ac1"], target, best["ac1_z"], best["dispersion"],
             c["dispersion"], best["dispersion_z"]))

    # Power statement: the plant is sigma > 0, so ac1 rising with sigma is the detector working, and its failure to rise would have been the
    # finding. Both directions are reported.
    hom = [x for x in out["cells"] if x["sigma"] == 0.0]
    top = [x for x in out["cells"] if x["sigma"] == max(SIGMAS)]
    out["power"] = {"homogeneous_ac1": band([x["ac1"] for x in hom]),
                    "max_sigma_ac1": band([x["ac1"] for x in top])}

    disp_z = (c["dispersion"] - best["dispersion"]) / (best["dispersion_sd"] or 1e-12)
    if abs(best["ac1_z"]) <= 2 and abs(disp_z) <= 2:
        out["verdict"] = (
            "a modulated suppression reproduces the corpus on both statistics at once: supp drifting with sigma %.2f over %d blocks gives "
            "gap ac1 %+.3f (corpus %+.3f, z %+.2f) and, as an unfitted prediction, per-window dispersion %.2f against the corpus's %.2f "
            "(z %+.2f). The anti-repeat filter is therefore not refuted - it is the same construction with its strength allowed to vary, and "
            "the doublet regime boundaries become measurable structure." % (best["sigma"], best["blocks"], best["ac1"], target, best["ac1_z"],
                                                                          best["dispersion"], c["dispersion"], disp_z))
    elif abs(best["ac1_z"]) > 2:
        out["verdict"] = (
            "no modulation reproduces the corpus's gap ac1: the closest cell (sigma %.2f over %d blocks) reaches %+.3f against %+.3f, "
            "z %+.2f. Block-to-block variation of the suppression strength does not order the gaps at this scale, so the clustering has a "
            "different source and the modulated-filter branch is excluded as a full explanation." % (best["sigma"], best["blocks"],
                                                                                                     best["ac1"], target, best["ac1_z"]))
    else:
        out["verdict"] = (
            "a modulation reproduces the corpus's ac1 (sigma %.2f over %d blocks, z %+.2f) but its unfitted dispersion prediction fails "
            "(%.2f against the corpus's %.2f, z %+.2f): the clustering is real and the rate is not over-dispersed at the scale that "
            "clustering implies, so the modulation is not blockwise in suppression." % (best["sigma"], best["blocks"], best["ac1_z"],
                                                                                      best["dispersion"], c["dispersion"], disp_z))

    out["mod_period_test"] = {
        "corpus_max_mod_chi2": c["max_mod_chi2"], "corpus_best_period": c["max_mod_period"],
        "null_max_mod_chi2": band([x["max_mod_chi2"] for x in out["cells"]]),
        "note": "maximum chi-square over periods %d-%d, so the null is the maximum and not a single-period test"
                % (min(PERIODS), max(PERIODS))}
    print("mod-period test: corpus max chi2 %.1f (p=%d), null %.1f +- %.1f"
          % (c["max_mod_chi2"], c["max_mod_period"], out["mod_period_test"]["null_max_mod_chi2"][0],
             out["mod_period_test"]["null_max_mod_chi2"][1]))

    json.dump(out, open(os.path.join(HERE, "lane_770_doublet_regimes.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_770_doublet_regimes.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
