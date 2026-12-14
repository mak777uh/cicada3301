"""Wordhood inside the search fails too, and the reason is structural: delayed reward against a pruning beam.

K-INST-288 named this as the remaining lever, so it was built: state = (key index, splices used, trie node), a rune either extends a
word, starts a new one, is charged as a gap, or spends a splice; the score sums word log frequencies with a per-boundary penalty so
chopping cannot pay. On tier 1 from MARIGOLD alone it produces 1 877 runes of gibberish and 0 of 19 blocks, worse than the
quadgram decoder's 13.

The cause is not the lexicon. Letters are free in this scoring - the price of a word arrives only when the word completes - while a
gap costs 9 immediately. Under a beam that prunes on accumulated score, that asymmetry systematically deletes the true path: it
carries deferred cost and looks worse than a path that pays its gaps up front. The measured consequence is in the output: the
decoder prefers to take gaps and chain fragments rather than hold a word open.

So the lever is not "put the trie in the state" but "charge every letter as it is emitted", which needs a within-word per-letter
model - bigram or trigram inside the dictionary - that this repository does not yet have. Recorded so the next attempt starts from
the diagnosis instead of from the same lever.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-629-C20-TRIE-STATE-SEARCH", lane="720",
    question="A re-ranking cannot repair tier 1's residual because it only chooses among paths the quadgram model kept. Does "
             "carrying the dictionary trie inside the search - wordhood as a constraint rather than a score - reach 19 of 19 "
             "blocks from MARIGOLD alone?",
    method="The beam state became (key index, splices used, trie node). At each printed rune the decoder may spend one key "
           "symbol, spend two, or splice an F; the emitted plaintext rune must extend the current word, start a new one at a root "
           "child, or be declared a gap. The score is a sum: the log frequency of each completed word, minus 9 per word boundary so "
           "a path of two-rune fragments cannot outscore real words, minus 9 per gap rune, minus 8 per splice. Sums rather than "
           "per-rune averages, because EXP-628 measured how an average flatters a path that deletes awkward runes. Width 400, and "
           "tier 1's committed blocks are the judge.",
    result="Worse than the quadgram decoder, and instructively so: 1 877 plaintext runes, 0 of 19 blocks, and an opening of "
           "'THSSEXITHIURAEBEOWXIOPYOE...' against the known 'WASEXPOUNDING...'. The lexicon is not the problem - it covers 98 % of "
           "the true text - the accounting is: a letter inside a word is free and its price arrives only at the word boundary, while "
           "a gap is charged immediately, so under pruning on accumulated score the true path carries deferred cost and looks worse "
           "than paths that pay as they go. The decoder therefore abandons words mid-way and chains fragments.",
    verdict="negative", artifact="analysis/lane_720_trie_state.json")

CLAIM = dict(
    id="K-INST-289", section="2. C20, the sealed benchmark", lane="720", epistemic="open",
    text="Putting the dictionary trie inside the search does not repair tier 1: from MARIGOLD alone it yields 0 of 19 committed "
         "blocks against the quadgram decoder's 13. The failure is delayed reward, not vocabulary - letters inside a word are free "
         "and the price arrives at the word boundary while a gap is charged immediately, so a beam pruning on accumulated score "
         "prefers paths that pay as they go and abandons the true one.",
    detail="What this rules out and what it points at. Ruled out: that the residual is a matter of where wordhood is applied - "
           "re-ranking it afterwards failed (EXP-628), and constraining with it inside fails harder here, for a reason that is "
           "structural rather than a matter of tuning. Pointed at: the scoring must be per emitted letter, not per completed word. A "
           "within-word letter model - bigrams or trigrams counted inside the 292 514-word lexicon, so that 'TH' scores better than "
           "'TX' the moment the second letter is emitted - would make the reward immediate and the beam's pruning sound. That model "
           "does not exist in this repository yet, and it is the only piece standing between the current 13 blocks and a "
           "reproduction of a tier from an eight-letter word. Reopens if: a per-letter within-word model lifts this decoder above "
           "13 blocks, or another decoder reaches 19 of 19.",
    evidence=["analysis/lane_720_trie_state.py", "analysis/lane_720_trie_state.json", "analysis/lane_719_word_rank.json"],
    exp="EXP-629-C20-TRIE-STATE-SEARCH")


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
