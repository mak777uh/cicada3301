"""File the book-as-its-own-running-key read, and the gate failure that had to be fixed before it counted."""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-550-SELFKEY-RUNNING", lane="548",
         question="The ledger has no record for a running key drawn from this book itself. The two neighbouring families "
                  "are both narrower: K-COR-51 fixes the key stream to the plaintext at a lag of 1-30 with a zero seed, "
                  "and lane 547 (K-INST-208) searches an unknown primer of length 1-3. A primer *longer* than the text "
                  "never reaches the plaintext feedback, so it is a plain running key whose key is a whole passage. Is any "
                  "block keyed by another block?",
         method="For every ordered pair of blocks, every offset inside the key block and both signs, a rigid decode "
                "p = +-(c - key) scored by the quadgram mixture over the whole block. Gate before any corpus cell: nine "
                "slices of the map's cleartext, eight of them enciphered by another slice, with the search run over the "
                "full slice library minus the attacked page's own plaintext; every enciphered page must come back with its "
                "true key page and sign.",
         result="Gate 8 of 8 recovered, scores -10.6863 to -11.2586, median -10.8766, bar -10.9267. Corpus: 53 blocks (page "
                "66 carries no runes), zero hits, closest gap 2.6075 nats - page 72 at 85 runes, the shortest block, which "
                "is where this map's weakest cells always land - and the next closest 2.6173 on page 67 at 92 runes. The "
                "first version of the gate returned 5 of 8 and was wrong in a way worth keeping: every slice served as "
                "both a plaintext and a candidate key, so the search could score -10.7 by returning the plaintext it had "
                "been handed, a solution the real corpus cannot contain because the plaintext is unknown there.",
         verdict="negative", artifact="analysis/lane_548_selfkey.json"),
]

CLAIMS = [
    dict(id="K-INST-209", section="5. External keys and the string-seed class", lane="548", epistemic="bounded",
         text="No unsolved block is keyed by another block as a rigid running key: 53 blocks, every ordered pair, every "
              "offset, both signs, zero hits and a closest gap of 2.6075 nats against a gate that recovers its true key "
              "page and sign in 8 of 8 synthetic cases at a median of -10.8766.",
         detail="This is the case between two families that are already closed - a key stream implied by the plaintext at "
                "a fixed lag (K-COR-51) and a short unknown primer (K-INST-208) - and it is the one where the primer is "
                "longer than the text, so the feedback never fires. Bounded by the library: another block's *ciphertext* "
                "is the key here, which is the only thing available for an unsolved block; the five solved pages' "
                "plaintexts are not among the keys read by this lane, and that is a real gap rather than a formality, "
                "because a prose key is what K-INST-203 predicts would fit the corpus's doublet rate. The gate lesson is "
                "filed with the result because it is the reusable part: a synthetic library that contains the attacked "
                "object's own plaintext lets a rigid decode score as prose by handing the plaintext back, and the first "
                "version of this gate did exactly that and read 5 of 8 before it was caught.",
         evidence=["analysis/lane_548_selfkey.json", "analysis/lane_548_selfkey.py"],
         exp="EXP-550-SELFKEY-RUNNING"),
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
