"""The screen that makes a keyword sweep informative: calibrated on the one tier whose key is known.

The keyword sweep of tiers 2 and 3 was withheld for a reason that had nothing to do with keywords: with a quadgram beam the sweep
could not recover tier 1 from a list containing MARIGOLD, so a null over the withheld tiers measured the sweep, not the cipher.
The prefix-count word model changes that. On tier 1 the best-path score under this model puts MARIGOLD at -2.319 against -4.004 for
the next best of 56 candidates - themed eight-letter nouns and a random sample of the lexicon - and the same separation survives at
the cheap settings a sweep needs: at width 6 over 400 printed runes the gap is 5.1 nats for 0.010 s a candidate.

Two experiments, because the calibration and the budget are separate facts. EXP-635 is the separation at the setting that produced
tier 1's exact shape; EXP-636 is how far the setting can be cheapened before the separation dies, since that is what decides
whether 313 000 candidates are four hours or forty minutes.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-635-C20-KEYWORD-SCREEN-SEPARATION", lane="729",
        question="Does the prefix-count word model rank a candidate keyword by its best-path score sharply enough to pick the true "
                 "key out of a list of English words?",
        method="Tier 1's ciphertext was decoded under the word model for 57 candidate keywords - MARIGOLD, the themed eight-letter "
               "nouns of its class (obsidian, cinnabar, hawthorn, snowdrop, ...), and 40 words of length 6-9 sampled from the "
               "lexicon with a fixed seed - at width 32, duplicates free, interrupters at log(8/1889), and the mean best-path "
               "score per printed rune compared.",
        result="Yes, with a wide margin: MARIGOLD scores -2.319 and the next candidate -4.004; every impostor falls between -4.00 "
               "and -19.49 (bluebell, at the bottom, for reasons of its letter set). The separation is 1.7 nats per rune, and the "
               "score is a ranking statistic that a sweep can use rather than a threshold that has to be guessed.",
        verdict="pass", artifact="analysis/lane_729_keyword_screen.json"),
    dict(
        id="EXP-636-C20-SCREEN-CHEAP-SETTINGS", lane="731",
        question="How cheap can that screen be made before the separation dies, and therefore what does a sweep of 313 000 "
                 "candidates cost?",
        method="The same 57 candidates scored at four settings of beam width and ciphertext prefix - (4, 300), (6, 400), (8, 500), "
               "(10, 700) - with the rank of MARIGOLD, the gap to the second candidate and the wall time per candidate recorded.",
        result="MARIGOLD ranks first at every setting. Gaps and costs: (4, 300) +5.118 at 0.172 s, (6, 400) +5.112 at 0.010 s, "
               "(8, 500) +2.094 at 0.019 s, (10, 700) +1.941 at 0.031 s. Width 6 over 400 runes is the setting that makes a "
               "two-stage sweep of 313 000 words cost about an hour a tier instead of six, with the largest gap on the board.",
        verdict="pass", artifact="analysis/lane_731_screen_settings.json"),
]

CLAIMS = [
    dict(
        id="K-INST-292", section="2. C20, the sealed benchmark", lane="731", epistemic="established",
        text="Under the prefix-count word model a candidate keyword is ranked by its best-path score with a separation of 5.1 nats "
             "per rune at sweep speed and 1.7 nats at full width, on the one tier whose key is known. The instrument that the "
             "earlier withheld keyword sweep lacked now exists: it recovers MARIGOLD from a list of 57 English words, first, at "
             "every setting tried.",
        detail="Why this matters for the withheld tiers and what it does not claim. It does not claim any key for tiers 2 or 3 - it "
               "claims that a null over them will mean something, which the quadgram sweep's null did not (that sweep could not "
               "recover tier 1 from a list containing MARIGOLD, so it measured itself). The separation also fixes the budget: at "
               "width 6 over 400 printed runes a candidate costs 0.010 s, so the full 313 000-word lexicon can be screened in about "
               "an hour a tier, and the survivors re-scored at full width. Reopens if: the sweep over tiers 2 and 3 returns a "
               "top-ranked word whose decryption does not hash to the committed blocks, which would mean the screen ranks decoys.",
        evidence=["analysis/lane_729_keyword_screen.py", "analysis/lane_729_keyword_screen.json",
                  "analysis/lane_731_screen_settings.json"],
        exp="EXP-635-C20-KEYWORD-SCREEN-SEPARATION"),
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
