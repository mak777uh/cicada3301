"""File the word-level instrument and the dual-model negative it produces on tiers 2 and 3.

The word model is the first instrument in this project that rejects a decode wholesale rather than shading a score: a chain
of runes that cannot be cut into dictionary words is thrown out, where a rune quadgram merely looks less English.  It is
validated on a plant and then applied to both tiers, so the negative arrives with the margin measured in the same units.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-615-C20-WORD-LEVEL-CLIMB", lane="698,699",
    question="Rune quadgrams cannot police a decoder with free phase choices (K-INST-275), and the quadgram climb misses tier "
             "2 by two to three nats. Does wordhood - the constraint a wrong phase destroys within a few runes - close that "
             "gap, and does it change the answer for tiers 2 and 3?",
    method="The KJV text the rig ships yields 9 790 distinct rune words (663 055 tokens), each word transliterated greedily by "
           "the same multi-letter rule the benchmark's normaliser uses, and a decoded stream is scored by its best segmentation "
           "into those words: a log-frequency gain per word, a fixed -9.0 penalty per rune no word covers, averaged per rune. "
           "The climb then maximises quadgram score plus word score over the key, decoding every candidate through the strict "
           "doublet filter with the beam of lane_693. Three reference numbers fix the scales: tier 1's read plaintext scores "
           "-3.34 per rune under the word model and -10.88 under quadgrams; the tier-2 ciphertext as printed scores -8.38 and "
           "-14.95. The plant is tier 1's plaintext re-enciphered under a fresh period-8 key.",
    result="The instrument has power and states the negative in its own units. On the plant, the true key scores combined "
           "-15.689 (quadgram -11.468, word -4.221), and the climb returns exactly that score with 85.9 % of the plaintext "
           "right - the plant is solved, not merely approached. On tier 2 the best combined score is -22.321 at period 8 and "
           "-22.308 at 12, with the word channel at -7.745 and -7.677: 3.5 nats per rune worse than a solved plant in the very "
           "channel that tests wordhood, and no block hash in any cell. Tier 3 behaves the same: -22.382 and -22.229 combined, "
           "word channel -7.765 and -7.657.",
    verdict="negative", artifact="analysis/lane_699_word_climb.json")

CLAIM = dict(
    id="K-INST-276", section="2. C20, the sealed benchmark", lane="698,699", epistemic="established",
    text="A word-level scorer built from the rig's KJV vocabulary separates English from noise by 5 nats per rune (-3.34 "
         "against -8.38) - a wider margin than rune quadgrams give - and a climb that maximises wordhood plus quadgrams finds "
         "a period-8 plant key exactly, at 85.9 % plaintext agreement. Under that instrument C20 tiers 2 and 3 are not "
         "periodic-key additive ciphers through the strict doublet filter at periods 8 or 12: both sit 3.5 nats per rune below "
         "a solved plant in the word channel and no 100-rune block matches.",
    detail="Why this is stronger than the quadgram negative (K-INST-274) and what is still open. The word model rejects "
           "strings rather than shading them, so it is the first instrument here that could police a decoder with drift state, "
           "which K-INST-275 identified as the gap. It also widens the margin at short periods: the quadgram channel separates "
           "solved plant from tier 2 by 2.9 nats at period 8 (-11.47 against -14.58), the word channel by 3.5 (-4.22 against "
           "-7.75). Still open, and unchanged by this: periods above 12; keys derived from a source rather than drawn "
           "uniformly, which is what the maker withholds for tier 2; and the hidden-symbol variants, for which the decoder "
           "needs drift states the word model can now in principle police but has not yet been wired to. Reopens if: a "
           "periodic key of this family at any period reads a block under either channel; or a drift-state decoder that "
           "solves its own plant at 90 % then reads a tier.",
    evidence=["analysis/lane_698_wordscore.py", "analysis/lane_699_word_climb.py", "analysis/lane_698_wordscore.json",
              "analysis/lane_699_word_climb.json"],
    exp="EXP-615-C20-WORD-LEVEL-CLIMB")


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


if __name__ == "__main__":
    main()
