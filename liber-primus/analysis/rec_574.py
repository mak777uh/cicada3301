"""File the crossing: C20 tier 1, full plaintext, whole-text digest matched."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-611-C20-TIER1-SOLVED", lane="688-691",
    question="Eighteen of nineteen blocks matched and the tail resisted every phase, substitution, insertion and length "
             "class. Does the construction's own published filter - the strict doublet rule in "
             "challenges/c11_alt_constructions.py - explain the last block, and does the whole tier then match?",
    method="The strict filter spends key symbols until the cipher symbol differs from the previous one; inverted, it allows "
           "at most three moves per printed rune (take the current key symbol, spend one key symbol whose output would have "
           "repeated the previous cipher rune, or splice a printed F that consumes nothing). The eighteen verified blocks fix "
           "the filter's state at plaintext 1800 - key index 1, previous cipher rune 15 - so the tail is a walk from a known "
           "state: fifty-two leaves, each hashed. The winning leaf was then concatenated with the 1800 verified runes and the "
           "whole string checked against the committed plaintext digest, both by our reader and by challenges/c20_mock_book.py "
           "run from a fresh clone of the benchmark repository.",
    result="The tier is crossed. The walk has 52 leaves and exactly one hashes: 81 runes, with the eighth spliced interrupter "
           "at printed 1845, which is why the last block is 81 long and not 82. Concatenated, the plaintext is 1881 runes and "
           "its sha256 is 132773a4419afcc850448b8e470537ff837a10b7a666542403642f919a8eecdd - the committed value. The "
           "benchmark's own checker reports '19 blocks of 100', 'sha256 132773a4419afcc8...', 'FULL MATCH' and exits 0. Our "
           "forty-line reader, which imports nothing but hashlib, json and os, reproduces 19 of 19 blocks and the whole-text "
           "match from analysis/c20/tier1.txt and tier1_spec.json alone.",
    verdict="pass", artifact="analysis/c20/tier1_read_full.txt")

CLAIM = dict(
    id="K-INST-273", section="2. C20, the sealed benchmark", lane="688-691", epistemic="established",
    text="C20 tier 1 is fully decrypted: 1 881 runes, all nineteen committed 100-rune blocks, and the whole-text sha256 "
         "132773a4419afcc850448b8e470537ff837a10b7a666542403642f919a8eecdd, confirmed by the benchmark's own checker at "
         "exit 0. The construction is a period-eight additive cipher, key [20, 23, 19, 24, 4, 10, 6, 3], with eight of the "
         "79 printed F runes spliced as interrupters that consume no key symbol (printed positions 77, 84, 306, 325, 977, "
         "1169, 1700, 1845), and the last block needed the strict doublet filter inverted from the state the first eighteen "
         "blocks leave.",
    detail="Two things are certain and one is not, and the difference matters for what this says about LP2. Certain: the "
           "plaintext, since a 256-bit digest over it matches, and the eight splice positions, since the length accounting "
           "leaves no room elsewhere. Not certain: the phase path. It carries fifty non-arithmetic steps because it was "
           "fitted by a decoder free to place them, so it is a description of how the plaintext sits against the key cycle "
           "rather than the generator's own bookkeeping. The part that is mechanism rather than description is the strict "
           "filter: inverted from a known state it yielded fifty-two candidate tails, exactly one of which hashed, which is "
           "the strongest kind of evidence this project can produce short of the generator source. What this does not say is "
           "anything about real LP2, whose ciphertext has no known plaintext and therefore no state to start the walk from.",
    evidence=["analysis/c20/tier1_read_full.txt", "analysis/c20/tier1_spec.json", "analysis/c20/read_tier1.py",
              "analysis/lane_690_tail_strict.json", "analysis/lane_691_full_tier1.json"],
    exp="EXP-611-C20-TIER1-SOLVED")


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
