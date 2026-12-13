"""File the ladder's blindness to the interrupter convention."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-576-LADDER-CONVENTION", lane="576",
    question="K-INST-215 measured that the instrument every lane uses reads a plant built the book's way - F written "
             "literally, consuming no keystream - at 0.178, and the generator families, the library, the prose pool, the "
             "block-as-key pairing, the deck and the autokey primer were all re-read because of it. The periodic ladder, "
             "lengths six to eighteen, was not, and it is the largest single body of nulls in the map. Can the ladder's own "
             "instrument read a plant built the way the book's solved pages are built?",
    method="A 240-rune English plant with seven interrupters (2.9 %, the book's order of magnitude) was enciphered under a "
           "periodic key at lengths 6, 8 and 12, in both conventions - the key cursor frozen at each interrupter, and the key "
           "advanced on it - and decoded by lane 503's own instrument at the true key, so the test isolates the convention "
           "from the search. Recovery is counted over the enciphered positions only.",
    result="Book's convention: recovery 0.0730 at L=6, 0.0687 at L=8, 0.0687 at L=12. Consuming convention: 1.0000, 1.0000, "
           "0.9958. So the ladder is blind to the convention the book's own solved pages demonstrate (K-COR-73: 03.jpg is a "
           "Vigenere under DIVINITY with seven interrupters), and every length-6-to-18 null it has produced is a statement "
           "about the consuming convention.",
    verdict="pass", artifact="analysis/lane_576_ladder_convention.json")

CLAIM = dict(
    id="K-INST-234", section="4. Mechanism recovery", lane="576", epistemic="established",
    text="The periodic ladder is blind to the interrupter convention: it recovers a plant built the book's way at 0.0730, "
         "0.0687 and 0.0687 for lengths 6, 8 and 12, against 1.0000, 1.0000 and 0.9958 when the interrupter consumes a key "
         "step. Its nulls over lengths 6 to 18 therefore hold under the consuming convention only, while K-COR-73 and "
         "K-INST-215 show the solved pages use the other one, so the ladder's negatives are conditional rather than "
         "established.",
    detail="This is the third instrument found with the same blindness and it is the largest: the generator grid, the library "
           "and the prose pool were re-read under the correct convention after K-INST-215, and the ladder - hundreds of lanes "
           "across lengths 6 to 18, the map's central body of evidence about key length - was not. The same failure appeared "
           "in the C9 reader last turn, where the fix was a key-zeroing recipe (K-INST-232); here the fix is cheaper still: "
           "strip the interrupters from the ciphertext, decode the 96.4 % core with the periodic instrument, and re-insert "
           "them, which is exactly the shape lanes 551 and 553 already use for the generator and library legs. What this does "
           "NOT say: that a periodic key exists. Nothing in this measurement weakens a null that was already sound in the "
           "consuming convention, and the ladder's own search remains as it was. It says the nulls must be re-read before "
           "they can be called closed, and it names the recipe.",
    evidence=["analysis/lane_576_ladder_convention.json", "analysis/lane_576_ladder_convention.py"],
    exp="EXP-576-LADDER-CONVENTION")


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
