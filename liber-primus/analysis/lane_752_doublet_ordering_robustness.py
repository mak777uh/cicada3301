"""Is the gap-ordering excess carried by the whole book or by one local cluster?

lane_751 left a discrepancy that decides how the result goes into the ledger: against the page-fitted null the Pearson ac1 sits at
z=+3.07 while the rank-based ac1 sits at z=+1.81. Pearson reacts to the size of gaps, ranks do not, so a divergence means the excess is
carried by a few long gaps - exactly the reading the note itself warned about when it said removing the three largest gaps drives
Pearson to +0.905 mechanically.

Three checks, each with its own null, none of which the note ran:

  1  winsorised ac1 (gaps capped at the 95th percentile, then at 300 runes), against both the global and the page-fitted null. Capping
     keeps 85 gaps and their ordering; it only removes the outliers' leverage. If the excess survives capping it is not outlier-driven.
  2  a model-free ordinal test: take consecutive gap pairs and count how often both sit on the same side of the median. Under iid
     ordering this is a coin, so the p-value comes from the hypergeometric distribution, not from simulation.
  3  stability: compute the statistic on the first and second halves separately. A regime that runs through the book should show up in
     both; a single dense cluster will concentrate in one half and not the other.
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
CHAINS = 300


def gaps_of(stream):
    pos = [i for i in range(1, len(stream)) if stream[i] == stream[i - 1]]
    return [pos[i] - pos[i - 1] for i in range(1, len(pos))]


def ac1(g):
    if len(g) < 4:
        return 0.0
    m = statistics.mean(g)
    v = statistics.pvariance(g)
    return sum((g[i] - m) * (g[i + 1] - m) for i in range(len(g) - 1)) / ((len(g) - 1) * v) if v else 0.0


def winsor(g, cap):
    return [min(x, cap) for x in g]


def concordance(g):
    """count consecutive pairs landing on the same side of the median; hypergeometric p under iid ordering"""
    med = statistics.median(g)
    hi = [x > med for x in g]
    n_hi = sum(hi)
    n_lo = len(g) - n_hi
    same = sum(1 for i in range(len(g) - 1) if hi[i] == hi[i + 1])
    total = len(g) - 1
    # under random ordering, the number of same-side adjacent pairs is a sum over the arrangement; use exact expectation by pairing
    # counts: adjacent pairs of the same sign = (sum over runs) - ... simplest exact route is enumeration of the hypergeometric:
    # P(pair same) = (n_hi*(n_hi-1) + n_lo*(n_lo-1)) / (n*(n-1)); adjacent pairs are not independent, so p from a permutation null.
    exp = (n_hi * (n_hi - 1) + n_lo * (n_lo - 1)) / (len(g) * (len(g) - 1))
    return same, total, exp


def perm_p(g, obs, trials=40000, seed=3301):
    rng = random.Random(seed)
    g = list(g)
    c = 0
    for _ in range(trials):
        rng.shuffle(g)
        same, _, _ = concordance(g)
        if same >= obs:
            c += 1
    return (c + 1.0) / (trials + 1.0)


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


def main():
    stream = nc.unsolved()
    n = len(stream)
    g = gaps_of(stream)
    rate = 1.0 * (len(g) + 1) / (n - 1)
    p_glob = N * rate / (1 - rate)

    pages = nc.segments()[:55]
    page_len = [len(p) for p in pages]
    dbl_on_page, off = [], 0
    for L in page_len:
        seg = stream[off:off + L]
        dbl_on_page.append(sum(1 for i in range(1, L) if seg[i] == seg[i - 1]))
        off += L
    p_pag = [N * ((d + 0.5) / L) / (1 - (d + 0.5) / L) for d, L in zip(dbl_on_page, page_len)]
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

    caps = {"none": None, "p95": sorted(g)[int(0.95 * len(g))], "300": 300}
    print("gap quantiles: median %d, p95 %d, max %d" % (statistics.median(g), sorted(g)[int(0.95 * len(g))], max(g)))

    out = {"caps": {k: v for k, v in caps.items()}, "gaps": g}
    for name, pat in (("A_global", lambda i: p_glob), ("C_page", page_rate)):
        null = {"none": [], "p95": [], "300": [], "conc": [], "h1": [], "h2": []}
        for s in range(CHAINS):
            gg = gaps_of(sim(n, pat, 30000 + s))
            if len(gg) < 8:
                continue
            for k, cap in caps.items():
                null[k].append(ac1(gg if cap is None else winsor(gg, cap)))
            null["conc"].append(concordance(gg)[0])
            h = len(gg) // 2
            null["h1"].append(ac1(gg[:h]))
            null["h2"].append(ac1(gg[h:]))
        print("\n--- null %s (%d chains) ---" % (name, len(null["none"])))
        rec = {}
        for k, cap in caps.items():
            obs = ac1(g if cap is None else winsor(g, cap))
            mu, sd = statistics.mean(null[k]), statistics.pstdev(null[k])
            z = (obs - mu) / sd if sd else 0.0
            reach = sum(1 for x in null[k] if x >= obs)
            rec[k] = {"obs": obs, "z": z, "p_emp": (reach + 1.0) / (len(null[k]) + 1.0)}
            print("  ac1 %-4s obs %+.3f   null %+.3f +- %.3f   z=%+.2f   p=%.4f" % (k, obs, mu, sd, z, rec[k]["p_emp"]))
        same, total, exp = concordance(g)
        mu, sd = statistics.mean(null["conc"]), statistics.pstdev(null["conc"])
        zc = (same - mu) / sd if sd else 0.0
        rec["concordance"] = {"obs": same, "n_pairs": total, "expected_fraction": exp, "z": zc,
                              "p_perm": perm_p(g, same)}
        print("  concordance: %d/%d pairs same side of median (iid expectation %.1f)  z=%+.2f  p_perm=%.4f"
              % (same, total, exp * total, zc, rec["concordance"]["p_perm"]))
        h = len(g) // 2
        rec["halves"] = {}
        for key, seg in (("h1", g[:h]), ("h2", g[h:])):
            obs = ac1(seg)
            mu, sd = statistics.mean(null[key]), statistics.pstdev(null[key])
            rec["halves"][key] = {"obs": obs, "z": (obs - mu) / sd if sd else 0.0}
            print("  %s: ac1 %+.3f   z=%+.2f" % (key, obs, rec["halves"][key]["z"]))
        out[name] = rec

    json.dump(out, open(os.path.join(HERE, "lane_752_doublet_ordering_robustness.json"), "w"), indent=1)
    print("\nwrote lane_752_doublet_ordering_robustness.json")


if __name__ == "__main__":
    main()
