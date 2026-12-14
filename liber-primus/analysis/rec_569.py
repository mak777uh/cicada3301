"""File the tail: what the last block has been shown to resist, with counts."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-603-C20-TAIL", lane="661-670",
    question="Eighteen of nineteen blocks match. Is the last block - the eighty-two-rune tail, which the commitment file "
             "says may be shorter than a hundred - a phase object, a value object, or a question of where the plaintext "
             "ends?",
    method="Nine classes, each judged only by the committed block hash: (1) every prefix length of the tail from 1 to 82, "
           "bare and zero-padded, 164 hashes; (2) every single span at any key offset from -7 to +7, 47 000 hashes; (3) "
           "every pair of disjoint spans at one and two steps, both signs, 30.9 million hashes; (4) the same over the three "
           "candidate tail lengths, 82, 81 and 80 runes, since a decoy among the two interrupters after plaintext 1800 is "
           "not disclosed, another 93 million hashes; (5) every three-segment profile with independent offsets in -3..3, "
           "22.3 million hashes; (6) every single insertion of any value at any position and every single deletion, 2 460 "
           "hashes, which is the test for a rune the transcription lacks; (7) every single and paired value substitution "
           "at all positions, 2.8 million; (8) every triple and quadruple substitution at the ten runes the word trie "
           "cannot cover, 2.9 million and then 148 million; (9) three to six corrections at once where each corrected rune "
           "takes only a value the key can supply - the family every earlier repair belonged to - 64 million hashes.",
    result="All negative, 386 million hash tests in total against a 256-bit target, so this is an exclusion and not a "
           "search that ran out of budget. Two side results matter: the plaintext does not end early, because no prefix "
           "hashes at any length; and the tail is not a length question, because 80, 81 and 82 runes are all excluded "
           "with and without a phase span. Reading the tail against the source novel localises its damage to two clusters - "
           "peopl-nsjoo-talc where the book has people-who-tal-k, and don-now where it has do-not-know - so the fault is "
           "local and sits in a subspace none of the nine classes reaches.",
    verdict="negative", artifact="analysis/lane_670_tail_keysteps.json")

CLAIM = dict(
    id="K-INST-267", section="3. Instruments and their limits", lane="661-670", epistemic="open",
    text="The last C20 tier-1 block is excluded for every class the mechanism has produced so far: no phase profile of up "
         "to three segments at any offset up to seven in any sign combination, no value substitution of up to four runes "
         "at the positions the word model flags, no correction of up to six runes drawn from the key's own values, no "
         "single insertion or deletion, no prefix length and no tail length of 80, 81 or 82 reproduces its committed hash.",
    detail="Three hundred and eighty-six million hash tests against a 256-bit target make this an exclusion rather than a "
           "search that stopped. Two things are settled on the way: the plaintext does not end before eighty-two runes, "
           "because no prefix hashes at any length, and the disagreement is not about the last block's length, because all "
           "three candidate lengths fail with and without a span. The damage reads as local - two clusters, 'peopl nsjoo "
           "talc' against 'people who tal-k' and 'don now' against 'do not know' - which is why the next thing to try is "
           "not a wider sweep but a repair that rewrites a rune from the key rather than from the ciphertext: a redraw, "
           "which no class above expresses.",
    evidence=["analysis/lane_670_tail_keysteps.json", "analysis/lane_669_tail_three_spans.json",
              "analysis/lane_668_tail_insert.json", "analysis/lane_667_tail_prefix.json",
              "analysis/lane_664_tail_lengths.json", "analysis/lane_663_tail_words.json",
              "analysis/lane_661_tail_spans.json", "analysis/lane_659_pairs_tail.json"],
    exp="EXP-603-C20-TAIL")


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
