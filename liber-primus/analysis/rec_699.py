"""The numbers the book computes about itself: verified from the runes, and read as key material for the first time.

The owner of this project passed on a claim from the Uncovering Cicada wiki: "THE INSTAR EMERGENCE" sums to 761 in Gematria Primus, and the
parable's three sentences sum to 1259, 1031, 1229, whose product is 1 595 277 641. `lane_862` reproduces all of it from
`data/krisyotam_runes.txt` alone, under the segmentation rule this tree established (a line break splits a word and carries no marker,
`K-COR-12`, so the unit is the sentence and the page's own label PARABLE is not part of sentence one).

What that adds
--------------
  * **`K-EXT-24`** — the external claim, recorded with its verification rather than with its URL: 761 for the title (17 runes), 449 for the
    label, 1259 / 1031 / 1229 for the three sentences, product 1 595 277 641 matching the wiki digit for digit, and the primality status of
    each. All five are prime, and the product is composite *by construction* — `lane_199`'s docstring said otherwise and is corrected.
  * **`K-STAT-74`** — the documented-integer family re-read with the repaired decoder. `E46`'s negative came from `lane_829`, which reads
    through `lane_816`'s `p < 26` gate (the defect of `K-STAT-68`), and its list carried 3301, 509, 503, 845145127, 1033, 761, 167,
    2 143 909 608 and the years — **not** the parable's own numbers. Fifteen candidates x six derivations (MT19937, xorshift32, KISS99,
    decimal digits, base-29 digits, and the digits as cumulated *steps*), each with its own plant.
  * **`K-INST-398`** — the blast radius of `K-STAT-68` is larger than the six lanes it named: `lane_816` and `lane_829` carry the same gate,
    so `E42`'s thirteen arithmetic sequences and `E46`'s integers are void as negatives too.

    python3 analysis/rec_699.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
EXT = "9. What the community has measured, and how it compares"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    s = json.load(io.open(os.path.join(HERE, "lane_862_instar_numbers.json"), encoding="utf-8"))
    a = s["arithmetic"]
    best = s["read"]["best"]

    exp = once(
        map_ledger.record_experiment, "EXP-788-INSTAR-NUMBERS",
        question="Do the numbers the book computes about itself read the corpus as key material?",
        method="the parable's sentence sums and the title's sum recomputed from the canonical runes under the sentence rule; then 15 "
               "documented integers x 6 derivations (MT19937, xorshift32, KISS99, decimal digits, base-29 digits, digits as cumulated "
               "steps), each read through lane_859's repaired decoder with its own plant behind it",
        result="arithmetic reproduces exactly: title 761, label 449, sentences %s, product %d (wiki: %d), reversal %d. All five numbers "
               "are prime; the product is their product and therefore composite. Read: best screen %.4f per rune, full read %.4f, against "
               "a genuine read at -2.89 and a read bar of -3.2; every one of the %d plants recovers at rank 1 of 20."
               % ("/".join(str(x["sum"]) for x in a["lines"]), a["product"], a["product"],
                  a["reversal"], best["screen_per_rune"], best["full_per_rune"],
                  s["candidates"] * s["generators"]),
        verdict="pass",
        artifacts=["analysis/lane_862_instar_numbers.py", "analysis/lane_862_instar_numbers.json"],
        lane="862")

    once(map_ledger.record_claim, "K-EXT-24",
         "The parable's own arithmetic is verified from our transcription: the title sums to 761 and the three sentences to 1259, 1031 and "
         "1229, five primes whose product is 1 595 277 641",
         detail="The claim reached this project from the Uncovering Cicada wiki and is recorded as external data with its check rather than "
                "with its URL. Recomputed from `data/krisyotam_runes.txt` alone, with Gematria Primus prime values and the sentence rule of "
                "`K-COR-12` (a line break splits a word and carries no marker, so the printed lines are an artefact of layout): "
                "THE INSTAR EMERGENCE = 761 over 17 runes; PARABLE = 449, which the sentence sums exclude and which is why a naive sum of the "
                "first printed line reads 1708; sentence 1 LICE THE INSTAR TUNNELNG TO THE SURFACE = 1259; sentence 2 WE MUST SHED OUR OWN "
                "CIRCUMFERENCES = 1031; sentence 3 FIND THE DIVUINITY WITHIN AND EMERGE = 1229; product 9 = 1 595 277 641, matching the "
                "wiki. All five are prime - probability about 6.6e-5 if the word choices were not engineered - and the product is composite "
                "by construction, while its decimal reversal 1 467 725 951 is prime. `lane_199`'s docstring said the product was prime and "
                "`lane_862` corrects it.",
         epistemic="established",
         evidence=["analysis/lane_862_instar_numbers.py", "analysis/lane_862_instar_numbers.json"],
         experiment="EXP-788-INSTAR-NUMBERS", section=EXT, lane="862")

    once(map_ledger.record_claim, "K-STAT-74",
         "The documented integers read nothing as key material, and neither do the parable's own numbers: 90 derivations, 0 reads, every "
         "plant certified",
         detail="`E46` reported 71 candidates and 0 survivors, but it read through `lane_829`, which inherits `lane_816`'s `p < 26` gate and "
                "its Latin-order model - the defect of `K-STAT-68` - so the negative was measured by a decoder with no power against the "
                "corpus, and its list did not carry the parable's numbers at all (3301, 509, 503, 845145127, 1033, 761, 167, 2 143 909 608 "
                "and the puzzle years). Re-read here with `lane_859`'s repaired decoder: 15 integers (the title's 761, the three sentence "
                "sums 1259/1031/1229, their sum 3519, their product 1 595 277 641, its reversal 1 467 725 951, the label's 449, plus 3301, "
                "509, 503, 845145127, 1033, 167, 2 143 909 608) x 6 derivations (MT19937, xorshift32, KISS99, decimal digits, base-29 digits, "
                "digits as cumulated steps) = 90 streams. Best screen -4.6532 per rune, full read -4.7237, against a genuine read at about "
                "-2.89 and noise at -4.41; no stream reads. Every candidate's own plant recovers at rank 1 of 20, so the negative has power "
                "this time.",
         epistemic="bounded",
         evidence=["analysis/lane_862_instar_numbers.py", "analysis/lane_862_instar_numbers.json"],
         experiment="EXP-788-INSTAR-NUMBERS", section=STAT, lane="862")

    once(map_ledger.record_claim, "K-INST-398",
         "The alphabet defect reaches further than the six lanes it was recorded against: the integer and arithmetic-sequence families were "
         "read through the same gate",
         detail="`K-STAT-68` named lanes 841, 847, 848, 850, 851 and 852. The same `p < 26` gate and the same Latin-order model sit in "
                "`lane_816_keytext_repair`, which `lane_829_documented_numbers` reads through, so `E42` (thirteen arithmetic sequences as "
                "keystreams) and `E46` (documented integers as seeds) were also measured by a decoder that rejects its own true key. Both are "
                "void as negatives and both are owed a re-read: `E46`'s has been done (`K-STAT-74`, 90 derivations, 0 reads), `E42`'s is "
                "priced in `P19`.",
         epistemic="established",
         evidence=["analysis/lane_862_instar_numbers.py", "analysis/lane_829_documented_numbers.py",
                   "analysis/lane_816_keytext_repair.py"],
         experiment="EXP-788-INSTAR-NUMBERS", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="862")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E82" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E82", "date": "2026-12-17", "lane": "862",
            "claims": ["K-EXT-24", "K-STAT-74", "K-INST-398"], "experiments": ["EXP-788-INSTAR-NUMBERS"],
            "statistic": "the parable's sentence sums recomputed from the canonical runes, then 15 documented integers x 6 derivations as "
                         "keystreams through the repaired decoder",
            "value": "title 761 (17 runes), label 449, sentences 1259 / 1031 / 1229, product 1 595 277 641 - all five sums prime; read: best "
                     "screen -4.6532, full -4.7237, 0 of 90 streams read",
            "null": "each stream's own plant must recover real plaintext at rank 1 of 20 before its negative counts (all 90 did); bars from "
                    "lane_858: genuine read -2.89, noise -4.41",
            "argument": "statistics",
            "excludes": ["761, 1259, 1031, 1229, their sum, their product and its reversal as PRNG seeds, decimal digits, base-29 digits or "
                         "cumulated steps"],
            "leaves": ["the same numbers as positions rather than as key material", "the product used as a modulus or a state size"],
            "bears_on": ["K-INST-381", "K-STAT-68", "K-INST-398", "K-STR-06"],
            "next": "re-read the thirteen arithmetic sequences of E42 with the repaired decoder (P19), since they share the voided gate"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
