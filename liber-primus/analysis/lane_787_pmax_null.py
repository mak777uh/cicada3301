"""Re-derive the claim bar from the lane's own measured tail, instead of inheriting a constant.

The bar decides what a null means. A lane that reports "no seed above the bar in the full space" is only informative if the bar sits where noise
does not reach; if noise crosses it, the null is a statement about the bar, not about the cipher. The bar in the plan is a constant carried over
from an earlier round, and nothing has checked it against the 1.99e9 seeds the exact-relation lane has already scored.

Two sources are available and only one of them is complete:

  * run/hist_S2.u64 - the per-worker pmax histogram, which holds 113.7 million seeds against a coverage of 1.99 billion. It lost its accumulated
    rows at some restart (the loader zeroes the array when the file's row count does not match the worker count) and nothing reported it. It is
    used here only to check the shape, never for the tail.
  * run/candidates.jsonl - every seed at or above the candidate bar 5.0, appended and never reset: 180 003 of them over the full 1.99e9. This is
    the tail, measured over the whole coverage, and it is what the bar is derived from.

Method: empirical survival counts at a grid of thresholds, an exponential tail fitted to the region where the counts are still large enough to
be stable, and then the pmax at which the expected number of noise crossers over the full 2^32 is one. That number is reported next to the
constant the plan uses, so the difference is visible rather than assumed.

    python3 analysis/lane_787_pmax_null.py [--run-dir DIR] [--out analysis/lane_787_pmax_null.json]
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_RUN = os.path.join(ROOT, "analysis", "round27", "P1-engine", "run")
SPACE = 4294967296.0          # the lane sweeps the whole 32-bit seed space


def load_pmax(run_dir):
    vals = []
    path = os.path.join(run_dir, "candidates.jsonl")
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                vals.append(float(json.loads(line)["pmax"]))
            except (ValueError, KeyError):
                continue
    return vals


def coverage(run_dir):
    with open(os.path.join(run_dir, "STATUS.json"), encoding="utf-8") as fh:
        st = json.load(fh)
    for name in os.listdir(run_dir):
        if name.startswith("hist_") and name.endswith(".u64"):
            blob = open(os.path.join(run_dir, name), "rb").read()
            row = 2600 * 8
            n = len(blob) // row
            total = 0
            for i in range(n):
                base = i * row
                for b in range(2600):
                    total += int.from_bytes(blob[base + b * 8: base + b * 8 + 8], "little")
            hist = {"file": name, "rows": n, "seeds": total}
            break
    else:
        hist = None
    return st, hist


def fit_tail(vals, n, u=None, min_exceed=100):
    """Peaks-over-threshold with an exponential tail, fitted by maximum likelihood on the exceedances.

    A straight line through log(counts) over the whole populated range is the obvious thing and it is wrong here: it produced a bar of -7 when
    tried, because the counts fall faster than exponentially at 5 and the line is dominated by the dense part. The standard treatment for the
    tail of a maximum is peaks-over-threshold: pick the highest threshold that still has enough exceedances to be stable, and fit the excesses
    above it. With an exponential tail the MLE is one number - the mean excess - so there is nothing to over-fit, and the fit can be checked
    against the thresholds it did not see.
    """
    over = sorted((v for v in vals if v >= 5.0), reverse=True)
    if u is None:
        # the largest round threshold with at least min_exceed exceedances
        cands = [5.0 + 0.1 * i for i in range(0, 30)]
        u = max((c for c in cands if sum(1 for v in over if v >= c) >= min_exceed), default=None)
    if u is None:
        return None
    exc = [v - u for v in over if v >= u]
    if len(exc) < 20:
        return None
    lam = sum(exc) / len(exc)            # MLE of the exponential scale
    nu = len(exc)
    # survival from the fit, and the same measured directly, at thresholds the fit never used as its own scale
    check = []
    for t in (u + 0.5, u + 1.0, u + 1.5):
        pred = nu / n * math.exp(-(t - u) / lam)
        obs = sum(1 for v in over if v >= t) / n
        check.append({"threshold": round(t, 3), "predicted_rate": pred, "observed_rate": obs,
                      "ratio": (obs / pred) if pred > 0 else None, "observed_count": sum(1 for v in over if v >= t)})
    return {"u": u, "n_exceed": nu, "scale": lam, "check": check,
            "rate_at": lambda x: (nu / n) * math.exp(-(x - u) / lam)}


def bar_for(count, fit, n):
    """the pmax at which the fit expects `count` noise crossers over the whole space"""
    if not fit:
        return None
    target_rate = count / SPACE
    return fit["u"] - fit["scale"] * math.log(target_rate * n / fit["n_exceed"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=DEFAULT_RUN)
    ap.add_argument("--out", default=os.path.join(HERE, "lane_787_pmax_null.json"))
    a = ap.parse_args()

    vals = load_pmax(a.run_dir)
    st, hist = coverage(a.run_dir)
    n = float(st["aggregate"]["lane_words_covered"])
    if not vals or n <= 0:
        print("no candidate tail or no coverage to normalise by")
        return 2

    grid = []
    t = 5.0
    while t <= max(vals) + 0.0001:
        c = sum(1 for v in vals if v >= t)
        grid.append((round(t, 2), c))
        t += 0.1

    fit = fit_tail(vals, n)
    print("lane %s: %d scored seeds, %d candidates at or above 5.0, best %.6f"
          % (st["current_lane"], int(n), len(vals), max(vals)))
    print("  coverage %.6f, candidates per seed %.3e" % (st["aggregate"]["lane_coverage_fraction"], len(vals) / n))
    if hist:
        print("  histogram: %d rows, %d seeds - %.1f%% of the coverage, so it is used for shape only"
              % (hist["rows"], hist["seeds"], 100.0 * hist["seeds"] / n))
    print("\n  threshold   seeds >=     rate        expected over the full 2^32")
    for tt, c in grid:
        if c < 1:
            continue
        rate = c / n
        print("  %8.2f  %10d  %.3e  %14.2f" % (tt, c, rate, rate * SPACE))

    out = {"lane": st["current_lane"], "seeds_scored": int(n), "coverage": st["aggregate"]["lane_coverage_fraction"],
           "n_candidates": len(vals), "best_pmax": max(vals), "grid": grid, "histogram": hist}
    if fit:
        pinned = st.get("claim_bar")
        out["fit"] = {"u": fit["u"], "n_exceed": fit["n_exceed"], "scale": fit["scale"], "check": fit["check"]}
        out["bar_expected_1"] = bar_for(1.0, fit, n)
        out["bar_expected_0p05"] = bar_for(0.05, fit, n)
        out["pinned_claim_bar"] = pinned
        print("\n  peaks-over-threshold at pmax >= %.2f on %d exceedances: exponential scale %.4f"
              % (fit["u"], fit["n_exceed"], fit["scale"]))
        print("  the fit checked where it was not fitted:")
        for c in fit["check"]:
            print("    pmax >= %5.2f   predicted %.2f crossers over the space, observed %d in this lane (%.2fx)"
                  % (c["threshold"], c["predicted_rate"] * SPACE, c["observed_count"], c["ratio"]))
        print("  bar where noise yields 1 crosser over the whole space        : %.3f" % out["bar_expected_1"])
        print("  bar where noise yields 1 crosser in twenty full sweeps       : %.3f" % out["bar_expected_0p05"])
        if pinned:
            exp_at = fit["n_exceed"] / n * math.exp(-(pinned - fit["u"]) / fit["scale"]) * SPACE
            out["expected_noise_crossers_at_pinned_bar"] = exp_at
            print("  the plan's bar %.6f expects %.2f noise crossers over the whole space" % (pinned, exp_at))

    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote %s" % os.path.relpath(a.out, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
