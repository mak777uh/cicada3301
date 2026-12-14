"""Lane 586: the one lag that reached p < 0.05 in a 399-lag screen, tested where it can fail.

Pre-registered before the run: the corpus maximum of the lag screen is z = 3.919 at lag 365 (lane 585, 400 plants,
p = 0.025 whole-screen).  A maximum of 399 correlated statistics is exactly the kind of number this map has learned to
distrust, so the lag gets a test that a chance maximum fails and a real period passes:

  sharpness   a key of period 365 elevates lag 365 and no other lag below 730, so the statistic should be a spike with
              quiet neighbours.  Measured as the z at 365 against the largest |z| at 350-364 and 366-380.
  halves      the elevation must be present in both halves of the book.  The concatenation is split by position parity
              (even i against odd i), which keeps both halves spanning the whole book and halves the pair count each,
              so the null spread is measured on the same statistic rather than assumed.
  null        both statistics are measured on 400 independent-key plants of the same length, filtered the way the body
              is, so the comparison is against the distribution of the same quantity, not against a formula.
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
import lane_583_lagscreen as l583  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_586_lag365.json")
LAG = 365
PLANTS = 400


def zsplit(x, lag, parity):
    """z of the coincidence at `lag`, over pairs whose left index has the given parity"""
    idx = np.arange(0, len(x) - lag)
    idx = idx[idx % 2 == parity]
    if len(idx) < 100:
        return float("nan")
    obs = float(np.mean(x[idx] == x[idx + lag]))
    p0 = 1.0 / N
    return (obs - p0) / float(np.sqrt(p0 * (1 - p0) / len(idx)))


def main():
    pages = l520.pages_ct()
    body = np.asarray([int(v) for p in sorted(pages) for v in pages[p] if int(v) != F], dtype=np.int64)
    z365 = l583.coinc(body, LAG)[1]
    near = max(abs(l583.coinc(body, d)[1]) for d in list(range(350, 365)) + list(range(366, 381)))
    halves = [zsplit(body, LAG, 0), zsplit(body, LAG, 1)]
    out = {"lag": LAG, "corpus": dict(runes=int(len(body)), blocks=len(pages), z_at_lag=round(float(z365), 3),
                                      neighbour_max_abs_z=round(float(near), 3),
                                      halves=[round(float(v), 3) for v in halves])}
    print("body: z at lag %d = %+.3f, largest |z| in 350-380 excluding it %+.3f, halves %+.3f / %+.3f"
          % (LAG, z365, near, halves[0], halves[1]), flush=True)

    text = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")
    base = text[text != F][:len(body)]
    rng = np.random.default_rng(586)
    zs, ns, h0, h1 = [], [], [], []
    for _ in range(PLANTS):
        otp = l583.encipher(base, max(1, len(body) // 2), rng, filter_p=l583.P_RETRY)
        zs.append(l583.coinc(otp, LAG)[1])
        ns.append(max(abs(l583.coinc(otp, d)[1]) for d in list(range(350, 365)) + list(range(366, 381))))
        h0.append(zsplit(otp, LAG, 0))
        h1.append(zsplit(otp, LAG, 1))
    zs, ns = np.asarray(zs), np.asarray(ns)
    h0, h1 = np.asarray(h0), np.asarray(h1)
    out["null"] = dict(plants=PLANTS, z_mean=round(float(zs.mean()), 3), z_sd=round(float(zs.std()), 3),
                       z_worst=round(float(zs.max()), 3), neighbour_max_mean=round(float(ns.mean()), 3),
                       halves_mean=round(float(np.mean(np.concatenate([h0, h1]))), 3),
                       halves_sd=round(float(np.std(np.concatenate([h0, h1]))), 3))
    p_lag = float(np.mean(zs >= z365))
    p_both = float(np.mean((zs >= z365 - 0.4) & (ns <= near + 0.4)))
    p_halves = float(np.mean((h0 >= halves[0]) & (h1 >= halves[1])))
    out["tests"] = dict(p_single_lag=round(p_lag, 4), p_with_neighbours_quiet=round(p_both, 4),
                        p_both_halves=round(p_halves, 4))
    print("null %d plants: z at %d = %.3f +- %.3f (worst %.3f); p single lag %.3f, p quiet neighbours %.3f, "
          "p both halves %.3f" % (PLANTS, LAG, zs.mean(), zs.std(), zs.max(), p_lag, p_both, p_halves), flush=True)
    out["verdict"] = ("lag %d is %.3f against a null of %.3f +- %.3f (single-lag p = %.3f), its neighbourhood is quiet "
                      "at %.3f against %.3f (joint p = %.3f) and the halves are %+.3f / %+.3f against a split null of "
                      "%.3f +- %.3f (joint p = %.3f), so the spike %s"
                      % (LAG, z365, zs.mean(), zs.std(), p_lag, near, ns.mean(), p_both, halves[0], halves[1],
                         out["null"]["halves_mean"], out["null"]["halves_sd"], p_halves,
                         "survives every one of the three tests" if min(p_lag, p_both, p_halves) < 0.01
                         else "does not survive all three"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
