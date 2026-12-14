"""File the climb's certification envelope, which is the reason the ladder cannot be extended by spending more."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-584-LADDER-REACH", lane="581/582",
    question="The periodic ladder's nulls above twelve are unmeasured rather than null, and the cause is the climb's own "
             "budget. Where exactly does the climb stop certifying a plant - length by length, block length by block "
             "length, budget by budget - so that a future reader knows which lengths are worth running and which are a "
             "null of the search?",
    method="Plants built the way the lane judges them - clear text with interrupters stripped, enciphered with a periodic "
           "key of the given length - and the same batched climb asked to recover each at 128, 512 and 2048 restarts on "
           "75, 175, 233 and 275 rune cores. Certification is through the decoder's own phase path. Then the same question "
           "asked from the other side: run the ladder's own bar construction at 2048 restarts for lengths 16, 17, 18, 19 "
           "and 20 and record what recovery each bucket reaches.",
    result="Length 19: 75 runes never recover (0.533 at 2048 restarts, 82 s), 175 needs 2048 (1.0000), 233 recovers at 512 "
           "(1.0000, 36 s), 275 reaches 0.9927 and never certifies. Length 22: 75 and 175 never (0.613, 0.600), 233 needs "
           "2048 (1.0000, 181 s), 275 stalls at 0.7273 at every budget. Length 25: nothing certifies - the best cell is "
           "275 runes at 2048 reaching 0.5745. From the bar side, lengths 16, 17 and 18 at 2048 restarts reach 0.983 to "
           "0.996 of a 175-275 rune plant and never 0.999, so they are near-recovery and still uncertified.",
    verdict="negative", artifact="analysis/lane_581_reach_L19.json")

CLAIM = dict(
    id="K-INST-243", section="3. Instruments and their limits", lane="581/582", epistemic="established",
    text="The periodic ladder's certification envelope is measured, and it is per (period, block length, budget) rather "
         "than a single number. Period 19 certifies a 233-rune block at 512 restarts and a 175-rune block at 2048, period "
         "22 needs 2048 for 233, period 25 certifies nothing at any budget tested (best 0.5745 on 275 runes), and no budget "
         "recovers a period-19 plant on a 75-rune block. Lengths 16 to 18 at 2048 restarts land at 0.983 to 0.996 - near "
         "recovery, below the gate - so the ladder's unmeasured cells above 15 are a property of the search, not of the "
         "corpus.",
    detail="This is the number that decides where future periodic work goes, and it is non-monotonic in block length, "
           "which is the part worth flagging: the 275-rune plants are harder than the 233-rune ones at both 19 and 22 "
           "(0.9927 and 0.7273 against 1.0000), so a longer block is not automatically a better-measured one and the "
           "bucketing has to stay. Two consequences follow for the map. The cheap direction is to certify at a budget that "
           "buys the bucket: 512 restarts is enough for 233 runes at period 19 in 36 s, and 2048 costs 151 s for the same "
           "block, which is why the 128-restart runs reported 194 unmeasured cells at 13-18. The expensive direction is "
           "closed: 2048 restarts and 400 s of climbing buy 0.03 of recovery at period 25, so extending the ladder further "
           "by spending compute is not a plan - the periods above 20 are the lag screen's business, and its power at those "
           "periods is 0.00 under the retry filter (K-INST-240), which is the honest reason the long-period class stays "
           "untested rather than excluded.",
    evidence=["analysis/lane_581_reach_L19.json", "analysis/lane_581_reach_L22.json", "analysis/lane_581_reach_L25.json",
              "analysis/lane_581_reach.py"],
    exp="EXP-584-LADDER-REACH")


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
