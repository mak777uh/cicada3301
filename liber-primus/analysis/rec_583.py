"""The 51 extra advances and the fitted spans are the same thing described twice, and the punctuation test is inconclusive.

Two results, one negative and one a caution about our own bookkeeping.  The punctuation hypothesis - that the maker enciphered
his text with its full stops and then stripped them from the committed plaintext, so each mark consumed one key symbol and left
no trace - could not be tested: the maker scrambled words, and a greedy aligner held only 220 of 1 881 runes (11.7 %), too few
to locate punctuation with any confidence.  Nothing about the hypothesis is refuted; it is simply untested at this alignment
quality.

The caution is more useful.  The extra advances cluster exactly where our own spec put phase spans: extras at plaintext
positions 205, 207 and 208 against spans [202, 205] and [206, 208]; 347 against [347, 350]; 428 against [428, 429].  So the
"51 free duplications" of K-INST-281 and the "phase spans" of the tier-1 fit are one phenomenon counted twice, and the ledger
must not treat them as independent evidence.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-622-C20-EXTRA-ADVANCE-SOURCE", lane="710",
    question="What spends the 51 extra key symbols? The extras are free of any ciphertext condition and their mean gap is 39 "
             "runes, about a sentence, so punctuation stripped from the committed plaintext is the natural candidate - and the "
             "book is identified, so its punctuation can be consulted.",
    method="The book's rune stream was re-derived while remembering, for every rune, which punctuation mark (if any) precedes it "
           "in the source. Tier 1's plaintext was then aligned to the book by a greedy walk that follows exact matches and "
           "skips up to 40 book runes at a time, and each of the 51 extra advances was asked whether a full stop, comma or other "
           "mark sits at the corresponding point of the source. Base rates were counted the same way over the whole text.",
    result="Inconclusive, and the alignment is the reason: only 220 of 1 881 plaintext runes (11.7 %) could be placed, because "
           "the maker swapped and dropped words and the greedy walk lost the thread. Within that sliver no extra advance sat at "
           "any mark (0 of 51 for every mark, with base rates of 6 full stops and 12 commas among the 220 placed runes), which "
           "neither supports nor contradicts the hypothesis. The second finding is a correction to our own record: the extras "
           "cluster exactly at the phase spans of the tier-1 spec (205, 207, 208 against [202, 205] and [206, 208]; 347 against "
           "[347, 350]; 428 against [428, 429]), so the extra advances and the fitted spans are one phenomenon, not two.",
    verdict="fail", artifact="analysis/lane_710_punct_test.json")

CLAIM = dict(
    id="K-INST-282", section="2. C20, the sealed benchmark", lane="710", epistemic="bounded",
    text="Tier 1's 51 extra key advances are the same phenomenon as the phase spans recorded in its spec - they coincide position "
         "for position - so they are one open question, not two corroborating ones. Whether they mark punctuation in the maker's "
         "source is untested: the plaintext aligns to the book over only 11.7 % of runes because the maker scrambled words, and "
         "no extra advance in that sliver sits at a mark.",
    detail="Why this is filed as a caution rather than as progress. K-INST-281 counted 51 duplications in the key stream and "
           "EXP-619 counted 51 extra advances; both are correct arithmetic and both describe the same steps as the spans of the "
           "original fit, which were introduced to make the decode work. A reader could take the coincidence of three "
           "descriptions as three findings. It is one: the maker's key stream takes 51 more symbols than the plaintext has runes, "
           "and nothing yet says why. The punctuation hypothesis stays open and cheap to settle - a proper Needleman-Wunsch "
           "alignment of 1 881 against ~2 300 runes would place the marks, and the test is the same one - but it must not be "
           "counted as supported until an aligner holds most of the text. Reopens if: a full alignment places the marks, or the "
           "extra advances are shown to follow the source's sentence structure.",
    evidence=["analysis/lane_710_punct_test.py", "analysis/lane_710_punct_test.json", "analysis/c20/tier1_spec.json"],
    exp="EXP-622-C20-EXTRA-ADVANCE-SOURCE")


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
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
