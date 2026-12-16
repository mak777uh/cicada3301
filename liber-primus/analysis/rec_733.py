"""The equality profile at lags 2..64 against the admitted law, and what the maximum of sixty-three z-scores means.

Every echo claim in this problem - ours at lag 5, RiskAverseTech's at lag 5, any "long-lag" story - is a
statement about one number in a family of sixty-three, and the family is what decides whether the number is an
anomaly. The admitted law (M1) makes the profile flat at 1/29 for every lag >= 2, so the honest test is the
maximum of |z| over the family against the maximum the law itself produces.

Measured on the pinned corpus, 400 draws of the admitted law:

    worst lag  11    z -2.89   2.982 % observed against 3.451 % expected
    maximum |z| over lags 2..64   2.89, which the admitted law reaches in 85 of 400 draws (p 0.214)
    lag 5 itself   z +0.42 (455 against 445.7) - nothing, at 63-lag multiplicity or without it

So the profile is flat and the lag-5 story - already called an artefact of its null in K-STAT-32, on within-word
pairs - is flat in the absolute profile too. That closes the echo thread from both sides: no lag in 2..64 carries
an excess beyond what the law produces, and the one deficit (11) is what a flat profile throws up once in five
runs.

The C18 gate agrees, and this records its number: the lag-5 equality count submitted as a C18 statistic
(`analysis/c18_lag5/s01_lag5_eq.py`, plant = the admitted law with a 1 per cent lag-5 echo injected) clears
stages 1-3 at `--nulls 40 --flukes 5 --seed 7` with power 1.000 and cross-family size 0.000, scores LP2 at 479
against a 99th-percentile threshold of 479 and an empirical p of 0.0569, and dies at stage 5 (the T7-carrying
nulls reach 500). At the scored requirement of p <= 1/7001 there is nothing to claim here, which is the same
sentence the lane prints in its own units.

    python3 analysis/rec_733.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "3. Statistical structure of LP2 as measured"
EXP = "EXP-818-EQ-PROFILE-MULTIPLICITY"
ART = ["analysis/lane_897_eq_profile.py", "analysis/lane_897_eq_profile.json", "analysis/c18_lag5/s01_lag5_eq.py"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_897_eq_profile.json"), encoding="utf-8"))
    once(
        map_ledger.record_experiment, EXP,
        question="Is there any lag in 2..64 at which LP2's rune-equality count departs from the admitted law's "
                 "1/29, once the sixty-three lags are treated as a family rather than as sixty-three chances?",
        method="observed equality counts x[i] == x[i+k] for k = 2..64 on the pinned corpus, against 400 draws of "
               "the M1 law (independent increments, zero at 86/12955, else uniform on the 28 non-zero values), "
               "with a z per lag and the maximum |z| compared to the distribution of the same maximum under the "
               "law",
        result="The profile is flat. The worst lag is 11 at z %.2f (2.982 %% observed against 3.451 %% expected), "
               "and the admitted law reaches |z| >= %.2f in %d of %d draws, p %.3f. Lag 5 - the one every echo "
               "claim is about - sits at z %+0.2f (%d against %.1f). No lag in the family carries an excess the "
               "law does not produce."
               % (d["worst_z"], d["max_abs_z"], d["null_max_exceed"], d["draws"], d["p_max_abs_z"],
                  d["lag5_z"], int(d["lag5_observed"]), d["lag5_null_mean"]),
        verdict="pass", artifacts=ART, lane="897")

    once(map_ledger.record_claim, "K-STAT-93",
         "LP2's rune-equality profile is flat from lag 2 to lag 64: the largest departure over the family is lag 11 "
         "at z %.2f, and the admitted law produces a maximum that large in %d of %d draws (p %.3f), so no lag "
         "carries an echo - lag 5 sits at z %+0.2f and the lag-5 story is closed from the absolute side too"
         % (d["worst_z"], d["null_max_exceed"], d["draws"], d["p_max_abs_z"], d["lag5_z"]),
         detail="**What was measured.** Equality counts x[i] == x[i+k], k = 2..64, on the pinned corpus (12 956 "
                "runes), against 400 draws of the admitted M1 law, with the family treated as a family: the "
                "statistic of interest is the *maximum* of sixty-three z-scores, not any one of them. **The "
                "numbers.** Worst lag 11: 386 equalities, 2.982 per cent against 3.451 per cent expected, "
                "z %.2f. Maximum |z| 2.89, reached by the law itself in 85 of 400 draws, p 0.214. Lag 5: 455 "
                "against 445.7, z +0.42. Lags 2-10 and 12-64 all sit inside +-2.0. **Why it matters.** The "
                "lag-5 echo is cited in the wild as one of the book's laws (RiskAverseTech/cicada-ioc, and our "
                "own earlier lanes measured +3.61 against a within-word shuffle). K-STAT-32 already showed that "
                "the within-word null is circular and that against 1/29 every lag agrees within noise; this "
                "measures the absolute profile, which is what any claim about an echo has to mean, and it is "
                "flat. The one departure that looks interesting, lag 11, is the arithmetic of a family of "
                "sixty-three. **What it does not do.** It does not say the corpus has no structure: the doublet "
                "count (86, matched by construction), T7 (the lag-1 gap autocorrelation, +0.380) and the "
                "within-word lag-2 decay of K-STAT-32 are all still there. It says the rune-equality profile, "
                "which is where the echo claims live, is the law's."
                % (d["worst_z"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="897")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E114" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E114", "date": "2026-12-17", "lane": "897",
            "claims": ["K-STAT-93"], "experiments": [EXP],
            "statistic": "the maximum over lags 2..64 of the z-score of the rune-equality count x[i] == x[i+k], "
                         "against 400 draws of the M1 law",
            "value": "worst lag 11 at z %.2f (2.982 %% against 3.451 %%); maximum |z| %.2f, p %.3f; lag 5 at "
                     "z %+0.2f" % (d["worst_z"], d["max_abs_z"], d["p_max_abs_z"], d["lag5_z"]),
            "null": "400 draws of the admitted law at the same length, the same statistics, with the same family "
                    "maximum taken",
            "argument": "statistics",
            "excludes": ["a rune-level echo at any single lag in 2..64 as a fact about the book",
                         "the lag-5 echo as anything but a within-word artefact of a circular null (with "
                         "K-STAT-32)"],
            "leaves": ["T7's lag-1 gap autocorrelation (K-STAT-92 and njloof #13) as the one replicated anomaly "
                       "in the doublet process",
                       "lag 11 at z -2.89 in a family of 63 as noise the law produces one time in five"],
            "bears_on": ["K-STAT-32", "K-STAT-92"],
            "next": "any future echo claim gets the family maximum, not the single lag, or it is not a measurement"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in erows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
