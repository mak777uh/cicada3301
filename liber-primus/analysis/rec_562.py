"""File the last two claims of the turn (EXP-595 and K-INST-254 are already in)."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

CLAIMS = [
    dict(id="K-INST-255", section="3. Instruments and their limits", lane="620", epistemic="established",
         text="The strict key-skip filter is not tier 1's filter: its deterministic decode reads at noise (-6.95 score_norm "
              "against -4.0 for English) at every rotation and both signs, matches none of the 19 blocks, and is "
              "self-inconsistent at the corpus's own doublets, so the filter is probabilistic - about 83%, as this project "
              "measured on LP2 itself.",
         detail="Filed as a closed variant, because it was the one reading that would have made decryption free of "
                "statistical choices and would have explained the residual 8% as nothing but repair guesswork. The "
                "self-inconsistency is the sharper evidence: a deterministic rule would have to fire at every doublet, and "
                "it fires at a minority of them. What remains is a genuinely random filter with a secret probability, which "
                "is why the exact plaintext is not recoverable by path-fitting alone.",
         evidence=["analysis/lane_620_strict_filter.json"],
         exp="EXP-595-C20-STRICT-FILTER"),
    dict(id="K-INST-256", section="3. Instruments and their limits", lane="613-621", epistemic="established",
         text="The book is not a mechanical oracle: 'ciphertext minus book is one of the eight key runes' is true by chance "
              "at 28% of positions, so a cursor-free alignment reports 84.6% explained on the real passage against 18-27% on "
              "nulls, yet only 3 of its 36 long runs follow the key's cyclic order - the excess is real, the path is not "
              "recovered.",
         detail="This is the fifth self-referential reference value this map has caught, and the subtlest: unlike a screen "
                "scored against its own corpus, the null here was measured and the number still misleads, because a 28% "
                "per-position chance rate is high enough that a search over cursor positions can build long 'matches' out of "
                "coincidence. The lesson for the tier is concrete: an explained fraction is evidence of a correct plaintext "
                "only if the key's cyclic order is followed inside the runs, and it is not.",
         evidence=["analysis/lane_621_filter_rule.json", "analysis/lane_613_travel.json"],
         exp="EXP-594-C20-TIERS-ALL"),
]


def main():
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
