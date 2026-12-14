"""File two cheap negatives: the tiers do not share a key, and an in-domain beam does not find the tail."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

E1 = dict(
    id="EXP-606-C20-TIER-KEY", lane="681",
    question="Tier 1's key is period eight. Do tiers 2 and 3 reuse it, with or without a different starting phase, so that "
             "their block hashes fall out for free?",
    method="Tier 2 (1 897 printed runes) and tier 3 (1 555) were decrypted with tier 1's key at all eight starting phases and "
           "every hundred-rune block hashed against each tier's own committed set: 152 hashes.",
    result="Negative everywhere - no block of either tier matches at any phase. The tiers do not share a key, so tier 1's key "
           "is a property of that tier's parameters and not of the construction.",
    verdict="negative", artifact="analysis/lane_681_tiers_share_key.json")

E2 = dict(
    id="EXP-607-C20-TAIL-BEAM", lane="682",
    question="With 1 800 runes of verified plaintext, a language model can be trained on this exact text rather than on the "
             "book or on the corpus. Does a phase-space beam under that model recover the tail?",
    method="Quadgrams counted over the eighteen verified blocks with half-count smoothing (1 527 distinct quadgrams out of "
           "707 281), then a beam of 4 000 over the eighty-two tail positions where the state is the key phase, the score is "
           "the quadgram log-probability and leaving the phase costs two nats. Every surviving path was hashed.",
    result="Negative at 4 000 distinct paths. The negative is weak on its own terms and worth saying so: 1 800 runes is too "
           "little to build a sharp quadgram table, so the model is close to uniform and the beam's ranking carries little "
           "information. It does not exclude the tail, it only fails to find it, and a sharper model would need more verified "
           "plaintext than this tier provides.",
    verdict="inconclusive", artifact="analysis/lane_682_tail_beam.json")

CLAIM = dict(
    id="K-INST-270", section="3. Instruments and their limits", lane="681-683", epistemic="open",
    text="The tail's remaining error is not expressed by the tier key, by a beam under an in-domain language model, or by any "
         "of the substitution classes now swept: singles and pairs are excluded, triples with key values and triples at the "
         "word model's wildcards are excluded, and the sweeps that remain in progress are all triples anywhere and four "
         "key-value corrections inside the two damaged clusters.",
    detail="The value of this entry is the shape of what is left. The plaintext length is fixed at eighty-two by the block "
           "rule and the interrupter count; deletions, insertions, alternate lengths and every span profile are excluded; so "
           "the difference is substitutions and nothing else. Since the text reads as English outside two clusters, five or "
           "more arbitrary substitutions outside those clusters is not a serious hypothesis, which leaves four to six "
           "corrections inside twenty-two runes of 'peopl nsjoo talc' and twelve of 'don now'. If those come back empty too, "
           "the honest conclusion is that the tail needs one more fact about the construction that we do not have, and the "
           "eighteen blocks are where this line of attack stops.",
    evidence=["analysis/lane_672_tail_triples_all.json", "analysis/lane_670_tail_keysteps.json",
              "analysis/lane_677_tail_cluster_triples.json", "analysis/lane_681_tiers_share_key.json",
              "analysis/lane_682_tail_beam.json"],
    exp="EXP-606-C20-TIER-KEY")


def main():
    subprocess.run(LED + ["experiment", "--id", E1["id"], "--question", E1["question"], "--method", E1["method"],
                          "--result", E1["result"], "--verdict", E1["verdict"], "--artifact", E1["artifact"],
                          "--lane", E1["lane"]], check=True)
    subprocess.run(LED + ["experiment", "--id", E2["id"], "--question", E2["question"], "--method", E2["method"],
                          "--result", E2["result"], "--verdict", E2["verdict"], "--artifact", E2["artifact"],
                          "--lane", E2["lane"]], check=True)
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
