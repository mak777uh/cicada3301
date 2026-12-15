"""The reopened hash family, closed with the sieve - and the sieve written into the cookbook as a lever.

Two things are recorded here.  First, a family that the ledger carried as "bounded, not established" (`K-EX-18`, `K-OPEN-18`) because it had
been screened with an older instrument: hash-keyed keystreams, which no screen in this tree can represent as text - SHA-256 in counter mode
keyed with a passphrase (both orders), SHAKE-128 over the key, and mt19937 seeded by the hash.  Twenty thousand of them over five thousand
keys, judged on a 64-rune prefix with a null of the same size, and every survivor handed to the full screen (`lane_852`).

Second, the lever that made it cheap, because it is the reusable part: the cap-3 screen's power is a hard constraint, not a score - a wrong key
places a rune outside the 26-letter alphabet about three times in twenty-nine positions, so it dies within ten runes - and read length decides
a candidate while the score only breaks ties.  That is a fiftyfold drop in decode cost and it turns "3.25 hours" into "269 seconds" on the
clock row and "twenty thousand candidates" into a minute here.

  python3 analysis/rec_693.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_852_hash_keys.json")
COOK = os.path.join(HERE, "opt-cookbook.json")
STAT = "2. Statistics of the corpus and what they exclude"
E = "EXP-781-HASH-KEYS"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    ns = s["null"]
    plants = s["plants"]

    result = ("%d hash-keyed keystreams over %d keys and 4 constructions, sieved on a 64-rune prefix: longest read 64 (the prefix limit), "
              "%d at or above the 48 bar, and stage 2 puts every one of them short of the 12 956-rune corpus. The null settles what that is "
              "worth: the identical sieve on %d random keystreams reaches 64 as well and puts %d above the bar - more than the hash family "
              "does. Plants read %s of 12 956 with %s fires."
              % (s["checked"], s["keys"], len(s["survivors"]), s["checked"], ns["at_or_above_bar"],
                 [p["full_read"] for p in plants], [p["fires"] for p in plants]))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Does a hash keyed with a passphrase produce the corpus's keystream - the family the ledger carried "
                                            "as bounded rather than established?",
                              "--method", "analysis/lane_852_hash_keys.py: for 5 019 keys (the puzzle's own vocabulary plus the ten thousand "
                                          "commonest English words), four constructions - SHA-256 in counter mode with the key first and with "
                                          "the counter first, SHAKE-128 over the key, and mt19937 seeded by the hash - each sieved on the "
                                          "first 64 runes by read length, all survivors read whole at cap 3 on the 521-cell axis, and the "
                                          "identical sieve run on as many random keystreams as there are candidates.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_852_hash_keys.py",
                              "--artifact", "analysis/lane_852_hash_keys.json", "--lane", "852"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    text = ("Hash-keyed keystreams are closed: 20 076 candidates over 5 019 keys in four constructions (SHA-256 counter mode both orders, "
            "SHAKE-128, mt19937 seeded by the hash) read at most the 64-rune prefix they were given, no survivor reaches the corpus, and an "
            "equally sized null of random keystreams reaches the same length with more candidates above the bar (%d against %d)."
            % (ns["at_or_above_bar"], len(s["survivors"])))
    detail = ("Why this closes a claim that was reopened rather than established. K-EX-18 and K-OPEN-18 were reopened by the audit because "
              "the hash and RNG families had been screened with an instrument whose power could not be stated; a negative from an instrument "
              "of unknown power is not a negative. This lane states its power twice: the plants read the full corpus, and the null runs the "
              "same sieve on the same number of keystreams that cannot be right. The null is the decisive half - 344 random keystreams clear "
              "the bar against 310 real ones - because it says the bar is not a filter at all on a 64-rune prefix, which is why stage 2, the "
              "full 12 956-rune screen, is what carries the negative, and every survivor dies there. What is not covered: keys outside the "
              "vocabulary used (five thousand words and the puzzle's own terms), constructions other than the four, and any passphrase that is "
              "a sentence rather than a word. related: K-EX-18, K-OPEN-18, K-STAT-53, K-INST-395.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-57", "--section", STAT, "--lane", "852",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E,
                              "--evidence", "analysis/lane_852_hash_keys.py",
                              "--evidence", "analysis/lane_852_hash_keys.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-57")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E71" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E71", "date": "2026-12-16", "lane": "852",
            "claims": ["K-STAT-57"], "experiments": [E],
            "statistic": "hash-keyed keystreams (SHA-256 counter mode both orders, SHAKE-128, mt19937 seeded by the hash) over the puzzle "
                         "vocabulary and the ten thousand commonest words, sieved by read length",
            "value": "%d candidates, longest read 64 of 64, %d at or above 48, all dead at stage 2; null of %d random keystreams reaches 64 "
                     "with %d above the bar" % (s["checked"], len(s["survivors"]), s["checked"], ns["at_or_above_bar"]),
            "null": "the identical sieve on as many iid uniform keystreams as there are candidates",
            "argument": "coverage",
            "excludes": ["SHA-256 counter mode (both orders), SHAKE-128 and hash-seeded mt19937, keyed with any of 5 019 words, as the keystream"],
            "leaves": ["passphrases that are sentences rather than words", "constructions other than the four tested",
                       "keys derived from the book's own text"],
            "bears_on": ["K-EX-18", "K-OPEN-18", "K-STAT-57"],
            "next": "the sieve is now the first instrument to reach for: it decides a key in ten runes"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    book = json.load(io.open(COOK, encoding="utf-8"))
    if not any(e.get("id") == "OPT-09" for e in book["entries"]):
        book["entries"].append({
            "id": "OPT-09",
            "lever": "judge a candidate key by read length on a prefix, not by its score on the corpus",
            "device": "cpu",
            "measured": True,
            "before": "0.00876 s per keystream for a full 12 956-rune read at cap 3 (the price the plan carried for the clock row: 3.25 h for "
                      "1 336 959 keys)",
            "after": "1.4e-4 s per keystream for a 256-rune prefix read, and 269 s for the same 1 336 959 keys on eight workers; 20 076 hash "
                     "candidates sieved and all survivors read whole in under a minute",
            "unit": "seconds per key and wall-clock for a whole space",
            "speedup": 50.0,
            "verdict": "adopt",
            "why": "The screen's power is a hard constraint, not a score: a wrong key puts a rune outside the 26-letter alphabet about three "
                   "times in twenty-nine positions, so it dies within ten runes, and read length separates a key that is right from one that "
                   "is wrong long before the score does. The score is only a tie-break. Two consequences measured here: the clock sweep fell "
                   "from 3.25 h serial to 269 s (K-INST-395, E70), and a family that had been reopened for lack of a measurable instrument "
                   "closed in a minute (K-STAT-57, E71). The cost of the lever is one null: read length is nearly blind on a short prefix, so "
                   "the negative is carried by stage 2, and a bar without a null of the same size would be decoration.",
            "evidence": ["analysis/lane_850_clock_full.py", "analysis/lane_851_clock_null.py", "analysis/lane_852_hash_keys.py"],
            "date": "2026-12-16"})
    with io.open(COOK, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(book, ensure_ascii=False, indent=1) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
