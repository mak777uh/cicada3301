"""File the autokey primer read, and the bug its own gate caught before any corpus cell counted."""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-549-AUTOKEY-PRIMER", lane="547",
         question="Autokey was closed at every fixed lag 1-30 (K-COR-51) and at lags 1-2 in both signs (K-INST-123), but "
                  "in every one of those reads the key stream is implied: zeros, or plaintext from a fixed earlier "
                  "position. A classic autokey is keyed by an unknown short primer followed by the plaintext, and the "
                  "ledger has no record for that dimension at all. Is the body autokeyed under a 1-, 2- or 3-rune "
                  "primer?",
         method="Vectorised exhaustive search over every primer of length 1-3 (29 + 841 + 24 389 streams), both signs, "
                "scoring the whole 240-rune window with the quadgram mixture. Power measured before any corpus cell: a "
                "genuine autokey plant at the same length against a uniform-random block of the same length, same "
                "search. The bar is the plant's own selection maximum minus 0.05.",
         result="Power exists in exactly one arm: primer length 3, additive, where the plant scores -11.2191 with its true "
                "primer [5, 11, 27] recovered and a uniform-random block scores -13.6786, a separation of 2.4596 nats. "
                "Primer lengths 1 and 2 separate by 0.0185-0.0420 and the subtractive sign by 0.0426-0.1006 - those are "
                "instruments without power and are recorded as such rather than as nulls. The read on the powered arm: "
                "54 blocks, 0 hits, closest gap 2.1800 nats above the bar, median score -13.6549 against the random "
                "arm's -13.6786, i.e. the corpus sits on the noise level rather than anywhere near a plant. The first "
                "attempt at this lane searched 4 096 of the 24 389 primers (the chunk size was used as the total) and "
                "returned the wrong primer on its own plant; the gate caught it before a corpus cell was written.",
         verdict="negative", artifact="analysis/lane_547_autokey_read.json"),
]

CLAIMS = [
    dict(id="K-INST-208", section="5. External keys and the string-seed class", lane="547", epistemic="bounded",
         text="The body is not autokeyed under an unknown primer of length one, two or three in the additive direction: "
              "54 blocks read, zero hits, closest 2.1800 nats above a bar whose plant recovers its true primer at 2.4596 "
              "nats of separation from a uniform-random block. Median corpus score -13.6549 against the random arm's "
              "-13.6786, so the book sits on the noise level in the one arm of this family that can see at all.",
         detail="This is the fourth reading of the autokey family and the first that searches the family rather than one "
                "instance of it: K-COR-51 and K-INST-123 both fix the key stream to be implied - zeros, or plaintext from a "
                "fixed earlier position - and the ledger had no record for the word primer before this lane. The other "
                "arms are the more useful part of the record: primer lengths 1 and 2 separate a plant from noise by "
                "0.02-0.04 nats, because with an unknown primer a wrong guess only corrupts the positions congruent to the "
                "error modulo the primer length, so (L-1)/L of the text survives and the score landscape is flat by "
                "construction. Coverage stated rather than implied: primers above three are unread, the subtractive "
                "convention is unread, and the window is the first 240 runes of each block. The reason this family was "
                "worth an hour at all is K-INST-203 - an autokey's adjacent differences are the plaintext's, so it is the "
                "only structure in the map predicted by the corrected doublet null rather than fitted to it - and the "
                "answer is that it is not there at the lengths the instrument can see.",
         evidence=["analysis/lane_547_autokey_read.json", "analysis/lane_547c_autokey_read.py",
                   "analysis/lane_547b_autokey_null.json", "analysis/lane_547b_autokey_null.py"],
         exp="EXP-549-AUTOKEY-PRIMER"),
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
