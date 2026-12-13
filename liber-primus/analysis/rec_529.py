"""File the Solitaire/Pontifex read and the completion of the length-18 corpus pass."""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-554-SOLITAIRE", lane="550",
         question="The additive classes this map has closed leave one shape standing: a keystream with a near-uniform "
                  "monogram but non-i.i.d. adjacent differences - K-EX-12 excludes language monograms, the generator grid "
                  "excludes six PRNGs, and lanes 547/548/548c exclude an unknown primer, a block key and the book's own "
                  "prose. A deck-driven stream is exactly that shape. Has the card cipher (Solitaire/Pontifex) ever been "
                  "read? The ledger had zero records for solitaire, pontifex, deck or card-cipher.",
         method="A 54-card deck keyed by a passphrase with the standard keying pass, then the standard output cycle: joker "
                "A down one, joker B down two, triple cut, count cut, output the card at the position named by the top card, "
                "skipping joker outputs. Two documented conversions to the 29-rune alphabet - (value-1) mod 29, and "
                "rejection of values above 29 - both signs, and every starting offset in the first 29 output symbols, "
                "because a page may begin anywhere in the stream. 21 passphrases: the words the book prints and the ones "
                "the corpus already uses as seeds.",
         result="Gate: the map's cleartext enciphered under DIVINITY comes back with DIVINITY ranked 1 of 21 in both "
                "conversions, at the cleartext's own score of -11.2191. Corpus: 54 blocks, 131 544 cells, zero hits, "
                "closest gap 2.2649 nats (page 72, 85 runes, THEPRIMES/mod at offset 10), then page 67 at 92 runes. Two "
                "instrument bugs were caught by the gate before any corpus cell: the count cut was first written as a "
                "rotation, which collapsed every passphrase into one rotation class - seven keys scored identically on the "
                "plant and their streams were suffixes of each other - and a single-letter passphrase left the deck "
                "unordered, which is why A and B were identical.",
         verdict="negative", artifact="analysis/lane_550_solitaire.json"),
    dict(id="EXP-555-LENGTH18-COMPLETE", lane="534",
         question="The length-18 pass over the corpus ran alongside four other lanes for a day. Is it complete, and what "
                  "does it say?",
         method="Read the finished artifact: 56 blocks at key length 18, 1024 restarts each, per-batch checkpointing, "
                "per-window quadgram score for the best key found.",
         result="Complete: 56 of 56 blocks, best per window -11.4333 (page 72), median -13.0580, all with 1024 restarts. "
                "Length 17 completed earlier at 56 of 56, best -11.6025, median -13.0761. Neither file carries a per-block "
                "shuffle column - the searched-shuffle comparison that K-INST-176 made the whole test exists for 16 and 17 "
                "in lane_534_ladder and lane_534_ceiling, and for 18 it does not exist yet - so this is recorded as "
                "coverage with scores, not as a null judged against its own permutation.",
         verdict="inconclusive", artifact="analysis/lane_534_corpus_batch.json"),
]

CLAIMS = [
    dict(id="K-INST-213", section="5. External keys and the string-seed class", lane="550", epistemic="bounded",
         text="The card cipher is not the key: Solitaire/Pontifex over a 54-card deck, 21 passphrases, two documented "
              "value-to-rune conversions, both signs and every starting offset in the first 29 symbols, gives 131 544 cells "
              "over 54 blocks with zero hits and a closest gap of 2.2649 nats against a gate that ranks the true passphrase "
              "first at the cleartext's own score.",
         detail="This is the first record of the family in the map, and it was chosen because the map's own exclusions leave "
                "its shape standing: uniform monogram (K-EX-12 forbids language monograms), not periodic (K-EX-02), not a "
                "seeded PRNG (the 648-cell grid), not a book-derived running key (lanes 547/548/548c). Bounded by the "
                "passphrase list - 21 words the book prints or the corpus uses as seeds - and by the two conversions; a "
                "passphrase outside that list is unread, and a 29-card adaptation of the cipher (rather than a 54-card deck "
                "reduced to 29 symbols) is a different construction that this lane does not cover.",
         evidence=["analysis/lane_550_solitaire.json", "analysis/lane_550_solitaire.py"],
         exp="EXP-554-SOLITAIRE"),
    dict(id="K-INST-214", section="5. External keys and the string-seed class", lane="534", epistemic="bounded",
         text="The periodic passes at key lengths 16, 17 and 18 are complete over 56 blocks each at 1024 restarts, best per "
              "window -11.6025 at length 17 and -11.4333 at length 18, medians -13.0761 and -13.0580. Length 18 is "
              "coverage, not a verdict: its artifact carries no per-block shuffle column, and the searched-shuffle "
              "comparison is what K-INST-176 made the whole test above length 16.",
         detail="Stated as coverage rather than as a null on purpose. The map has been bitten twice by calling a score a "
                "verdict: the fixed -12.0 bar was retired because permutations of the blocks themselves beat real text at "
                "these lengths, and page 65 at length 18 scored -11.4333 against a best permutation of -11.4028. Recording "
                "56 blocks of scores without the column that judges them would rebuild the same trap, so the row says what "
                "is missing and the queue says who should supply it.",
         evidence=["analysis/lane_534_corpus_batch.json", "analysis/lane_534_corpus18.log"],
         exp="EXP-555-LENGTH18-COMPLETE"),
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
