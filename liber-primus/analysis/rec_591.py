"""The per-letter reward, measured before and after: the bigram was blind, the prefix count is sharp, and the beam still stops at 4.

K-INST-289 ended on a prescription: charge every letter as it is emitted, with a within-word model, and the beam's pruning becomes
sound. That prescription was written, in that order: first the model, then the decoder.

The within-word bigram fails, and the failure is measurable rather than a matter of tuning. On the solved tier 1, whose published
phase reveals the 50 true duplications, the bigram sees them at AUC 0.42-0.52 - a coin - and prefers the true phase by 0.02 nats
per rune (EXP-630). A decoder pruned on that statistic cannot be repaired by width, which is what lane_721 and lane_720 showed
from the other end.

The prefix count on the dictionary trie is sharp where the bigram was not: the true reading of tier 1 scores -2.88 nats per rune
against -6.13 for the same ciphertext with the duplications missed and -6.58 with a spurious one, a gap of 3.2 nats on every
letter (EXP-631). Decoding on that reward alone, however, produced text that scored *better* than the truth (-2.500) by cutting
the nonsense into one- and two-letter fragments (EXP-632): a prefix ratio with no probability of stopping is a model every letter
can satisfy and no word has to finish.

With the terminal mass added - P(stop | prefix) = frequency of words equal to the prefix over frequency of words with it - and
with the word end charged after the letter instead of in place of it, the decoder recovers the published shape of tier 1 exactly:
1 889 printed runes become 1 881 letters with 8 interrupters, the same counts the reference reading has, and the first 156 runes
are the true text letter for letter. It still lands 4 of 19 committed blocks, because at rune 156 it places an interrupter one
rune earlier than the maker did and the frame shifts (EXP-633). Adding the book quadgrams to the same beam does not help: the
weighted sums reach 4-5 blocks against the quadgram-only decoder's 13 (EXP-634).

So the residual of tier 1 is now pinned to the *placements*, not the model or the search: 15 of 19 blocks were reproduced with
quadgrams (EXP-627), 156 runes exactly with the word model, and no instrument here yet decides where an interrupter goes.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-630-C20-WITHIN-WORD-BIGRAM-BLIND", lane="723",
        question="Does a within-word letter bigram, the model K-INST-289 pointed at, actually distinguish tier 1's true phase from "
                 "a phase that has lost a duplication?",
        method="Tier 1's published phase (analysis/c20/tier1_spec.json) gives 50 positions where the key index advances by two. "
               "For every position the within-word bigram log-likelihood of the true reading over a window of L runes was "
               "compared with the same ciphertext read with a missed duplication (the phase then lags one key symbol) and with a "
               "spurious one. The statistic is P(rune | previous rune of the same word) estimated over the 292 514-word lexicon "
               "weighted by word frequency, with a word-start marker. AUC over the 50 true positions against 1 700-odd positions "
               "where no duplication belongs.",
        result="Blind. Mean gain of the truth over the lagged path is +0.02 nats per rune at L=4-12 and +0.03 at L=96, AUC 0.42, "
               "0.44, 0.42, 0.46, 0.49, 0.50 for L = 4, 8, 12, 24, 48, 96. A decoder pruned on this statistic is pruned on noise, "
               "which is what lane_721 (0-2 blocks) and lane_720 (0 blocks) showed from the other side.",
        verdict="negative", artifact="analysis/lane_723_separation.json"),
    dict(
        id="EXP-631-C20-PREFIX-COUNT-SEPARATION", lane="724",
        question="Is the count on a node of the dictionary trie sharp enough to see a phase error on the letter that carries it?",
        method="The same supervised harness as EXP-630, with the reward changed to log(count(node + rune) / count(node)) on a trie "
               "built from the 292 514-word lexicon weighted by frequency. The truth, the missed-duplication path and the "
               "spurious-duplication path were each scored over the whole of tier 1, and the mean per-rune difference reported.",
        result="Sharp. The true reading scores -2.876 nats per rune; with every duplication missed -6.128; with a spurious one "
               "-6.578. That is a 3.2-nat gap on every letter, against 0.02 for the within-word bigram of EXP-630, and it arrives "
               "with the letter rather than at the end of the word.",
        verdict="pass", artifact="analysis/lane_724_prefix_separation.json"),
    dict(
        id="EXP-632-C20-PREFIX-BEAM-FRAGMENT-EXPLOIT", lane="725",
        question="If the reward is sharp per letter, does the beam reproduce tier 1 from MARIGOLD alone?",
        method="The prefix-count reward inside the beam that reached 13 blocks with quadgrams: state (key index, interrupters "
               "used, current prefix), each printed rune spends one key symbol or two (duplicates free), an F may be spliced at "
               "log(8/1889), width 400, tier 1's committed blocks the judge.",
        result="No, and for a reason worth recording: the beam produced a reading scoring -2.500 per rune, *better* than the truth's "
               "-2.876, by declaring short fragments words wherever the letters happened to fit ('MOUNPTYPOWHEAE'). A prefix "
               "ratio with no probability of stopping gives every letter a cheap continuation and asks no word to finish, so the "
               "optimum is nonsense the model can never end. 1 of 19 blocks.",
        verdict="negative", artifact="analysis/lane_725_prefix_beam.json"),
    dict(
        id="EXP-633-C20-WORD-END-MODEL", lane="727",
        question="With a probability of ending the word, does the word-level decoder reproduce tier 1's shape and its text?",
        method="The same trie supplies the terminal mass, P(stop | prefix) = frequency of words equal to the prefix over frequency "
               "of words with that prefix, so continuing into nonsense is bought at the price of never being allowed to end. The "
               "word end is charged *after* the letter that closes the word, not in place of it - charging it as a step of its "
               "own silently deleted 442 of 1 889 runes in the first version of this decoder (analysis/lane_726_word_end_beam.py, "
               "a void instrument kept in the tree only as that). Paths are carried in the state; width 300.",
        result="The shape comes out exactly: 1 889 printed runes become 1 881 letters with 8 interrupters, the counts the "
               "reference reading has, and the first 156 runes are 'WASEXPOUNDINGARECONDITEMATTERTOUSGREYSHONEEYESAND..."
               " letter for letter. It still lands 4 of 19 committed blocks: at rune 156 it places an interrupter one rune early, "
               "the frame shifts, and the rest of the reading is wrong although word-shaped (49.5 % of positions agree with the "
               "truth purely by accident of alphabet).",
        verdict="inconclusive", artifact="analysis/lane_727_word_end_paths.json"),
    dict(
        id="EXP-634-C20-COMBINED-REWARDS", lane="728",
        question="Does the word model plus the book quadgrams beat either alone?",
        method="The lane 727 decoder with a weighted quadgram term from the book-trained table of lane_715, weights 0.5, 1, 2 and "
               "4, everything else unchanged, tier 1's blocks the judge.",
        result="No. 4, 5, 1 and 1 blocks of 19 for weights 0.5, 1, 2, 4, against 13 for quadgrams alone (EXP-627) and 4 for the "
               "word model alone (EXP-633). The head stays exactly right at every weight, so the two models agree on the opening "
               "and disagree about the placements.",
        verdict="negative", artifact="analysis/lane_728_combined.json"),
]

CLAIMS = [
    dict(
        id="K-INST-290", section="2. C20, the sealed benchmark", lane="723", epistemic="established",
        text="A within-word letter bigram does not make the per-letter reward sharp, so it cannot repair tier 1's residual: on the "
             "solved tier it separates the true phase from a lost duplication at AUC 0.42-0.52 and by 0.02 nats per rune. The "
             "prescription in K-INST-289 stands in its diagnosis and fails in its model - the reward has to be per letter, but a "
             "bigram does not carry enough information to be one.",
        detail="What this settles. Two decoders failed on this family (lane_720 with the trie inside the state, lane_721 with the "
               "bigram reward) and the separation test explains both without appealing to beam width or lexicon coverage: the "
               "statistic they optimised is a coin flip at exactly the decision that matters. It also retires a line of work - "
               "within-word bigrams and, by extension, models that condition only on the immediately preceding letter - and points "
               "at the count on a trie node, which EXP-631 measures at a 3.2-nat gap. Reopens if: a within-word model conditioned "
               "on the preceding letter alone is shown to separate the phase, or another lane reaches 19 of 19.",
        evidence=["analysis/lane_723_separation.py", "analysis/lane_723_separation.json", "analysis/lane_721_word_bigram.json"],
        exp="EXP-630-C20-WITHIN-WORD-BIGRAM-BLIND"),
    dict(
        id="K-INST-291", section="2. C20, the sealed benchmark", lane="727", epistemic="bounded",
        text="The sharp per-letter reward for this ciphertext is the count on a node of the word trie together with a probability of "
             "ending the word. On that reward a beam reproduces tier 1's exact shape - 1 889 printed runes to 1 881 letters with 8 "
             "interrupters - and its first 156 runes letter for letter, but reaches only 4 of 19 committed blocks, because the "
             "placement of an interrupter is still decided wrongly at rune 156.",
        detail="What holds and what does not. Holds: the gap between the true reading (-2.876 nats per rune) and a phase that has "
               "lost a duplication (-6.128) is 3.2 nats, measured, so the reward is sharp where the bigram was blind; and the "
               "decoder reproduces the reference counts exactly, which no earlier instrument did. Does not hold: the text. Four "
               "blocks against 13 for quadgrams alone and 5 for the two added together, with the divergence localised at rune 156 "
               "where an interrupter is placed one rune early. The residual is therefore not the model family and not the search "
               "but the placements - the same wall the quadgram decoder hit at rune 806 (EXP-628), now ten blocks earlier in the "
               "text and for a different reason. Reopens if: an instrument that decides interrupter placement lifts either decoder "
               "above 13 blocks, or 19 of 19 is reached.",
        evidence=["analysis/lane_724_prefix_separation.json", "analysis/lane_727_word_end_paths.json",
                  "analysis/lane_727_tier1_read.txt", "analysis/lane_728_combined.json"],
        exp="EXP-633-C20-WORD-END-MODEL"),
]

RECORDS = """Three instrument facts, recorded because they cost time:

1. A transition that consumes no ciphertext rune must not be charged as a step. The first word-end decoder ended a word by
   creating a state for the next rune, which ate one printed rune per word boundary: 1 889 runes in, 1 447 letters out, and a
   score that beat the truth because it had deleted a quarter of the text. The assertion that would have caught it - letters out
   plus interrupters equals printed runes in - is now in the decoder.
2. A word boundary is a decision taken after a letter, not instead of one. Both errors are the same error: a no-consumption move
   treated as a consumption.
3. Measure the separation of a reward before writing a decoder around it. EXP-630 took ten minutes and would have saved two
   decoders: the bigram it was meant to justify separates at AUC 0.5.
"""


def main():
    for e in EXPS:
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)
    open("analysis/RECORDS-591.txt", "w", encoding="utf-8").write(RECORDS)


if __name__ == "__main__":
    main()
