"""The prose arm becomes publishable: trigram 0.960 with the true key first, and LP2 stays 0.6 nats below its own plant.

`K-INST-415` left the prose arm at 0.387 recovery and said plainly that no negative drawn on it may be published. The fix costs one dimension of
state, not a new instrument: a trigram needs p_{i-1} and p_{i-2}, both functions of the residue and of the last two burn counts, so the Viterbi
state becomes (r, b_prev) and the emission is Q3[p_{i-2}, p_{i-1}, p_i] with the trigram interpolated against its own bigram.

    prose plant, 3 000-rune prefix    trigram 0.960 recovery, true key 1 of 13, z = +37.8
    numeric plant, same model         0.072 recovery, rank 5 of 13  (the mismatch is the control)

Then the same screen on LP2's first 2 000 runes, 24 keys from the sacred-integer family of lane 912, with the bar fixed in advance as the
expected maximum of a family that size from its own spread: max -2.6130 against a bar of -2.5936, so the family maximum is below what its own
size produces by chance. The plant's true key, for scale, sits at -2.0145 - six tenths of a nat per rune above the corpus's best.

    python3 analysis/lane_913_prose_trigram.py
    python3 analysis/lane_914_prose_arm_on_corpus.py
    python3 analysis/rec_745.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-830-PROSE-TRIGRAM"
CLAIM = "K-INST-417"
ART = ["analysis/lane_913_prose_trigram.py", "analysis/lane_913_prose_trigram.json",
       "analysis/lane_914_prose_arm_on_corpus.py", "analysis/lane_914_prose_arm_on_corpus.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    t = json.load(io.open(os.path.join(HERE, "lane_913_prose_trigram.json"), encoding="utf-8"))
    c = json.load(io.open(os.path.join(HERE, "lane_914_prose_arm_on_corpus.json"), encoding="utf-8"))
    pro, num = t["plants"]["prose"], t["plants"]["numeric"]
    best = c["best"]

    once(
        map_ledger.record_experiment, EXP,
        question="Can the prose arm of the register screen be brought to the power at which its negatives may be published, and what does it "
                 "then say about LP2?",
        method="a trigram interpolated with its own bigram, carried by the same drift DP with the state extended to (residue, previous burn "
               "count); measured on the prose and numeric plants over a 3 000-rune prefix, then applied to LP2's first 2 000 runes over 24 "
               "keys of the sacred-integer family with the family-size bar fixed in advance",
        result="Yes. The prose plant is read at %.3f with the true key first of %d at z = %+.2f, where the bigram reached 0.387; the numeric "
               "plant under the same model is read at %.3f, which is the mismatch control. On LP2 the family maximum is %+.4f against a bar "
               "of %+.4f, so nothing in the family is prose: the plant's own true key sits at %+.4f, six tenths of a nat per rune above the "
               "corpus's best."
               % (pro["recovery_trigram"], pro["rank_of_true_key"], pro["z"], num["recovery_trigram"],
                  c["score_max"], c["expected_family_max"], pro["score"]),
        verdict="pass", artifacts=ART, lane="914")

    once(map_ledger.record_claim, CLAIM,
         "The prose arm is publishable at last: the trigram reads its own plant at %.3f with the true key first of %d (z = %+.2f) against "
         "%.3f for the bigram, and under it LP2's first %d runes give a family maximum of %+.4f against a family-size bar of %+.4f, with the "
         "plant's true key at %+.4f - so no key of the sacred-integer family turns the book into prose, at an instrument that can now carry "
         "that negative"
         % (pro["recovery_trigram"], pro["rank_of_true_key"], pro["z"], 0.3865, c["prefix"], c["score_max"],
            c["expected_family_max"], pro["score"]),
         detail="**What the extra order buys.** A trigram needs the last two plaintext symbols, and with a periodic stream both are functions "
                "of the residue and the last two burn counts, so the state becomes (r, b_prev) - 40 x 3 - and the emission is "
                "Q3[p_{i-2}, p_{i-1}, p_i]. Recovery of a prose plant goes 0.162 (unigram) -> 0.387 (bigram) -> %.3f (trigram), and only at "
                "the last of those does the true key become the single best of its family, which is the condition K-INST-415 said had to be "
                "met before a prose negative could be published. **The control.** The numeric plant under the same model is read at %.3f, so "
                "the arm reads the register it is for and not registers in general. **What the corpus says.** Over %d keys drawn from the "
                "sacred-integer family the maximum is %+.4f, below the %+.4f that a family of that size produces from its own spread, and the "
                "plant's true key is %+.4f - a gap of %.2f nats per rune, which is the distance between prose and a wrong-key decode and not "
                "a near miss. **What it does not say.** The measurement is on a %d-rune prefix of one family of 24 keys, so the negative is "
                "scoped to that prefix and that family; the corpus as a whole, and the families the map prices in hours, are not covered by "
                "it. **What it enables.** Any future negative can now be stated in both registers, which is what the closure map's U column "
                "was asking for."
                % (pro["recovery_trigram"], num["recovery_trigram"], c["n_keys"], c["score_max"],
                   c["expected_family_max"], pro["score"], pro["score"] - c["score_max"], c["prefix"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="914")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E124" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E124", "date": "2026-12-17", "lane": "914",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "recovery and true-key rank of the prose trigram on its own plant, and the trigram score of LP2 over the "
                         "sacred-integer key family read against a family-size bar",
            "value": "plant %.3f, true key 1 of %d, z %+.2f; numeric plant %.3f; corpus max %+.4f against bar %+.4f (plant true key %+.4f)"
                     % (pro["recovery_trigram"], pro["rank_of_true_key"], pro["z"], num["recovery_trigram"],
                        c["score_max"], c["expected_family_max"], pro["score"]),
            "null": "random period-40 streams for the plant bar, and the family's own expected maximum for the corpus, both fixed in advance",
            "argument": "statistics",
            "excludes": ["the sacred-integer family as a prose key for LP2's first 2 000 runes",
                         "the complaint that a prose negative could not be published for want of decoder power"],
            "leaves": ["the corpus beyond 2 000 runes and the generator families the map prices, now screenable in both registers",
                       "trigram-level power on the numeric arm, which is still the unigram-and-bigram one"],
            "bears_on": ["K-INST-415", "K-INST-416", "K-OPEN-21"],
            "next": "run the two-register screen on a priced generator family at full length"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("prose plant %.3f rank %d z %+.2f ; corpus max %+.4f vs bar %+.4f ; plant key %+.4f"
          % (pro["recovery_trigram"], pro["rank_of_true_key"], pro["z"], c["score_max"],
             c["expected_family_max"], pro["score"]))
    print("done")


if __name__ == "__main__":
    main()
