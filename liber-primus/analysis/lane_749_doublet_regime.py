"""Is the serial autocorrelation of doublet gaps new structure, or the block heterogeneity we already measured?

The 2026-12 impact note reports that the gaps between the 86 doublets are positively autocorrelated (Pearson ac1 = +0.384,
z = +3.86 against 600 chains of the pinned constant-p rejection sampler; Spearman +0.272, p = 0.0033) and concludes that the
constant global coin is excluded as a complete mechanism, leaving section-varying suppression or key structure.

Two things have to be separated before that conclusion can stand, and both are measurable here:

  1. **Is the number real?** Recompute ac1 and its rank analogue from this tree's corpus, and check that a shuffled-gap null (which
     preserves the marginal gap distribution exactly) does not produce it.

  2. **Is the explanation new?** This registry already holds K-INST-142: the suppression is not one global coin across blocks -
     per-block retention runs 0.107 to 0.691 with chi-square 301.1 over 56 blocks. If a chain whose *block* retention varies like that
     also reproduces ac1 ~ +0.38, then the ordering signal is a consequence of a fact already established, not a new structure, and
     the note's conclusion ("constant coin excluded") would be true but not novel. If it does not, the ordering is genuinely extra.

So the lane runs four nulls: the constant coin (the note's), a block-varying coin calibrated to the observed block doublet counts, a
gap permutation, and - for the ordering question - the same statistics computed on the constant coin's own realisations.
"""
import json
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
import lib_numchannel as nc  # noqa: E402

N = 29
CHAINS = 600
NBLOCKS = 10


def ac1(g):
    if len(g) < 3:
        return float("nan")
    m = statistics.mean(g)
    v = statistics.pvariance(g)
    if v == 0:
        return float("nan")
    return sum((g[i] - m) * (g[i + 1] - m) for i in range(len(g) - 1)) / ((len(g) - 1) * v)


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    r = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            r[order[k]] = avg
        i = j + 1
    return r


def spearman(g):
    return ac1(ranks(g))


def gaps_of(pos):
    return [pos[i] - pos[i - 1] for i in range(1, len(pos))]


def doublet_positions(stream):
    return [i for i in range(1, len(stream)) if stream[i] == stream[i - 1]]


def sim_constant(n, p_keep, seed):
    """the pinned construction: a memoryless uniform base with a soft anti-repeat filter"""
    r = random.Random(seed)
    out = [r.randrange(N)]
    for _ in range(n - 1):
        prev = out[-1]
        while True:
            y = r.randrange(N)
            if y == prev and r.random() > p_keep:
                continue
            break
        out.append(y)
    return out


def sim_blocks(n, block_len, p_keeps, seed):
    """same filter, but the rejection strength changes between blocks: the K-INST-142 finding"""
    r = random.Random(seed)
    out = [r.randrange(N)]
    for i in range(1, n):
        pk = p_keeps[min(len(p_keeps) - 1, i // block_len)]
        prev = out[-1]
        while True:
            y = r.randrange(N)
            if y == prev and r.random() > pk:
                continue
            break
        out.append(y)
    return out


def main():
    stream = nc.unsolved()
    n = len(stream)
    pos = doublet_positions(stream)
    g = gaps_of(pos)
    c_pearson, c_spear = ac1(g), spearman(g)
    rate = len(pos) / (n - 1)
    print("corpus: %d runes, %d doublets, rate %.4f %%; %d gaps" % (n, len(pos), 100 * rate, len(g)))
    print("  gap ac1 Pearson %+.3f  Spearman %+.3f  mean %.1f  var %.0f"
          % (c_pearson, c_spear, statistics.mean(g), statistics.pvariance(g)))

    # block-level rates, for the heterogeneous null
    block = n // NBLOCKS
    counts = []
    for b in range(NBLOCKS):
        lo, hi = b * block, (b + 1) * block if b < NBLOCKS - 1 else n
        counts.append(sum(1 for i in range(lo + 1, hi) if stream[i] == stream[i - 1]))
        print("  block %2d  runes %5d  doublets %3d  rate %.3f %%" % (b, hi - lo, counts[-1], 100 * counts[-1] / (hi - lo)))
    p_blocks = [min(0.95, N * (c / (block - 1)) / (1 - c / (block - 1))) if c else 0.001 for c in counts]
    print("  implied p_keep per block: %s" % ", ".join("%.3f" % p for p in p_blocks))

    # null 1: the note's constant coin, tuned to the corpus doublet rate
    p_const = N * rate / (1 - rate)
    const = []
    for s in range(CHAINS):
        o = sim_constant(n, p_const, 5000 + s)
        gg = gaps_of(doublet_positions(o))
        if len(gg) > 3:
            const.append((ac1(gg), spearman(gg)))
    zp = (c_pearson - statistics.mean(x[0] for x in const)) / statistics.pstdev(x[0] for x in const)
    zs = (c_spear - statistics.mean(x[1] for x in const)) / statistics.pstdev(x[1] for x in const)
    print("\nNULL 1 constant coin (p_keep %.3f), %d chains: Pearson %+.3f+-%.3f (z %+.2f), Spearman %+.3f+-%.3f (z %+.2f)"
          % (p_const, len(const), statistics.mean(x[0] for x in const), statistics.pstdev(x[0] for x in const), zp,
             statistics.mean(x[1] for x in const), statistics.pstdev(x[1] for x in const), zs))
    print("  chains reaching corpus Pearson: %d/%d" % (sum(1 for x in const if x[0] >= c_pearson), len(const)))

    # null 2: block-varying coin, calibrated to the observed block counts (K-INST-142's finding)
    hetero = []
    for s in range(CHAINS):
        o = sim_blocks(n, block, p_blocks, 7000 + s)
        gg = gaps_of(doublet_positions(o))
        if len(gg) > 3:
            hetero.append((ac1(gg), spearman(gg)))
    mp = statistics.mean(x[0] for x in hetero)
    sp = statistics.pstdev(x[0] for x in hetero)
    print("\nNULL 2 block-varying coin (K-INST-142 calibrated), %d chains: Pearson %+.3f+-%.3f (z %+.2f), Spearman %+.3f+-%.3f"
          % (len(hetero), mp, sp, (c_pearson - mp) / sp,
             statistics.mean(x[1] for x in hetero), statistics.pstdev(x[1] for x in hetero)))
    print("  chains reaching corpus Pearson: %d/%d" % (sum(1 for x in hetero if x[0] >= c_pearson), len(hetero)))

    # null 3: permutation of the gaps themselves - keeps the marginal distribution exactly, destroys order
    rng = random.Random(3301)
    perm = []
    for _ in range(4000):
        h = g[:]
        rng.shuffle(h)
        perm.append(ac1(h))
    p_perm = sum(1 for x in perm if x >= c_pearson) / len(perm)
    print("\nNULL 3 gap permutation: mean %+.3f sd %.3f, empirical p = %.4f"
          % (statistics.mean(perm), statistics.pstdev(perm), p_perm))

    # page-boundary sanity: gaps that span a page join are artefacts of concatenation
    pages = nc.segments()[:55]
    bounds = set()
    acc = 0
    for p_ in pages:
        acc += len(p_)
        bounds.add(acc)
    spanning = [i for i in pos if i in bounds or (i - 1) in bounds]
    print("\npage-boundary doublets (artefact of concatenation): %d" % len(spanning))

    out = {"runes": n, "doublets": len(pos), "rate": rate, "gaps": len(g),
           "corpus": {"pearson": c_pearson, "spearman": c_spear, "gap_mean": statistics.mean(g),
                      "gap_var": statistics.pvariance(g)},
           "null_constant": {"p_keep": p_const, "chains": len(const),
                             "pearson_mean": statistics.mean(x[0] for x in const),
                             "pearson_sd": statistics.pstdev(x[0] for x in const), "z_pearson": zp,
                             "spearman_mean": statistics.mean(x[1] for x in const),
                             "spearman_sd": statistics.pstdev(x[1] for x in const), "z_spearman": zs,
                             "chains_ge_corpus": sum(1 for x in const if x[0] >= c_pearson)},
           "null_block_hetero": {"p_keeps": p_blocks, "chains": len(hetero),
                                 "pearson_mean": mp, "pearson_sd": sp, "z_pearson": (c_pearson - mp) / sp,
                                 "chains_ge_corpus": sum(1 for x in hetero if x[0] >= c_pearson)},
           "null_permutation": {"mean": statistics.mean(perm), "sd": statistics.pstdev(perm), "p": p_perm},
           "block_counts": counts, "page_boundary_doublets": len(spanning)}
    json.dump(out, open(os.path.join(HERE, "lane_749_doublet_regime.json"), "w"), indent=1)
    print("\nwrote lane_749_doublet_regime.json")


if __name__ == "__main__":
    main()
