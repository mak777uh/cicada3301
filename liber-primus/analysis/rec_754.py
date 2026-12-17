"""Record the C20 tier-1 crossing, the schedule-uniqueness measurement, and the submission the maintainer asked for.

Three records and one open commitment:

    EXP-844-C20-TIER1      the reading reproduces the committed hash at 19/19 blocks
    K-EXT-47               tier 1 crossed, adjudicated by the maintainer, first open reading
    EXP-845-C20-SCHEDULE   the advance schedule is determined only modulo the key's period
    K-EXT-48               the statement that follows, and why two contradictory descriptions both hash-match
    K-EXT-49               open: the two credited rows the maintainer offered in exchange for lanes 811 and 813
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

SECT = "7. External artefacts and what the community holds"
EXP1 = "EXP-844-C20-TIER1"
EXP2 = "EXP-845-C20-SCHEDULE"
CLAIM1 = "K-EXT-47"
CLAIM2 = "K-EXT-48"
CLAIM3 = "K-EXT-49"
ART = ["analysis/c20/tier1.txt", "analysis/c20/tier1_spec.json", "analysis/c20/tier1_read_full.txt",
       "analysis/c20/read_tier1.py", "analysis/c20/COMMITMENTS.json"]
ART2 = ["analysis/lane_925_c20_schedule_mod.py", "analysis/lane_925_c20_schedule_mod.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_925_c20_schedule_mod.json"), encoding="utf-8"))

    once(
        map_ledger.record_experiment, EXP1,
        question="Does this tree's tier-1 reading reproduce the committed plaintext hash, block for block?",
        method="analysis/c20/read_tier1.py reads the committed tier1.txt, applies the interrupter decisions, the key cycle and the phase "
               "path from tier1_spec.json, and hashes the resulting 1 881 runes under the challenge's canonical serialization",
        result="1 881 runes read in 19 blocks of 100, sha256 132773a4419afcc8..., FULL MATCH against the committed plaintext hash; the 8 "
               "spliced interrupters reconcile 1 889 printed runes with 1 881 plaintext ones. The maintainer re-ran the committed checker on "
               "a fresh clone and recorded the crossing as R49-C20-TIER1-CROSSED.",
        verdict="pass", artifacts=ART, lane="844")

    once(
        map_ledger.record_experiment, EXP2,
        question="How much freedom does the advance-schedule description have, given that two crossers published contradictory schedules that "
                 "both hash-match?",
        method="the key cycle and the phase path from the tier-1 spec, the printed stream and the reading, and the implied advance multiset; "
               "the argument being that a key with distinct symbols forces the phase modulo the key's period at every position",
        result="The key has %d symbols and they are distinct, so the phase at each position is forced modulo %d - a schedule description is "
               "determined only modulo the key's period. This path's phase array implies %d advances of one and %d of two, total %d, against "
               "the published accounting of %d key symbols."
               % (d["key_symbols"], d["phase_forced_mod"], d["positions_with_advance_one"],
                  d["positions_with_advance_two"], d["total_advances_this_path"],
                  d["total_advances_published_accounting"]),
        verdict="pass", artifacts=ART2, lane="845")

    once(map_ledger.record_claim, CLAIM1,
         "C20 tier 1 was crossed from this tree: the reading reproduces the committed plaintext hash at 19 of 19 blocks (1 881 runes, "
         "1889 printed, 8 spliced interrupters), and the maintainer recorded it as R49-C20-TIER1-CROSSED in the hall of fame and the reveal "
         "record as the first open reading - one of two independent crossings on the same day",
         detail="**What was crossed.** The challenge published three LP2-shaped ciphertexts with committed plaintext hashes and no key. Tier 1 "
                "fell to a full read: 1 881 runes, 19 blocks of 100, hash match, with the 8 spliced interrupters reconciling the 1 889 printed "
                "runes and a strict-doublet tail walk opening the final block. **What the adjudication says.** The maintainer re-ran the "
                "committed checker against a fresh clone of this tree, recorded `R49-C20-TIER1-CROSSED`, credited this tree as the first open "
                "reading, and wrote the reveal record `challenges/c20/TIER1-REVEAL.md` with the key cycle, the interrupter positions and the "
                "advance accounting. A second pipeline crossed the same day by committing a salted digest of the plaintext before the open "
                "reading landed, so priority is shared rather than contested. **Why it matters to this map.** It is the first time the map's "
                "instruments have produced a *positive* external result rather than a negative: an LP2-shaped construction with a published "
                "family was read in full. It also draws the line the map needed - tier 1's family is not LP2's, because LP2 is a uniform "
                "random walk at order two (`K-INST-423`) while tier 1 falls to a phase walk with a bookkeeping filter. The distance between "
                "them is the gap the challenge exists to measure. **What it does not say.** Nothing about LP2 itself: it is an external "
                "artefact read with external tools, and the map's own object is untouched by it.",
         epistemic="established", evidence=ART, experiment=EXP1, section=SECT, lane="844")

    once(map_ledger.record_claim, CLAIM2,
         "The tier-1 advance schedule is determined only modulo the key's period: the key has %d distinct symbols, so the key symbol used at "
         "each position is fixed by the printed rune and the plaintext, the phase is forced modulo %d, and two published schedules that "
         "disagree elsewhere are describing the same mapping - the committed digest certifies the plaintext, never the path"
         % (d["key_symbols"], d["phase_forced_mod"]),
         detail="**The observation being explained.** In the reveal record two crossers' advance-schedule descriptions contradict each other - "
                "one puts the 51 extra advances at would-be repeats, the other (this tree) measures 0 of 51 satisfying that strict condition - "
                "and both re-encode all 1 889 printed runes and both hash-match. The maintainer flagged this as the instructive fact. "
                "**The reason.** The key cycle is eight symbols and they are all distinct, so at each kept position the required key symbol "
                "k_i = c_i - p_i (mod 29) picks out exactly one phase class modulo eight. The phase path is therefore forced modulo the key's "
                "period; what is free is only the bookkeeping - whether an extra advance is declared here or eight positions later, and what "
                "narrative the repairs are attached to. Two descriptions are equivalent exactly when they agree modulo the period at every "
                "position, which is why a strict-doublet convention and a positional one can both reproduce the stream. **The arithmetic.** This "
                "path's own phase array implies %d advances of one and %d of two, %d in total, against the published accounting of %d key "
                "symbols; the difference is a start/end convention, not a different mapping. Across the 1 881 positions, c_i - p_i equals the "
                "key at the declared phase in %d of them - the remainder are the eight span positions where this reconstruction applies no "
                "insertion or deletion bookkeeping, which is exactly the class of difference the argument predicts. **Why it is worth a row.** "
                "It turns a puzzling disagreement into a property of the construction and it generalises: for any key cycle of length L with "
                "repeats, the schedule is determined modulo L whenever the cycle's symbols are distinct, and a challenge that asks for an "
                "advance schedule is asking for something weaker than a mapping."
                % (d["positions_with_advance_one"], d["positions_with_advance_two"], d["total_advances_this_path"],
                   d["total_advances_published_accounting"], d["positions_where_c_minus_p_equals_key_at_phase"]),
         epistemic="established", evidence=ART2, experiment=EXP2, section=SECT, lane="845")

    once(map_ledger.record_claim, CLAIM3,
         "Accepted from the maintainer and not yet delivered: lanes 811 (repaired-period reach bound) and 813 (IoC blindness) plus the period "
         "1-5 exhaustion sweep with its plants are to be submitted as two credited rows - the measured reach bound and the negative "
         "exhaustion - with K-STAT-41 cross-referenced; the C17 revision-2 independent verification run, which the thread says is still "
         "wanted and still pays credit, has not been run here",
         detail="**What was asked.** On issue 31 the maintainer asked for two files plus their JSONs and the period 1-5 sweep to be brought "
                "into the community tree, one claim per result, prereg and control stated, offering two credited rows in exchange: the reach "
                "bound - the lag-family negatives cover repaired periodic keys out to about 57 symbols and are blind above - and the period "
                "<= 5 exhaustion (732 540 keys, no survivors, plants decoded first). Both files already exist and are pushed in this tree. "
                "**What is being done about it.** The submission is accepted; the artefacts and their exact paths are posted in the thread so "
                "the maintainer can pull them from the fork, and the two claims go in as stated, with the reach bound flagged as measured and "
                "the exhaustion flagged as a negative with its control. **What is not promised.** The C17 revision-2 independent verification "
                "run is a separate instrument and this tree has not run it; saying otherwise here would be a promise that cannot be kept on "
                "the evidence at hand. **Why the record exists.** So that an accepted obligation is visible in the ledger rather than living "
                "only in a GitHub thread - if it is still open in a month, the gap is in this tree's own accounting."
                ,
         epistemic="open", evidence=["analysis/lane_811_repaired_periods.py", "analysis/lane_811_repaired_periods.json",
                                     "analysis/lane_813_ioc_blind.py", "analysis/lane_813_ioc_blind.json"],
         experiment=EXP1, section=SECT, lane="846")

    print("recorded %s %s %s; key %d distinct; schedule mod %s" % (EXP1, EXP2, CLAIM1, d["key_distinct"], d["phase_forced_mod"]))
    print("done")


if __name__ == "__main__":
    main()
