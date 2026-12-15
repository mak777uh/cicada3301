"""Record the two lanes that put the doublet anomaly on a known-plaintext baseline and validate its arithmetic on a solved page.

EXP-688 measures the doublet rate of streams that are known to be plaintext - the solved pages' transliteration, the C20 tier-1 read, real
English - each against a shuffle of its own symbols, and puts the corpus on the same metric. EXP-689 does the same for the page whose
construction is recorded (AN END, prime-totient keystream), where the difference arithmetic can be checked against an answer.

Together they add one correction and one trust anchor. The correction: adjacent repeats are already suppressed about twofold in ordinary
writing, so frequency skew alone puts any real text well above 1/29, and the corpus is 2.4 times further depleted than the plaintext witness -
which is the figure to quote, not "seventeen sigma below chance". The trust anchor: the difference arithmetic reproduces the solved page to
0.0011 over 84 adjacencies with no free parameter, so the formula behind every recent exclusion holds on ground truth, and the solved
ciphertext is not depleted (0.728 of its own shuffle against the corpus's 0.192), so depletion separates LP2's construction from one whose
answer is known.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-688-PLAINTEXT-DOUBLET-BASELINE", lane="775",
         question="What is the doublet rate of a rune stream known to be plaintext, and what does that make of the corpus's deficit?",
         method="Four known-plaintext witnesses - the solved pages' transliteration (1 768 runes), the C20 tier-1 read (1 859 runes), and real "
                "English at both lengths - plus the corpus, each compared with 400 shuffles of its own symbols, which is the only null that "
                "holds letter frequencies fixed.",
         result="Ordinary writing is already depleted, and the corpus is depleted further. Ratios to own shuffle: solved plaintext 0.458 "
                "(0.02773, z -6.28), C20 read 0.591 (0.03391, z -4.21), English 0.404 (0.02617, z -18.59), corpus 0.192 (0.00664, z -17.40). So "
                "the corpus is 2.4 times further depleted than the plaintext witness, and the correction is to state it that way: the uniform "
                "1/29 baseline remains the right one for a ciphertext, because a key randomises plaintext differences back toward uniform, but "
                "'seventeen sigma below chance' is a statement about uniform symbols and not about text.",
         verdict="negative", artifact="analysis/lane_775_lp1_doublet_rate.json"),
    dict(id="EXP-689-SOLVED-PAGE-ARITHMETIC", lane="776",
         question="Does the difference arithmetic that every recent exclusion rests on reproduce a page whose construction is known?",
         method="The AN END page (85 runes) decrypted with the prime-totient keystream, verifying the plaintext starts ANENDWITHINTHEDEEPWEB; "
                "then the ciphertext rate predicted from the plaintext's difference mass evaluated at the key's own differences, against the "
                "observed rate, plus a joint table of plaintext and ciphertext doublets and a 2 000-shuffle null for every stream.",
         result="The arithmetic holds: predicted 0.02494 against observed 0.02381, a delta of -0.0011 over 84 adjacencies, with no fitted "
                "parameter. The joint table shows 0 positions where both repeat, 3 plaintext-only, 2 ciphertext-only, 79 neither - the "
                "construction creates as many doublets as it removes at this length. And the solved ciphertext is not depleted: 0.728 of its "
                "own shuffle against the corpus's 0.192, while its plaintext sits at 0.656 and the PARABLE plaintext at 0.166.",
         verdict="pass", artifact="analysis/lane_776_solved_page_doublets.json"),
]

CLAIMS = [
    dict(id="K-INST-332", section=SEC, lane="775", epistemic="established",
         text="Plaintext in runes is already depleted about twofold below its own symbol shuffle (solved pages 0.458, C20 read 0.591, English "
              "0.404), so the uniform 1/29 baseline is right for a ciphertext but wrong for a text; against that corrected baseline the corpus "
              "sits at 0.192 and is 2.4 times further depleted than every known-plaintext witness.",
         detail="Why established. Four witnesses in the same transliteration, each with 400 shuffles of its own symbols so letter frequencies "
                "are held fixed, and the corpus placed on the same metric rather than compared with a uniform stream. What it settles: the "
                "anomaly's size, stated in a form that is about text rather than about uniform symbols, and the fact that language does not "
                "explain the corpus. What it does not settle: what removes the further factor of 2.4 - the venue is the construction, and the "
                "arithmetic that constrains possible constructions is validated on the solved page in EXP-689. A caution attached to the "
                "witnesses themselves: 1 768 and 1 859 runes are small, so their individual ratios carry a couple of percent of sampling "
                "noise; the direction is consistent across all three and the corpus is far outside their range. related: EXP-688, EXP-689, "
                "K-INST-327, K-INST-331.",
         evidence=["analysis/lane_775_lp1_doublet_rate.py", "analysis/lane_775_lp1_doublet_rate.json"],
         exp="EXP-688-PLAINTEXT-DOUBLET-BASELINE"),
    dict(id="K-INST-333", section=SEC, lane="776", epistemic="established",
         text="The doublet difference arithmetic is validated on a solved page: for AN END decrypted with the prime-totient keystream, the rate "
              "predicted from the plaintext's difference mass at the key's own differences is 0.02494 against an observed 0.02381 (delta "
              "-0.0011 over 84 adjacencies, no fitted parameter), and that solved ciphertext is not depleted - 0.728 of its own shuffle against "
              "the corpus's 0.192.",
         detail="Why established. A page whose construction and plaintext are both recorded, so the prediction is a calculation rather than a "
               "fit, and the decryption is verified by its first runes (ANENDWITHINTHEDEEPWEB) before any statistic is taken. What it settles: "
               "the formula behind K-INST-327's floors, the filter calibration and the deficit exclusions reproduces ground truth, so those "
               "results gain an independent check they did not have; and depletion is a distinguishing property of LP2's construction rather "
               "than of Liber Primus ciphertext in general. What it does not settle: which construction produces depletion - one solved page of "
               "85 runes cannot rule out that the totient keystream also depletes at LP2's scale, only that it does not at this one. related: "
               "EXP-689, K-INST-327, K-INST-331, K-INST-332.",
         evidence=["analysis/lane_776_solved_page_doublets.py", "analysis/lane_776_solved_page_doublets.json"],
         exp="EXP-689-SOLVED-PAGE-ARITHMETIC"),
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
