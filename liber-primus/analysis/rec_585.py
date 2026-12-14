"""A trigger sweep with a permutation null: twenty-two candidate conditions, and no rule among them.

Four one-at-a-time guesses had already failed to explain tier 1's 51 extra key symbols, so this asks the question properly. Every
boolean feature in a family of twenty-two is computed at all 1 881 plaintext positions, and each is scored by how many of the 51
extras it covers against how many it covers when 51 positions are drawn at random from the same text, ten thousand times. Two
features with different base rates cannot be compared by raw counts, so the family-wise number is the smallest per-feature p
compared with the smallest p a random draw reaches - twenty-two tests will always produce a winner, and this says whether the
winner is one.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-624-C20-EXTRA-TRIGGER-SWEEP", lane="711",
    question="What condition spends tier 1's 51 extra key symbols? Four guesses have failed separately; does any of twenty-two "
             "candidate conditions cover them better than chance, once chance is measured and the family of tests accounted for?",
    method="Tier 1's plaintext, ciphertext and used key symbol were aligned per plaintext position from the step rule of "
           "EXP-619. Twenty-two boolean features were computed at every position, spanning arithmetic relations (cipher equals "
           "plain, key equals plain, key equals previous plain or cipher, cipher equals its predecessor one and two back, key "
           "equals its predecessor), alphabet classes (key or plaintext a vowel rune, key index odd, rune is F), and text "
           "structure (first, second, penultimate and last rune of a word, from a greedy longest-match segmentation, since the "
           "reading is spaceless). For each feature the null is the same count over 10 000 random draws of 51 positions; the "
           "family-wise statistic is the minimum per-feature p compared with the minimum p reached in each draw.",
    result="No condition explains them. The best feature is 'the key symbol at this position is a vowel rune': 22 of the 51 "
           "extras against 12.7 expected by chance, nominal p = 0.0019, family-wise p = 0.0218 - a real excess that nonetheless "
           "fails as a mechanism, because vowel key symbols are 470 of 1 881 positions and 22 of 51 extras is 43 % of them left "
           "unexplained, and because it says which positions are more likely, never when a duplication is spent. Everything else "
           "is flat: position at a word start 9 of 51 against 9.7 chance, word end 8 against 9.7, second rune 7 against 9.8, "
           "cipher below plain 23 against 21.1, cipher equal to its predecessor 0 against 0.4, plaintext doublet 0 against 1.7, "
           "key equal to its predecessor 0 against 0.0. No feature reaches its own 99th percentile except the vowel one.",
    verdict="negative", artifact="analysis/lane_711_trigger_sweep.json")

CLAIM = dict(
    id="K-INST-284", section="2. C20, the sealed benchmark", lane="711", epistemic="bounded",
    text="No single boolean condition among twenty-two explains tier 1's 51 extra key symbols, tested with a permutation null "
         "over 10 000 draws and a family-wise correction. The only excess is that the duplicated symbol sits on a vowel rune "
         "more often than chance (22 of 51 against 12.7, family-wise p = 0.022), and that is a bias in which positions are "
         "picked, not a rule for when a duplication is spent: 43 % of the vowel positions carrying an extra would still be "
         "unexplained by it.",
    detail="What this closes and what it leaves. Closed: every simple trigger we could state - ciphertext doublet avoided, "
           "plaintext doublet, key equal to its neighbour, arithmetic relation between key, plaintext and ciphertext, word "
           "boundaries, alphabet class - is excluded at measured power, because each was compared against its own measured base "
           "rate rather than against an assumption. Left: the vowel excess, which is a lead rather than a mechanism and could "
           "equally be an artefact of the duplication distribution (A 16, G 10, O 6, I 6, M 5, D 4, R 3, L 1) refracting through "
           "the vowel set. Also left: any trigger that needs the *previous* few symbols' history rather than a single predicate, "
           "and any trigger defined on the maker's source text rather than on the plaintext he committed - which the "
           "segmentation here only approximates, since tier 1's reading is spaceless. Reopens if: a two- or three-symbol "
           "condition is found that covers most of the 51, or the vowel excess survives conditioning on letter.",
    evidence=["analysis/lane_711_trigger_sweep.py", "analysis/lane_711_trigger_sweep.json", "analysis/lane_707_step_rule.json"],
    exp="EXP-624-C20-EXTRA-TRIGGER-SWEEP")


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
