"""Record the exact relation's control, the threads-mismatch incident, its guard, and the first faithful resumption of S2.

Three things happened in one sequence and each is recorded separately because they fail in different ways.

The exact relation got the control its PREREG demands: sixty-four reference seeds on one contiguous band agree between the C engine and the
Python reference to 0.000e+00, and a keyskip1 plant decodes back to itself with the engine naming the plant's own seed as the band's best and
reproducing Python's pmax to 1e-12. That is what makes S2's null admissible rather than borrowed from the pair relation.

Then the resumption itself taught something the hard way. Reviving S2 with four threads against a six-worker record did not fail: it restored
workers 0-3, printed "resumed", reported coverage 0.2956 against the true 0.4414, and left the two tail bands uncovered - a silent coverage hole
in a lane that looked healthy. The recorded state survived because STATUS.json is committed, so the cursors came back from git byte for byte,
and the clobbered pair is kept as THREADS-4-RESET-EVIDENCE-*.json rather than deleted.

The guard is now in the engine and was tested both ways: refusing (exit 3, with the exact re-run instruction) when the count disagrees, and
resuming faithfully at six threads, which advanced the lane from 0.441384 to 0.443146 in a ninety-second slice with best pmax unchanged.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-695-EXACT-RELATION-CONTROL", lane="783",
         question="Does the exact relation carry its own planted control and reference vectors, as its PREREG requires before the lane's null "
                  "may count?",
         method="Sixty-four reference seeds taken as one contiguous band so a single engine run covers them; per-seed pmax produced on both "
                "sides (Python through driftbeam.beam_decode with the `exact` preset and the pinned panel, C through a `--mode score` path that "
                "was given a `--relation` flag because it previously scored only the pair relation); a keyskip1 plant enciphered at a chosen "
                "seed and scored in a ten-seed band around it.",
         result="Both halves pass. Parity 64 of 64 seeds within 1e-9, worst |delta| 0.000e+00. Plant: the plaintext enciphers under keyskip1 "
                "at seed 424242 and decodes back to itself with pmax 17.931159; the engine's best seed in the ten-seed band is exactly 424242 "
                "and its pmax agrees with Python to 1e-12, a margin of 12.93 over the 5.0 bar. The pair self-test still passes 64/64 after the "
                "relation flag was added, so the change to the score path is additive and the hot path is untouched.",
         verdict="pass", artifact="analysis/lane_783_exact_relation_control.json"),
    dict(id="EXP-696-RESUME-THREADS-MISMATCH", lane="783",
         question="What happens when a sweep lane is resumed with a different thread count than the one its checkpoint was written with?",
         method="Revive S2 at four threads against the six-worker STATUS record, then read the resulting coverage and worker list; restore the "
                "record from git and keep the clobbered copy as evidence; install a guard in load_lane_state that counts the recorded workers and "
                "refuses a mismatch; then test both branches - refusal at four threads, and a faithful ninety-second resume at six.",
         result="A silent coverage hole. Four threads restored workers 0-3 only, printed 'resumed', reported coverage 0.2956 against the true "
                "0.4414, and left the two tail bands (seeds 2.86e9-4.29e9) uncovered. The guard now refuses with exit 3 and the instruction to "
                "re-run at the recorded count; the faithful six-thread resume advanced coverage 0.441384 -> 0.443146 (1 903 297 006 seeds) in "
                "90 s at ~84k seeds/s, with best pmax unchanged at 7.670723 @ 35563892.",
         verdict="negative", artifact="analysis/round27/P1-engine/THREADS-4-RESET-EVIDENCE-STATUS.json"),
]

CLAIMS = [
    dict(id="K-INST-338", section=SEC, lane="783", epistemic="established",
         text="The exact relation now carries its own control, so S2's null is admissible rather than borrowed: 64 contiguous reference seeds "
              "agree between the C engine and the Python reference to worst |delta| 0.000e+00, and a keyskip1 plant at seed 424242 is recovered "
              "with the engine naming that seed as the band's best and reproducing Python's pmax 17.931159 to 1e-12, a margin of 12.93 over the "
              "5.0 bar.",
         detail="Why established. Both halves were executed: parity is the same comparison V1 makes for the pair relation, and recovery is the "
                "plant-and-recover the doctrine requires, with the score agreeing to twelve digits rather than merely clearing the bar. What it "
                "settles: the decisiveness question PREREG raised - a lane whose own control is not green cannot contribute a null - and in the "
                "lane's favour. What it does not settle: whether that lane will find anything; admissibility is about whether a null counts, not "
                "about what it will be. The change that made the measurement possible is `--mode score --relation`, and the pair self-test passing "
                "64/64 afterwards is the evidence that adding it changed nothing in the hot path. related: EXP-695, K-INST-337, K-INST-336.",
         evidence=["analysis/lane_783_exact_relation_control.py", "analysis/lane_783_exact_relation_control.json",
                   "analysis/round27/P1-engine/grind27.c"],
         exp="EXP-695-EXACT-RELATION-CONTROL"),
    dict(id="K-INST-339", section=SEC, lane="783", epistemic="established",
         text="Resuming a grind27 lane with a thread count different from its checkpoint silently drops the tail bands: four threads against a "
              "six-worker STATUS restored workers 0-3, printed 'resumed', reported coverage 0.2956 where the true figure was 0.4414, and left "
              "seeds 2.86e9-4.29e9 uncovered. The engine now refuses a mismatch (exit 3) and names the count to re-run with; a faithful six-thread "
              "resume advanced coverage 0.441384 -> 0.443146 with best pmax unchanged.",
         detail="Why established. The failure was produced, its effect measured against the committed checkpoint, and the record restored from git "
                "before any change was made - then the guard was tested in both branches rather than assumed. What it settles: a class of silent "
                "partial coverage in the sweep, which is the same failure mode as the December hit-counter desync - an instrument that reports "
                "health while losing state. What it does not settle: whether any earlier run in the project's history moved between thread counts; "
                "the guard prevents the future and does not audit the past, and the audit would need each lane's STATUS history. related: EXP-696, "
                "K-INST-337, ROUND27-S2-FLAG-RESOLUTION.",
         evidence=["analysis/round27/P1-engine/grind27.c",
                   "analysis/round27/P1-engine/THREADS-4-RESET-EVIDENCE-STATUS.json",
                   "analysis/round27/P1-engine/run/STATUS.json"],
         exp="EXP-696-RESUME-THREADS-MISMATCH"),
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
