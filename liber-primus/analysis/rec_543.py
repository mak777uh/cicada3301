"""File the reuse tests: page-wide reuse excluded with 76 sigma of power, pairwise reuse below power."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-570-PAIRWISE-REUSE", lane="568/569",
    question="K-STAT-17 concludes that the key is not reused anywhere in the book because the ciphertext holds no repeated "
             "8-gram. That does not follow: a repeated ciphertext needs a repeated plaintext as well, so reuse between two "
             "pages carrying different text leaves no repetition at all - which is exactly the two-time pad, the one attack "
             "that turns a stream cipher into a puzzle with no key search. Is the keystream reused between two pages?",
    method="For every pair of the 51 body pages and every offset from -8 to +8, the difference d = c_i - c_j was formed over "
           "the overlap and its distribution tested against uniform by chi-square on 29 bins - under independent keystreams "
           "d is uniform, under a shared keystream it is the difference of two English texts and visibly peaked. Power was "
           "measured first, on 400 pairs of distinct English texts at the corpus's own overlap lengths, half enciphered with "
           "a shared stream and half with independent ones. The threshold was then set from the null distribution of the "
           "*global maximum* over the scan's own 21 675 comparisons, not from a single test.",
    result="Power at the corpus's page length is 0.133 for a shared stream at the 99.99th percentile of a single comparison - "
           "before multiplicity. The scan's best pair is pages 28/42 at offset 0, chi-square 74.1 on an overlap of 269. The "
           "null global maximum over 21 675 comparisons has median 68.4 and 99th percentile 81.4, so 74.1 sits at the 91st "
           "percentile of its own null, with an expected false count of 0.104 at that value. Nothing survives. But a shared "
           "stream needs about 492 runes of overlap for a single comparison to reach three sigma and about 1 170 to clear the "
           "scan's family-wise threshold, against pages of 85-277 runes, so the power of this whole route at the book's page "
           "length is 0.000.",
    verdict="inconclusive", artifact="analysis/lane_569_reuse_power.json")

EXP2 = dict(
    id="EXP-571-POOLED-REUSE", lane="570",
    question="The pairwise test has no power at page length, but the hypothesis that actually matters is weaker and much "
             "easier: not 'these two pages share a stream' but 'the book reuses one stream across many pages', which is what "
             "a hand cipher built on a key page would do. Does that have power, and does the corpus show it?",
    method="Every pair contributes its own non-uniformity, so the contributions add: the statistic is the chi-square summed "
           "over all 1 275 pairs at a fixed phase, plus the same quantity written once as the pooled difference histogram. "
           "The null is not asymptotic - it is the same statistic over 200 draws of independent uniform keystreams at the "
           "book's real page lengths. The control is a single stream added to real English plaintext of each page's own "
           "length, which is the only honest construction: adding one stream to the corpus's own ciphertexts cancels in "
           "every pairwise difference and measures nothing, which is how the first version of this lane reported a control "
           "identical to the null.",
    result="Corpus: summed chi-square 35 720.5 over 1 275 pairs, null 35 710.9 +- 255.5 (theory 35 700 and 267.2), z = +0.04; "
           "pooled histogram 27.1 against 28.6 +- 7.9, z = -0.19. Control with one stream across every page: summed "
           "55 156.4, z = +76; pooled 17 311.8, z = +2 189. So the test would have seen a page-wide reused stream by a "
           "margin of 76 sigma and reads the corpus at four hundredths of a sigma.",
    verdict="negative", artifact="analysis/lane_570_reuse_pooled.json")

CLAIM1 = dict(
    id="K-INST-229", section="4. Mechanism recovery", lane="570", epistemic="established",
    text="The book does not reuse one keystream across its body pages. The pooled test - chi-square summed over all 1 275 "
         "page pairs at a fixed phase, null from 200 draws of independent streams at the book's own page lengths - reads "
         "35 720.5 against 35 710.9 +- 255.5, z = +0.04, and the pooled difference histogram reads z = -0.19. The same test "
         "with one stream keying every page reads z = +76. So the strongest form of the reuse hypothesis is excluded by a "
         "margin of 76 sigma.",
    detail="This is the version of reuse that a hand cipher built on a key page would produce, and it is the version that "
           "carries power at this book's page lengths; the pairwise version does not, which K-INST-230 records separately. "
           "Together they replace K-STAT-17's inference, which concluded from the absence of repeated 8-grams that the key "
           "is not reused anywhere: that test cannot see reuse with different plaintext, since repeated ciphertext requires "
           "repeated plaintext as well. The conclusion survives in the page-wide form only because the pooled statistic was "
           "built for it and measured at 76 sigma of power, not because repeated grams are absent.",
    evidence=["analysis/lane_570_reuse_pooled.json", "analysis/lane_570_reuse_pooled.py"],
    exp="EXP-571-POOLED-REUSE")

CLAIM2 = dict(
    id="K-INST-230", section="4. Mechanism recovery", lane="568/569", epistemic="bounded",
    text="Reuse of a keystream between two individual pages is not testable at this book's page lengths. A shared stream "
         "moves a pair's chi-square by about 11 on 240 runes while the scan's family-wise threshold over 21 675 comparisons "
         "sits 53 above the null mean, so a pair would need roughly 492 runes of overlap for a single 3-sigma test and about "
         "1 170 to clear the scan's own bar, against pages of 85-277 runes. Measured power at page length: 0.133 per test "
         "before multiplicity and 0.000 against the scan's threshold.",
    detail="The corpus's best pair is pages 28/42 at offset 0 with chi-square 74.1 on 269 runes, which is the 91st percentile "
           "of the null maximum over the scan's 21 675 comparisons, expected false count 0.104 - an ordinary draw. So the "
           "pairwise door is neither closed nor opened: it is below reach, and the record says which. The distinction "
           "matters for a future reader, because 'no pair shows reuse' and 'this test cannot see reuse' lead to opposite "
           "decisions about whether to spend anything on a two-time-pad attack.",
    evidence=["analysis/lane_569_reuse_power.json", "analysis/lane_568_reuse.json", "analysis/lane_568_reuse.py"],
    exp="EXP-570-PAIRWISE-REUSE")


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
