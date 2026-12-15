"""The deficit's magnitude pins the filter strength, and the two numbers this project already uses sit inside the interval.

The previous lane excluded key structure: no periodic additive key reaches 0.664 %, the floor being 1.8-2.0 %. So something suppresses, and
the next question is how much. It is cheap because the construction is already in the tree: `strict_free_encipher` implements the rig's soft
anti-repeat rule, in which a would-be repeat is suppressed with probability `supp` by advancing the key instead.

The first-order law is rate = (1 - supp) * (1/29) and it is wrong by about 15 %: a suppression advances the key by an extra symbol, which
re-aligns the key against the plaintext, so the pairs after it no longer sample the same differences. Rather than correct that by argument,
the map from `supp` to the printed doublet rate is measured - thirteen strengths, 12 000 runes of real plaintext per point - and the corpus's
observed rate is inverted through that curve. The result: **supp = 0.827, 95 % [0.777, 0.871]**.

Two constants already in this project sit inside that interval and neither was fitted to the deficit: `0.83`, the suppression the rig's own
encipherment uses, and `0.813`, the keep-probability fitted on C20 tier 1. That is the finding: LP2's only measured anomaly is not merely
evidence of *some* suppression rule but of one whose strength matches what this project has been using all along. The soft anti-repeat filter
with supp ~ 0.83 is therefore the branch to attack, and its parameter is no longer free.

Honest limits, stated with the number: the curve is measured on a KJV transliteration with a period-8 key, while LP2's plaintext and key
period are unknown; a different period or a different plaintext shifts the curve by a few per cent, which is why the interval is quoted rather
than the point estimate. And the fit is of one parameter to one statistic - it does not prove the filter was used, it says that if it was, its
strength is pinned.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(
        id="EXP-681-SUPPRESSION-CALIBRATION", lane="771",
        question="If LP2's doublet deficit requires suppression rather than key structure, how strong is that suppression - and does any "
                 "number this project already uses fall inside the interval?",
        method="The rig's soft anti-repeat rule was re-implemented (a would-be repeat is suppressed with probability supp by advancing the "
               "key), the map from supp to the printed doublet rate was measured at thirteen strengths on 12 000 runes of KJV transliteration "
               "with period-8 keys, and the corpus's observed rate 86/12955 was inverted through that curve by linear interpolation. The "
               "interval comes from the Poisson spread on 86 events. The first-order law rate = (1-supp)/29 was computed alongside, to show "
               "why the curve is needed rather than a formula.",
        result="supp = 0.827, 95 % [0.777, 0.871]. The rig's own encipherment value 0.83 and the tier-1 fitted keep-probability 0.813 both "
               "sit inside the interval, and neither was fitted to the deficit, so the anomaly is evidence of a suppression rule of the "
               "strength this project already uses rather than of an arbitrary one. The first-order law understates the rate by ~15 % because "
               "a suppression advances the key and re-aligns it; the calibration curve is what makes the inversion honest. Limits recorded: "
               "the curve is measured on one plaintext proxy with period-8 keys, and one parameter fitted to one statistic does not prove the "
               "filter was used - it pins its strength if it was.",
        verdict="pass", artifact="analysis/lane_768_suppression_strength.json"),
]

CLAIMS = [
    dict(
        id="K-INST-328", section=SEC, lane="771", epistemic="bounded",
        text="LP2's doublet deficit pins the strength of any soft anti-repeat filter to supp = 0.827 (95 % 0.777-0.871), measured by "
             "calibrating supp against the printed doublet rate on 12 000 runes of real plaintext and inverting the observed 86 in 12 955 "
             "through that curve. The two suppression values this project already uses - 0.83 in the rig's encipherment and 0.813 fitted on "
             "C20 tier 1 - both sit inside the interval without having been fitted to the deficit, which makes the soft filter at that "
             "strength the branch to attack.",
        detail="Why bounded. The curve is measured on one plaintext proxy with period-8 keys; LP2's plaintext and key period are unknown, and "
               "either would move the curve by a few per cent, which is why an interval is quoted. It is also one parameter fitted to one "
               "statistic: it does not prove a soft filter was used, it pins the strength if one was. What it does buy: the deficit stops "
               "being a qualitative anomaly and becomes a constraint with a number attached, and the construction branch that carries that "
               "number is the one the project's own rig already implements - so the next search has a parameter it can trust and a rival "
               "explanation (key structure) that is now measured out. related: EXP-681, K-INST-327, EXP-680.",
        evidence=["analysis/lane_768_suppression_strength.py", "analysis/lane_768_suppression_strength.json",
                  "analysis/campaign18_skip/skipdecode.py"],
        exp="EXP-681-SUPPRESSION-CALIBRATION"),
]


def main():
    for e in EXPS:
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
