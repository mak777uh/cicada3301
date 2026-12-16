"""The register screen pointed at the puzzle's own numbers: the family maximum is seed 845145127, and it is chance.

`lane_911` calibrated the two-armed screen (numeric bigram 0.9815 on a number-list plant, prose bigram 0.3865 on a prose plant, mismatched
arms 0.0686 and 0.0602). This lane points it at a family with a prior: period-40 streams from 34 integers the puzzle itself printed and the
text repeats, through three conventions (Mersenne Twister, Python's Mersenne, SHA-256 expansion), 102 keys.

The largest delta is +0.0312, from seed 845145127 expanded by SHA-256 - and 845 145 127 is 3301 x 509 x 503, the product the puzzle prints,
which is exactly the kind of number that makes a family maximum look like a finding. It is not one: the value is z = +2.24 against the
family's own spread (mean -0.1574, sd 0.0843), and a family of 102 draws reaches +0.0558 by chance (mu + 2.53 sd), which is *above* the
observed maximum. The plant's decoy bar (+0.0246) is a lower bar than the family's own size, which is why the number had to be read twice.

The prose arm reads all 102 decodes at about -2.33 per rune and cannot carry a negative of its own at 0.3865 recovery, so the only claim here
is the numeric one.

    python3 analysis/lane_912_sacred_seed_screen.py
    python3 analysis/rec_744.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "5. External keys and the string-seed class"
EXP = "EXP-829-SACRED-SEED-REGISTER"
CLAIM = "K-INST-416"
ART = ["analysis/lane_912_sacred_seed_screen.py", "analysis/lane_912_sacred_seed_screen.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_912_sacred_seed_screen.json"), encoding="utf-8"))
    b = d["best"]

    once(
        map_ledger.record_experiment, EXP,
        question="Under a period-40 stream built from the puzzle's own integers, does LP2 decode to a number list at a level the plant's "
                 "decoys do not reach?",
        method="102 keys (34 seeds the puzzle printed or the text repeats, three generator conventions) screened by the two-armed bigram "
               "screen of lane 911, with the plant decoy maximum as the bar and the family's own spread as the second bar",
        result="The family maximum is %+.4f from seed %s expanded by %s, above the plant bar %+.4f, and it is chance: the value sits at "
               "z = %+.2f in its own family (mean %+.4f, sd %.4f) and a family of %d draws reaches %+.4f by chance, which is above the "
               "observed maximum. The prose arm reads every key at about %+.4f per rune and cannot carry a negative of its own."
               % (d["delta_max"], b["seed"], b["kind"], d["bar"], d["best_z_against_family"], d["delta_mean"], d["delta_sd"],
                  d["n_keys"], d["expected_family_max"], d["prose_read_mean"]),
        verdict="pass", artifacts=ART, lane="912")

    once(map_ledger.record_claim, CLAIM,
         "No stream of this family decodes LP2 to a number list: the largest delta of %d keys is %+.4f (seed %s, %s), which is above the "
         "plant's decoy bar of %+.4f and below what a family of that size reaches by chance (%+.4f, i.e. z = %+.2f), so the family "
         "maximum is a size artefact and not a candidate"
         % (d["n_keys"], d["delta_max"], b["seed"], b["kind"], d["bar"], d["expected_family_max"],
            d["best_z_against_family"]),
         detail="**The family.** 34 seeds - 3301, 1033, 509, 503, 761, 12956, the products 3301 x 509, 3301 x 503, 509 x 503 and "
                "3301 x 509 x 503 - expanded to period-40 streams by Mersenne Twister, by Python's Mersenne and by SHA-256, 102 keys. "
                "**The tempting maximum.** Seed 845 145 127 is 3301 x 509 x 503, the product the puzzle prints, and its SHA-256 stream "
                "gives delta %+.4f, the largest of the family and above the plant's decoy bar of %+.4f. **Why it is not a finding.** "
                "The family's own spread is mean %+.4f with sd %.4f, so the maximum is z = %+.2f, and the expected maximum of %d draws "
                "from that spread is %+.4f - larger than what was observed. A maximum that is below the expectation of its own size is "
                "the definition of a null family max, whatever number it lands on. **What the prose arm says.** Every key reads at about "
                "%+.4f per rune under the prose bigram, and at 0.3865 recovery that arm is not allowed to carry a negative, so nothing is "
                "claimed about prose here. **What it leaves.** The screen is now cheap enough to point at families that are *not* built "
                "for it - the generator spaces the map prices - and the discipline it needs is the one used here: a family maximum is "
                "read against the maximum of a family of its own size, not against the smallest number in the table."
                % (d["delta_max"], d["bar"], d["delta_mean"], d["delta_sd"], d["best_z_against_family"], d["n_keys"],
                   d["expected_family_max"], d["prose_read_mean"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="912")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E123" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E123", "date": "2026-12-17", "lane": "912",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "numeric-versus-prose bigram delta of LP2 under 102 period-40 streams built from the puzzle's own integers, read "
                         "against the plant bar and against the family's own size",
            "value": "max %+.4f (seed %s, %s), z %+.2f in-family, expected family max %+.4f -> noise; prose arm reads %+.4f per rune and "
                     "carries no negative"
                     % (d["delta_max"], b["seed"], b["kind"], d["best_z_against_family"], d["expected_family_max"],
                        d["prose_read_mean"]),
            "null": "a family of the same size drawn at random, expressed as the expected maximum (mu + 2.53 sd) of the observed spread",
            "argument": "statistics",
            "excludes": ["the sacred-integer period-40 family as a number-list key for LP2",
                         "reading a family maximum against the smallest entry in a table"],
            "leaves": ["the same screen against the generator spaces the map prices, where the family is not built for it",
                       "a prose arm strong enough to carry its own negatives"],
            "bears_on": ["K-INST-415", "K-OPEN-21"],
            "next": "point the screen at a priced generator family, with the family-size null computed in advance"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("max %+.4f (seed %s/%s), z %+.2f, expected family max %+.4f -> %s"
          % (d["delta_max"], b["seed"], b["kind"], d["best_z_against_family"], d["expected_family_max"],
             "noise" if d["delta_max"] < d["expected_family_max"] else "CHECK"))
    print("done")


if __name__ == "__main__":
    main()
