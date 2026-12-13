"""File the interrupter-convention result: the instruments never tested it, the verdict survives it."""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-556-INTERRUPTER-SKIP", lane="551",
         question="On the solved pages F is written literally and consumes no keystream (K-COR-73: 03.jpg is a Vigenere "
                  "under DIVINITY with seven interrupters). Every read of the body, however, advances the keystream on F: "
                  "pages_ct() takes every rune. F is 3.55 % of the body, so under the solved-pages convention a decoder "
                  "loses one stream position every 28 runes. Do the existing nulls survive the other convention?",
         method="Arm 1, sensitivity: the map's cleartext enciphered under the skip convention - keystream consumed only on "
                "non-F positions - with F re-inserted at page 45's own recorded F positions, decoded by the current "
                "instrument and by a skip-aware read of the same object. Arm 2, run only if arm 1 collapses: the same "
                "corpus read with F stripped from each block, six families x both variants, judged against a skip-aware "
                "plant of the same length.",
         result="Arm 1 collapses: the current instrument recovers 0.1784 (mt19937) and 0.1859 (glibc) of the enciphered "
                "positions - chance - while the skip-aware read recovers 1.0000 at -11.2095 per window against -13.5162 "
                "and -13.4341. The two conventions are not interchangeable, so every null in this map is conditional on the "
                "one that the solved pages contradict. Arm 2 then ran: 54 blocks with F excluded from the keystream, six "
                "families, both variants, 0 hits, closest gap 2.3533 nats (page 72, 80 core runes), plant ceiling from the "
                "same skip convention. So the conclusion holds under the other convention even though no instrument had "
                "tested it.",
         verdict="pass", artifact="analysis/lane_551_interrupter_skip.json"),
]

CLAIMS = [
    dict(id="K-INST-215", section="5. External keys and the string-seed class", lane="551", epistemic="bounded",
         text="The interrupter convention had never been varied on the body, and it decides everything: a plant built the "
              "way the solved pages say - F consumes no keystream - is read at 0.178-0.186 of its enciphered positions by "
              "the instrument every lane in this map uses, while a skip-aware read of the same object recovers 1.0000. "
              "With F excluded, the six generator families are still null: 54 blocks, 0 hits, closest 2.3533 nats.",
         detail="This is the largest single assumption in the record and it was never a decision - pages_ct() advances on "
                "every rune because that is how the array was written, and the ledger's interrupter work (EXP-216, K-EX-14, "
                "EXP-218) applies the mechanism to the arithmetic streams only. The reassuring half is that the generator "
                "verdict survives the swap, which is a stronger statement than the original null: the families are dead "
                "whichever of the two conventions the book uses. The unaddressed half is everything else - the periodic "
                "passes, the library running key at 43 of 54 pages, the autokey reads, the joint cursor and the grid's "
                "per-cell numbers are all convention-specific, and none of them has been re-read with F skipped. Bounded "
                "accordingly: this row closes the generator families under both conventions and opens the question for "
                "every other family.",
         evidence=["analysis/lane_551_interrupter_skip.json", "analysis/lane_551_interrupter_skip.py"],
         exp="EXP-556-INTERRUPTER-SKIP"),
]


def main():
    have = ids()
    for e in EXPERIMENTS:
        if e["id"] in have:
            print("present", e["id"])
            continue
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", str(e["lane"])], check=True)
        print("recorded", e["id"])
    for c in CLAIMS:
        if c["id"] in have:
            print("present", c["id"])
            continue
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", str(c["lane"]),
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
        print("recorded", c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
