"""Depth two: 231 pairs of the single-predicate features, exact hypergeometric null, and still nothing.

The class left open by EXP-624 was conditions needing two symbols of history. Pairing every feature with every other gives 231
candidates plus the 22 singles; fishing 253 tests hard is exactly how a project convinces itself of a rule that is not there, so
the null here is the exact upper tail of a hypergeometric (which needs no simulation) and the correction is Bonferroni over all
253 - p < 0.00020 rather than an unstated 99th percentile.

The best pair is "the ciphertext fell below the plaintext and the key symbol is a vowel": 8 of the 51 extras against 1.8 expected,
p = 0.000354. It does not pass - it needs to be a factor of 1.8 smaller - and even if it had passed it would explain 8 of 51.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-625-C20-EXTRA-TRIGGER-DEPTH2", lane="712",
    question="Single predicates do not explain tier 1's 51 extra key symbols (EXP-624). Does any conjunction of two of them - "
             "a condition that needs two symbols of history rather than one - cover them better than chance, under an exact null "
             "and a correction for the size of the search?",
    method="The twenty-two single-predicate features of EXP-624 were paired with each other, giving 231 conjunctions plus the 22 "
           "singles (253 features). For each feature the null is exact rather than simulated: with the feature present at K of "
           "N = 1881 positions, the number of the 51 extras it covers is hypergeometric, and the p is that distribution's exact "
           "upper tail, summed in log-space. Fisher's correction is Bonferroni over all 253 tests, so the bar is p < 0.05/253 = "
           "0.00020.",
    result="Nothing passes. The best of 253 is 'ciphertext below plaintext AND the key symbol is a vowel': 8 of the 51 extras "
           "from 68 positions, 1.8 expected, p = 0.000354 - a factor of 1.8 short of the corrected bar, and it covers 16 % of the "
           "extras, so even a pass would not be a mechanism. Next: the vowel feature alone (22 of 51, p = 0.0031), then "
           "'key equals previous cipher AND the cipher is F' with a single occurrence, which is the noise floor. The depth-two "
           "class is empty at this power, and the bar is stated so a future run does not have to guess what 'significant' meant.",
    verdict="negative", artifact="analysis/lane_712_depth_two.json")

CLAIM = dict(
    id="K-INST-285", section="2. C20, the sealed benchmark", lane="712", epistemic="bounded",
    text="No conjunction of two of the twenty-two single-predicate features explains tier 1's 51 extra key symbols: of 253 "
         "candidates under an exact hypergeometric null and Bonferroni correction (bar p < 0.00020), none passes, and the best - "
         "ciphertext below plaintext together with a vowel key symbol - reaches only p = 0.000354 while covering 8 of the 51.",
    detail="What this closes: the class of triggers that needs one extra symbol of history on top of a single predicate. With "
           "EXP-624 this means the extra symbols are not produced by any condition on one or two of (plaintext rune, ciphertext "
           "rune, key symbol, position in a word) - the whole space of simple local rules is now excluded at a measured, "
           "corrected bar rather than by inspection. What remains open is narrower and harder: conditions on three or more "
           "symbols (22^3 plus mixed lengths, where the Bonferroni bar becomes brutal and a different strategy - a likelihood "
           "model rather than a significance hunt - is needed); triggers defined on the maker's *source* text, which we only "
           "approximate through a greedy segmentation because the reading is spaceless; and the possibility that the extra "
           "symbols carry no condition at all, i.e. that the maker's key stream was simply generated with a random duplication "
           "probability near 2.7 % per symbol. The last of those is not excluded and cannot be excluded by a trigger hunt - it "
           "is the null hypothesis this hunt has been failing to reject. Reopens if: a three-symbol condition covers a large "
           "share of the 51, or the duplication rate is shown to vary with position in a way a per-symbol draw cannot produce.",
    evidence=["analysis/lane_712_depth_two.py", "analysis/lane_712_depth_two.json", "analysis/lane_711_trigger_sweep.json"],
    exp="EXP-625-C20-EXTRA-TRIGGER-DEPTH2")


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
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
