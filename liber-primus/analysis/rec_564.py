"""File the wall: every repair family tried on blocks 2, 4, 9, 18, and what the blocks actually look like."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-597-C20-FOUR-BLOCKS", lane="632-638",
    question="Fifteen of nineteen committed blocks match; four (2, 4, 9, 18) do not. Their content is English, so the phase "
             "is nearly right. Which error class remains: a misplaced skip, an interrupter decision, a page-boundary key "
             "restart, or something outside all three?",
    method="Six independent attacks, each judged only by the committed block hash: (1) canceling phase pairs inside a block "
           "with shifts up to two key steps; (2) single and paired interrupter flips; (3) interrupter transpositions inside a "
           "block - one printed F re-read as a rune while another becomes a null, which shifts runes locally without changing "
           "the plaintext length; (4) key-step magnitudes 1 to 8 in a beam of 12 000 paths scored by the quadgram model; "
           "(5) a phase shift of every offset at each of the seven page breaks, kept only where it buys blocks; (6) the phase "
           "read off the book itself - at each position the phase is forced wherever the book's rune is known - enumerating "
           "every path within two disagreements of the best book agreement (300 to 480 paths per block).",
    result="All six fail on all four blocks. The diagnostics are the interesting part. Page restarts buy nothing (best 13 of "
           "15 at any break). The book forces the phase at 82-87 of every failing block's 100 positions, a monotone path "
           "agrees at 96-98 of them, and not one of the 300-480 near-optimal paths hashes - so 'agrees with the book' is not "
           "the criterion, and their light edits are not the residual. Reading the blocks shows why the book cannot locate "
           "the error: they are fluent English ('IN OUR GLASSES OUR CHAIRS BEING HIS PATENTS EMBRACED AND CARESSED US RATHER "
           "THAN SUBMITTED TO BE SAT UPON') while sharing only 5-8 runes of 100 with the book at a fixed offset, because the "
           "reading's own drift moves it out of correspondence - block 0, which hashes, shares 36. So the residual is a "
           "handful of runes per block, and the book is too displaced to point at them.",
    verdict="negative", artifact="analysis/lane_638_block_text.py")

CLAIM = dict(
    id="K-INST-260", section="3. Instruments and their limits", lane="632-638", epistemic="open",
    text="Blocks 2, 4, 9 and 18 of the C20 tier-1 reading resist every repair family tried: canceling phase pairs up to two "
         "key steps, single and paired interrupter flips, interrupter transpositions inside a block, key steps of 1-8 in a "
         "12 000-path beam, phase restarts at the seven page breaks, and every book-guided path within two disagreements of "
         "the best book agreement (up to 98 of 100).",
    detail="What makes this a wall rather than a puzzle is that the four blocks are fluent English while sharing only 5-8 "
           "runes of 100 with the book at a fixed offset - the reading has drifted out of correspondence with the source, so "
           "the book cannot name the wrong runes, and the hash cannot be inverted. The remaining error is a few runes per "
           "block, and locating them needs a better English model than the LP2 quadgram table, or a structural fact about "
           "the generator that has not been guessed yet. Fifteen of nineteen blocks is where the method stands.",
    evidence=["analysis/lane_631_wide2.json", "analysis/lane_633_page_phase.json", "analysis/lane_635_kbest.json",
              "analysis/lane_636_transpose.json", "analysis/lane_638_block_text.py"],
    exp="EXP-597-C20-FOUR-BLOCKS")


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
