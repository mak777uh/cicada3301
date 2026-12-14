"""File the partial crossing: 15 of 19 committed blocks, verified from the artifact file alone."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-596-C20-BLOCK-CREDIT", lane="623-631",
    question="The tier-1 read is English and the whole-text hash misses, so which runes are wrong? Since a committed block "
             "hash is a hard oracle - 100 runes either hash to their value or they do not - the errors can be searched for "
             "exactly, with the block count as the objective instead of a quadgram score.",
    method="Decoded all 1 889 printed runes rather than the 1 810-rune core, letting the model itself decide which printed F "
           "runes are nulls, and swept the interrupter and key-skip rates with blocks matched as the objective. Then repaired "
           "failing blocks by enumerating canceling phase-shift pairs inside a block (a mis-placed skip leaves the "
           "ciphertext-plaintext correspondence untouched and moves every later key index by one, so its repair is a pair "
           "+s at i and -s at j), and re-verified the surviving plaintext from the artifact file alone, with no model, no "
           "phase path and no cached state.",
    result="Fifteen of the nineteen committed 100-rune block hashes match: blocks 0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, "
           "15, 16 and 17. Under the checker's own rules that is partial credit (exit 2), not a crossing: the whole-plaintext "
           "hash still misses, and blocks 2, 4, 9 and 18 resist both a canceling phase pair up to two key steps and every "
           "single interrupter flip. What unlocked it was the interrupter convention: the model nulls 7 of the 79 printed F "
           "runes, so the standing 'all F runes are nulls' reading had been deleting 72 real plaintext runes, and the "
           "resulting text now reads 'WAS EXPOUNDING A RECONDITE MATTER TO US HIS GREY EYES SHONE AND TWINCLED AND HIS "
           "USUALLY PALE FACE WAS FLUSHED' where it previously read 'RPONITE' and 'GREY SHONE EES'.",
    verdict="pass", artifact="analysis/lane_631_wide2.json")

CLAIMS = [
    dict(id="K-INST-257", section="3. Instruments and their limits", lane="623-631", epistemic="established",
         text="C20 tier 1 is partially crossed: a reading of 1 882 runes matches 15 of the 19 committed 100-rune block "
              "hashes (blocks 0, 1, 3, 5, 6, 7, 8, 10-17), while the whole-plaintext hash still misses and blocks 2, 4, 9 "
              "and 18 do not match.",
         detail="This is the first credit this project has taken against a sealed external benchmark, and it came from "
                "correcting one convention rather than from more compute: all 79 printed F runes had been treated as nulls "
                "since the tier was first read, which deleted 72 real plaintext runes and garbled the text at 72 places. "
                "Decoding the printed runes and letting the model choose the nulls fixed it. The verification is deliberately "
                "weak on trust: the plaintext is written out as runes, and the block hashes are recomputed from that file "
                "alone, so anyone - including the benchmark's authors - can check it without running any of this code.",
         evidence=["analysis/lane_631_wide2.json", "analysis/c20/tier1_read_lane631.txt",
                   "analysis/lane_625_block_sweep.json", "analysis/c20/COMMITMENTS.json"],
         exp="EXP-596-C20-BLOCK-CREDIT"),
    dict(id="K-INST-258", section="3. Instruments and their limits", lane="623-631", epistemic="established",
         text="The tier-1 plaintext is Wells ch. I with the interrupter convention corrected: it reads 'WAS EXPOUNDING A "
              "RECONDITE MATTER TO US HIS GREY EYES SHONE AND TWINCLED AND HIS USUALLY PALE FACE WAS FLUSHED', so the earlier "
              "garbles ('RPONITE', 'GREY SHONE EES') were deletions, not key errors.",
         detail="Worth its own entry because it removes the last alternative explanation. The recovered key never changed - "
                "[20, 23, 19, 24, 4, 10, 6, 3] - and the phase path changed only at four repaired blocks, yet the text went "
                "from visibly wrong to matching fifteen committed blocks. That is what a convention error looks like from "
                "the inside: the score was already at English level, so no amount of scoring would have found it, and only "
                "the hash could.",
         evidence=["analysis/lane_631_wide2.json", "analysis/c20/tier1_read_lane631_latin.txt"],
         exp="EXP-596-C20-BLOCK-CREDIT"),
    dict(id="K-INST-259", section="3. Instruments and their limits", lane="627-631", epistemic="open",
         text="Four blocks of the tier-1 reading (2, 4, 9, 18) survive every repair in the family that fixed the other four: "
              "no canceling phase pair up to two key steps, no single or paired interrupter flip, no polish round improves "
              "them, so their errors are outside both models tried so far.",
         detail="The negative is sharp because the other four blocks were repaired by exactly these moves - (47,+1),(50,-1) "
                "in block 3, (20,+1),(21,-1) in block 11, (40,+1),(41,-1) in 15, (37,+1),(40,-1) in 16 - so the family is "
                "right for four errors and wrong for four. What remains uncovered: an error that is not a displaced skip "
                "(a wrong key value at one phase), a rune-level transcription artefact, or a three-or-more shift pattern.",
         evidence=["analysis/lane_628_two_repairs.json", "analysis/lane_631_wide2.json", "analysis/lane_630_f_flips.json"],
         exp="EXP-596-C20-BLOCK-CREDIT"),
]


def main():
    subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                          "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                          "--lane", EXP["lane"]], check=True)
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
