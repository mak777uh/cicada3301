"""File the convention-robustness sweep of the three cheap families."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-559-SKIP-THREE-FAMILIES", lane="554",
    question="K-INST-215 showed the interrupter convention decides the object and that the six generator families survive "
             "it. Do the prose pool, the self-key pairs and the deck survive it too, or were their nulls statements about "
             "a cipher the book does not use?",
    method="Each family re-read with F stripped from the ciphertext and from every key, because a separator that consumes "
           "no keystream is not a symbol of the keystream either: the book's own five known plaintexts as a pool at every "
           "offset under both signs, every block as a key for every other block at every offset under both signs, and "
           "Solitaire/Pontifex over 21 passphrases and two conversions at every offset in the first 29 symbols. Each "
           "family keeps its own gate, rebuilt under the stripped construction with an external plaintext.",
    result="All three gates pass and all three families stay null: prose pool 54 blocks, 0 hits, closest gap 1.2566; self "
           "key 53 blocks, 0 hits, closest gap 2.6407; deck 54 blocks, 0 hits, closest gap 2.0824. Together with the "
           "generators in K-INST-215, four families are now read twice, once under each convention, and are negative both "
           "ways.",
    verdict="negative", artifact="analysis/lane_554_skip_other_families.json")

CLAIM = dict(
    id="K-INST-217", section="5. External keys and the string-seed class", lane="554", epistemic="bounded",
    text="Four families now survive the interrupter convention in both directions: with F as an ordinary rune and with F "
         "skipped, the six generator families, the book's own prose pool, the block-as-key pairs and the card cipher are "
         "all null - the three new reads at closest gaps 1.2566, 2.6407 and 2.0824 nats, each behind a gate rebuilt under "
         "the stripped construction and passing.",
    detail="This is the cheapest kind of strengthening available to the record and the one that was missing: K-INST-215 "
           "converted 'all our nulls assume a convention' into 'and the generators hold under the other one', which left "
           "every other family a single-convention statement. The families still read only one way are named so the row "
           "cannot be read as blanket: the periodic passes at lengths up to 18, the autokey primer read, the joint cursor "
           "over the body, the seed catalogue arm, and the library leg - which is running under the skip convention now and "
           "is the only positive-capable one left. Bounded by the same things as the originals: passphrase list, conversion "
           "choices, window length and the 29-offset search.",
    evidence=["analysis/lane_554_skip_other_families.json", "analysis/lane_554_skip_other_families.py"],
    exp="EXP-559-SKIP-THREE-FAMILIES")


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
