"""The ranking levers tried and measured: wordhood does not fix the residual, and the diagnosis says why.

lane_718 located the divergence and priced it at the point of failure: at plaintext 806 the truth scores +2.589 under the
book-trained quadgram model and the decode's choice +2.435, so the local score prefers the truth and the model's total prefers the
error. Two ranking repairs followed from that, and both were run rather than assumed.

Re-ranking the survivors by wordhood should have worked in principle - K-INST-276 measured that channel separating English from
noise by five nats - and it does not. Ranked by the segmentation score, the winners are 11- and 12-splice paths (1 877-1 878
runes) that match 1 block, against the quadgram's 7-splice path that matches 13. The reason is a metric flaw worth recording: the
segmentation score is an average per rune, so a path that deletes awkward runes is flattered, and five extra splices bought a fake
+34 nats. Charging each splice -8 removes that bias and the ranking still misses (11 splices, 1 block).

So the residual is a language-model failure in the strict sense: the model that would keep the true path at rune 806 is not the one
we have, and neither ranking repair supplies it.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-628-C20-RANKING-REPAIRS", lane="718,719",
    question="The tier-1 decode from MARIGOLD alone reaches 13 of 19 blocks and diverges at rune 806, where the truth scores "
             "higher locally than the decode's choice. Two levers were named: rank survivors by wordhood, and constrain the length. "
             "Do either of them recover the tier?",
    method="The divergence was located by replaying the decode against the known plaintext of tier 1 and pricing the options the "
           "beam had at that rune under the book-trained model. Then the exact dynamic program's best path to every surviving final "
           "state (120 of them, distinct because the state carries the key index) was collected and ranked two ways: by quadgram "
           "score, and by the word-level segmentation score of K-INST-276, first as a per-rune average and then as a total with "
           "each splice charged 8 nats, because a per-rune average flatters a path that deletes awkward runes. Every ranking was "
           "hashed against the committed blocks.",
    result="Neither lever helps, and the numbers say why. At the divergence the truth scores +2.589 and the chosen rune +2.435, so "
           "the local term prefers the truth and the total does not - a global ranking failure, not a missed path. Ranking the 120 "
           "survivors by wordhood selects 11- and 12-splice paths of 1 877-1 878 runes matching 1 block, against the 7-splice path "
           "that matches 13; charging splices at -8 nats each removes the bias and the winner is still an 11-splice, 1-block path. "
           "By quadgram the ranking returns the same 13-block decode as before. The residual is a language-model failure that "
           "neither ranking repair supplies.",
    verdict="negative", artifact="analysis/lane_719_word_rank.json")

CLAIM = dict(
    id="K-INST-288", section="2. C20, the sealed benchmark", lane="718,719", epistemic="open",
    text="Tier 1's remaining failure from MARIGOLD alone is a global ranking failure of the language model, not a missed path: at "
         "the divergence (rune 806) the true rune scores +2.589 and the chosen one +2.435, so the local term prefers the truth while "
         "the total prefers the error. Neither named repair works - wordhood ranking prefers 11-12 splice paths matching 1 block "
         "over the 7-splice path matching 13, and charging splices at -8 nats does not change that.",
    detail="What the diagnosis buys, stated as a limit rather than a plan. The construction is confirmed (K-INST-286/287) and the "
           "decode is right for 800 runes; what is missing is a model whose total, over 1 881 runes, prefers the true path. A per-rune "
           "language model built from the same 131 669 runes can do that only if it is right about long stretches, and rune "
           "quadgrams top out below that. Two things follow. First, the word-level channel must be used as a constraint inside the "
           "search - a trie state carried alongside the key index - rather than as a re-ranking afterwards, because a re-ranking only "
           "chooses among paths the quadgram model already kept. Second, the honest reading stands: 13 of 19 is not a match, the "
           "keyword sweep over tiers 2 and 3 stays withheld, and the reproduction of tier 1 from the keyword alone is unfinished. "
           "Reopens if: a trie-state decoder solves tier 1's plant at 90 % or reaches 19 of 19 committed blocks here.",
    evidence=["analysis/lane_718_divergence.py", "analysis/lane_719_word_rank.py", "analysis/lane_718_divergence.json",
              "analysis/lane_719_word_rank.json"],
    exp="EXP-628-C20-RANKING-REPAIRS")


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
