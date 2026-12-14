"""File the reproducible artifact, and the two facts about the tail that came out of trying to repeat it."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

E1 = dict(
    id="EXP-604-C20-REPRO", lane="680",
    question="The eighteen-block crossing was produced by our decoder stack. Can it be reproduced from the committed printed "
             "runes and a flat specification, with no decoder, no language model and no analysis code?",
    method="The phase path before any repair, the key, the seven interrupter decisions, the eight phase spans and the two "
           "single-position skips were exported to analysis/c20/tier1_spec.json, and analysis/c20/read_tier1.py rebuilds the "
           "plaintext from that file plus tier1.txt alone - forty lines, imports limited to hashlib, json and os - then hashes "
           "each hundred-rune block.",
    result="The independent reader reproduces eighteen of nineteen committed block hashes, blocks 0 through 17, and reports "
           "the whole-text hash as unmatched. The tier-1 cipher file's own sha256 equals the committed cipher hash, so the "
           "input is the benchmark's file and not our transcript of it. The first attempt at the export matched only twelve "
           "blocks, which was worth having: the exported span list had been applied to a phase array that already contained "
           "the repairs, so the corrections were counted twice, and the process of writing the reader down is what surfaced "
           "it.",
    verdict="pass", artifact="analysis/c20/read_tier1.py")

C1 = dict(
    id="K-INST-268", section="3. Instruments and their limits", lane="676-680", epistemic="established",
    text="The C20 tier-1 plaintext of the first eighteen blocks is reproducible from analysis/c20/tier1.txt and "
         "analysis/c20/tier1_spec.json alone by a forty-line reader with no decoder and no language model. The phase path in "
         "that specification carries fifty non-arithmetic key steps, so it is a description of how the plaintext sits against "
         "the key cycle, not a claim about the generator's own bookkeeping.",
    detail="This matters for what we can honestly say. The plaintexts of blocks 0-17 are certain - a 256-bit hash per block "
           "leaves no room - but the phase path is not unique: any path that produces the same plaintext is equally "
           "consistent with the commitments, and ours happens to contain fifty steps because it was fitted by a decoder that "
           "is free to place them. Every tail sweep that assumed a smooth phase was therefore testing an assumption about our "
           "description rather than about the generator, which is why one span, two spans and three spans all came back empty "
           "while the tail stayed English.",
    evidence=["analysis/c20/tier1_spec.json", "analysis/c20/read_tier1.py", "analysis/lane_660_verify.json",
              "analysis/c20/tier1_read_lane660.txt"],
    exp="EXP-604-C20-REPRO")

E2 = dict(
    id="EXP-605-C20-TAIL-BOOK", lane="673-678",
    question="If the plaintext is the book's sentence with word drops, the tail should be recoverable from the book without "
             "any phase reasoning at all. Is it?",
    method="The passage from the T of WHAT to IT is eighty-four runes in the book and the tail is eighty-two, so two runes "
           "must go. Three searches, each judged by the hash: every pair of rune deletions (3 486), every pair of deletions "
           "plus one substitution (8 003 856), and a dynamic-programming match of the whole tail against the passage where a "
           "position may take any of the eight runes the key can supply there, minimising the substitutions needed to make "
           "the tail a subsequence of the book.",
    result="All three negative, and the third is the informative one: the best match still needs nineteen substitutions. So "
           "the plaintext is not the book's sentence with two runes missing, and not a subsequence of it under the key's own "
           "eight values either - the editing in the commitment file goes beyond the word drops and adjacent swaps it names, "
           "or the tail's letters are further from the book than its sense suggests. Either way the book can no longer guide "
           "the tail, which is worth knowing before another hour is spent aligning to it.",
    verdict="negative", artifact="analysis/lane_678_tail_subseq.json")

C2 = dict(
    id="K-INST-269", section="3. Instruments and their limits", lane="673-678", epistemic="bounded",
    text="The C20 tier-1 tail is not the book's sentence minus two runes, and it is not a subsequence of that sentence under "
         "the eight plaintext runes the key can supply at each position: the cheapest such match still needs nineteen "
         "substitutions. The book cannot localise the tail's remaining error.",
    detail="Three exhaustive searches: all pairs of deletions, all pairs of deletions with one substitution, and the "
           "subsequence match. The negative is bounded rather than established because the passage boundary is our own choice "
           "- the sentence was taken from the word WHAT to the word IT - so a plaintext that ends elsewhere is outside the "
           "test. What it does settle is the method: aligning the tail to the book, which produced the positions that opened "
           "blocks 2 and 4, has no more to give here.",
    evidence=["analysis/lane_674_tail_drops_anchored.json", "analysis/lane_675_tail_two_short.json",
              "analysis/lane_678_tail_subseq.json"],
    exp="EXP-605-C20-TAIL-BOOK")


def main():
    subprocess.run(LED + ["experiment", "--id", E1["id"], "--question", E1["question"], "--method", E1["method"],
                          "--result", E1["result"], "--verdict", E1["verdict"], "--artifact", E1["artifact"],
                          "--lane", E1["lane"]], check=True)
    cmd = LED + ["claim", "--id", C1["id"], "--section", C1["section"], "--lane", C1["lane"],
                 "--epistemic", C1["epistemic"], "--text", C1["text"], "--detail", C1["detail"],
                 "--experiment", C1["exp"]]
    for ev in C1["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["experiment", "--id", E2["id"], "--question", E2["question"], "--method", E2["method"],
                          "--result", E2["result"], "--verdict", E2["verdict"], "--artifact", E2["artifact"],
                          "--lane", E2["lane"]], check=True)
    cmd = LED + ["claim", "--id", C2["id"], "--section", C2["section"], "--lane", C2["lane"],
                 "--epistemic", C2["epistemic"], "--text", C2["text"], "--detail", C2["detail"],
                 "--experiment", C2["exp"]]
    for ev in C2["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
