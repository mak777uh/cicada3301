"""File the continuity read at one page boundary: calibrated at 1.0 nat, neutral on the corpus."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-586-CONTINUITY-PAIR", lane="591",
    question="K-STAT-19 concluded the stream runs continuously across the body, which makes every index-0 read in this map "
             "the wrong slice for every block but the first. The whole-body version does not scale (K-INST-244 stops at "
             "period 4). At one page boundary it does: does carrying the stream index across the boundary read the corpus "
             "where restarting cannot?",
    method="Two arms, plants first. Power: a 501-rune pair enciphered with one continuous generator stream, decoded twice - "
           "with the index carried across the boundary, and with both halves restarted at 0 - so the gain of carrying is "
           "measured on data that was built that way. Corpus: all 53 adjacent pairs of unsolved blocks, both reads, for 6 "
           "families x seeds 0-24 x 2 signs = 300 cells, the bar being the carried decode of the plant.",
    result="Power: carried -11.6713, both halves restarted -12.6669, so carrying the index is worth 0.9956 nats when the "
           "stream really is continuous. Corpus: the best gain over 300 cells is -0.0750 nats (mt19937, seed 6, sign -1), "
           "and that cell's carried read is -13.8674 against a bar of -11.6713, i.e. 2.196 nats short. No cell shows a "
           "gain anywhere near the plant's.",
    verdict="negative", artifact="analysis/lane_591_continuity_pair.json")

CLAIM = dict(
    id="K-INST-245", section="3. Instruments and their limits", lane="591", epistemic="bounded",
    text="Carrying the keystream index across a page boundary - the smallest form of K-STAT-19's continuity - reads "
         "nothing on the body: over 6 families, seeds 0 to 24, both signs and all 53 adjacent block pairs, the best gain "
         "over the restart-at-zero read is -0.0750 nats, where a pair built with a continuous stream gains +0.9956. So "
         "for the six generator families the block boundary is not where the stream is being broken, and an index-0 read "
         "is not what is hiding a key in that class.",
    detail="The instrument is what makes this a result rather than a shrug, and the instrument is cheap: the same decode "
           "with the index carried and with it restarted, compared on the same pair, so the statistic has no dependence on "
           "block length or on the plaintext's own quality, and a wrong family sits at zero by construction (-0.075 is one "
           "such). It also fixes what would otherwise be a systematic hole: every family in this map was closed on reads "
           "that restart at zero, and a single continuous stream is exactly the hypothesis under which those reads were "
           "looking in the wrong place. Bounded by the seed range (0 to 24, against 0 to 5 in the grid of K-INST-187), by "
           "the pair being the unit - a drift that accumulates over three or more boundaries is invisible here - and by "
           "the families themselves, which are six PRNGs and not the space of streams.",
    evidence=["analysis/lane_591_continuity_pair.json", "analysis/lane_591_continuity_pair.py"],
    exp="EXP-586-CONTINUITY-PAIR")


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
