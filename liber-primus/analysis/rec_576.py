"""The drift decoder has no power, and that is a result about the instrument, not about the tiers.

The first drift cells looked encouraging - tier 2 under V-DELETE scored -11.70, close to the -11.0 of real English - but the
plant that was run through the identical decoder recovers only 2 % of its known plaintext while scoring just as well. A
decoder that scores noise like English cannot report a negative, so the drift family's cells are withdrawn as evidence and
filed here as a power failure with its measured cause.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-614-DRIFT-DECODER-POWER", lane="696,697",
    question="V-DELETE and V-SILENT move the key on without printing anything, so their decoders need a drift state: 0 to 2 "
             "hidden key advances may precede each printed rune. Does a rune-quadgram beam with that freedom still track a key "
             "when one is present, or does the freedom absorb the constraint?",
    method="Plants were built from tier 1's read plaintext: for V-DELETE the plaintext was strict-filtered, then runes were "
           "deleted at the fitted 0.187, and the survivors' runes are the committed truth; for V-SILENT the plaintext was "
           "tier 1's text with word spaces restored as symbol 29, ciphered mod 36 under the strict filter over all 36 symbols, "
           "and only cipher symbols below 29 printed. The same climb and beam that recovered a period-8 key on the plain "
           "KEYSKIP plant (EXP-612: 97.4 % agreement) was then run on these two plants, and its output compared rune by rune "
           "with the known truth.",
    result="The decoder fails on both plants while scoring as though it had succeeded. V-DELETE: plant score -11.718, "
           "plaintext agreement 0.020. V-SILENT: plant score -9.508, agreement 0.044 - a score above real English (-10.876) "
           "with four runes in a hundred right. The cause is structural: two or three legal drift choices per printed rune "
           "give roughly 3^1897 trajectories, and at the level of rune quadgrams one of them will look like English whatever "
           "the key is. The tier-2 cells this decoder produced (-11.698 for V-DELETE at period 8, no block matches) are "
           "therefore uninformative and are not used as evidence anywhere.",
    verdict="fail", artifact="analysis/lane_697_drift.jsonl")

CLAIM = dict(
    id="K-INST-275", section="2. C20, the sealed benchmark", lane="696,697", epistemic="open",
    text="The drift decoders built for C20's hidden-symbol variants (V-DELETE, V-SILENT) are blind: on plants with known "
         "answers they recover 2 % and 4 % of the plaintext while scoring at or above real English. Rune-quadgram scoring "
         "cannot police a decoder with two or three free phase choices per position, so no negative about those variants can "
         "be stated from this instrument, and the earlier -11.70 / -10.04 readings on tier 2 are withdrawn as evidence.",
    detail="What this closes and what it opens. Closed: the claim that tiers 2 and 3 are not V-DELETE or V-SILENT is not "
           "available from a beam; the instrument's freedom, not the tier, explains the score. Open: the constraint that would "
           "police such a decoder is wordhood, not quadgrams - a wrong drift breaks words within a few runes, while a wrong "
           "rune-quadgram trajectory still looks plausible. A decoder that walks a dictionary trie instead of a rune table is "
           "the natural instrument, and it applies with equal force to real LP2, where the same freedom exists. Reopens if: a "
           "word-level decoder recovers its plant at 90 % or better and then either reads or fails to read a block.",
    evidence=["analysis/lane_696_drift.py", "analysis/lane_697_drift_cell.py", "analysis/lane_697_drift.jsonl"],
    exp="EXP-614-DRIFT-DECODER-POWER")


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
