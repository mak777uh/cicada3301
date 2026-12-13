"""File the mechanism-model screen: three deterministic models excluded, one probabilistic survivor, fixture calibrated."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-563-MODEL-SCREEN", lane="561",
    question="The audits ask for the experiment that separates advance-on-repeat, redraw-the-conflicting-symbol and "
             "unconditional skip. Before building a decoder for each, a necessary condition is cheap: a model that cannot "
             "produce the corpus's 0.698 % doublet rate cannot be the mechanism, whatever a decoder says about it. Which of "
             "them can?",
    method="Each model was implemented as stated and run on real prose with a uniform keystream over 60 seeds at a block's "
           "length and at the body's 12 400 runes: advance-until-different, one-retry advance, bounded retry counts 0-3, "
           "redraw-of-the-conflicting-symbol, unconditional skip at 5 %, and a probabilistic retry that fires with "
           "probability beta. The map's own fixture encoder (lane 519 encode_stream) was then run at reps 0.80, 0.85, 0.90 "
           "and 1.00 to see which of them, if any, reproduces the corpus statistic and how many repairs it fires per "
           "position. Every model was scored on seven statistics, not only the doublet rate, so that the equivalence "
           "question between the two suppressing models could be asked as well as the necessary-condition question.",
    result="Excluded: advance-until-different predicts exactly zero doubles for any plaintext and any keystream, because "
           "the rule is defined to avoid them - the corpus has 82. One retry predicts 0.105 % (sd 0.0003), 5.8x below the "
           "corpus. Two retries 0.004 %, three or more 0.000 %. No filter predicts 3.462 %, unconditional skip 3.474 %, "
           "both far above. Redraw predicts 0.000 %. Survivor: a probabilistic retry. The map's own encoder at reps 0.80 "
           "gives 0.792 % (sd 0.078) and at 0.85 gives 0.618 % (sd 0.085), so the corpus's 0.698 % is bracketed at a firing "
           "probability near 0.82, with 0.028-0.029 of positions repaired. On the separation question, advance and redraw "
           "differ on no single-block statistic by more than 0.43 sd (lag-2 coincidence), and on nothing else by more than "
           "0.27 sd, so an isolated block cannot say which of the two suppressing forms it was.",
    verdict="pass", artifact="analysis/lane_561_mechanism_models.json")

CLAIM = dict(
    id="K-INST-222", section="4. Mechanism recovery", lane="561", epistemic="established",
    text="The corpus's doublet rate fixes the mechanism's form: every deterministic model in the family predicts a rate "
         "outside it, and only a probabilistic retry survives. Advance-until-different predicts exactly zero doubles for any "
         "plaintext and any keystream, the corpus has 82; one retry predicts 0.105 %, 5.8x low; two or more 0.004 % or less; "
         "redraw 0.000 %; no filter 3.462 %; unconditional skip 3.474 %. A retry firing with probability 0.80 reproduces "
         "0.792 % and with 0.85 reproduces 0.618 %, so the corpus's 0.698 % brackets a firing probability near 0.82.",
    detail="Three consequences worth carrying. First, a claim that states the mechanism deterministically - advance until the "
           "rune would not repeat - is literally false for this corpus, since it would leave no doubles at all; K-INST-132 "
           "is careful about this and reports the surviving 0.678 %, so the correction belongs to any restatement rather than "
           "to the record itself. Second, the map's own fixture encoder already sits in the surviving band at its shipped "
           "setting of reps 0.85, which is the answer to the audit question of whether the decoders of lanes 513, 514 and "
           "519b are testing the right generator: they are, and the calibration can be stated rather than assumed. Third, "
           "the firing probability 0.82 is not the same number as the raw-rate/retention factorisation of K-INST-221 and "
           "inherits none of its circularity in the strict case, because advance-until-different's prediction of zero "
           "doubles involves no parameter at all. The two suppressing models, advance and redraw, are observationally "
           "equivalent at block scale: they differ by at most 0.43 sd on any of seven statistics across 60 seeds.",
    evidence=["analysis/lane_561_mechanism_models.json", "analysis/lane_561_mechanism_models.py"],
    exp="EXP-563-MODEL-SCREEN")


def main():
    subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                          "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                          "--lane", EXP["lane"]], check=True)
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
