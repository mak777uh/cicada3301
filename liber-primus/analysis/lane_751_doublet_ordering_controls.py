"""Is the ordering of doublet gaps explained by fixed heterogeneity between pages?

The note's claim rests on one null: a single global rejection coin. Its own text concedes that "a coin with p varying by section is not
excluded". That concession is not a detail - it is the whole question, because a book made of 57 pages with different content is *a
priori* expected to have different doublet rates per page, and fitted per-page rates reproduce much of the clustering that the note reads
as serial structure.

So this lane adds the missing nulls, ordered by how much freedom they are given:

  A  one global coin (the note's null)
  B  one coin per 10-block section (marginal heterogeneity at coarse scale)
  C  one coin per page, rate fitted to the observed doublet count on that page (57 pages - the most flexible *fixed* alternative)
  D  the observed gaps permuted in place (marginals fixed exactly, ordering destroyed) - a pure ordering test with no generative model

If the corpus ac1 is still far out under C, then ordering survives honest site heterogeneity, and the note's foothold is real. If C
swallows it, the signal is "pages differ", which the ledger already records from the per-block chi-square, and the note's headline
overstates what the data supports.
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
import lib_numchannel as nc  # noqa: E402

N = 29
CHAINS = 400


def gaps_of(stream):
    pos = [i for i in range(1, len(stream)) if stream[i] == stream[i - 1]]
    return [pos[i] - pos[i - 1] for i in range(1, len(pos))], 1.0 * len(pos) / (len(stream) - 1)


def ac1(g):
    m = statistics.mean(g)
    v = statistics.pvariance(g)
    if v == 0 or len(g) < 3:
        return 0.0
    return sum((g[i] - m) * (g[i + 1] - m) for i in range(len(g) - 1)) / ((len(g) - 1) * v)


def ac1_spearman(g):
    order = sorted(range(len(g)), key=lambda i: g[i])
    rank = [0.0] * len(g)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and g[order[j + 1]] == g[order[i]]:
            j += 1
        for k in range(i, j + 1):
            rank[order[k]] = (i + j) / 2.0
        i = j + 1
    m = statistics.mean(rank)
    v = statistics.pvariance(rank)
    return sum((rank[i] - m) * (rank[i + 1] - m) for i in range(len(rank) - 1)) / ((len(rank) - 1) * v) if v else 0.0


def sim(n, p_at, seed):
    r = random.Random(seed)
    out = [r.randrange(N)]
    for i in range(1, n):
        pk = p_at(i)
        prev = out[-1]
        while True:
            y = r.randrange(N)
            if y == prev and r.random() > pk:
                continue
            break
        out.append(y)
    return out


def zab(obs, null):
    mu, sd = statistics.mean(null), statistics.pstdev(null)
    z = (obs - mu) / sd if sd else 0.0
    reach = sum(1 for x in null if x >= obs)
    return {"null_mean": mu, "null_sd": sd, "z": z, "reach": reach, "p_emp": (reach + 1.0) / (len(null) + 1.0)}


def main():
    stream = nc.unsolved()
    n = len(stream)
    gaps, rate = gaps_of(stream)
    obs_p, obs_s = ac1(gaps), ac1_spearman(gaps)
    p_glob = N * rate / (1 - rate)
    print("%d runes, %d doublets, global p_keep-equiv %.3f" % (n, len(gaps) + 1, p_glob))
    print("corpus ac1 Pearson %+.3f  Spearman %+.3f\n" % (obs_p, obs_s))

    pages = nc.segments()[:55]
    page_len = [len(p) for p in pages]
    dbl_on_page = []
    off = 0
    for L in page_len:
        seg = stream[off:off + L]
        dbl_on_page.append(sum(1 for i in range(1, L) if seg[i] == seg[i - 1]))
        off += L
    blocks = [0] * 10
    blk_len = [0] * 10
    for i in range(n):
        b = min(9, i * 10 // n)
        blk_len[b] += 1
        if i > 0 and stream[i] == stream[i - 1]:
            blocks[b] += 1
    p_blk = [N * (blocks[b] / blk_len[b]) / (1 - blocks[b] / blk_len[b]) for b in range(10)]
    p_pag = [N * ((dbl_on_page[j] + 0.5) / page_len[j]) / (1 - (dbl_on_page[j] + 0.5) / page_len[j])
             for j in range(len(page_len))]
    starts, acc = [], 0
    for L in page_len:
        starts.append((acc, acc + L))
        acc += L
    starts.append((acc, n))

    def page_rate(i):
        for j, (lo, hi) in enumerate(starts):
            if lo <= i < hi:
                return p_pag[min(j, len(p_pag) - 1)]
        return p_glob

    nulls = {
        "A_global": (lambda i: p_glob),
        "B_10block": (lambda i: p_blk[min(9, i * 10 // n)]),
        "C_page_fitted": page_rate,
    }
    res = {}
    for name, pat in nulls.items():
        np_, ns_ = [], []
        for s in range(CHAINS):
            g, _ = gaps_of(sim(n, pat, 20000 + s))
            if len(g) > 3:
                np_.append(ac1(g))
                ns_.append(ac1_spearman(g))
        r = {"pearson": zab(obs_p, np_), "spearman": zab(obs_s, ns_), "n_chains": len(np_),
             "null_doublets": statistics.mean([len(x) for x in [np_]])}
        res[name] = r
        print("%-14s Pearson z=%+.2f (p=%.4f, %d/%d reach)   Spearman z=%+.2f (p=%.4f, %d/%d reach)"
              % (name, r["pearson"]["z"], r["pearson"]["p_emp"], r["pearson"]["reach"], len(np_),
                 r["spearman"]["z"], r["spearman"]["p_emp"], r["spearman"]["reach"], len(ns_)))

    rng = random.Random(3301)
    perm = []
    for _ in range(20000):
        g = list(gaps)
        rng.shuffle(g)
        perm.append(ac1(g))
    r = zab(obs_p, perm)
    res["D_permutation"] = {"pearson": r, "n_chains": len(perm)}
    print("%-14s Pearson z=%+.2f (p=%.5f, %d/%d reach)"
          % ("D_permute", r["z"], r["p_emp"], r["reach"], len(perm)))

    print("\nread: A reproduces the note's exclusion, B is the coarse heterogeneity the note hand-waves, "
          "C is the honest site alternative. Whatever survives C is the foothold; what C explains is page-to-page variation.")

    json.dump({"runes": n, "doublets": len(gaps) + 1, "ac1_pearson": obs_p, "ac1_spearman": obs_s,
               "p_global": p_glob, "p_per_block": p_blk, "p_per_page": p_pag,
               "doublets_per_page": dbl_on_page, "page_len": page_len, "nulls": res},
              open(os.path.join(HERE, "lane_751_doublet_ordering_controls.json"), "w"), indent=1)
    print("wrote lane_751_doublet_ordering_controls.json")


if __name__ == "__main__":
    main()
