"""File the three-tier sweep, the rejected strict filter, and the book-oracle caution."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(id="EXP-594-C20-TIERS-ALL", lane="618",
         question="Tier 1 was readable and tiers 2-3 were never run. Does the same instrument read them, and is the "
                  "readable tier 1 a property of the corpus or of one lucky cell? Run all three under identical settings.",
         method="The climb instrument of lane 592/617 run over all three published tiers one after another at the same "
                "settings (key lengths 2-10, 1 024 restarts, one decoder, one prior), with the power arm disabled so the "
                "numbers are comparable and the run fits in one pass; each tier's file sha256 and printed rune count were "
                "checked against COMMITMENTS.json first, and every best cell was hashed the checker's way.",
         result="Tier 1: best -11.5835 per window at length 8, the same cell as the earlier 1 024-restart sweep, 0 of 19 "
                "committed blocks. Tier 2 (1 897 printed runes, 49 interrupters, 11 doublets) peaks at -13.5799 at length 9 "
                "and tier 3 (1 555 runes, 65 interrupters, 7 doublets) at -13.5870 at length 9 - both at noise, both 0 of 19 "
                "blocks. So a readable tier 1 is a property of its construction family (a published periodic-keyword "
                "Vigenere with their doublet filter), not of the sweep - which is exactly what the benchmark's tier "
                "descriptions predict.",
         verdict="inconclusive", artifact="analysis/lane_618.log"),
    dict(id="EXP-595-C20-STRICT-FILTER", lane="620",
         question="Their tier-1 filter is secret; ours treats a repair as a statistical decision, which leaves ~8% of runes "
                  "wrong. If the filter were instead the strict key-skip rule (advance the key while the candidate output "
                  "would equal the previous output), decryption would have no free choices at all. Is the strict rule the "
                  "one they used?",
         method="Decoded the tier deterministically under the strict rule at all eight rotations of the climbed key and "
                "both signs, in both interrupter conventions, checking at each ciphertext doublet that the skipped key "
                "symbol really reproduces the previous output, and hashing every resulting plaintext whole and by block.",
         result="Rejected. The strict decode reads at noise level - its best score_norm is -6.95 against -4.0 for English "
                "and a -5.2 threshold - and matches 0 of 19 blocks, while the statistical repair decode reads at English "
                "level. The strict rule is also self-inconsistent on the corpus: it fires at only some of the 22 ciphertext "
                "doublets, which is what a probabilistic filter looks like, not a deterministic one.",
         verdict="negative", artifact="analysis/lane_620_strict_filter.json"),
]

CLAIMS = [
    dict(id="K-INST-254", section="3. Instruments and their limits", lane="618", epistemic="established",
         text="Under one instrument and one budget, tier 1 of the sealed C20 book reads at English level (-11.58 per window "
              "at length 8) while tier 2 (-13.58 at length 9) and tier 3 (-13.59 at length 9) stay at noise, so the readable "
              "tier is a property of its construction family and not of the sweep.",
         detail="This is what makes the tier-1 result interpretable. The benchmark's own table says tier 1 is the one built "
                "from a published family (periodic-keyword Vigenere through their doublet filter) and tiers 2-3 are not, and "
                "the instrument agrees without being told: the same code, the same restarts, the same prior, and 2.0 nats "
                "per window of separation between tier 1 and the other two. A null that only ever fires on one of three "
                "identically shaped files has to be explained, and the explanation here is the construction, not luck.",
         evidence=["analysis/lane_618.log", "analysis/lane_618_tier1_r1024.json"],
         exp="EXP-594-C20-TIERS-ALL"),
    dict(id="K-INST-255", section="3. Instruments and their limits", lane="620", epistemic="rejected",
         text="The strict key-skip filter is not tier 1's filter: its deterministic decode reads at noise (-6.95 score_norm "
              "against -4.0 for English) at every rotation and both signs, matches none of the 19 blocks, and is "
              "self-inconsistent at the corpus's own doublets.",
         detail="Worth filing as a rejection because it closes the one variant that would have made decryption free of "
                "statistical choices - and with it the hope that the residual 8% is nothing but repair guesswork. The "
                "self-inconsistency is the sharper evidence: a deterministic rule would have to fire at every doublet, and "
                "it fires at a minority of them, which is the signature of the probabilistic suppression their own campaign "
                "measured at about 83%.",
         evidence=["analysis/lane_620_strict_filter.json"],
         exp="EXP-595-C20-STRICT-FILTER"),
    dict(id="K-INST-256", section="3. Instruments and their limits", lane="613-621", epistemic="established",
         text="The book is not a mechanical oracle: 'ciphertext minus book is one of the eight key runes' is true by chance "
              "at 28% of positions, so a cursor-free alignment reports 84.6% explained on the real passage against 18-27% on "
              "nulls, yet only 3 of its 36 long runs follow the key's cyclic order - the excess is real, the path is not "
              "recovered.",
         detail="This is the fifth self-referential reference value this map has caught, and the subtlest: unlike a screen "
                "scored against its own corpus, the null here was measured and still the number misleads, because a 28% "
                "per-position chance rate is high enough that a search over cursor positions can build long 'matches' out of "
                "coincidence. The lesson for the tier is concrete: an explained fraction is only evidence of a correct "
                "plaintext if the key's cyclic order is followed inside the runs, and it is not.",
         evidence=["analysis/lane_621_filter_rule.json", "analysis/lane_613_travel.json"],
         exp="EXP-594-C20-TIERS-ALL"),
]


def main():
    for e in EXPS:
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", e["lane"]], check=True)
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
