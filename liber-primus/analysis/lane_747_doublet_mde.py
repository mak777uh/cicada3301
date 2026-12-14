"""How big would an excess of doublets have to be before this project could see it? Measure it, do not assert it.

The corpus-level verdict rests on one fact: 86 doublets in 12 956 runes against the ~3.45 % a uniform rune stream carries, z about
-17. That is a strong statement about the *pooled* corpus. It says nothing about how small an excess in a subset would have to be
before a test at the project's own alpha could detect it, and without that number "the doublet channel is exhausted" is an opinion.

So this lane measures the minimum detectable excess for the pooled test - the one the corpus verdict actually uses - by simulation:
draw the null (n adjacent pairs, per-pair doublet probability equal to the observed 86/12 956), plant an excess of k doubles, and
count how often a one-sided binomial test at alpha = 0.01 rejects. The smallest k whose rejection rate reaches 0.8 is the MDE.

Reported in doubles, as a fraction of the corpus, and as a per-page equivalent, so the answer can be compared with upstream's
per-page statistic (R44/C5) rather than mistaken for it: a pooled test and a per-page stationarity test have different floors, and
the difference matters when the claim is "we could not have seen it".
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
import lib_numchannel as nc  # noqa: E402

ALPHA = 0.01
POWER = 0.80
TRIALS = 2000
PAGES = 54


def main():
    text = nc.unsolved()
    n = len(text)
    doubles = sum(1 for a, b in zip(text, text[1:]) if a == b)
    p0 = doubles / n
    print("corpus: %d runes, %d adjacent pairs, %d doublets, p0 = %.5f" % (n, n, doubles, p0))

    # critical value of the one-sided binomial test at alpha, under the null
    mu = n * p0
    sd = math.sqrt(n * p0 * (1 - p0))
    from statistics import NormalDist
    z_alpha = NormalDist().inv_cdf(1 - ALPHA)
    crit = mu + z_alpha * sd
    print("null: mean %.1f doubles, sd %.2f, one-sided alpha=0.01 critical count %.1f" % (mu, sd, crit))

    rng = random.Random(3301)
    rows = []
    for k in range(0, 61, 5):
        hits = 0
        for _ in range(TRIALS):
            base = sum(1 for _ in range(n) if rng.random() < p0)
            if base + k > crit:
                hits += 1
        power = hits / TRIALS
        rows.append({"excess_doubles": k, "power": power,
                     "per_page_if_spread_over_54": round(k / PAGES, 3)})
        print("planted +%2d doubles: power %.3f  (per page %.3f)" % (k, power, k / PAGES), flush=True)
    mde = next((r["excess_doubles"] for r in rows if r["power"] >= POWER), None)
    out = {"runes": n, "doublets": doubles, "p0": p0, "alpha": ALPHA, "trials": TRIALS,
           "critical_count": crit, "rows": rows, "mde_doubles": mde,
           "mde_fraction_of_corpus": (mde / n) if mde is not None else None,
           "mde_per_page_spread": (mde / PAGES) if mde is not None else None,
           "note": "pooled test; a per-page stationarity test (upstream R44/C5 reports k~4.3 for that one) has a different floor"}
    print("\nMDE (pooled, alpha=0.01, power 0.80): %s doubles = %.3f %% of the corpus = %.2f per page if spread over 54"
          % (mde, 100 * (mde / n) if mde else float("nan"), (mde / PAGES) if mde else float("nan")))
    json.dump(out, open(os.path.join(HERE, "lane_747_doublet_mde.json"), "w"), indent=1)
    print("wrote lane_747_doublet_mde.json")


if __name__ == "__main__":
    main()
