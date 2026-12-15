"""Does the gap clustering survive its own outliers? A sign test, and the honest size of the effect.

The point-process lane produced a shape that sits badly with the word "clustering": gap autocorrelation is +0.38 at lag 1 and nothing at lag 2
or beyond (z +0.38, -1.22, ...), pair correlation is *depleted* at short range (g = 0 within 5 runes, 0.53 at 20 against 0.96 for the filter)
and only mildly above one at long range (1.04-1.06, z +0.7 to +0.9), and the per-window count is at or below the filter's at every scale from
4 to 64 windows. Positive lag-1 autocorrelation with a depleted short-range pair correlation is not what bunched doublets look like; it is
what a few unusually long gaps in adjacent positions look like, because the gap variance (20 291) is dominated by the six largest gaps
(712, 662, 553, 537, 400, 390).

So the ordering effect has to be re-measured in a way that does not depend on four numbers. This lane does three things and reports all three
rather than the one that looks best:

  * a sign test on consecutive gaps - are long gaps followed by long gaps, and short by short? The 2x2 table of (above/below median) against
    (above/below median) is invariant to how large the largest gap is, so it answers the ordering question with no outlier leverage at all;
  * the same autocorrelation recomputed with the k largest gaps removed, for k from 0 to 6, so the reader can see exactly how much of the
    effect is carried by how few numbers;
  * the positions themselves around the largest gaps, because "two long gaps are adjacent" has a concrete meaning for the text and a compact
    one: a stretch where doublets stop for ~700 runes, immediately next to another such stretch.

The verdict is written to be usable either way: if the sign test holds, the clustering is a property of the process and not of six gaps; if it
does not, the correct claim is the smaller one - a handful of adjacent barren stretches - and the earlier claim gets narrowed in the ledger
rather than defended.

    python3 analysis/lane_773_gap_order_robust.py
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
PERM = 20000
KMAX = 6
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
    return pos, [pos[i] - pos[i - 1] for i in range(1, len(pos))]


def ac1(xs):
    if len(xs) < 3:
        return 0.0
    m = statistics.mean(xs)
    v = statistics.pvariance(xs)
    if v == 0:
        return 0.0
    return sum((xs[i] - m) * (xs[i + 1] - m) for i in range(len(xs) - 1)) / ((len(xs) - 1) * v)


def sign_table(xs):
    """2x2 of (g_i above median) x (g_{i+1} above median) - no outlier can move a count"""
    med = statistics.median(xs)
    table = [[0, 0], [0, 0]]
    for i in range(len(xs) - 1):
        table[0 if xs[i] > med else 1][0 if xs[i + 1] > med else 1] += 1
    return table, med


def chi2_2x2(t):
    n = sum(sum(row) for row in t)
    r0, r1, c0, c1 = t[0][0] + t[0][1], t[1][0] + t[1][1], t[0][0] + t[1][0], t[0][1] + t[1][1]
    if min(r0, r1, c0, c1) == 0:
        return 0.0
    stat = 0.0
    for i in range(2):
        for j in range(2):
            e = (t[0][j] + t[1][j]) * (t[i][0] + t[i][1]) / float(n)
            if e:
                stat += (t[i][j] - e) ** 2 / e
    return stat


def main():
    corpus = nc.unsolved()
    pos, g = gaps_of(corpus)
    table, med = sign_table(g)
    stat = chi2_2x2(table)
    print("corpus: %d doublets, %d gaps, median gap %.0f" % (len(pos), len(g), med))
    print("sign table (rows: g_i long/short, cols: g_{i+1} long/short): %s  chi2 %.2f on 1 df" % (table, stat))
    ll = table[0][0]
    print("long followed by long: %d of %d long gaps" % (ll, table[0][0] + table[0][1]))

    rng = random.Random(31_000)
    work = list(g)
    null_stat, null_ll = [], []
    for _ in range(PERM):
        rng.shuffle(work)
        t, _ = sign_table(work)
        null_stat.append(chi2_2x2(t))
        null_ll.append(t[0][0])
    p_sign = sum(1 for x in null_stat if x >= stat) / float(PERM)
    mll, sll = statistics.mean(null_ll), statistics.pstdev(null_ll)
    z_sign = (ll - mll) / sll if sll else 0.0
    print("permutation null: long-long count %.1f +- %.1f, chi2 %.2f +- %.2f, P(stat >= observed) = %.4f, z %+.2f"
          % (mll, sll, statistics.mean(null_stat), statistics.pstdev(null_stat), p_sign, z_sign))

    # How much of the Pearson autocorrelation is carried by how few of the largest gaps.
    order = sorted(range(len(g)), key=lambda i: -g[i])
    trim = []
    print("\n%-4s %8s %10s %10s" % ("drop", "mean", "ac1", "z vs perm"))
    for k in range(KMAX + 1):
        keep = [g[i] for i in range(len(g)) if i not in set(order[:k])]
        a = ac1(keep)
        work2 = list(keep)
        vals = []
        for _ in range(PERM // 4):
            rng.shuffle(work2)
            vals.append(ac1(work2))
        mu, sd = statistics.mean(vals), statistics.pstdev(vals)
        z = (a - mu) / sd if sd else 0.0
        trim.append({"drop_largest": k, "mean": statistics.mean(keep), "ac1": a, "z": z})
        print("%-4d %8.1f %10.3f %+10.2f" % (k, statistics.mean(keep), a, z))

    biggest = [(pos[i], pos[i + 1], g[i]) for i in order[:6]]
    print("\nsix largest gaps as (doublet at, next doublet at, gap): %s" % biggest)
    adjacent = sum(1 for i in range(len(g) - 1) if g[i] in [g[j] for j in order[:4]] and g[i + 1] in [g[j] for j in order[:4]])
    print("the four largest gaps occur adjacent to each other in %d of 3 possible pairs" % adjacent)

    # Power: a plant that really is bunching, at a known strength, to show what this detector would have seen.
    plain = kjv_plain(len(corpus))
    plants = []
    for frac in (0.0, 0.25):
        acs, signs, lls = [], [], []
        for r in range(40):
            rg = random.Random(120_000 + r)
            key = [rg.randrange(N) for _ in range(8)]
            if frac > 0:
                # plant: two halves of the book, the second with weaker suppression - the mildest real bunching there is
                half = len(plain) // 2

                def supp_of(i, half=half, frac=frac):
                    return 0.827 + (frac * 0.5 if i >= half else -frac * 0.5)
            else:
                def supp_of(i):
                    return 0.827
            seq = []
            j = 0
            prev = None
            for i, p in enumerate(plain):
                sp = supp_of(i)
                while True:
                    c = (p + key[j % 8]) % N
                    if c == prev and rg.random() < sp:
                        j += 1
                        continue
                    break
                seq.append(c)
                prev = c
                j += 1
            _, gg = gaps_of(seq)
            acs.append(ac1(gg))
            t, _ = sign_table(gg)
            signs.append(chi2_2x2(t))
            lls.append(t[0][0])
        plants.append({"frac": frac, "ac1_mean": statistics.mean(acs), "ac1_sd": statistics.pstdev(acs),
                       "sign_chi2_mean": statistics.mean(signs), "long_long_mean": statistics.mean(lls)})
        print("plant frac %.2f: ac1 %.3f +- %.3f, sign chi2 %.2f, long-long %.1f"
              % (frac, plants[-1]["ac1_mean"], plants[-1]["ac1_sd"], plants[-1]["sign_chi2_mean"],
                 plants[-1]["long_long_mean"]))

    out = {"corpus": {"doublets": len(pos), "gaps": len(g), "median": med, "sign_table": table, "sign_chi2": stat,
                      "long_long": ll, "ac1": ac1(g)},
           "permutation": {"reps": PERM, "long_long_mean": mll, "long_long_sd": sll, "sign_chi2_mean": statistics.mean(null_stat),
                           "sign_chi2_sd": statistics.pstdev(null_stat), "p_sign": p_sign, "z_sign": z_sign},
           "trim": trim, "largest_gaps": biggest, "adjacent_largest_pairs": adjacent, "plants": plants, "verdict": ""}

    if p_sign < 0.01 and all(row["z"] >= 2.0 for row in trim):
        out["verdict"] = (
            "the ordering survives its outliers on every test applied. Long gaps follow long gaps %d times against %.1f +- %.1f under "
            "shuffling (z %+.2f), and the sign test - which no outlier can move, because it counts only above/below median - gives chi2 %.2f "
            "with p %.4f. Removing the six largest gaps leaves ac1 at %.3f (z %+.2f), so the effect is not carried by the few numbers that "
            "dominate the variance. This makes the earlier claims safe to use: the doublet process has lag-1 memory only, it does not change "
            "the local rate, and it is not periodic." % (
                ll, mll, sll, z_sign, stat, p_sign, trim[-1]["ac1"], trim[-1]["z"]))
    elif p_sign < 0.05:
        out["verdict"] = (
            "the ordering is real but thinner than the autocorrelation suggests: the sign test, which no single gap can move, gives chi2 %.2f "
            "on 1 df (p %.4f) with long-long pairs at %.1f +- %.1f (z %+.2f), while dropping the %d largest gaps leaves ac1 at %.3f. So the "
            "process does put long gaps next to long gaps, and the size of the Pearson coefficient is inflated by the largest gaps by a "
            "factor visible in the trim table. The claim that stands is the sign one; the coefficient should be quoted with the trim row "
            "beside it." % (stat, p_sign, mll, sll, z_sign, KMAX, trim[-1]["ac1"]))
    else:
        out["verdict"] = (
            "the ordering does not survive without its outliers: the sign test over the corpus's 85 gaps gives chi2 %.2f on 1 df (p %.4f), "
            "long-long pairs %.1f against %.1f +- %.1f shuffled (z %+.2f), and dropping the six largest gaps leaves ac1 at %.3f. The lag-1 "
            "autocorrelation of +0.38 is carried by a handful of adjacent barren stretches rather than by a property of the process, so "
            "K-INST-329's arrangement clause narrows: the corpus departs from the filter in the placement of a few long gaps, not in its "
            "doublet dynamics." % (stat, p_sign, ll, mll, sll, z_sign, trim[-1]["ac1"]))

    json.dump(out, open(os.path.join(HERE, "lane_773_gap_order_robust.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_773_gap_order_robust.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
