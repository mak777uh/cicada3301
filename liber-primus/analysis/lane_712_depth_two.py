"""Conditions of depth two: do pairs of features cover tier 1's extra key symbols better than chance?

EXP-624 excluded every single-predicate trigger with a permutation null. What it left untested is the class where a duplication
needs two symbols of history - "the previous rune was a vowel and the ciphertext fell", "the word ends and the key is odd" - which
is 22 x 22 = 484 candidates instead of 22. Fishing that hard demands a stricter null than simulation, so the null here is exact:
for a feature present at K of N positions, the number of extras it covers is hypergeometric, and the p is the exact upper tail.
Family-wise correction is Bonferroni over all 484 pairs plus the 22 singles, so the bar is p < 0.05/506 rather than a 99th
percentile nobody corrected.

A pair that passes this bar would be the first evidence of what spends the extra symbols. A sweep that finds nothing is the
measurement that the class is empty, which is what the ledger needs to stop re-running it.
"""
import json
import math
import os
import sys
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lane_711_trigger_sweep import aligned, features, word_marks  # noqa: E402

N = 29
ALPHA = 0.05


def log_comb(n, k):
    if k < 0 or k > n:
        return -math.inf
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def hyper_tail(n_total, k_feature, draws, hits):
    """P(X >= hits) for X ~ Hypergeometric(N=n_total, K=k_feature, n=draws), exact"""
    hi = min(k_feature, draws)
    if hits <= 0:
        return 1.0
    if hits > hi:
        return 0.0
    denom = log_comb(n_total, draws)
    total = 0.0
    for k in range(hits, hi + 1):
        total += math.exp(log_comb(k_feature, k) + log_comb(n_total - k_feature, draws - k) - denom)
    return min(1.0, total)


def main():
    P, C, K, extra = aligned()
    starts, ends = word_marks(P)
    singles = features(P, C, K, starts, ends)
    idx = np.array(extra)
    n = len(P)
    if idx.max() >= n:
        raise SystemExit("positions and arrays disagree")

    feats = dict(singles)
    names = list(singles)
    for a, b in combinations(names, 2):
        key = "%s & %s" % (a, b)
        feats[key] = singles[a] & singles[b]

    rows = []
    for name, mask in feats.items():
        hits = int(mask[idx].sum())
        total = int(mask.sum())
        if hits == 0 or total == 0:
            continue
        p = hyper_tail(n, total, len(extra), hits)
        rows.append((p, name, hits, total, hits / max(1, total), len(extra) * total / n))
    rows.sort()
    m = len(feats)
    bar = ALPHA / m
    print("features: %d singles+pairs; extras %d; N %d; Bonferroni bar p < %.5f" % (m, len(extra), n, bar))
    print("\n  p(exact)    extras/K  feature")
    for p, name, hits, total, share, exp in rows[:10]:
        flag = "  <-- PASSES" if p < bar else ""
        print("  %.6f   %2d/%-4d  %s%s" % (p, hits, total, name[:78], flag))
    passed = [r for r in rows if r[0] < bar]
    print("\npassing the corrected bar: %d" % len(passed))
    if not passed:
        best = rows[0]
        print("best: %s -> %d of %d, p %.6f (%.1f x the bar)" % (best[1], best[2], len(extra), best[0], bar / best[0]))

    out = {"features": m, "extras": len(extra), "bonferroni_bar": bar,
           "top": [{"name": nm, "hits": h, "positions": t_, "p": p} for p, nm, h, t_, _, _ in rows[:10]],
           "passed": [r[1] for r in passed]}
    json.dump(out, open(os.path.join(HERE, "lane_712_depth_two.json"), "w"), indent=1)
    print("\nwrote lane_712_depth_two.json")


if __name__ == "__main__":
    main()
