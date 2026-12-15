"""K-INST-381: the numbers the puzzle actually printed, used as key material - all rejected, with plants reading.

K-INST-379 tested natural sequences (primes, gaps, Fibonacci, pi, e, sqrt2) and rejected thirteen of them. This lane
asks the other question the record could now answer: the integers the authors *wrote down*. The documentation is
concrete - the 2012 image is 509 x 503 (both prime), the name is 3301 (prime), and the next step was their product
845 145 127 with .com; the 2013 Cicada OS printed the primes up to 3301 with pauses at 1033, and its 761.mp3 (The Instar
Emergence, 167 seconds) gave three more primes; a 5x5 magic square sums to 1033 and a 7x7 to 3301; and one telephone
number, 2143909608, came out of a book cipher.

Each integer is used the three ways a number becomes a stream: as the seed of the three generators with reference
checks, as its printed decimal digits, and in base 29. 71 candidates, all rejected at the cap each keystream implies,
with 66 plants reading their own stream at full length.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_829_documented_numbers.json")
EID = "EXP-754-DOCUMENTED-NUMBERS"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    nums = d["documented"]
    result = (
        "%d documented integers (%s) used three ways - as seeds of MT19937, SHA-256 chain and drand48, as the printed "
        "decimal digits, and in base 29 - give %d candidates, of which %d are screened (the rest collapse to a run of "
        "one value and are recorded as the absence of a keystream). None survives: the median death is at rune %s, and "
        "%d of them read their own plant at full length, so the rejections are about the candidates." %
        (len(nums), ", ".join(sorted(nums, key=int)), len(d["candidates"]), d["screened"],
         d["median_death_at"], d["plants_reading"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Do the integers the Cicada puzzles actually printed - 3 301, 509, 503, their "
                                            "product 845 145 127, the 2013 numbers 1 033, 761, 167, the years and their "
                                            "factors - supply key material for the corpus when used as a seed, as digits or "
                                            "in base 29?",
                              "--method", "analysis/lane_829_documented_numbers.py: the documented set with its derivation "
                                          "kept in the artifact, each integer used as a seed for the three generator families "
                                          "this project has reference checks for, as the concatenated decimal digits reduced "
                                          "mod 29, and in base 29; the primes up to 3301 as the cycled stream the Cicada OS "
                                          "printed; every candidate screened against the 12 956-rune corpus with the repair "
                                          "carried at its own run cap, with a plant per generator.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_829_documented_numbers.py", "--lane", "829"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    claim = dict(
        id="K-INST-381", section="5. External keys and the string-seed class", lane="829", epistemic="bounded",
        text=("The integers the puzzle itself printed are not key material for the corpus. 22 documented numbers - 3 301, "
              "509, 503 and their product 845 145 127; the 2013 material 1 033 (a pause in the Cicada OS's run of primes), "
              "761 (761.mp3) and 167 (its duration in seconds); the three puzzle years with the factors they force "
              "(2^2 * 503, 3 * 11 * 61, 2 * 19 * 53); the 5x5 and 7x7 magic-square orders; and the book-cipher telephone "
              "number 2 143 909 608 - used as seeds of MT19937, SHA-256 chain and drand48, as their printed decimal digits, "
              "and in base 29, give 71 candidates of which none reaches a letter-valued plaintext past the median of rune 6, "
              "with 66 plants reading their own streams at full length."),
        detail=("Why bounded: the set is what this record can attribute to the puzzle from published accounts, and each "
                "number is used in its natural form - no offsets, no orderings other than the one stated, no two numbers "
                "mixed. A number printed where this record has not read, or the same number used after a permutation, is "
                "another hypothesis and prices at about a second per candidate. What it does say: 'the key is 3301', "
                "'the year is the seed', 'the product in the URL is the keystream' - the three readings the primeness motif "
                "invites most directly - are excluded at the corpus's own construction. What it does not touch, and the map "
                "keeps it: the same numbers as *positions* rather than as key material - 509 x 503 as a grid, 13 and 17 as "
                "column counts, 5x5 and 7x7 magic squares as routings - which are layout hypotheses, and a layout cannot be "
                "tested by a screen that assumes the printed order."),
        evidence=["analysis/lane_829_documented_numbers.py", "analysis/lane_829_documented_numbers.json"],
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

    row = {"id": "E46", "date": "2026-12-15", "lane": "829", "claims": ["K-INST-381"], "experiments": [EID],
           "statistic": "22 integers the puzzle printed, used as PRNG seeds, as decimal digits and in base 29",
           "value": "71 candidates, 0 survive, median death at rune 6; 66 plants reading their own stream at full length",
           "null": "plant-and-recover per generator, plus the 0.43 per cent base rate of uniform random keystreams reaching "
                   "64 runes (1 897 of 445 653 in the clock sweep)",
           "argument": "statistic",
           "excludes": ["3301, 509, 503, 845145127, 1033, 761, 167, the years 2012-2014 and their factors, the magic-square "
                        "orders 5 and 7, or the telephone number, used as a seed, as digits or in base 29",
                        "the reading in which the primeness motif is a hidden key of the 'the key is 3301' kind"],
           "leaves": "the same numbers as positions rather than as key material - 509 x 503 as a grid, 13 and 17 as column "
                     "counts, the 5x5 and 7x7 magic squares as routings - and any number printed in a place this record has "
                     "not read",
           "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey", "OTP-class"],
           "next": "price the layout class: build a screen that admits a permutation, since every positional reading of the "
                   "motif - grids, magic squares, column counts - is invisible to a screen that assumes the printed order, "
                   "and that is now the largest untested part of what the puzzle's own numbers name"}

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
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
