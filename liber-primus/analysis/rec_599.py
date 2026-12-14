"""The one-degree-of-freedom test that 86 doublets can actually pay for, and the answer it gives.

Free-form segmentation is closed at this data volume (EXP-657: 32 % power at 86 events). A fixed predictor costs one degree of freedom
instead of many, and the natural candidate is the F-rune - the rune that marks word boundaries in the plaintext. If the suppression of
adjacent repeats is driven by key or plaintext structure rather than by one global coin, regions of dense F are where the rate should
move. That is a prediction made before the data speak.

The test is a Poisson score statistic over 51 windows of 250 runes: the doublet count is regressed on the standardised F density of the
same window, with the bar taken from constant-rate chains.

The result is a clean zero with measured power behind it. Corpus z = +0.39 (p = 0.35). Power was measured against a plant in which one
latent section label drives both the F weight and the rejection strength - the alternative the test is aimed at - at three contrasts:
strong (F weight 6.0 %/2.0 % with p_keep 0.34/0.10) gives mean z +4.73 and detection 1.00; medium (4.5 %/2.8 % with 0.24/0.15) gives
+1.15 and 0.28; weak (4.0 %/3.2 % with 0.20/0.17) gives +0.26 and 0.04.

So the strong version of "structure raises word-boundary density and repeat-tolerance together" is excluded, and the medium and weak
versions are not testable on this corpus. That is the honest shape of the answer: not "no structure", but "no structure of this kind
stronger than the medium contrast".
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-658-DOUBLET-F-COVARIATE-TEST", lane="754",
        question="Does the local density of the F-rune - the rune that marks word boundaries - predict the local doublet rate, as a"
                 " key-or-plaintext modulation would require, and what coupling strength can 86 doublets actually detect?",
        method="The stream was cut into 51 windows of 250 runes; each window gives a doublet count, an F-rune count and a pair count. The"
               " statistic is the Poisson score for a slope of the doublet rate on the standardised F density of the same window; the bar"
               " is the 95th percentile of that score on 200 constant-rate chains. Power was measured on chains where one latent section"
               " label (sections of 500 runes) drives both the F emission weight and the rejection strength, at three contrasts, 100 chains"
               " each; a first version of the plant that coupled the rate to an independent reference chain's F density was discarded after"
               " it produced zero response even at k = 20, because the covariate in the generated chain was then independent of the plant by"
               " construction.",
        result="No coupling, with power behind the zero. Corpus score z = +0.39 against a null of +0.02 +- 1.00 (p = 0.348, one-sided 5 %"
               " bar z = 1.75); F density is 3.575 % with a window-to-window sd of 0.0119. Power: strong plant (F weight 6.0 %/2.0 %, p_keep"
               " 0.34/0.10) gives mean z +4.73 and detection 1.00; medium (4.5 %/2.8 %, 0.24/0.15) gives +1.15 and 0.28; weak (4.0 %/3.2 %,"
               " 0.20/0.17) gives +0.26 and 0.04. So a strong co-modulation of word-boundary density and repeat tolerance is excluded, and"
               " the medium and weak versions are below this corpus's resolution - which is a measured limit, not a claim of absence.",
        verdict="negative", artifact="analysis/lane_754_doublet_F_covariate.json"),
]

CLAIMS = [
    dict(
        id="K-INST-307", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="754",
        epistemic="bounded",
        text="F-rune density does not co-vary with the local doublet rate in LP2 (Poisson score z = +0.39 over 51 windows of 250 runes,"
             " p = 0.35), and the test has power 1.00 against a strong co-modulation (F weight 6.0 %/2.0 % with p_keep 0.34/0.10) while"
             " reaching only 0.28 and 0.04 at medium and weak contrasts - so a strong structure of that kind is excluded and weaker ones"
             " are below this corpus's resolution.",
        detail="Why this is the right form of the question. Free-form segmentation of the doublet rate is uninformative at 86 doublets"
               "(EXP-657: 32 % power, 1.8 false boundaries per chain), but a fixed predictor costs a single degree of freedom and 86 events"
               " can pay for one. The F-rune is the predictor worth paying for because it is the plaintext's word boundary: if the"
               " suppression comes from key or text structure rather than one global coin, dense-F regions are where the rate should move,"
               " and that is a prediction fixed before the data speak. The answer is a zero with a measured ceiling: strong co-modulation"
               " excluded at power 1.00, medium at 0.28, weak at 0.04. Not covered: modulation by a predictor other than F density,"
               " coupling weaker than the medium plant, and any structure that moves the doublet rate without moving F density. Reopens if"
               " a longer stream or a sharper predictor arrives; the plant contrasts and the bar are in the artifact so the same"
               " calibration can be reused.",
        evidence=["analysis/lane_754_doublet_F_covariate.py", "analysis/lane_754_doublet_F_covariate.json"],
        exp="EXP-658-DOUBLET-F-COVARIATE-TEST"),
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
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
