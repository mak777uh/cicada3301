"""File the lag profile and the citation lint."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-565-LAG-PROFILE", lane="563",
    question="K-INST-222 fixes the mechanism from a single number, the lag-1 doublet rate. That number is the whole story "
             "only if the mechanism looks at the immediately preceding rune and nothing else. A run-length rule - avoid a "
             "third repetition, or avoid repeating the rune two back - would leave a signature at other lags, and a decoder "
             "built on the pairwise reading would then model the wrong mechanism, which is the exact failure this map spent "
             "a week finding inside its own decoders.",
    method="Coincidence rate P(c_i = c_(i-k)) for lags 1-12 on the 51 unsolved blocks pooled, each block compared with 200 "
           "of its own shuffles - a shuffle preserves the rune frequencies and nothing else, so every lag is 1/29 under it "
           "and any deviation is adjacency structure. No key and no plaintext are involved, so the test cannot be defeated "
           "by a wrong generator model. Pre-registered: a lag counts as anomalous only outside four sigma of the shuffle "
           "band, the direction at lag 1 must agree with the mechanism reading, lags 2-12 must be null, and a deviation at "
           "any of them voids the pairwise reading however well lag 1 fits.",
    result="Lag 1 alone is anomalous: 0.698 % against a shuffle band of 3.421 % +- 0.175 %, z = -15.54. Lags 2-12 are all "
           "null: 3.447 % (z +0.08), 3.341 % (-0.54), 3.554 % (+0.69), 3.752 % (+2.01), 3.586 % (+1.04), 3.418 % (-0.11), "
           "3.372 % (-0.19), 3.546 % (+0.70), 3.447 % (+0.13), 3.044 % (-2.21), 3.326 % (-0.61). Anomalous set = {1}. The "
           "largest off-lag-1 excursion is lag 11 at -2.21 sigma, which is what eleven draws produce.",
    verdict="pass", artifact="analysis/lane_563_lag_profile.json")

CLAIM1 = dict(
    id="K-INST-224", section="4. Mechanism recovery", lane="563", epistemic="established",
    text="The repeat filter is pairwise. On the 51 unsolved blocks the coincidence rate is depressed at lag 1 only - 0.698 % "
         "against a shuffle band of 3.421 % +- 0.175 %, z = -15.54 - while lags 2 to 12 all sit inside their shuffle bands "
         "(largest |z| = 2.21 at lag 11). No run-length rule, no third-repetition rule and no lag-2 avoidance is present.",
    detail="This is the premise under every decoder in the map, and it had been assumed from a single number rather than "
           "measured as a profile. It matters because the two readings imply different decoders: under a pairwise rule the "
           "admissibility of a repair depends only on the rune about to be written, which is what lanes 513/514/519b "
           "implement, while a run-length rule would make it depend on the two preceding runes and make the repair window "
           "wider. Measured now, at twelve lags with a matched null, the pairwise reading holds and the decoders' shape is "
           "right. Note what this does not say: it does not say the mechanism is pairwise in the *key*, only in the "
           "observable output, and a mechanism whose firing condition depends on the key position would still look pairwise "
           "from here.",
    evidence=["analysis/lane_563_lag_profile.json", "analysis/lane_563_lag_profile.py"],
    exp="EXP-565-LAG-PROFILE")

EXP2 = dict(
    id="EXP-566-CITATION-LINT", lane="lint",
    question="Row 8 of the audit plan: the phantom citation of K-INST-183 and the stray K-GEN-10 are one defect class, so "
             "does every claim and experiment id named anywhere in the tree exist in the ledger?",
    method="analysis/lint_citations.py scans every .py, .md, .txt and .json outside the caches for K-*-NNN and EXP-* "
           "tokens and checks each against the ledger's own ids, accepting the short form (EXP-282 for "
           "EXP-282-PAGECENSUS) because that is how this tree writes them but not a longer id built by appending, because "
           "that is the failure mode. A short allow-list carries three deliberate mentions with their reasons. Generated "
           "files are skipped: MAP-STATE.md and HYPOTHESES.md are rebuilt from the ledger, so a finding there would be a "
           "finding about the ledger's own prose. Ran over the whole tree, then examined every hit.",
    result="4 014 files scanned, 463 claims and 351 experiments known, 0 unknown citations after the fixes below. First run "
           "reported 198, of which 194 were short forms the ledger itself uses. Two real defects: `K-GEN-10`, cited as a row "
           "header in LP2-KNOWN-MAP.md and never filed - that row also carried the 1/29 reasoning that K-INST-203 disproved, "
           "so it was rewritten and now states the product form and the floor of K-INST-220 instead of the phantom id; and "
           "`EXP-538-R28L3-VERDICT`, which turned out to be an external addendum's own identifier quoted inside the sentence "
           "that explains why this tree filed the same read as EXP-544, so it is allow-listed with that reason rather than "
           "changed.",
    verdict="pass", artifact="analysis/lint_citations.py")

CLAIM2 = dict(
    id="K-INST-225", section="0. Recorded by experiments", lane="lint", epistemic="established",
    text="Every claim and experiment id named anywhere in the tree now exists in the ledger: 4 014 files scanned, 0 unknown "
         "citations, with three deliberate mentions allow-listed by reason. The scan found one live phantom - a `K-GEN-10` "
         "row in LP2-KNOWN-MAP.md that also carried the discredited 1/29 reasoning - and rewrote it to state the product "
         "form of K-INST-203 and the floor of K-INST-220.",
    detail="Row 8 of the queue, closed. The check runs in milliseconds and should gate commits, because the class it catches "
           "is not cosmetic: a sentence that cites a real-looking id reads as sourced, so a reader has no reason to check "
           "it, and that is how a per-page search came to look derived from a measurement it had assumed (K-INST-183). The "
           "lint checks existence and not agreement - a file citing a real id for the wrong thing passes - and it does not "
           "distinguish a quotation of a superseded id from a live citation, which is why the output is a report and the "
           "allow-list entries carry reasons.",
    evidence=["analysis/lint_citations.py"],
    exp="EXP-566-CITATION-LINT")


def main():
    for e in (EXP1, EXP2):
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", e["lane"]], check=True)
    for c in (CLAIM1, CLAIM2):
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
