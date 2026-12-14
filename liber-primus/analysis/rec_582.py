"""Tier 1's key is MARIGOLD, and the 51 extra symbols are duplications the ciphertext does not explain.

lane_707 pinned the phase at every printed position; lane_708 spelled the key stream out and it reads MARIGOLD repeated, the
keyword the spec key [20, 23, 19, 24, 4, 10, 6, 3] is a rotation of.  1 932 key symbols for 1 881 plaintext runes means 51 extra
symbols, and the stream shows them for what they are: in the key stream, not one of the doubled symbols repeats three times, all
eight keyword positions carry some (16 at A, 10 at G, 6 at O, 6 at I, 5 at M, 4 at D, 3 at R, 1 at L), and the gaps between them
run from 3 to 212 with mean 39 - so they are not a periodic rule and not a word-, sentence- or restart-aligned one either.

Four candidate mechanisms were tested against their base rates and none explains them: a plaintext doublet (true at 64
positions of 1 881, at 0 of the 51 duplicates), a key symbol equal to its plaintext (89 positions, 2 of 51), a key symbol equal
to the previous key symbol (0 positions, 0 of 51), and a ciphertext doublet avoided (0 positions, 0 of 51 - which is
EXP-619's result again, from the other side).

The keyword is the finding that outlives the puzzle: the maker picks a memorable English word, writes it in runes and repeats
it. A dictionary sweep of tiers 2 and 3 then follows naturally, and it is also why it cannot yet decide anything - with the
correct keyword in hand, no decoder here reproduces tier 1, because the duplications are unexplained.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-620-C20-TIER1-KEY-MARIGOLD", lane="708,709",
    question="K-INST-280 left the 51 extra key symbols unexplained: they are free of any ciphertext condition, so they belong "
             "to the maker's key stream. What is that stream, and what produces the extra symbols?",
    method="The phase walk of K-INST-280 was inverted: with the key cycle fixed, the key symbol actually used at every plaintext "
           "position is (cipher - plaintext) mod 29, so the stream can be spelled out and read. The 51 positions were then tested "
           "against four candidate triggers, each compared with its own base rate over all 1 881 positions: the plaintext "
           "repeating its previous rune, the key symbol equalling its plaintext rune, the key symbol equalling its predecessor, "
           "and a ciphertext doublet being avoided. The distribution of the doubled symbols over the keyword's eight positions, "
           "and the gaps between them, were measured as well.",
    result="The stream reads MARIGOLD, repeated - the spec key [20, 23, 19, 24, 4, 10, 6, 3] is MARIGOLD rotated to start on L. "
           "1 932 key symbols for 1 881 plaintext runes, so 51 symbols are extra, and in the stream each extra is a single "
           "duplication of one keyword letter: no triple occurs, all eight letters carry some (A 16, G 10, O 6, I 6, M 5, D 4, "
           "R 3, L 1), and the gaps between duplications run 3 to 212 with mean 39, so there is no period and no restart "
           "alignment. None of the four triggers explains them: plaintext doublet 0 of 51 (base rate 64 positions), key equal to "
           "plaintext 2 of 51 (89 positions), key equal to predecessor 0 of 51 (0 positions), ciphertext doublet avoided 0 of 51 "
           "(0 positions). The duplications are a property of the maker's key stream with no ciphertext cause we can find.",
    verdict="pass", artifact="analysis/lane_708_key_stream.json")

EXP2 = dict(
    id="EXP-621-C20-KEYWORD-SWEEP-TIER23", lane="709",
    question="The maker uses keyword keys - MARIGOLD for tier 1. Do tiers 2 and 3 also use a single English word, and does a "
             "dictionary sweep over every word in the tree's corpora find it?",
    method="47 101 distinct words from the book, the KJV, the 50 000-word frequency list and the 10 000-word ranked list, plus "
           "nine Cicada- and Wells-flavoured candidates, were transliterated with the greedy rule, repeated to the tier's length, "
           "and used to decode tiers 2 and 3 by plain subtraction in both cipher directions; each of the 94 202 readings per "
           "tier was hashed against that tier's thirty committed slots and against the whole-text digest. The same sweep was run "
           "on tier 1 with MARIGOLD as a control.",
    result="No tier matched: 94 202 readings hashed per tier, zero block hits and zero whole-text hits for both. The control "
           "also fails, and that is the informative part: with the correct keyword and only 51 unexplained duplications in 1 881 "
           "runes, plain subtraction does not reproduce tier 1 either, so this sweep has no measured power and its null is weak "
           "rather than strong. Recorded as such - a keyword sweep cannot be trusted until a decoder reproduces tier 1 from "
           "MARIGOLD alone.",
    verdict="negative", artifact="analysis/lane_709_keyword_sweep.json")

CLAIM = dict(
    id="K-INST-281", section="2. C20, the sealed benchmark", lane="707-709", epistemic="established",
    text="C20 tier 1's key stream is the keyword MARIGOLD in runes, repeated: 1 932 symbols for 1 881 plaintext runes, in which "
         "51 single duplications of one keyword letter appear (all eight letters, no triples, gaps 3 to 212, mean 39). None of "
         "four candidate triggers explains them - plaintext doublet 0 of 51, key equal to plaintext 2 of 51, key equal to "
         "predecessor 0 of 51, ciphertext doublet avoided 0 of 51 - so they belong to the maker's key stream, not to any "
         "ciphertext rule. The maker's habit is therefore a memorable English word repeated in runes.",
    detail="What this gives and what it withholds. Given: the maker's key convention, which is the single most transferable "
           "fact about all three tiers, and the reason a dictionary sweep of tiers 2 and 3 is the right shape of attack rather "
           "than a search over 29^p keys. Withheld: the rule that inserts the 51 duplications, and without it the tier cannot be "
           "reproduced even though the keyword is known - which is why EXP-621's dictionary sweep has no measured power and its "
           "null is weak. The duplications look like noise at 2.7 % per symbol rather than a structural rule, but 'looks like "
           "noise' is not a mechanism and the ledger should not treat it as one. Reopens if: a duplication rule is found that "
           "reproduces tier 1 from MARIGOLD (a per-symbol draw, a plaintext-driven trigger we have not tested, or a second "
           "stream), or a keyword from the sweep reads a tier under some decoder that also reads tier 1.",
    evidence=["analysis/lane_708_key_stream.py", "analysis/lane_708_key_stream.json", "analysis/lane_709_keyword_sweep.py",
              "analysis/lane_709_keyword_sweep.json", "analysis/c20/tier1_spec.json"],
    exp="EXP-620-C20-TIER1-KEY-MARIGOLD")


def main():
    for e in (EXP1, EXP2):
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", e["lane"]], check=True)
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
