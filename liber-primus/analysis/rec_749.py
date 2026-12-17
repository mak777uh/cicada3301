"""The corpus is 18 sigma outside the stationary-additive class and inside the repair class, on a statistic neither was fitted to.

`EXP-833` proved that convolution by the plaintext's difference spectrum is a circulant operator and inverted it, which gave a loose
operator-norm bound (0.847) and one negative entry for a prose reference. Both of those depend on a reference plaintext and on the norm of
an inverse. The question the map actually needs answered is sharper and reference-free:

    how far is the corpus's difference spectrum from *every* spectrum a stationary additive key could produce with that plaintext?

That is a linear program in 29 variables - `min ||d_c - d_p * d_k||_1` over the key-difference simplex - so it needs no key search, no
reference key stream, and no operator norm. And it has a meaning the bound did not: an effect size.

    reference plaintext      D (L1 distance to the stationary class)
    KJV transliterated       0.0398
    Benford number list      0.0371
    uniform                  0.0789

The number is only interpretable against two calibrations, both run 20 times:

    a construction that truly is stationary (random key, no filter)   D = 0.0034 +- 0.0020, max 0.0078
    the fitted repair law at s = 0.813 (truly non-stationary)         D = 0.0417 +- 0.0018, min 0.0384

    corpus against the stationary class   z = +18.12
    corpus against the repair class       z = -1.05

So the stationary-additive class is excluded with an effect size rather than by a bound, and the repair construction is *inside* its own
class on a statistic it was never fitted to - the difference spectrum's distance to the class. That is the first confirmation of the
surviving mechanism that does not come from the doublet rate it was calibrated on.

    python3 analysis/lane_918_stationary_distance.py
    python3 analysis/rec_749.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-834-STATIONARY-DISTANCE"
CLAIM = "K-INST-421"
ART = ["analysis/lane_918_stationary_distance.py", "analysis/lane_918_stationary_distance.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_918_stationary_distance.json"), encoding="utf-8"))
    obs, ns, nr = d["observed"], d["null_stationary"], d["null_repair"]

    once(
        map_ledger.record_experiment, EXP,
        question="How far is the corpus's difference spectrum from every spectrum a stationary additive key could produce, and is that "
                 "distance consistent with the repair law the map already fits?",
        method="the L1 distance from the corpus's difference distribution to the set {d_p * d_k : d_k in the simplex}, solved as a linear "
               "program in 29 variables for three reference plaintexts, calibrated against twenty truly stationary constructions and twenty "
               "simulations of the fitted repair law",
        result="For the prose reference the corpus sits at D = %.4f, against %.4f +- %.4f for a truly stationary construction (z %+.2f) and "
               "%.4f +- %.4f for the fitted repair law (z %+.2f). A Benford number list gives D = %.4f and a uniform reference %.4f. So the "
               "stationary class is excluded with an effect size and the repair construction is inside its own class on a statistic it was "
               "not fitted to."
               % (obs["prose_kjv"]["D"], ns["mean"], ns["sd"], d["z_vs_stationary"],
                  nr["mean"], nr["sd"], d["z_vs_repair"],
                  obs["benford_list"]["D"], obs["uniform"]["D"]),
        verdict="pass", artifacts=ART, lane="918")

    once(map_ledger.record_claim, CLAIM,
         "The corpus's difference spectrum lies %.4f (L1) from the stationary-additive class - %+.2f sigma outside the %.4f +- %.4f that a "
         "truly stationary construction produces - and %+.2f sigma inside the %.4f +- %.4f of the fitted repair law, so the filter is not "
         "merely consistent with the doublet rate it was calibrated on: it is the only class in the map that survives a key-free, "
         "search-free test of the whole difference spectrum"
         % (obs["prose_kjv"]["D"], d["z_vs_stationary"], ns["mean"], ns["sd"], d["z_vs_repair"], nr["mean"], nr["sd"]),
         detail="**The statistic.** For a fixed plaintext reference, the difference spectra reachable by a stationary additive key are exactly "
                "`d_p * d_k` with `d_k` a probability vector. The distance from the corpus to that set is a linear program over 29 variables "
                "and needs neither a key nor a reference key stream - which is what makes it stronger than the operator-norm bound of "
                "EXP-833, whose 0.847 was loose because prose's smallest Fourier eigenvalue is 0.0357. **The numbers.** Prose reference "
                "%.4f, Benford list %.4f, uniform %.4f. Truly stationary constructions give %.4f +- %.4f (max %.4f over twenty runs), the "
                "fitted repair law gives %.4f +- %.4f (min %.4f). **The reading.** Against the stationary class the corpus is at z = %+.2f: "
                "excluded, with an effect size an order of magnitude above the sampling noise of the class. Against the repair law it is at "
                "z = %+.2f: inside, on a statistic that law was not fitted to - the law was fitted to the doublet *rate*, this test uses the "
                "whole 28-bin difference distribution. **Why that matters.** Every other surviving-mechanism claim in the closure map rests "
                "on the doublet rate or on a decoder's reading of a page. This one rests on neither: it is linear algebra over the corpus's "
                "own differences, calibrated by two constructions that differ only in whether the filter is present. **What it does not say.** "
                "It does not choose between the surviving mechanisms inside the non-stationary class - delete, silent, two-layer - because all "
                "of them are non-stationary and this test only measures the departure. It also cannot rule out that the position-dependence "
                "sits in a second component of the construction rather than in a filter on the first."
                % (obs["prose_kjv"]["D"], obs["benford_list"]["D"], obs["uniform"]["D"],
                   ns["mean"], ns["sd"], ns["max"], nr["mean"], nr["sd"], nr["min"],
                   d["z_vs_stationary"], d["z_vs_repair"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="918")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E128" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E128", "date": "2026-12-17", "lane": "918",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "L1 distance from the corpus's difference spectrum to the stationary-additive class, solved as a simplex linear "
                         "program, calibrated on stationary constructions and on simulations of the fitted repair law",
            "value": "corpus %.4f (prose ref) against stationary %.4f +- %.4f (z %+.2f) and repair %.4f +- %.4f (z %+.2f)"
                     % (obs["prose_kjv"]["D"], ns["mean"], ns["sd"], d["z_vs_stationary"],
                        nr["mean"], nr["sd"], d["z_vs_repair"]),
            "null": "twenty stationary constructions (random key, no filter) and twenty simulations of the fitted repair law, same statistic",
            "argument": "statistics",
            "excludes": ["the whole stationary additive class, with an effect size rather than a bound",
                         "the reading that the filter is only an artefact of the doublet statistic it was fitted to"],
            "leaves": ["which mechanism inside the non-stationary class: delete, silent or two-layer all pass this test",
                       "a position-dependence placed in a second component rather than in a filter"],
            "bears_on": ["K-INST-335", "K-INST-419", "K-INST-420"],
            "next": "make the test discriminate inside the non-stationary class, which means a second statistic on the fire pattern"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("D %.4f vs stationary %.4f+-%.4f (z %+.2f) and repair %.4f+-%.4f (z %+.2f)"
          % (obs["prose_kjv"]["D"], ns["mean"], ns["sd"], d["z_vs_stationary"], nr["mean"], nr["sd"], d["z_vs_repair"]))
    print("done")


if __name__ == "__main__":
    main()
