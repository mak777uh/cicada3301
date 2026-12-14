"""File the 13-22 ladder re-read, and the fact that most of it is unmeasured rather than null."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-580-LADDER-13-18", lane="577/579",
    question="K-INST-236 read lengths 6 to 12 with length-bucketed, self-certifying bars. The ladder's own map claimed "
             "six to eighteen. What do 13 to 18 return at the same recipe and the same budget?",
    method="Same lane as K-INST-236: interrupters stripped, the 96.3 % core decoded by lane 533's batched climb at 128 "
           "restarts, every block judged against a plant of its own core-length bucket enciphered with a periodic key of "
           "the same length, and the bar certified through the decoder's own phase path before the block is scored.",
    result="324 cells, 0 hits. Length 13 is fully measured, 54 of 54, closest gap 1.2135 and median 1.8314; length 14 is "
           "45 of 54 measured, closest 1.5262 and median 1.8144; length 15 is 31 of 54, closest 1.7204 and median 1.8153. "
           "Lengths 16, 17 and 18 are 0 of 54 measured each: their bars do not certify at 128 restarts on any bucket, so "
           "all 162 cells are unmeasured rather than null. Arm A recovers the recipe's own plant at 0.9742 to 0.9957.",
    verdict="negative", artifact="analysis/lane_579_ladder_fskip.json")

CLAIM1 = dict(
    id="K-INST-238", section="4. Mechanism recovery", lane="577/579", epistemic="bounded",
    text="Lengths 13, 14 and 15 of the periodic ladder are null under the book's convention with certified bars: 130 "
         "measured cells, zero hits, closest gap 1.2135 at length 13 (median 1.8314), 1.5262 at length 14 over 45 blocks "
         "and 1.7204 at length 15 over 31. Lengths 16, 17 and 18 are not null but unmeasured - all 162 cells - because no "
         "bucket bar certifies at the lane's 128-restart budget.",
    detail="The distinction this claim is built to preserve is the one the map has been careless about: an unmeasured "
           "cell is not a negative. Read at one budget, the ladder appears to close six to eighteen; read with bars that "
           "certify themselves, 194 of its 324 cells in this range are simply outside the climb's reach, and the "
           "reachability is not uniform across lengths - 13 certifies in every bucket, 15 in one of four, 16 to 18 in "
           "none. The direction of the artefact also matters: an uncertified bar is usually *too low*, which converts "
           "blocks into false hits rather than hiding them, and that is exactly how the first version of this lane "
           "produced eight apparent hits at lengths ten to twelve. Bounded by the 128-restart budget, by the four buckets, "
           "and by the recipe itself, which recovers its own plant at 0.9742 to 0.9957 rather than at 1.0000 - a periodic "
           "key of length 13 on a 233-rune core is already hard for this climb.",
    evidence=["analysis/lane_579_ladder_fskip.json", "analysis/lane_577_ladder_fskip.py"],
    exp="EXP-580-LADDER-13-18")

EXP2 = dict(
    id="EXP-581-LADDER-19-22", lane="577/580",
    question="The ladder was never read past eighteen. A keyword can be a phrase rather than a word. Do lengths 19 to 22 "
             "return anything on the blocks whose bars certify at the same budget?",
    method="Same recipe and budget as K-INST-238, with lengths 19 to 22 in place of 13 to 18, checkpointed per cell and "
           "self-certifying per bucket before any block is scored.",
    result="216 cells, 62 measured, zero hits. Length 19 measures on 31 blocks - only the 250-rune bucket certifies - with "
           "closest gap 1.6121 and median 1.7126; length 20 measures on the same 31 with closest 1.5545 and median 1.6907. "
           "Lengths 21 and 22 certify in no bucket, so their 108 cells are unmeasured. Arm A recovers the recipe's plant "
           "at 0.9914 to 0.9957 at all four lengths.",
    verdict="negative", artifact="analysis/lane_580_ladder_fskip_19_22.json")

CLAIM2 = dict(
    id="K-INST-239", section="4. Mechanism recovery", lane="577/580", epistemic="bounded",
    text="Lengths 19 and 20 of the periodic ladder are null on the blocks long enough to be judged: 62 measured cells, "
         "zero hits, closest gaps 1.6121 and 1.5545 against bars that certify at 1.0000. They are measured on 31 blocks "
         "each, the 250-rune bucket, and nowhere else: lengths 21 and 22 certify in no bucket at 128 restarts and their "
         "108 cells are unmeasured.",
    detail="This is the first periodic read past eighteen that is not blind, and it is worth stating what it does not say. "
           "It does not say a 19- or 20-rune keyword is excluded for the book: it says it is excluded on the 31 longest "
           "blocks, with a bar certified on a plant of the same kind, and that the shorter 23 blocks cannot be judged at "
           "this budget at all. The arm A numbers also show why the bar has to be per length and per bucket rather than "
           "per lane: the recipe still recovers its own plant at 0.9914 to 0.9957, while the same climb cannot recover a "
           "bucket plant at 21 or 22 within 128 restarts - the recipe and the search are not the same measurement, and "
           "only the second one certifies a null.",
    evidence=["analysis/lane_580_ladder_fskip_19_22.json", "analysis/lane_577_ladder_fskip.py"],
    exp="EXP-581-LADDER-19-22")


def main():
    for exp, claim in ((EXP1, CLAIM1), (EXP2, CLAIM2)):
        subprocess.run(LED + ["experiment", "--id", exp["id"], "--question", exp["question"], "--method", exp["method"],
                              "--result", exp["result"], "--verdict", exp["verdict"], "--artifact", exp["artifact"],
                              "--lane", exp["lane"]], check=True)
        cmd = LED + ["claim", "--id", claim["id"], "--section", claim["section"], "--lane", claim["lane"],
                     "--epistemic", claim["epistemic"], "--text", claim["text"], "--detail", claim["detail"],
                     "--experiment", claim["exp"]]
        for ev in claim["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
