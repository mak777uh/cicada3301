"""Lane 939 - the two assumptions an outside auditor should attack first, measured: the filter's model, and the drift that excludes periodic keys.

An external review of `docs/MATH.md` named the right targets: the repair law is verified for the *thinning* reading and merely argued for the *repair*
reading, and the drift of 374 +- 20 depends on where in the chain the filter sits. Both are cheap to settle, and settling them changes what the map
may say.

**A. Three filter models, not one.** Every model below fires on a would-be repeat with probability s, and they differ in what a fire does:

    M1 thinning        the repeat is deleted; the printed stream is shorter than the plaintext
    M2 repair-28       the repeat is replaced by a draw over the 28 symbols that are not the previous one; length preserved
    M3 repair-29       the repeat is replaced by a draw over all 29, re-firing while it lands on the same symbol; length preserved

Each is simulated, its rate table rho(s) is measured, and the s that reproduces the corpus's 86 repeats in 12 955 pairs is found by inverting that
table rather than by trusting a formula. M1 and M3 share the closed form in MATH.md; M2 does not, and the fitted strength moves a little. If the
corpus cannot distinguish the three, the record should say so.

**B. Where the filter sits decides whether periodic keys drift.** If the filter acts after the key is added, every fire consumes an extra key symbol and
a periodic key slides out of alignment. If it acts before, the key index advances exactly once per printed rune, there is *no* drift, and a periodic
key would instead imprint the plaintext's own lag structure at multiples of its period. The corpus statistic cannot distinguish the two placements -
equality of adjacent symbols survives addition - so the exclusion has to be argued twice, once per placement, and the numbers differ.

The measurement that decides the second case is the corpus's own lag-coincidence against the plaintext's: prose repeats at lag L with probability
about 1.754/29 while a uniform stream repeats at 1/29, so a periodic key under a pre-key filter would show 0.0605 at its multiples, not 0.0345.

    python analysis/lane_939_filter_models.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "lane_939_filter_models.json")
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402
from lane_859_repaired_read import solved_runes  # noqa: E402

N = 29
RNG = np.random.default_rng(939)


def thinning(p, s, rng):
    """M1: delete the repeat with probability s. Returns (printed stream, fires)."""
    fire = rng.random(len(p)) < s
    out = [p[0]]
    fires = 0
    last = p[0]
    for i in range(1, len(p)):
        x = p[i]
        if x == last and fire[i]:
            fires += 1
            continue
        out.append(x)
        last = x
    return np.asarray(out), fires


def repair28(p, s, rng):
    """M2: replace the repeat with a draw over the 28 symbols that are not the previous one."""
    print_out = list(p)
    fires = 0
    for i in range(1, len(print_out)):
        if print_out[i] == print_out[i - 1] and rng.random() < s:
            fires += 1
            draw = int(rng.integers(0, N - 1))
            prev = print_out[i - 1]
            print_out[i] = draw if draw < prev else draw + 1
    return np.asarray(print_out), fires


def repair29(p, s, rng):
    """M3: replace the repeat with a draw over all 29, re-firing while it lands on the previous symbol."""
    print_out = list(p)
    fires = 0
    for i in range(1, len(print_out)):
        while print_out[i] == print_out[i - 1] and rng.random() < s:
            fires += 1
            print_out[i] = int(rng.integers(0, N))
    return np.asarray(print_out), fires


MODELS = {"M1_thinning": thinning, "M2_repair28": repair28, "M3_repair29": repair29}


def rate_table(model, ss=(0.0, 0.3, 0.6, 0.75, 0.807, 0.85, 0.95), trials=6, m=6000):
    fn = MODELS[model]
    rows = []
    for s in ss:
        hits = pairs = fires = 0
        for _ in range(trials):
            p = RNG.integers(0, N, m)
            c, f = fn(p, s, RNG)
            hits += int((c[1:] == c[:-1]).sum())
            pairs += len(c) - 1
            fires += f
        rows.append({"s": s, "rho": hits / pairs, "pairs": pairs, "fires_per_position": fires / pairs})
    return rows


def invert(table, target):
    """The s whose measured rho equals the corpus's, by linear interpolation in the table."""
    xs = [r["s"] for r in table]
    ys = [r["rho"] for r in table]
    for i in range(len(xs) - 1):
        y0, y1 = ys[i], ys[i + 1]
        if (y0 - target) * (y1 - target) <= 0 and y0 != y1:
            return xs[i] + (target - y0) * (xs[i + 1] - xs[i]) / (y1 - y0)
    return None


def lag_coincidence(a, lags=range(2, 301)):
    out = []
    for k in lags:
        out.append(int((a[k:] == a[:-k]).sum()) / (len(a) - k))
    return np.asarray(out)


def main():
    a = np.asarray(cc.load()[0], dtype=np.int64)
    pairs = len(a) - 1
    rho_obs = int((a[1:] == a[:-1]).sum()) / pairs

    tables = {name: rate_table(name) for name in MODELS}
    fits = {name: invert(tables[name], rho_obs) for name in MODELS}

    # drift: fires at the fitted strength, per printed pair, and the rune at which a period-L key slides by L
    drift = {}
    for name in MODELS:
        s = fits[name] if fits[name] is not None else 0.8129
        fires_per = [r["fires_per_position"] for r in tables[name] if abs(r["s"] - 0.807) < 1e-9]
        frac = fires_per[0] if fires_per else 0.0288
        drift[name] = {"theta": frac, "fires_over_corpus": frac * pairs,
                       "period_dies_at": {str(L): int(L / frac) for L in (2, 13, 50, 300)}}

    # the corpus's own lag structure against the plaintext's
    lag = lag_coincidence(a)
    pt = np.asarray(solved_runes(), dtype=np.int64)
    ioc_pt = float((np.bincount(pt, minlength=N) ** 2).sum() / len(pt) ** 2) * N
    lag_z = (lag - 1.0 / N) / np.sqrt((1.0 / N) * (1 - 1.0 / N) / np.array([len(a) - k for k in range(2, 301)]))
    res = {
        "rho_observed": rho_obs, "pairs": pairs,
        "tables": tables, "fits": fits, "drift": drift,
        "lags": {"min": float(lag.min()), "max": float(lag.max()), "mean": float(lag.mean()),
                 "uniform": 1.0 / N, "max_abs_z": float(np.abs(lag_z).max()),
                 "plaintext_ioc_x29": ioc_pt, "plaintext_lag_rate": ioc_pt / N},
    }
    json.dump(res, open(OUT, "w"), indent=1)

    print("corpus rho = %.5f (%d repeats in %s pairs)" % (rho_obs, int((a[1:] == a[:-1]).sum()), "{:,}".format(pairs)))
    for name in MODELS:
        tab = tables[name]
        print("== %s: fitted s = %s" % (name, "none" if fits[name] is None else "%.4f" % fits[name]))
        for r in tab:
            print("   s %.3f -> rho %.5f (fires/pair %.4f)" % (r["s"], r["rho"], r["fires_per_position"]))
    print("drift: %s" % {k: {"theta": round(v["theta"], 5), "fires": round(v["fires_over_corpus"], 1)} for k, v in drift.items()})
    print("lags 2..300 on the corpus: min %.5f max %.5f mean %.5f (uniform %.5f), max |z| %.2f" %
          (lag.min(), lag.max(), lag.mean(), 1.0 / N, np.abs(lag_z).max()))
    print("plaintext: IoC x29 = %.3f, so a periodic key under a pre-key filter would show lag-L rate %.5f" % (ioc_pt, ioc_pt / N))


if __name__ == "__main__":
    main()
