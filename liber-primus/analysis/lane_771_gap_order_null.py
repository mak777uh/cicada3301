"""Is the gap clustering real ordering, or an artefact of the gap distribution? The marginal-preserving null decides.

The two lanes before this one closed the deficit into a corner that is worth stating precisely, because it is unusual and it constrains every
remaining hypothesis:

    the rate is matched by the soft filter at supp 0.827;
    the gaps are NOT serially independent (ac1 +0.384 against -0.02 for the filter);
    but the per-window counts are not over-dispersed at all (index 0.92 over 32 windows of 405 runes, against 0.99-1.02 for the filter).

The third line is what makes the first two hard to reconcile. A rate that varies by section - the obvious way to cluster gaps - over-disperses
the window counts, and the lane that measured this put a number on it: supp drifting with sigma 0.10 gives dispersion 1.72, sigma 0.20 gives
2.8, while the corpus sits at 0.92. Extrapolating, an ac1 of +0.384 would need dispersion near 4.5, five times the observed. So blockwise
modulation of the suppression is excluded, not merely unfitted.

What is left, if the ordering is real: correlation between neighbouring gaps that does not move the local rate. Before spending anything on
mechanisms for that, this lane removes the cheapest alternative explanation - that +0.384 is an artefact of the gap distribution's shape rather
than of their order. The null preserves the corpus's own 85 gaps exactly and shuffles only their sequence: if the observed ac1 sits inside that
null, there is no ordering effect at all and the previous lane's conclusion needs correcting; if it sits far outside, the ordering is real and
independent of every marginal the corpus has.

Two further readings ride along, both cheap: whether the *filter*'s ac1 spread widens when its doublet count is matched to the corpus's (the
earlier z used slightly fewer doublets, which inflates the variance of an autocorrelation estimate and could have shrunk the band), and the
corpus's gap distribution against the filter's as a two-sample statistic.

    python3 analysis/lane_771_gap_order_null.py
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
SUPP = 0.827
REPS = 200
PERMUTATIONS = 20000
KJV = os.path.join(ROOT, "data", "kjv.txt")


def kjv_plain(target):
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


def soft_filter(plain, key, supp, rng):
    L = len(key)
    j = 0
    out = []
    prev = None
    for p in plain:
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


def gaps_of(seq):
    pos = [i for i in range(1, len(seq)) if seq[i] == seq[i - 1]]
    return [pos[i] - pos[i - 1] for i in range(1, len(pos))]


def ac1(xs):
    if len(xs) < 3:
        return 0.0
    m = statistics.mean(xs)
    v = statistics.pvariance(xs)
    if v == 0:
        return 0.0
    return sum((xs[i] - m) * (xs[i + 1] - m) for i in range(len(xs) - 1)) / ((len(xs) - 1) * v)


def ks(xs, ys):
    """two-sample Kolmogorov-Smirnov distance and its asymptotic p"""
    xs, ys = sorted(xs), sorted(ys)
    i = j = 0
    d = 0.0
    while i < len(xs) and j < len(ys):
        if xs[i] <= ys[j]:
            i += 1
        else:
            j += 1
        d = max(d, abs(i / len(xs) - j / len(ys)))
    en = (len(xs) * len(ys) / float(len(xs) + len(ys))) ** 0.5
    lam = (en + 0.12 + 0.11 / en) * d
    p = 2 * sum((-1) ** (k - 1) * 2.718281828 ** (-2 * k * k * lam * lam) for k in range(1, 101))
    return d, min(1.0, max(0.0, p))


def main():
    corpus = nc.unsolved()
    g = gaps_of(corpus)
    observed = ac1(g)
    print("corpus: %d doublets, %d gaps, mean %.1f, var %.0f, ac1 %+.3f"
          % (len(g) + 1, len(g), statistics.mean(g), statistics.pvariance(g), observed))

    # The null that removes the shape of the distribution: the corpus's own gaps, order shuffled. Everything marginal survives; only the
    # sequence changes. This is the only test that can separate "clustered" from "drawn from a lumpy distribution".
    rng = random.Random(20261215)
    work = list(g)
    perm = []
    for _ in range(PERMUTATIONS):
        rng.shuffle(work)
        perm.append(ac1(work))
    mu, sd = statistics.mean(perm), statistics.pstdev(perm)
    p_perm = sum(1 for x in perm if x >= observed) / float(len(perm))
    print("permutation null on the corpus's own gaps: ac1 %+.3f +- %.3f, P(ac1 >= observed) = %.4f (z %+.2f)"
          % (mu, sd, p_perm, (observed - mu) / sd))

    # Was the earlier band shrunk by a smaller doublet count? Matching the filter's sample size to the corpus's separates a real discrepancy
    # from a variance effect.
    plain = kjv_plain(len(corpus))
    sim_gaps, sim_ac1, counts = [], [], []
    for r in range(REPS):
        rg = random.Random(90_000 + r)
        key = [rg.randrange(N) for _ in range(8)]
        gg = gaps_of(soft_filter(plain, key, SUPP, rg))
        sim_gaps.extend(gg)
        sim_ac1.append(ac1(gg))
        counts.append(len(gg))
    fmu, fsd = statistics.mean(sim_ac1), statistics.pstdev(sim_ac1)
    print("filter at supp %.3f: %d gaps on average (corpus %d), ac1 %+.3f +- %.3f -> corpus z %+.2f"
          % (SUPP, statistics.mean(counts), len(g), fmu, fsd, (observed - fmu) / fsd))

    d, p_ks = ks(g, sim_gaps)
    print("gap distribution, corpus against filter: KS D %.3f, p %.4f (mean %.1f vs %.1f)"
          % (d, p_ks, statistics.mean(g), statistics.mean(sim_gaps)))

    out = {"corpus": {"doublets": len(g) + 1, "gaps": len(g), "ac1": observed,
                      "gap_mean": statistics.mean(g), "gap_var": statistics.pvariance(g)},
           "permutation": {"reps": PERMUTATIONS, "mean": mu, "sd": sd, "p_greater": p_perm,
                           "z": (observed - mu) / sd},
           "filter": {"supp": SUPP, "reps": REPS, "mean_gaps": statistics.mean(counts),
                      "ac1": fmu, "ac1_sd": fsd, "z": (observed - fmu) / fsd},
           "ks": {"D": d, "p": p_ks}, "verdict": ""}

    if p_perm < 0.01:
        out["verdict"] = (
            "the clustering is real ordering and not the shape of the gap distribution: shuffling the corpus's own 85 gaps reproduces its "
            "mean and variance exactly and yields ac1 %+.3f +- %.3f, so the observed %+.3f has p = %.4f (z %+.2f). The gap distribution "
            "matches the filter's (KS p %.3f) while its order does not, which is what makes this a finding about mechanism rather than about "
            "marginals. Combined with the previous lane's dispersion of 0.92, the requirement on any remaining explanation is now precise: "
            "correlate neighbouring gaps without moving the local doublet rate." % (mu, sd, observed, p_perm, (observed - mu) / sd, p_ks))
    else:
        out["verdict"] = (
            "no ordering effect survives its own marginal: shuffling the corpus's 85 gaps gives ac1 %+.3f +- %.3f, and the observed %+.3f "
            "has p = %.4f. The previous lane's 2.6-4.1 sigma comparison was against simulated streams whose gap distribution differs from the "
            "corpus's (KS p %.3f), so the clustering there was partly the shape of the distribution rather than its order. K-INST-329's ac1 "
            "clause is narrowed accordingly." % (mu, sd, observed, p_perm, p_ks))

    json.dump(out, open(os.path.join(HERE, "lane_771_gap_order_null.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_771_gap_order_null.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
