"""Lane 889 - what shape of arrangement produces a gap autocorrelation of 0.380? A calibration, not a mechanism.

`lane_888` closed two doors by measuring its own blindness: the piecewise-rate test has power 0.085 against a sixteen-session modulation at 1.8x contrast, and
such a modulation does not even raise the gap autocorrelation (0.009 +- 0.097 on 200 plants). So T7 is not session modulation, and "a rate that changes" is
not a description of it. What is left is the shape question: the statistic is +0.380 on 86 sites, and this lane asks which *local arrangement* of sites
produces that number, keeping the count and the overall rate fixed.

The families tried, each keeping 86 sites in 12 955 draws:

  * **burst(k, w)** - the excess sites are packed into one window of w runes, the deficit is spread uniformly over the rest;
  * **two bursts** and **three bursts** of the same size, to see whether one burst is enough;
  * **uniform** - no structure at all, the reference the earlier plants already used.

For each family the ac1 distribution over 300 draws is reported with the fraction that reaches the corpus's 0.380. A family that reaches it half the time is a
description of T7 the ledger can use; one that never reaches it is ruled out; and the winner is a *signature* to look for in the doublet positions, which is
the thing a mechanism has to produce.

    python3 analysis/lane_889_t7_shape.py          (~2 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

DRAWS = 300
SEED = 889
T7 = 0.3795
FAMILIES = [("uniform", 0, 0), ("burst3_50", 3, 50), ("burst5_50", 5, 50), ("burst6_100", 6, 100),
            ("burst8_200", 8, 200), ("burst12_400", 12, 400), ("bursts2x5_200", 5, 200), ("bursts3x5_200", 5, 200)]


def ac1_from_sites(pos):
    if len(pos) < 4:
        return 0.0
    g = np.diff(np.sort(pos)).astype(np.float64)
    g -= g.mean()
    d = (g * g).sum()
    return float((g[:-1] * g[1:]).sum() / d) if d > 0 else 0.0


def make(n, total, family, k, w, rng):
    """Place `total` sites in n draws with the requested local arrangement; the count and the rate are held fixed."""
    if family == "uniform":
        return np.sort(rng.choice(n, size=total, replace=False))
    nb = 2 if family.startswith("bursts2") else (3 if family.startswith("bursts3") else 1)
    centres = np.sort(rng.choice(n, size=nb, replace=False))
    sites, used = [], 0
    for c in centres:
        lo = max(0, int(c) - w // 2)
        hi = min(n, int(c) + w // 2)
        take = min(k, hi - lo)
        sites.extend(rng.choice(np.arange(lo, hi), size=take, replace=False).tolist())
        used += take
    rest = total - len(set(sites))
    if rest > 0:
        mask = np.ones(n, dtype=bool)
        mask[np.asarray(sites, dtype=int)] = False
        allowed = np.flatnonzero(mask)
        extra = rng.choice(allowed, size=min(rest, len(allowed)), replace=False)
        sites.extend(extra.tolist())
    return np.sort(np.asarray(sorted(set(sites))[:total], dtype=int))


def main():
    runes, pages = cc.load()
    a = np.asarray(runes)
    pos = np.flatnonzero(a[1:] == a[:-1]) + 1
    n, total = len(a) - 1, len(pos)
    out = {"n": n, "sites": total, "corpus_ac1": round(ac1_from_sites(pos), 4), "draws": DRAWS, "families": {}}
    print("corpus: %d sites, ac1 %+.4f" % (total, out["corpus_ac1"]), flush=True)

    rng = np.random.default_rng(SEED)
    for name, k, w in FAMILIES:
        vals = np.empty(DRAWS)
        for i in range(DRAWS):
            vals[i] = ac1_from_sites(make(n, total, name, k, w, rng))
        out["families"][name] = {"ac1_mean": round(float(vals.mean()), 4), "ac1_sd": round(float(vals.std()), 4),
                                 "ac1_p95": round(float(np.quantile(vals, 0.95)), 4), "ac1_max": round(float(vals.max()), 4),
                                 "frac_at_or_above_corpus": round(float((vals >= out["corpus_ac1"]).mean()), 3)}
        f = out["families"][name]
        print("%-14s ac1 %+.3f +- %.3f  95%% %+.3f  max %+.3f  P(>= corpus) %.3f"
              % (name, f["ac1_mean"], f["ac1_sd"], f["ac1_p95"], f["ac1_max"], f["frac_at_or_above_corpus"]), flush=True)

    ok = [k for k, v in out["families"].items() if v["frac_at_or_above_corpus"] >= 0.25 and k != "uniform"]
    out["reproducing_families"] = ok
    out["verdict"] = ("T7's value is reproduced by %s: those are the arrangements a mechanism has to produce, and the uniform stream reaches it in only %.1f "
                      "per cent of draws" % (", ".join(ok), 100 * out["families"]["uniform"]["frac_at_or_above_corpus"])
                      if ok else "no arrangement tried here reproduces 0.380 more than a quarter of the time; the uniform stream reaches it in %.1f per cent, "
                                 "so the corpus sits in the tail of every family and T7 is a fluctuation rather than a describable shape of the sites"
                      % (100 * out["families"]["uniform"]["frac_at_or_above_corpus"]))
    print("\nverdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_889_t7_shape.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_889_t7_shape.json")


if __name__ == "__main__":
    main()
