"""File the sixteenth block, the validated key-skip mechanism, and the closure of the remaining three blocks' neighbourhoods."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

E1 = dict(
    id="EXP-599-C20-KEYSKIP", lane="647-654",
    question="The book-guided sweep broke block 9 with a two-position value repair. Is that repair a key skip - the "
             "generator using the next key value for one output and carrying on - and if so, does the same search close "
             "blocks 2, 4 and 18?",
    method="Two deltas of the block-9 repair were compared with the key cycle: offset 12 needs plaintext 1 -> 24, which is "
           "-6 = -(k[5]-k[4]), and offset 46 needs 23 -> 6, which is +12 = -(k[0]-k[7]) mod 29. A one-position skip leaves "
           "the phase untouched, so per position there are only two alternatives instead of twenty-eight, and subsets of "
           "positions can be hashed deterministically. The search was run as a control on block 9 with up to three skips "
           "and both signs, then on blocks 2, 4 and 18 with up to four skips. Separately the whole reading was aligned to "
           "the book with a full rune-level DP (score 427, 1859 of 1882 runes placed, 296 disagreements) and substitutions "
           "were enumerated at the disagreement positions: triples for block 2 (4 070 759 hashes), quadruples for block 4 "
           "(25 626 314 hashes).",
    result="Block 9 fell at k=2 with signs +1 at positions (12, 46) - the same repair the book-guided sweep found, in 2 311 "
           "hashes - so the key-skip description is exact and self-consistent: both deltas are single steps of the key "
           "cycle because they are the decryption of the neighbouring key value. Blocks 2, 4 and 18 survive four skips "
           "(block 2 and 4: 4 254 725 hashes each, block 18: 1 932 986) and the book-guided value sweeps are also "
           "exhausted: 35 million hash tests at the book's own disagreement positions, no hit. The reading is now sixteen "
           "of nineteen blocks with a reproducible artifact (analysis/c20/tier1_read_lane652.txt), and the three that "
           "remain need more than four key skips or a class the enumeration does not express.",
    verdict="pass", artifact="analysis/c20/tier1_read_lane652.txt")

C1 = dict(
    id="K-INST-263", section="3. Instruments and their limits", lane="647-654", epistemic="established",
    text="The C20 tier-1 reading stands at 16 of 19 committed blocks after block 9 was opened by exactly two single-step "
         "key skips - repairs that change one output's key value and leave the phase untouched, so they never propagate. "
         "Both deltas of that repair equal one step of the key cycle to the rune, and an independent deterministic search "
         "over key skips reproduces the same two positions in 2 311 hashes.",
    detail="This is the first mechanism-level result on the benchmark. Earlier repairs (blocks 3, 11, 15, 16) were "
           "recorded as canceling phase excursions; under the skip description the same blocks are explained by short "
           "bursts of single-position skips, which is a self-correcting rule and therefore consistent with sixteen blocks "
           "hashing while three do not. The control matters more than the win: a search that knows the rule finds the "
           "known repair at the same positions, so the rule is not a description invented after the fact. The remaining "
           "three blocks resist four skips and 35 million value substitutions at the positions where the book itself "
           "disagrees with the reading.",
    evidence=["analysis/lane_649_block9_fix.json", "analysis/lane_654_key_skip.json", "analysis/lane_656_book_triples.json",
              "analysis/c20/tier1_read_lane652.txt"],
    exp="EXP-599-C20-KEYSKIP")

E2 = dict(
    id="EXP-600-C20-RESIDUE-CLOSED", lane="647-656",
    question="The three surviving blocks resist substitutions. Do they also resist every structural change a printed "
             "layer can express - reordering, phase profiles, and a different interrupter bookkeeping?",
    method="(1) Every rotation of a span inside a block, which is the general form of moving a run of printed runes or "
           "of swapping two adjacent segments: 166 650 per block, 591 831 across the four then-failing blocks. (2) Every "
           "single and every paired adjacent transposition. (3) Every two-jump phase profile: the block plaintext "
           "recomputed for offsets -3..+3 on each of the two spans, 568 818 hashes over three blocks. (4) Every tail "
           "convention for block 18: the eight- and hundred-rune tail rebuilt with each of the two interrupters after "
           "plaintext 1800 treated as a null, with zero, empty and repeating padding, 15 combinations. (5) The interrupter "
           "count argument: block 2 has four printed interrupters and no nulls, block 4 six and none, block 18 two and "
           "none, so a different decision about which printed interrupter is a decoy would change the block's plaintext "
           "length and break a boundary that currently hashes - that family is empty, not merely unexplored. (6) Triple "
           "substitutions at the segmentation wildcards of blocks 2 and 4 (487 780 hashes).",
    result="Every sweep is negative. Rotations: none. Adjacent transpositions, single and paired: none. Two-jump phase "
           "profiles at any offset in -3..+3: none, which excludes the burst-of-shifts family that opened the other four "
           "blocks. Tail conventions: none, so block 18 is not a padding or last-interrupter question. The interrupter "
           "count argument closes the null-swap family for blocks 2, 4 and 18 without search. Wildcard triples: none. What "
           "remains for these three blocks is five or more isolated skips, or a change that alters the plaintext of a "
           "span without being a rotation, a substitution, or a phase profile.",
    verdict="negative", artifact="analysis/lane_651_rotation.json")

C2 = dict(
    id="K-INST-264", section="3. Instruments and their limits", lane="647-656", epistemic="open",
    text="For C20 tier-1 blocks 2, 4 and 18 the neighbourhood is closed: no arrangement of up to four single-position "
         "key skips, no rotation, no adjacent transposition, no two-jump phase profile at any offset up to three, no "
         "single, pair or triple substitution at all positions, no triple at the book's own disagreement positions, no "
         "quadruple at block 4's seven, no wildcard triple, and no tail or padding convention reproduces the committed "
         "hash.",
    detail="The interrupter count makes one part of this exact rather than empirical: each of the three blocks carries "
           "printed interrupters and no nulls, so treating one of those interrupters as a decoy while keeping the block "
           "length would have to be balanced inside the block, which no committed block hash allows. What is left is a "
           "class of change that rewrites a span without being a permutation, a substitution, or a shift of the key "
           "phase - for instance a repair that redraws a rune from the key rather than the ciphertext. That is the next "
           "thing to formalise, not a larger sweep: the enumeration is dense enough now that another order of magnitude "
           "would test the same shapes again.",
    evidence=["analysis/lane_651_rotation.json", "analysis/lane_650_tail_phase.json", "analysis/lane_652_phase_profile.json",
              "analysis/lane_656_book_triples.json", "analysis/lane_647_suspects.json"],
    exp="EXP-600-C20-RESIDUE-CLOSED")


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
