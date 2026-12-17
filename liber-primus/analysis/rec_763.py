"""The two documents an outside auditor gets: `docs/MATH.md` (generated) and `docs/WHAT-WE-KNOW.md` (hand-written digest).

Recorded so that the dossier itself has a provenance entry: which script produced the mathematics, which run, and what the numbers in it are.
No new claim is made here - every statement in either document is either a recomputation of an existing claim or a pointer to its artifact - so
this is an experiment record only.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

SECT = "0. Recorded by experiments"
EXP = "EXP-855-MATH-DOSSIER"
ART = ["docs/MATH.md", "docs/WHAT-WE-KNOW.md", "analysis/lane_936_math_dossier.py", "analysis/lane_936_math_dossier.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_936_math_dossier.json"), encoding="utf-8"))
    fl, inv, mono, lags = d["filter_law"], d["inversion"], d["monogram"], d["lags"]
    once(
        map_ledger.record_experiment, EXP,
        question="Can every number this campaign rests on be put in one file and recomputed there, so that an outside auditor checks the "
                 "mathematics instead of the prose?",
        method="`analysis/lane_936_math_dossier.py` recomputes the filter law against a simulation of the mechanism, inverts it on the corpus with "
               "an interval, checks the invariance of the adjacent-repeat count under relabelling, checks the deletion bound exhaustively on small "
               "words, computes I(p;c) exactly for a uniform and for a 28-of-29 key, measures the monogram and the lag spectrum, and re-derives the "
               "unicity figures; it then emits `docs/MATH.md` with those numbers in place, and prints the Lean theorem inventory of `lean/lp2` "
               "with file and line so the document's theorem table cannot name a file that does not hold the theorem",
        result="Filter law matches its simulation at four strengths (0.0345/0.0175/0.0069/0.0018 against 0.0345/0.0173/0.0068/0.0017); the corpus "
               "inverts to s = %.5f [%.5f, %.5f] from %d repeats in %s pairs; the adjacent-repeat count is invariant under 200 random relabellings "
               "(largest deviation 0); the deletion bound holds over every subset of up to three positions (worst excess 0); I(p;c) is %.1e nats "
               "for a uniform key and %.4f for a 28-of-29 key, which is the sharpness the document claims; the monogram is chi-square %.1f on 28 df "
               "(p = %.3f); lag 1 is %.5f (z %.1f) against a flat 2..40 at %.5f. %d Lean theorems and lemmas were found and cited by file and line."
               % (inv["s"], inv["s_lo"], inv["s_hi"], inv["repeats"], "{:,}".format(inv["pairs"]),
                  d["uniform_key"]["uniform_29"]["mutual_information_nats"], d["uniform_key"]["uniform_28"]["mutual_information_nats"],
                  mono["chi2"], mono["p"], lags["lag1"], lags["z_lag1"], lags["mean_lags_2_40"], d["lean"]["count"]),
        verdict="pass", artifacts=ART, lane="936")
    print("recorded %s" % EXP)


if __name__ == "__main__":
    main()
