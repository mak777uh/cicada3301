"""File the wider ladder re-read, and the four bar-certification failures that preceded it."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-578-LADDER-FSKIP-WIDE", lane="577/578",
    question="K-INST-235 closed lengths 6, 8 and 12 under the book's convention but its bars were single plants at one core "
             "length, so a 117-rune block was judged against a 255-rune plant and appeared as a hit. With bars matched to "
             "core length and certified on their own plant, what do lengths 6, 8, 10, 11 and 12 read?",
    method="Interrupters stripped, the 96.3 % core decoded by lane 533's batched climb at 128 restarts, every block judged "
           "against a plant of its own core-length bucket enciphered with a periodic key of the same length. Every bar is "
           "certified before it is used: the plant is decoded through the decoder's own phase path and must come back at "
           "0.999 of its positions, otherwise the block is reported unmeasured rather than null. Checkpointed per cell.",
    result="270 cells, 215 measured, 55 unmeasured, zero hits. Per length: 6 gives 54 of 54 measured with closest gap "
           "1.5611 (median 2.0481); 8 gives 54 of 54 at 1.6013 (1.9627); 10 gives 9 of 54 measured at 1.3353 (1.6357), the "
           "rest unmeasured because that bucket's bar does not certify at 128 restarts; 11 gives 49 of 54 at 1.4062 "
           "(1.8776); 12 gives 49 of 54 at 1.3664 (1.8561). Overall closest gap 1.3353, median 1.9286.",
    verdict="negative", artifact="analysis/lane_578_ladder_fskip.json")

CLAIM = dict(
    id="K-INST-236", section="4. Mechanism recovery", lane="577/578", epistemic="bounded",
    text="Lengths 6, 8, 11 and 12 of the periodic ladder are null under the book's own convention with length-matched, "
         "certified bars: 6 gives closest gap 1.5611 over 54 blocks, 8 gives 1.6013 over 54, 11 gives 1.4062 over 49 and 12 "
         "gives 1.3664 over 49, zero hits anywhere. Length 10 is mostly unmeasured - 9 of 54 - because its bucket bar does "
         "not certify at the current restart budget, and those 45 blocks are reported as unmeasured rather than null.",
    detail="Four bar-certification failures stand between the first version of this lane and this number, and all four are "
           "worth naming because they are the same defect in different clothes: a plant built from a generator stream while "
           "the climb searches for a periodic key; a single bar at the median core length judging a 117-rune block and "
           "reporting it as a hit at 0.43 nats; certification by comparing key arrays, which fails because a periodic key is "
           "defined up to rotation; certification by decrypting with a flat key, which fails because the decoder's answer "
           "carries a phase path; and certification by demanding the climb reach the plaintext's gold score, which it cannot "
           "at any reasonable budget even when it has recovered. What works is asking the reader itself: decode the plant "
           "with the recovered key, take its phase path, and require the planted text at 0.999. Bounded because five of the "
           "twelve lengths are read, and because 55 cells inside those five are unmeasured for want of a certifiable bar.",
    evidence=["analysis/lane_578_ladder_fskip.json", "analysis/lane_577_ladder_fskip.py"],
    exp="EXP-578-LADDER-FSKIP-WIDE")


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
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
