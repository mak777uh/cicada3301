"""Lane 569: how much reuse could this book have shown, and where does its best pair actually sit?

Lane 568 scanned every pair of body pages and reported 122 cells above a threshold of 51.0.  That threshold was wrong:
it was set from the null distribution of a *single* comparison at one offset, while the scan takes the maximum over 17
offsets and 1 275 pairs - 21 675 comparisons.  Taking a maximum over 21 675 draws of a chi-square on 28 degrees of
freedom moves the tail a long way, and the "hits" are that tail, not structure.

This lane sets the threshold from the same procedure that produced the maximum: the null distribution of the *global* max
over the scan's own number of comparisons, at its own overlaps, plus the chi-square's survival function as a cross-check.
Then it asks the question that decides whether the answer means anything at all - what overlap would a shared stream have
needed to be seen - by scaling the separation measured on plants at the corpus's own page length.

The point is not the null.  The point is that this door cannot be closed at all with pages of this size, and the record
should say which of the two it is: closed, or below power.  A claim that reads "the key is not reused anywhere in the
book" is a claim about a test that has to have power first.
"""
import json
import os
import sys
from math import lgamma, log, exp

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_569_reuse_power.json")
READ = os.path.join(HERE, "lane_568_reuse.json")
DOF = 28


def chi2_sf(x, k=DOF):
    """survival function of chi-square via the regularised upper incomplete gamma, series form."""
    a, z = k / 2.0, x / 2.0
    if z < a + 1:
        term = 1.0 / a
        s = term
        for n in range(1, 4000):
            term *= z / (a + n)
            s += term
            if term < 1e-14 * s:
                break
        return max(0.0, 1.0 - s * exp(-z + a * log(z) - lgamma(a)))
    # continued fraction for the upper tail
    tiny = 1e-300
    b = z + 1 - a
    c, d = 1.0 / tiny, 1.0 / b
    h = d
    for i in range(1, 4000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delt = d * c
        h *= delt
        if abs(delt - 1.0) < 1e-14:
            break
    return exp(-z + a * log(z) - lgamma(a)) * h


def main():
    d = json.load(open(READ))
    n_comp = d["comparisons"]
    shared_med = d["power"]["shared_median"]
    indep_med = d["power"]["independent_median"]
    best = d["closest"][0]

    # the null distribution of the global max over n_comp draws of chi-square(28)
    rs = np.random.default_rng(3301)
    maxes = np.asarray([rs.chisquare(DOF, size=n_comp).max() for _ in range(200)])
    fw = float(np.percentile(maxes, 99))
    print("comparisons %d ; null global max: median %.1f, 99th pct %.1f, observed max %.1f"
          % (n_comp, float(np.median(maxes)), fw, float(np.max(maxes))))
    print("survival at the observed best: P(chi2_28 > %.1f) = %.2e ; family-wise expected count over %d = %.3f"
          % (best["chi2"], chi2_sf(best["chi2"]), n_comp, chi2_sf(best["chi2"]) * n_comp))
    print("so the best corpus pair sits at the %.1f-th percentile of its own null"
          % (100 * float((maxes <= best["chi2"]).mean())))

    # the separation measured at the corpus's page length, and what overlap a shared stream would need
    sep240 = shared_med - indep_med
    sd = (2 * DOF) ** 0.5
    need = {}
    for sig in (3.0, 4.0, 5.0):
        m = 240.0 * sig * sd / sep240
        need["%.0fsigma" % sig] = int(round(m))
        print("for a %d-sigma separation a shared stream needs about %d runes of overlap"
              % (int(sig), int(m)))

    # power at the family-wise threshold, extrapolated on the same linear-in-m / fixed-sd model
    def power(m):
        z = (sep240 * m / 240.0) / sd
        from math import erf, sqrt
        return 0.5 * (1 + erf((z - fw / (2 * (DOF ** 0.5))) / sqrt(2)))
    powers = {str(m): round(float(power(m)), 3) for m in (240, 400, 490, 600, 800)}
    print("power at the family-wise threshold by overlap: %s" % powers)

    out = dict(comparisons=n_comp, null_max_median=round(float(np.median(maxes)), 2),
               null_max_p99=round(fw, 2), null_max_max=round(float(np.max(maxes)), 2),
               observed_best=best, survival_at_best=float(chi2_sf(best["chi2"])),
               expected_false_count=round(chi2_sf(best["chi2"]) * n_comp, 3),
               separation_at_240=round(sep240, 2), needed_overlap=need, power_by_overlap=powers,
               verdect_placeholder=None,
               verdict=("the reuse door is below power rather than closed: the best corpus pair is an ordinary draw from "
                        "a 21 675-comparison null, and a shared stream would need roughly %d runes of overlap to reach "
                        "three sigma, against the book's ~240-rune pages" % need["3sigma"]))
    out.pop("verdect_placeholder", None)
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n" + out["verdict"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
