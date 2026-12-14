"""Lane 588: the lag-365 spike against the null it should have been compared with - the blocks' own shuffles.

Lane 586/587 found the body's coincidence at lag 365 at z = +3.919 with quiet neighbours, present in both halves, and
rarer than any of 400 independent-key plants reached.  Lanes 587 then found the excess spread evenly over block pairs
rather than concentrated in one, which rules out a duplicated passage but not the real alternative: the lag-365 pairs are
almost all cross-block, and a coincidence rate between two blocks depends on their rune marginals through sum_v pi1(v)
pi2(v).  A null built from one continuous independent-key stream has no block structure at all, so it cannot reproduce
that term - the statistic's variance is understated by exactly the amount the blocks contribute.

The null that can: shuffle each block's runes among themselves.  That preserves every block's marginal exactly, and with
it the cross-block coincidence term, while destroying any relation the enciphering might have created.  Every lag
statistic of interest is recomputed on those plants and on the body, so the comparison is like for like.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_520_families as l520  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_588_shuffle_null.json")
LAGS = (365, 730, 1095)
DMAX = 400
PLANTS = 400


def blocks():
    pages = l520.pages_ct()
    return [np.asarray([int(v) for v in pages[p] if int(v) != F], dtype=np.int64) for p in sorted(pages)]


def concat(bl):
    return np.concatenate(bl)


def zlag(x, d):
    n = len(x) - d
    p0 = 1.0 / N
    obs = float(np.mean(x[:n] == x[d:d + n]))
    return obs, (obs - p0) / float(np.sqrt(p0 * (1 - p0) / n))


def main():
    rng = np.random.default_rng(588)
    bl = blocks()
    body = concat(bl)
    out = {"runes": int(len(body)), "blocks": len(bl), "plants": PLANTS, "body": {}, "null": {}}
    for d in LAGS:
        obs, z = zlag(body, d)
        out["body"]["lag%d" % d] = dict(coinc=round(obs, 5), z=round(z, 3))
        print("body lag %-5d coinc %.5f z %+.3f" % (d, obs, z), flush=True)

    zb = {}
    for d in LAGS:
        vals = []
        for _ in range(PLANTS):
            perm = concat([rng.permutation(b) for b in bl])
            vals.append(zlag(perm, d)[1])
        vals = np.asarray(vals)
        zb["lag%d" % d] = dict(mean=round(float(vals.mean()), 3), sd=round(float(vals.std()), 3),
                               worst=round(float(vals.max()), 3),
                               p_value=round(float(np.mean(vals >= out["body"]["lag%d" % d]["z"])), 4))
        print("null(shuffle) lag %-5d z %.3f +- %.3f (worst %.3f) -> p = %.3f"
              % (d, vals.mean(), vals.std(), vals.max(), zb["lag%d" % d]["p_value"]), flush=True)
    out["null"] = zb

    # the whole-screen maximum under the same null, so the lane's own p-value for the 399-lag maximum is comparable
    mx, at365 = [], []
    for _ in range(60):
        perm = concat([rng.permutation(b) for b in bl])
        zs = np.asarray([zlag(perm, d)[1] for d in range(2, DMAX + 1)])
        mx.append(float(zs.max()))
        at365.append(float(zs[LAGS[0] - 2]))
    out["null_screen"] = dict(plants=60, max_mean=round(float(np.mean(mx)), 3), max_sd=round(float(np.std(mx)), 3),
                              max_worst=round(float(np.max(mx)), 3), at365_mean=round(float(np.mean(at365)), 3),
                              at365_sd=round(float(np.std(at365)), 3),
                              p_screen_max=round(float(np.mean(np.asarray(mx) >= out["body"]["lag365"]["z"])), 3))
    print("null(shuffle) whole screen: max z %.3f +- %.3f (worst %.3f); z at 365 %.3f +- %.3f"
          % (np.mean(mx), np.std(mx), np.max(mx), np.mean(at365), np.std(at365)), flush=True)

    out["verdict"] = (
        "against within-block shuffles the body's lag 365 reads z %+.3f where the null gives %.3f +- %.3f (p = %.3f), "
        "so the spike %s; the whole-screen maximum under the same null is %.3f +- %.3f, which is the number the earlier "
        "independent-stream null understated"
        % (out["body"]["lag365"]["z"], zb["lag365"]["mean"], zb["lag365"]["sd"], zb["lag365"]["p_value"],
           "is block-marginal structure rather than periodicity" if zb["lag365"]["p_value"] > 0.05
           else "survives its own shuffle null and needs an explanation",
           out["null_screen"]["max_mean"], out["null_screen"]["max_sd"]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
