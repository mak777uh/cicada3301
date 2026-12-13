"""Withdraw K-INST-228 and file the per-block column the correct way round."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-572-C9-SIGN-PLANT", lane="572",
    question="Lanes 567 and 571 reported that the C9 reader has no power on 26 of 54 blocks, and K-INST-228 attributed it "
             "to the family. Reading `c9_vnull_luxia.decode` shows it computes p = (C + sign*K), so a sign +1 cell must be "
             "planted as C = p - K while every lane here planted C = p + K. Which explanation survives: the family, or the "
             "orientation of the plant?",
    method="Re-plant the same 78 cells - 26 blocks x three families at sign +1 - twice in the same run: once with the "
           "backwards encoder and once with the encoder that inverts the reader's own convention, each decoded with the "
           "same reader and the same six seeds. The two recoveries are then compared cell for cell, so the explanation is "
           "decided by the instrument rather than by argument.",
    result="Backwards plant: 0 of 78 cells reach 0.90 recovery, median 0.048. Corrected plant: 78 of 78 reach 0.90, median "
           "1.0000, every one at exactly 1.0000. So the reader has full power at sign +1, the family has nothing to do with "
           "it, and the void bars were the plant's orientation.",
    verdict="pass", artifact="analysis/lane_572_c9_sign.json")

EXP2 = dict(
    id="EXP-573-C9-PERBLOCK-FINAL", lane="573",
    question="Row 5 wanted a per-block, length-matched plant column so the V-NULL negative stops depending on a pooled bar. "
             "Lanes 567 and 571 both tried it and both were wrong for the same reason. What is the column once the plant is "
             "built in the reader's own orientation?",
    method="For each of the 54 blocks, that block's best cell was taken from the stored 648-cell read, whatever family and "
           "sign it used, and a plant was built at the block's own length in the same orientation and family, decoded by the "
           "same reader over the same six seeds. Every block is judged against its own plant; a block whose plant fails to "
           "recover is named rather than averaged, and no pooled bar appears anywhere.",
    result="54 of 54 blocks have a sign-aware plant that recovers at 0.90 or better, with minimum recovery 1.0000 across the "
           "whole column. Block-local gaps: minimum 1.6229, median 1.9676, none within 1 nat, 39 of 54 within 2. No block "
           "is close to its own plant.",
    verdict="negative", artifact="analysis/lane_573_perblock_final.json")

CLAIM = dict(
    id="K-INST-231", section="4. Mechanism recovery", lane="572/573", epistemic="established",
    text="The C9 V-NULL negative is per-block unconditional over all 54 blocks, and K-INST-228 is withdrawn. The reader "
         "computes p = C + sign*K, so a sign +1 cell must be planted as C = p - K; every lane here planted C = p + K for "
         "both signs, which made half the bars void and produced the family effect, the length effect and the reader-defect "
         "story in turn. Re-planted correctly, 78 of 78 previously void cells recover at exactly 1.0000 against 0 of 78 "
         "backwards, and the full per-block column gives 54 valid blocks with a minimum local gap of 1.6229 nats (median "
         "1.9676, none within 1 nat, 39 within 2).",
    detail="Three diagnoses were filed and all three were the same bug. Lane 567 blamed the pooled bar and reported 28 of "
           "54 covered; K-INST-228 then blamed the family (ansi 8 of 15 void, drand48 9 of 12) and blamed the length "
           "hypothesis while correctly rejecting it; lane 571 tried to repair the gap by changing families and recovered 24 "
           "of 26 blocks, which looked like a fix and was in fact the sign - every one of the 26 void pages had a best cell "
           "at sign +1, and every valid page at sign -1. The lesson is generic and is the one this map keeps paying for: a "
           "plant and a decoder must agree on orientation, and a bare recovery number cannot tell you that they do. What "
           "stands after the correction: the negative covers all 54 blocks, each judged against a plant of its own length, "
           "family and orientation, with no pooled bar anywhere - which is exactly what row 5 asked for, reached by fixing "
           "the instrument rather than by narrowing the claim.",
    evidence=["analysis/lane_573_perblock_final.json", "analysis/lane_572_c9_sign.json",
              "analysis/lane_573_perblock_final.py", "analysis/lane_572_c9_sign.py"],
    exp="EXP-573-C9-PERBLOCK-FINAL", supersedes="K-INST-228")


def main():
    for e in (EXP1, EXP2):
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", e["lane"]], check=True)
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"], "--supersedes", CLAIM["supersedes"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
