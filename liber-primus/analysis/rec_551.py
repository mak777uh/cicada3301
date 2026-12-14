"""File the lag screen: what it reaches, what it is worth, and the spike that dissolved under its own null."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-582-LAGSCREEN", lane="583/584/585",
    question="The climb cannot certify a period past about twenty (K-INST-239, lane 581). A coincidence screen at lag L "
             "costs nothing and reaches any period: positions L apart share a key rune under a period-L key, so they are "
             "equal exactly when the plaintext runes are. What is the screen's power in a 29-rune alphabet, and what does "
             "it read on the body?",
    method="Two plaintext models for the power measurement - the library's bigram-collapsed transliteration of the KJV "
           "and a letter-for-letter one with F dropped - because the screen's signal is the plaintext's own coincidence at "
           "the true lag and that depends on how much structure the transliteration leaves. Plants enciphered the book's "
           "way at lengths 6 to 320, with and without the retry filter at its measured 0.82 firing rate. Null: the largest "
           "lag statistic over 2..400 on 400 independent-key plants, which is the multiple-testing threshold the screen "
           "must beat. Corpus: the body core, 12 441 runes over 54 blocks.",
    result="The plaintext's coincidence at lag L is 0.055 to 0.085 in both models against 0.0345 uniform, so the screen's "
           "signal is real and large: z = +21 to +31 on the body's length. Power is 1.00 up to length 40 with the filter "
           "in place, 0.40 at 80 and 0.00 from 160 - the filter shifts the cursor by one at roughly 2.8 % of positions, so "
           "over L runes it accumulates 0.028 L shifts and a 160-rune alignment is destroyed almost surely. Without the "
           "filter power is 1.00 at every length to 320. The body's largest statistic over 2..400 is z = +3.919 at lag "
           "365, against a stream-null maximum of 3.02 +- 0.39.",
    verdict="negative", artifact="analysis/lane_583_lagscreen.json")

EXP2 = dict(
    id="EXP-583-LAG365", lane="586/587/588",
    question="z = +3.919 at lag 365 is above the largest statistic any of 400 independent-key plants produced. Is it a "
             "period, duplicated content, or the maximum of 399 correlated statistics?",
    method="Three pre-registered tests on the one lag. Sharpness: a period-365 key elevates lag 365 and no other lag below "
           "730, so the neighbourhood 350-380 must be quiet. Halves: the elevation must appear in both halves of the "
           "concatenation, split by position parity so each half spans the whole book. Then the null the earlier lanes "
           "should have used: within-block shuffles, 400 plants, which preserve every block's rune marginal exactly and "
           "with it the cross-block coincidence term sum_v pi1(v) pi2(v) that a single continuous plant cannot reproduce. "
           "Finally the multiples, 730 and 1095, which a real period must also elevate.",
    result="Sharpness and halves both pass, and the excess is spread evenly over block pairs rather than concentrated in "
           "one, so no duplicated passage. But the third test fails and takes the finding with it: against within-block "
           "shuffles the same lag reads 0.686 +- 1.085, so the body's 3.919 sits 3.0 sd above the *lag-specific* null "
           "(p = 0.0025) while the whole-screen maximum under that null is 3.741 +- 0.388, so the body's maximum is 0.18 "
           "of one sd above the null's typical maximum: p = 0.25. The multiples decay rather than repeat (3.919, 1.629, "
           "0.399), which no period does.",
    verdict="negative", artifact="analysis/lane_588_shuffle_null.json")

CLAIM1 = dict(
    id="K-INST-240", section="4. Mechanism recovery", lane="583", epistemic="bounded",
    text="A lag-coincidence screen reaches every period the climb cannot, and its power is now measured: the plaintext's "
         "coincidence at the true lag is 0.055 to 0.085 against 0.0345 uniform, worth z = +21 to +31 on the 12 441-rune "
         "body; power is 1.00 up to period 40 with the retry filter in place, 0.40 at 80 and 0.00 from 160, because the "
         "filter shifts the cursor at 2.8 % of positions and destroys a long alignment; without the filter power is 1.00 "
         "to 320. On the body it reads nothing: the largest statistic over lags 2 to 400 is 3.919, and the whole-screen "
         "maximum of its own shuffle null is 3.741 +- 0.388, p = 0.25.",
    detail="This is the first instrument in this map that reaches past period 20 at all, and the price is visible in the "
           "same table: the retry mechanism that K-INST-222 established is exactly what blinds it. That is worth keeping "
           "because the two instruments fail in opposite directions - the climb is strong on short periods and cannot "
           "certify anything past 20, while the screen is blind past 160 and sharp below 40 - so between them the range 2 "
           "to 400 is covered once, with 40 to 160 the only zone where the screen is weakened but not blind. Bounded by "
           "the plaintext model: both models are English transliterated into Gematria Primus, and a plaintext in another "
           "register, or one whose transliteration is flatter than these, lowers the signal proportionally, which is why "
           "the power numbers are reported rather than the verdict alone.",
    evidence=["analysis/lane_583_lagscreen.json", "analysis/lane_585_lagscreen_null400.json",
              "analysis/lane_583_lagscreen.py"],
    exp="EXP-582-LAGSCREEN")

CLAIM2 = dict(
    id="K-INST-241", section="4. Mechanism recovery", lane="588", epistemic="established",
    text="No periodic key with a period of 400 or less survives on the body: the lag screen's largest statistic is "
         "z = +3.919 at lag 365 and the maximum that within-block shuffles of the same corpus produce is 3.741 +- 0.388, "
         "so p = 0.25 and the body does not exceed what 399 correlated lag statistics generate by chance. The apparent "
         "spike at 365 dissolves on every test that a real period passes: its multiples decay instead of repeating "
         "(3.919, 1.629, 0.399) and its excess is spread evenly across block pairs rather than carried by one passage.",
    detail="Recorded because the tempting reading is the wrong one and three of the four tests encouraged it. Lag 365 "
           "passed the sharpness test, passed the both-halves test, and beat 400 of 400 independent-key plants - and it is "
           "still nothing, because all three of those tests share one blind spot: they treat the 12 076 pairs at lag 365 as "
           "12 076 independent observations, while in fact they come from 54 blocks and the statistic between two blocks "
           "depends on their marginals through sum_v pi1(v) pi2(v). The correction is not a formula but a null: shuffle "
           "each block within itself, which holds every marginal fixed while destroying any relation the enciphering "
           "created. It moves the whole-screen threshold from 3.02 to 3.74 - 0.72 of a z - and that is exactly the gap the "
           "spike lived in. Established rather than bounded because the statement is about the corpus and its own "
           "shuffles, with no external model assumed.",
    evidence=["analysis/lane_588_shuffle_null.json", "analysis/lane_586_lag365.json",
              "analysis/lane_587_lag365_localise.json"],
    exp="EXP-583-LAG365")

CLAIM3 = dict(
    id="K-INST-242", section="3. Instruments and their limits", lane="588", epistemic="established",
    text="A lag statistic computed on a concatenation of blocks must be nulled by shuffling each block within itself. A "
         "single continuous independent-key plant has no block marginals and therefore no cross-block coincidence term, "
         "so it understates the whole-screen maximum by 0.72 of a z (3.02 against 3.74), and that gap is wide enough to "
         "turn a p = 0.25 fluctuation into an apparent p = 0.0025.",
    detail="This is the fifth member of one family the map now holds: the pooled bar (K-INST-236), the selection bias of "
           "fitting unshuffled and scoring shuffled (the 46-of-56 effect), the wrong-kind plant (a generator stream judging "
           "a periodic search), the absent null for a maximum over many statistics, and now the null that ignores "
           "clustering. Each one failed in the same direction - it made a statistic look better than it was - and the "
           "cheapest defence is a rule rather than a lesson: the null is the same quantity computed on objects that share "
           "the data's structure and nothing else.",
    evidence=["analysis/lane_588_shuffle_null.json", "analysis/lane_583_lagscreen.py"],
    exp="EXP-583-LAG365")


def main():
    for exp, claim in ((EXP1, CLAIM1), (EXP2, CLAIM2)):
        subprocess.run(LED + ["experiment", "--id", exp["id"], "--question", exp["question"], "--method", exp["method"],
                              "--result", exp["result"], "--verdict", exp["verdict"], "--artifact", exp["artifact"],
                              "--lane", exp["lane"]], check=True)
    for claim in (CLAIM1, CLAIM2, CLAIM3):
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
