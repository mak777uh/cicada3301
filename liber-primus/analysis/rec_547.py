"""File the ladder re-read under the book's convention, and state what of the ladder it covers."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-577-LADDER-FSKIP", lane="577",
    question="K-INST-234 measured that the periodic ladder recovers a plant built the book's way at 0.069 against 1.0000 for "
             "the consuming convention, so its nulls are conditional. Does the ladder stay null once it is re-read with the "
             "interrupters stripped, and does the recipe itself recover a plant before the corpus is touched?",
    method="Two arms, plants first. Arm A: a 240-rune plant with seven interrupters, enciphered under a periodic key at "
           "lengths 6, 8 and 12 with the cursor frozen at each interrupter, then stripped and decoded by the ladder's own "
           "instrument at the true key; the recipe is only usable if this recovers at 0.90. Arm B: the same strip on every "
           "corpus block, decoded by lane 533's batched climb (which reproduces lane 503 to the digit at a tenth of the "
           "cost) at 128 restarts, lengths 6, 8 and 12, each block judged against a stripped-core plant at its own core "
           "length enciphered with a periodic key of that length. Checkpointed per (length, block).",
    result="Arm A: 0.9914, 0.9957, 0.9914 at lengths 6, 8, 12 - the recipe recovers plants, so the corpus arm runs. Arm B: "
           "162 cells, zero hits. Closest gaps by length: 1.4590 at length 6 (median 2.0039), 1.2111 at length 8 (median "
           "1.9308), 0.9377 at length 12 (median 1.8083). The bar is -11.4476 per window and is identical at all three "
           "lengths, which is the check that it is right: an exact recovery scores the plaintext, not the key.",
    verdict="negative", artifact="analysis/lane_577_ladder_fskip.json")

CLAIM = dict(
    id="K-INST-235", section="4. Mechanism recovery", lane="577", epistemic="bounded",
    text="Lengths 6, 8 and 12 of the periodic ladder are null under the book's own convention - the interrupters stripped "
         "and the 96.4 % core decoded - with 162 cells, zero hits and closest gaps of 1.4590, 1.2111 and 0.9377 nats "
         "against a bar of -11.4476 per window, which is the score of the true plaintext. The strip-and-decode recipe was "
         "validated on plants first, at 0.9914 to 0.9957.",
    detail="Bounded, and the bound is the point: K-INST-234 showed all the ladder's nulls over 6 to 18 were read in the "
           "wrong convention, and this closes three of those twelve lengths under the right one. Lengths 10, 11 and 13 to 18 "
           "are still read only in the consuming convention and must be marked as such until they are re-read at this recipe. "
           "Two details worth keeping: the bar is identical at every length because an exact recovery scores the plaintext "
           "rather than the key, which is what makes a cross-length comparison meaningful; and the first version of this "
           "lane built its bar from a generator stream while the climb searches for a periodic key, which made the bar worse "
           "than the corpus and turned three blocks into false hits before the error was caught - a plant that is not of the "
           "kind the search looks for measures nothing, which is the fourth variant of the same mistake this map has now "
           "recorded.",
    evidence=["analysis/lane_577_ladder_fskip.json", "analysis/lane_577_ladder_fskip.py"],
    exp="EXP-577-LADDER-FSKIP")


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
