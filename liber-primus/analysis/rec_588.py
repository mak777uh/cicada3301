"""The book-trained model takes tier 1 from 4 blocks to 13, and the residual is a ranking problem, not a count.

K-INST-286 named two fixes: a quadgram table counted in the maker's register rather than the KJV, and a hard cap on splices. Both
were built. The model counts 131 669 runes of The Time Machine; the beam now carries splices-used in its state and refuses moves
past the cap, and the splice count is swept rather than bought.

Result: 13 of 19 committed blocks - from 4 before the model change - and the splice-count sweep shows why there is no simple
remaining fix. With 7 splices the decoder reaches 13 blocks; with the true 8 it reaches 2. So the count is not the problem and
forcing it makes things worse; the ranking chooses a wrong branch somewhere after the first verifiable run of blocks. The
hash-verified prefix is 8 consecutive blocks (800 runes), and a tail search launched from that verified state, with the remaining
budget of 4 splices, still lands at 13.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-627-C20-BOOK-MODEL-TAIL", lane="715,716,717",
    question="K-INST-286 blocked the reproduction of tier 1 on two named defects: KJV quadgrams applied to Wells' prose, and a "
             "splice count the score could trade away. Fixed both, does the beam reach 19 of 19 blocks from MARIGOLD alone?",
    method="A quadgram table was counted in the book itself - 131 669 runes of data/wells_time_machine.txt, add-one smoothed and "
           "mean-centred - and the beam was rewritten so that the number of splices used is part of the state, with moves past a "
           "cap refused and the cap swept from 8 to 16. Every splice count that survived was then hashed separately, and finally "
           "the tail was re-solved from a verified state: the longest run of consecutive blocks whose hashes match was taken as "
           "proved, the key index and last three runes were read off it by replaying the plaintext against the ciphertext, and the "
           "remainder was beamed with the remaining splice budget.",
    result="A large gain and a precise blocker. The book-trained model raises tier 1 from 4 of 19 blocks to 13 of 19. The "
           "splice sweep then rules out the counting explanation: 0 splices 0 blocks, 5 -> 8, 6 -> 9, 7 -> 13, 8 -> 2, 9 -> 1, "
           "10-14 -> 1 each, so the true count of 8 scores worse than 7 and forcing it is not the fix. The longest consecutive "
           "verified run is 8 blocks (800 runes); replaying it gives key index 5, 4 splices used in 804 printed runes, and a tail "
           "search from that state with a budget of 4 splices assembles 1 882 runes and still matches 13 blocks with no whole-text "
           "match. The residual is therefore a ranking failure in the last thousand runes.",
    verdict="pass", artifact="analysis/lane_717_tail_from_state.json")

CLAIM = dict(
    id="K-INST-287", section="2. C20, the sealed benchmark", lane="715-717", epistemic="bounded",
    text="With quadgrams counted in the maker's own book and the splice count carried in the search state, tier 1 decoded from "
         "MARIGOLD alone reaches 13 of 19 committed blocks (from 4), with 8 consecutive blocks verified and the residual confined "
         "to the last thousand runes. The remaining failure is ranking, not counting: the true splice count of 8 scores worse "
         "than 7 (2 blocks against 13), so forcing the count makes it worse and a better language model is the only lever left.",
    detail="What this establishes about the construction, and what it does not. Established: the generator is real and now nearly "
           "reproduces a tier it was never fitted to - a word, repeated, occasionally doubled, with 8 spliced interrupters - and "
           "the decode is driven by hashed evidence for its first 800 runes. Not established: the tier itself, because 13 of 19 is "
           "not a match and the words 'nearly reproduced' must not be read as 'reproduced'. The two remaining levers are named and "
           "cheap: rank the survivors by wordhood inside the tail search instead of after it (K-INST-276 measured that channel "
           "separating English from noise by five nats, and word-level re-ranking failed earlier only because the beam had "
           "collapsed to near-identical paths), and constrain the search to the true length once the splice count is fixed, since "
           "ciphertext length minus splices is known exactly. Neither has been run. Reopens if: either lever reaches 19 of 19, at "
           "which point the keyword sweep over tiers 2 and 3 becomes evidence.",
    evidence=["analysis/lane_715_book_model.py", "analysis/lane_716_splice_count.py", "analysis/lane_717_tail_from_state.py",
              "analysis/lane_716_splice_count.json", "analysis/lane_717_tail_from_state.json"],
    exp="EXP-627-C20-BOOK-MODEL-TAIL")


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
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
