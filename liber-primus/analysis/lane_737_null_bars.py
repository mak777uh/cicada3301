"""The bars the length law actually produces, printed from the module rather than by hand.

`benchmark/null.py` now scales its Gumbel spread with segment length (beta proportional to 1/sqrt(L), the law L7-C measured at 2.00
against 1.97 predicted). This lane writes down what that does to the bar at a fixed sweep size, because the direction matters and is
easy to get backwards: shorter segments have a wider null and therefore a *stricter* bar, longer segments a wider one, and below
about 240 runes the historical -5.5 floor stops binding and the correction takes over.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "benchmark"))
import null  # noqa: E402

ALPHA = 0.01
N_TRIALS = 10 ** 9
LENGTHS = (31, 60, 120, 240, 400, 800)


def main():
    rows = []
    for L in LENGTHS:
        beta = null.beta_for(L)
        fw = null.DEFAULT_MU + beta * (math.log(N_TRIALS) - math.log(-math.log(1 - ALPHA)))
        rows.append({"segment_len": L, "beta": round(beta, 4), "family_wise": round(fw, 3),
                     "bar": round(null.threshold_for(N_TRIALS, L, alpha=ALPHA), 3),
                     "floor_binds": bool(fw < null.FIXED_BAR)})
    out = {"n_trials": N_TRIALS, "alpha": ALPHA, "calibrated_on": null.CALIB_L, "rows": rows,
           "length_blind_bar": round(null.threshold_for(N_TRIALS), 3)}
    for r in rows:
        print("L=%4d beta=%.4f  fw=%+.3f  bar=%+.3f%s"
              % (r["segment_len"], r["beta"], r["family_wise"], r["bar"], "  (floor binds)" if r["floor_binds"] else ""))
    print("\nlength-blind bar (the old behaviour): %+.3f" % out["length_blind_bar"])
    json.dump(out, open(os.path.join(HERE, "lane_737_null_bars.json"), "w"), indent=1)
    print("wrote lane_737_null_bars.json")


if __name__ == "__main__":
    main()
