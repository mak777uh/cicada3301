"""K-INST-379: the primeness motif, taken literally as a keystream, supplies nothing.

The motif is arithmetically real: the periodic cicadas use 13 and 17, 3301 is prime, the first photograph's pixel
dimensions 509 x 503 are both prime with a gap of six, the corpus is 12 956 = 2^2 * 41 * 79 runes, and 73 pages is
also prime. A motif is not a key. What it does name is a concrete class - sequences nature supplies without a
secret - and that class the screens can test in a fifth of a second per candidate, so it is measured.

13 such sequences, each screened against the 12 956-rune corpus with the repair carried at its own fire cap, and
each reading its own plant at full length so a rejection is about the sequence rather than the screen: none reaches
rune 2. Two more "generators" collapse (factorials mod 29 become zero, the sieve indicator has two symbols) and are
recorded as collapsed rather than screened, because a keystream of one value is the absence of a keystream.
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_826_prime_keystreams.json")
SEC = "5. External keys and the string-seed class"
EID = "EXP-750-NATURAL-CONSTANT-KEYSTREAMS"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    screened = [r for r in d["generators"] if not r["degenerate"]]
    names = ", ".join(r["generator"] for r in screened)
    result = (
        "%d sequences screened at their own fire cap (%s), %d recorded as collapsed. None survives: the median "
        "death is at rune %s and the longest is %s, against a base rate of 0.43 per cent of uniform random keystreams "
        "that reach 64 runes in the clock sweep (1 897 of 445 653). All %d screened sequences read their own plant at "
        "full length, so the rejections are about the sequences." %
        (len(screened), names, d["degenerate"], d["median_death_at"],
         max(r["died_at"] for r in screened), d["plants_reading"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "The motif is prime numbers - 13 and 17 for the cicadas, 3301, 509 x 503, and a "
                                            "corpus of 12 956 = 2^2 * 41 * 79 runes. Taken literally, does any of that supply "
                                            "the keystream?",
                              "--method", "analysis/lane_826_prime_keystreams.py: thirteen arithmetic sequences (primes mod 29, "
                                          "prime gaps, the prime index, prime decimal digits, Fibonacci, Lucas, n^2, n^3, pi, e, "
                                          "sqrt2 each in base 29, Mersenne exponents, digits of 1/3301 in base 29) used "
                                          "position-for-position as the keystream of the repair-aware screen, each at the cap its "
                                          "own longest equal run implies, each with a plant built from the same keystream at the "
                                          "corpus's suppression. Constants computed in integer arithmetic, so they are exact to "
                                          "the truncation.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_826_prime_keystreams.py", "--lane", "826"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    claim = dict(
        id="K-INST-379", section=SEC, lane="826", epistemic="bounded",
        text=("The primeness motif is arithmetically real and supplies no keystream. 13 and 17 are the periodic cicada "
              "cycles, 3 301 is prime, 509 and 503 are both prime with a gap of six, and the corpus is 12 956 = 2^2 * 41 * 79 "
              "runes across 73 prime pages - but none of the thirteen sequences the motif names, used literally as a "
              "keystream at the corpus's own construction, spells English past rune %s, while every one of them reads its "
              "own plant at full length. The exclusion is per sequence and hard (0.43 per cent of uniform random keystreams "
              "reach 64 runes), and it is bounded: it says nothing about the motif entering through a permutation, an "
              "offset, or a construction the screen does not model." % max(r["died_at"] for r in screened)),
        detail=("Why bounded rather than established: thirteen named sequences are a small sample of the class 'nature "
                "supplies the numbers', and the test is one-sided - it rejects a sequence used position-for-position, "
                "starting at its first term, in the stated base. A shift of the same sequence, a different base, a "
                "different mapping of the decimal digit stream, or the sequence used to order a transposition instead of "
                "to key an addition are all different hypotheses, and the screen prices each at about 0.2 s, so extending "
                "the sample is cheap rather than expensive. What it does say: the motif cannot be read as a Vigenere key "
                "drawn from a natural sequence, which was the reading under which '3301 is prime' would have been the "
                "answer. The two collapsed generators are worth keeping in the record for a reason of method: factorials "
                "mod 29 are zero from the 29th term on, and the sieve indicator has two symbols, so both are the absence "
                "of a keystream; screening them would have produced a rejection that meant nothing and a number that "
                "looked like a result."),
        evidence=["analysis/lane_826_prime_keystreams.py", "analysis/lane_826_prime_keystreams.json"],
        exp=EID)

    cmd = LED + ["claim", "--id", claim["id"], "--section", claim["section"], "--lane", claim["lane"],
                 "--epistemic", claim["epistemic"], "--text", claim["text"], "--detail", claim["detail"],
                 "--experiment", claim["exp"]]
    for ev in claim["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % claim["id"])

    row = {"id": "E42", "date": "2026-12-15", "lane": "826", "claims": ["K-INST-379"],
           "experiments": [EID],
           "statistic": "thirteen arithmetic sequences used position-for-position as the keystream, at each sequence's own fire cap",
           "value": "0 of 13 survive; median death at rune %s; 13 of 13 read their own plant at full length" %
                    d["median_death_at"],
           "null": "plant-and-recover with the same sequence, plus the 0.43 per cent base rate of uniform random keystreams "
                   "reaching 64 runes (1 897 of 445 653 in the clock sweep)",
           "argument": "statistic",
           "excludes": ["a keystream taken literally from primes, prime gaps, prime digits, Fibonacci, Lucas, n^2, n^3, pi, e, "
                        "sqrt2, the Mersenne exponents or 1/3301, in base 29 or mod 29, starting at the first term",
                        "the reading of the primeness motif as 'the key is 3301' or 'the period is 13 or 17' in the sense of a "
                        "repeating sequence of these numbers"],
           "leaves": "the same sequences shifted, in another base, used as a permutation rather than a key, or combined with a "
                     "second source; and any use of the motif that does not name a sequence",
           "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey", "OTP-class"],
           "next": "extend the sample where the motif names structure rather than a sequence: 509 x 503 as a transposition grid, "
                   "13 and 17 as column counts, and the 41 x 79 factorisation of the corpus length as a layout - all of which are "
                   "positional hypotheses the current screen does not model"}

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run([sys.executable, lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
