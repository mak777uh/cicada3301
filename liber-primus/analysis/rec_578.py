"""Wordhood does not rescue the drift decoder: on a V-DELETE plant the true key ranks tenth of thirty-one.

The reasoning that got here was sound - a wrong phase breaks words, so a trie walk should police phase drift where quadgrams
cannot - and it is wrong for a reason worth recording.  With a hidden advance on roughly a fifth of positions, the trie walk
has enough freedom to find words under almost any key: the true key scores -3.280 on its own plant while thirty random keys
span -3.434 to -3.246, which puts it tenth.  No instrument distinguishes a key it cannot separate from noise on a plant whose
plaintext it already knows.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-616-C20-TRIE-DRIFT-POWER", lane="700,701,702",
    question="Wordhood is the constraint quadgrams lack (K-INST-275/276). Does a dictionary trie, walked under the hidden "
             "advances V-DELETE and V-SILENT require, separate a true key from a wrong one on a plant whose plaintext is known?",
    method="Three instruments were built and gated in turn. (1) A strict trie walk over a 9 790-word KJV lexicon requiring "
           "coverage rune by rune: it dies at 5 % of the plant under the true key, because Wells' vocabulary is not the KJV's "
           "- that measured the vocabulary, not the key. (2) A 292 514-word lexicon (KJV, a 10 000-word ranked list and a "
           "50 000-word frequency list, all shipped under data/, fetched from the FrequencyWords and english-words "
           "repositories) scoring best segmentation, which separates real English at -2.25 per rune from random runes at "
           "-6.73; walked as a trie with gap and word-boundary penalties and 0..2 charging hidden advances log(0.187) each, it "
           "scores a V-DELETE plant's true key at -3.280. (3) The same decoder inside a key climb, and against thirty random "
           "period-8 keys, to measure whether that score means anything.",
    result="It does not. Thirty random keys on the plant score -3.434 to -3.246 with median -3.297 against the true key's "
           "-3.280, so the true key ranks 10 of 31 - no separation at all. The climb that maximises the same score returns a key "
           "scoring -3.206, above the truth, with 5 % plaintext agreement: it is optimising the freedom, not the message. Panels "
           "without the word penalty and without the drift charge were tried first and were worse in the same way (8 % and 11 % "
           "agreement at higher scores than the truth). Conclusion: with a hidden advance on ~19 % of positions the decode has "
           "more freedom than the language model can police, whatever the lexicon, and wordhood buys nothing here.",
    verdict="negative", artifact="analysis/lane_702_trie.jsonl")

CLAIM = dict(
    id="K-INST-277", section="2. C20, the sealed benchmark", lane="700-702", epistemic="bounded",
    text="A dictionary-trie decoder with word and drift penalties does not separate a true V-DELETE key from a wrong one: on a "
         "plant built from tier 1's known plaintext the true period-8 key scores -3.280 and ranks 10 of 31 against random keys "
         "(-3.434 to -3.246), while the key that maximises the score beats the truth at 5 % agreement. So C20's hidden-advance "
         "variants stay untested, and the missing ingredient is not a better language model but the deletion schedule itself.",
    detail="What this rules out and what it leaves. Ruled out: that a stronger language model alone makes V-DELETE and "
           "V-SILENT decodable - three variants of the scorer (no word penalty, word penalty 9.0, drift charged at log 0.187) "
           "all failed the plant the same way, with the search scoring above the truth at 5-11 % agreement. The reason is "
           "structural: at ~19 % hidden advances per position the decoder may choose among ~9 moves per rune, and at that "
           "freedom any key yields words somewhere. What would change it is not a lexicon but a joint inference over the "
           "deletion schedule and the key, where the schedule is discrete and constrained (a deletion takes a plaintext rune "
           "and a key symbol with it) rather than a free per-position choice - the difference between estimating a hidden "
           "state and permitting one. Left untouched: the tiers themselves. Nothing here says a tier is or is not V-DELETE; it "
           "says this instrument cannot tell. Reopens if: a decoder that infers the deletion schedule, rather than choosing "
           "drift per position, solves its own plant at 90 % agreement.",
    evidence=["analysis/wordscorer.py", "analysis/lane_700_trie_decode.py", "analysis/lane_701_trie_words.py",
              "analysis/lane_702_trie_cells.py", "analysis/lane_702_trie.jsonl", "data/words_freq50k.txt",
              "data/words_top10k.txt", "data/words_english.txt"],
    exp="EXP-616-C20-TRIE-DRIFT-POWER")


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
