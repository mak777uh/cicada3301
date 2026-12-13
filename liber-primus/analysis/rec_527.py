"""File the prose-pool running key: the book's own five known plaintexts as the key, whole pool, every offset."""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-551-PROSE-POOL-KEY", lane="548c",
         question="K-INST-209 closed the class where one block keys another, and named its own gap: an unsolved block can "
                  "only be attacked with another block's ciphertext, but the book also holds 1 769 runes of known plaintext "
                  "on five solved pages, and a prose key is exactly the shape K-INST-203 says would reproduce the corpus's "
                  "0.70 % doublet rate with no filter. Does any block read under the prose pool at any offset?",
         method="The five solved pages' derived transliterations from SOLVED-PAGES.json, concatenated into one 1 769-rune "
                "key, searched at every offset and both signs against all 54 blocks with a rigid decode scored by the "
                "quadgram mixture. Gate on an external prose plaintext enciphered by a known pool region: the read must "
                "return that offset and sign.",
         result="Gate 3 of 3 after two corrections, recovering the planted offsets exactly at the plaintext's own score. "
                "Corpus: 54 blocks, zero hits, closest 1.3564 nats below the gate ceiling - page 72 at 85 runes, then page "
                "67 at 92, which is where this map's weakest cells always land - median -13.6947 against the noise level "
                "of -13.68. Two gate failures had to be fixed before this cell counted, and both would have produced a "
                "null that looked like a result: a pool built by running each page's documented cipher over the canonical "
                "runes scores -13.8, because the canonical pages carry interrupter material their plaintext does not (82 "
                "runes on page 01 alone), so the text was padded with junk; and a gate whose library contains the attacked "
                "plaintext passes on the swap, because a rigid decode p = c - plaintext hands the key back as prose.",
         verdict="negative", artifact="analysis/lane_548c_prose_pool.json"),
]

CLAIMS = [
    dict(id="K-INST-210", section="5. External keys and the string-seed class", lane="548c", epistemic="bounded",
         text="No block is keyed by the book's own known plaintext: the five solved pages concatenate to 1 769 runes of "
              "prose that reads at -10.51 to -11.39 on the same screen, and searched at every offset and both signs "
              "against all 54 blocks they give zero hits and a closest gap of 1.3564 nats. This closes the gap K-INST-209 "
              "declared rather than leaving it as prose.",
         detail="The two gate failures are the part worth carrying forward, because each is a way to get a null that is "
                "not a null. First, the canonical pages are longer than their plaintexts: running the documented cipher "
                "over the raw rune list pads the result with interrupter material and lands at -13.8, the noise level, so a "
                "pool built that way discredits itself silently - the fix is to take the repository's derived "
                "transliterations and check that every page *scores as prose* before it is used as a key. Second, a gate "
                "whose synthetic plaintext is drawn from the key library cannot fail: with p = c - key, choosing the key "
                "region that contains the plaintext returns the plaintext's neighbour as prose, and the first two versions "
                "of this gate did exactly that and returned the plaintext's own offset instead of the key's. The corpus has "
                "no such escape, because its plaintext is unknown. Both are recorded here rather than in a commit message, "
                "since the next lane that builds a key library will hit the first one.",
         evidence=["analysis/lane_548c_prose_pool.json", "analysis/lane_548c_prose_pool.py",
                   "analysis/lane_548b_prose_keys.py"],
         exp="EXP-551-PROSE-POOL-KEY"),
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
