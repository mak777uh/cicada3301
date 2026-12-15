"""The V1 parity failure is one register, and its size at the candidate bar is measured rather than argued.

The engine's decode path is bit-exact on 55 of 64 reference vectors: same plaintext, same beam score to 0.000e+00, same pointer, skips and
character count. On the other nine only pmax differs. That is a signature, and it resolves to a single register: `engine.dat` takes its MU/SD
from `vectors.json`'s `constants.panel_mu_n120`, written when the vectors were made - before the December rebuild, hence with the original Welsh
pair - while `panel.npz`'s own `cal(120)` now returns the rebuilt one. Eight registers agree to the last digit; CY differs by 1.16e-2 in mu and
2.7e-3 in sd.

Which side is the reference? Neither, exactly: the stored vectors and `engine.dat` are on one side and the pin on the other, and on all nine
failing seeds the Python reference run through the pinned panel reproduces the engine's deviation from the stored vectors to the last digit
(seed 4267930568: stored 1.894578, pinned 1.156052, engine off by 0.7385 in both directions).

So the question stops being "which is right" and becomes "what is it worth at the bar", and that is measurable in one pass: the engine scores
every decode under both Welsh pairs and reports both candidate counts. Over 200 000 seeds at bar 5.0 the pre-pin pair yields 16 candidates and
the pinned pair 19; 13.38 % of all decodes move, always upward under the pin, by up to 0.416. The Gumbel prediction is 13.9 per 200 000, so
both counts sit inside the kill-condition band - but a candidate the engine selects can fail the oracle's re-score, which is exactly the kind of
inconsistency a null must not inherit silently.

    ./grind27 --cydiag 200000 --threads 4        (with GRIND27_CY_MU / GRIND27_CY_SD set)
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-693-ENGINE-CALIBRATION-SPLIT", lane="780",
         question="Where does the engine's nine-vector V1 failure live, and what is it worth at the candidate bar?",
         method="Register-by-register comparison of engine.dat's MU/SD against the pinned panel's own cal(120); then a Python re-score of all "
                "nine failing seeds against the stored vectors to identify which side moved; then a diagnostic added to the engine that scores "
                "every decode under both Welsh calibrations and reports both candidate counts over 200 000 seeds.",
         result="One register: eight of nine agree to the last digit, CY differs by 1.16e-2 in mu and 2.7e-3 in sd. The stored vectors and "
                "engine.dat are pre-pin; the pinned panel is post-rebuild, and the Python reference reproduces the engine's deviation on all "
                "nine seeds. At bar 5.0 over 200 000 seeds the pre-pin pair gives 16 candidates and the pinned pair 19, with 13.38 % of decodes "
                "moving upward under the pin by up to 0.416. The Gumbel prediction is 13.9, so both sit inside the K2 band - the null is not in "
                "danger, but engine-selected and oracle-adjudicated scores are on different instruments.",
         verdict="negative", artifact="analysis/lane_780_engine_calibration.json"),
]

CLAIMS = [
    dict(id="K-INST-336", section=SEC, lane="780", epistemic="established",
         text="The R27 engine and the pinned panel are on two calibrations of the Welsh register: eight of nine registers agree to the last "
              "digit and CY differs by 1.16e-2 in mu (1.986413 against 1.998041) and 2.7e-3 in sd, because engine.dat's MU/SD come from "
              "vectors.json's pre-rebuild constants while panel.npz's cal(120) is post-rebuild. At the 5.0 candidate bar this moves 13.38 % of "
              "decodes, always upward under the pin, by up to 0.416, and gives 19 candidates per 200 000 seeds against 16 - both inside the "
              "Gumbel band of 13.9, so the null is safe but the instrument is split.",
         detail="Why established. A register-by-register diff against the panel's own calibration, then a Python re-score identifying which "
                "side moved (the stored vectors and engine.dat are pre-pin; the reference run through the pin reproduces the engine's deviation "
                "to the last digit), then a direct measurement of the consequence instead of an estimate: a diagnostic mode that scores every "
                "decode under both pairs. What it settles: the nine remaining V1 failures are the December crisis' residue in the calibration "
                "rather than a decoder defect, and their operational size is 3 candidates per 200 000 seeds. What it does not settle: which "
                "resolution to take - exporting the pin into the engine, or restoring the pre-pin pair into the panel - because the first turns "
                "the stored vectors into a generated artifact and the second edits the instrument of record. Both are written up in "
                "P1-engine/PANEL-PIN.md with costs, and the choice is the operator's. related: EXP-693, K-INST-312, the December V1-GATE-FAILURE.",
         evidence=["analysis/lane_780_engine_calibration.py", "analysis/lane_780_engine_calibration.json",
                   "analysis/lane_781_cy_disagreement.py", "analysis/lane_781_cy_disagreement.json",
                   "analysis/round27/P1-engine/PANEL-PIN.md"],
         exp="EXP-693-ENGINE-CALIBRATION-SPLIT"),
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
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
