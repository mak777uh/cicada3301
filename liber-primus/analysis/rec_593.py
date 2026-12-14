"""Tiers 2 and 3 against every word in the language: a null that finally means something.

The keyword sweep over the withheld tiers was withheld because it could not recover tier 1 from MARIGOLD. That control now exists
(EXP-635: the word model ranks MARIGOLD first of 57 candidates by 1.7 nats, and by 5.1 at the cheap stage-one settings,
EXP-636), so the same screen was run over all 312 976 lexicon words of length 4-12, forked over twelve cores - four minutes a tier
instead of twenty-one, which is PROTOCOL 1a in practice - with the top 1 500 re-scored at width 32 and the top 10 decoded and
hashed.

Both withheld tiers come back empty, and the way they come back empty is informative: the best candidate on tier 2 scores -3.955
(DESMOSITE) and on tier 3 -4.110 (BEDQUILTS), while the true key on tier 1 scores -2.319 at the same setting and every one of 55
impostors there falls between -4.00 and -19.49. The best word in the language on either withheld tier sits at the top edge of the
impostor band, not at a true-key score, and none of the twenty decoded candidates matches a single committed block.

That statement has strict boundaries, and they are the point of filing it: it covers a single dictionary word of four to twelve
letters used as a repeating cycle, with duplications free and interrupters at the printed F. It says nothing about a key of
several words, a key longer than twelve, a key that is not a word, or a different construction - and the two tiers evidently use
one of those, since the maker's own tier 1 does not.

EXP-639 is the soundness check that lets the sweep be trusted at all: the forked screen reproduces the serial screen exactly, on
six real candidates at full width.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-637-C20-TIER2-KEYWORD-SWEEP", lane="735",
        question="Is tier 2's key a single English word of length 4-12, used as MARIGOLD is used on tier 1?",
        method="All 312 976 lexicon words of length 4-12 were scored on tier 2's ciphertext at width 4 over the first 300 printed "
               "runes, forked over twelve cores (1 400 words/s, four minutes), the best 1 500 re-scored at width 32 over the whole "
               "ciphertext, and the best 10 decoded with paths carried and every hundred-rune block hashed against tier 2's "
               "commitments. The control is the same pipeline on tier 1, where the answer is known.",
        result="Empty, at the top of the impostor band rather than at a true-key score. Best stage-2 score -3.955 (DESMOSITE), "
               "then -4.019 (UNINTERESTED), -4.034 (DEDUCTIBLES), -4.036 (SOCIOLOGESE); 0 of 19 committed blocks for every one of "
               "the top 10, and no whole-text match. On tier 1 the same screen puts the true key at -2.319 and the impostor band "
               "at -4.00 to -19.49, so no word of the language reads tier 2 like a key reads tier 1.",
        verdict="negative", artifact="analysis/lane_735_tier2.json"),
    dict(
        id="EXP-638-C20-TIER3-KEYWORD-SWEEP", lane="735",
        question="Is tier 3's key a single English word of length 4-12?",
        method="Identical pipeline and settings to EXP-637, on tier 3's 1 555 printed runes.",
        result="Empty the same way. Best stage-2 score -4.110 (BEDQUILTS), then -4.115 (STUPEFY), -4.148 (HISTOCYTE); 0 of 19 "
               "blocks for the top 10 and no whole-text match. The best word in the language again sits at the top edge of tier "
               "1's impostor band, 1.8 nats below what the true key scores there.",
        verdict="negative", artifact="analysis/lane_735_tier3.json"),
    dict(
        id="EXP-639-C20-FORK-EQUIVALENCE", lane="736",
        question="Does the forked screen compute the same statistic as the serial one, so that the sweep's numbers can be trusted?",
        method="Six real candidates - MARIGOLD, DESMOSITE, BEDQUILTS, STUPEFY, UNINTERESTED, OVERSTATES - scored on tier 2 at width "
               "32 over the whole ciphertext, first in one process, then through analysis/parallel.py over six forked workers, "
               "compared at six decimal places.",
        result="Identical to the last digit on all six: DESMOSITE -3.954815, UNINTERESTED -4.018577, OVERSTATES -4.051703, "
               "MARIGOLD -4.160858, BEDQUILTS -4.144377, STUPEFY -4.272923 in both. The speed-up did not touch the statistic.",
        verdict="pass", artifact="analysis/lane_736_fork_equivalence.json"),
]

CLAIMS = [
    dict(
        id="K-INST-293", section="2. C20, the sealed benchmark", lane="735", epistemic="bounded",
        text="Neither withheld tier has a single English word of four to twelve letters for a key. Swept over 312 976 words with a "
             "screen that recovers MARIGOLD from the lexicon it contains - first, by 1.7 to 5.1 nats - tier 2's best candidate "
             "scores -3.955 and tier 3's -4.110 against the true key's -2.319 on tier 1, and no candidate matches one of the "
             "nineteen committed blocks. The null is now informative, which the earlier quadgram sweep's was not.",
        detail="What this rules out and what it leaves. Ruled out: a key that is one dictionary word of length 4-12, used as a "
               "repeating cycle with duplications free and interrupters at the printed F - the construction that reads tier 1. "
               "Left open, and now the whole of the problem for these tiers: a key of several words, a key longer than twelve "
               "letters, a key that is not a word at all, or a different construction for the withheld tiers than for the "
               "published one. The screen's own boundary is measured rather than assumed: on tier 1 the impostor band is -4.00 "
               "to -19.49 and the truth -2.319, so a key of the tier-1 kind would have stood out; both tiers' best sit at the "
               "band's top edge. Reopens if: any of those four shapes is tried and reaches a committed block.",
        evidence=["analysis/lane_735_tier2.json", "analysis/lane_735_tier3.json", "analysis/lane_736_fork_equivalence.json",
                  "analysis/lane_735_tier2.log", "analysis/lane_735_tier3.log"],
        exp="EXP-637-C20-TIER2-KEYWORD-SWEEP"),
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
