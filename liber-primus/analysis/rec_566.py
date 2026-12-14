"""File the exhaustive exclusion of the four failing blocks: what was tried, with counts."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-598-C20-EXHAUSTIVE", lane="639-645",
    question="After six structural repairs failed on blocks 2, 4, 9 and 18, is anything left in the space of errors that a "
             "decoder can reach - or is the residue a class no search of this shape can express?",
    method="Four exhaustive or near-exhaustive sweeps, each judged by the committed block hash alone: (1) a word-level "
           "language model, a trie over the book's 4 603 words, in a 30 000-path beam with a wildcard branch for words the "
           "book lacks, every surviving path hashed; (2) the same with key steps including ZERO - a key symbol that does not "
           "advance, the family the F runes belong to and the only step value never tried - quadgram beam and word beam, "
           "40 000 paths each, all hashed (320 000 paths across four blocks); (3) every single-rune value substitution at "
           "every position of every failing block (11 600 candidates, all excluded); (4) every two-rune value substitution, "
           "3 880 800 candidates per block (block 2 fully excluded); (5) word-level alignment to the book - segmenting the "
           "reading with the book's own vocabulary, aligning word sequences with difflib, which forces the phase at 81% of "
           "positions - then all near-optimal paths plus every single and paired value change at the positions where the "
           "path disagrees with the book (1.5 million hash tests).",
    result="All negative. The four blocks remain at 15 of 19. The measurements that matter: the word-level beam keeps 30 000 "
           "sensible paths per block and none hashes; adding the zero key step, which doubles the reachable phase space, "
           "changes nothing; single and paired value errors are excluded outright (block 2 exhaustively, 3.88 M candidates); "
           "and a phase path that reproduces the book at 99 of 100 runes exists inside every failing block, yet neither it "
           "nor any near-optimal relative, with any one or two of its disagreement positions corrected, hashes. So the block "
           "hash disagrees with a reading that is, by two independent language models and by the source text, the right "
           "reading - which means the residue is a convention, not an error in the text.",
    verdict="negative", artifact="analysis/lane_645_edit_values.json")

CLAIM = dict(
    id="K-INST-262", section="3. Instruments and their limits", lane="639-645", epistemic="open",
    text="The four unmatched C20 tier-1 blocks are excluded for every error class a decoder can enumerate - phase paths with "
         "key steps 0-3 in 40 000-path quadgram and word-level beams (320 000 paths hashed), single-rune value errors "
         "(11 600), two-rune value errors (3.88 M in block 2), interrupter flips and transpositions, page-boundary restarts, "
         "and word-aligned book paths at 99 of 100 agreement - while a reading that two language models and the source text "
         "all call correct still fails the hash.",
    detail="The shape of this negative points away from the text and towards a convention: a phase path exists inside each "
           "failing block whose plaintext equals the book at 99 of 100 runes, and neither it nor 320 of its relatives hashes "
           "with any one or two of its few disagreement positions corrected. When the text is right by every independent "
           "measure and the hash still disagrees, the difference is in how the plaintext is being written down - the "
           "interrupter positions, the treatment of the two doublets inside those spans, or a rune whose transcription is not "
           "what the generator used. Fifteen of nineteen blocks is where the method stands; the four that remain need the "
           "generator's own convention, not more search.",
    evidence=["analysis/lane_641_step0.json", "analysis/lane_642_single_value.json",
              "analysis/lane_643_pair_value_b2.json", "analysis/lane_645_edit_values.json",
              "analysis/lane_644_word_align.json"],
    exp="EXP-598-C20-EXHAUSTIVE")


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
