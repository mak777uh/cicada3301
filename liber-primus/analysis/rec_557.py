"""File what the sealed tier actually returned: a readable plaintext that no committed block confirms."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-591-C20-TIER1-READ", lane="592/594/595",
    question="The 1 024-restart sweep of the sealed C20 tier 1 changed the answer: one cell read at -11.58 nats per window, "
             "which is plaintext level, while the 128-restart sweep had read noise. What does that cell contain, and does the "
             "published commitment confirm it?",
    method="The climbed key of every cell at 1 024 restarts was applied through the decoder's own phase path and the result "
           "transliterated for reading. Every variant was then hashed the checker's way - rune indices as two ASCII digits, "
           "sha256 of the whole string and of each 100-rune block - against the published 30-slot block set, in both "
           "commitment conventions (interrupters stripped, and interleaved back at their recorded positions). Finally the "
           "decoder's two priors were swept over 20 combinations and every key rotation, and the decoded string was polished "
           "position by position on quadgrams, hashing each variant.",
    result="The cell reads as continuous English: 'WAS EXPOUNDING A ... MATTER TO US ... PALE FACE WAS FLUSHED AND BURNT FIRE "
           "BRIGHTLY AND THE SOFT RADIANCE OF THE INCANDESCENT ... SILVER CAUGHT THE BUBBLES THAT FLASHED AND PASSED OUR ... "
           "CHANCES BEING PATENT ...'. Length 8 at -11.5835 and length 25 at -11.7088 converge on the same text, which is the "
           "signature of a correct key rather than a lucky score. No committed block matched in any variant: 0 of 19 blocks, "
           "whole-text hash never equal, across 3 cells x 20 prior settings x every rotation x both conventions. The "
           "8 192-restart sweep of lengths 2-8 is running.",
    verdict="inconclusive", artifact="analysis/lane_592_c20_tier1_r1024.json")

CLAIM = dict(
    id="K-INST-249", section="3. Instruments and their limits", lane="592/594", epistemic="open",
    text="The sealed C20 tier 1 is readable but not yet exact. The 1 024-restart climb returns a plaintext that is "
         "continuous English at -11.5835 nats per window (length 8) and the same text at -11.7088 from length 25, yet 0 of "
         "19 published 100-rune blocks match and the whole-text hash does not, across 20 prior settings, every key rotation "
         "and both commitment conventions. The text is therefore right in substance and wrong in at least one rune per "
         "hundred-rune block.",
    detail="This is the first time this project has read anything outside its own corpus, and the shape of the result is "
           "worth more than the wording: a key recovered blind from a ciphertext whose construction was disclosed but whose "
           "keyword was not, producing prose about an incandescent light and silvery bubbles. What it is not is a crossing - "
           "the benchmark's finish line is the full hash, and a block needs all hundred runes - so the entry is open, not "
           "established, and the failure mode is specific: isolated wrong runes, most plausibly wrong repair decisions, "
           "since the phase path is what carries a repair and one wrong repair displaces everything after it inside that "
           "block. Two things would close it: a higher-restart climb at the same length, and a quadgram polish that is "
           "anchored on the right quadgram orientation - the first attempt at that polish rewrote 1 807 of 1 810 positions, "
           "which means the indexing was wrong, not that the text was.",
    evidence=["analysis/lane_592_c20_tier1_r1024.json", "analysis/lane_594_c20_refine.json",
              "analysis/lane_592_c20_tier1.py", "analysis/c20/COMMITMENTS.json"],
    exp="EXP-591-C20-TIER1-READ")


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
