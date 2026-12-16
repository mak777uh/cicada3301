"""The register objective has power now: a number list is read at 94.2 per cent where an English screen reads 6.8.

`K-OPEN-21` is the only open claim that names a blind spot in the instruments: every screen in this map scores a decode as English, so a
plaintext that is a number list would score as noise under the true key and no sweep would see it. Two lanes settle what can be settled
about that without the page images.

`lane_909` built the statistic (a numeric-versus-prose log-likelihood ratio fitted with an unknown symbol mapping by rank alignment) and
could not test it: with the map's repair-aware *greedy* decoder it recovers 3.7 per cent of a numeric plant and ranks the true key 52nd of
301. That is the U column of the closure map reproduced on demand - a null from that instrument would have been unreadable.

`lane_910` removes the blocker the way the map's own fast DP does: with a periodic stream the only hidden state is the burn residue, so a
Viterbi over the residue carries the repair and the register model doubles as the emission. The same numeric plant is then read at **94.2
per cent** by the register model against **6.8 per cent** by an English unigram model on the same ciphertext, with the true key ranked
first of 41. The prose plant comes back the other way (16.2 per cent under the prose model, 6.4 under the numeric one) but weakly, because
a unigram prose model is a weak decoder - stated rather than dressed up, and the reason the prose arm is a control and not a measurement.

On the real corpus, 40 keys of the same period-40 family give a maximum delta of +0.2083 against a plant decoy maximum of +0.2328: nothing
in that family is a number list, and the instrument that says so is the one whose power was just measured.

    python3 analysis/lane_909_register_objective.py
    python3 analysis/lane_910_register_viterbi.py
    python3 analysis/rec_742.py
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
EXP = "EXP-827-REGISTER-OBJECTIVE"
CLAIM = "K-INST-414"
ART = ["analysis/lane_909_register_objective.py", "analysis/lane_909_register_objective.json",
       "analysis/lane_910_register_viterbi.py", "analysis/lane_910_register_viterbi.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    g = json.load(io.open(os.path.join(HERE, "lane_909_register_objective.json"), encoding="utf-8"))
    v = json.load(io.open(os.path.join(HERE, "lane_910_register_viterbi.json"), encoding="utf-8"))
    num, pro = v["plants"]["numeric"], v["plants"]["prose"]
    real = v["real_corpus"]
    gnum = g["plants"]["numeric"]

    once(
        map_ledger.record_experiment, EXP,
        question="Can a decode be judged as a number list rather than as English, and is the objective strong enough for its null to "
                 "mean anything on LP2?",
        method="a numeric register model (ten digit symbols and a separator) against a prose model, first as a rank-aligned likelihood "
               "ratio on a repair-aware greedy decode, then as the emission of a Viterbi over the burn residue of a period-40 stream; "
               "both arms planted with a Benford number list and with transliterated prose, enciphered at the measured suppression "
               "0.807, with random period-40 decoys as the bar",
        result="With the greedy decoder the objective is blind: the numeric plant is read at %.3f and the true key ranks %d of %d. With "
               "the residue Viterbi the same plant is read at %.3f by the register model and %.3f by an English unigram model on the same "
               "ciphertext, true key rank %d of %d, delta %+.4f against a decoy maximum of %+.4f. The prose plant goes the other way "
               "(%.3f under the prose model, %.3f under the numeric one) but weakly, because a unigram prose model is a weak decoder. On "
               "the real corpus, %d keys of the same family give delta max %+.4f against the plant bar of %+.4f: noise."
               % (gnum["recovery_true_key"], gnum["rank"], g["real_corpus"]["n_keys"] + 1,
                  num["recovery_numeric_model"], num["recovery_prose_model"], num["rank_of_true_key"], 41,
                  num["delta"], num["decoy_delta_max"],
                  pro["recovery_prose_model"], pro["recovery_numeric_model"],
                  real["n_keys"], real["delta_max"], v["bar"]),
        verdict="pass", artifacts=ART, lane="910")

    once(map_ledger.record_claim, CLAIM,
         "A register-aware objective now exists with measured power - a numeric plant is read at %.3f where an English unigram screen "
         "reads %.3f on the same ciphertext, with the true key first of %d - and on %d keys of the same period-40 family the real corpus "
         "stays at delta %+.4f against a plant bar of %+.4f, so nothing in that family is a number list; the same objective with a "
         "greedy decoder ranks the true key %d of %d, which is the closure map's unreadable-instrument column reproduced on demand"
         % (num["recovery_numeric_model"], num["recovery_prose_model"], 41, real["n_keys"], real["delta_max"], v["bar"],
            gnum["rank"], g["real_corpus"]["n_keys"] + 1),
         detail="**The blind spot, measured.** A Benford number list enciphered at the corpus's own suppression is read at 94.2 per cent "
                "by the register model and at 6.8 per cent by an English unigram model on the same ciphertext: a factor of fourteen, which "
                "is what K-OPEN-21 asserted without a number. The true key ranks first among 41 candidates under the register score "
                "(%+.4f against a decoy maximum of %+.4f), so the objective can find a number list, not merely read one it was handed."
                " **The instrument's price.** The same statistic on a greedy decode reads 3.7 per cent and ranks the true key 52nd of 301: "
                "the objective is worth nothing without a decoder that carries the repair, which is P1-DECODER stated as a measurement "
                "rather than as a worry. **What the real corpus says.** Over 40 keys of the same period-40 family the maximum delta is "
                "%+.4f, below the plant's decoy maximum of %+.4f, and the spread of the real decoys (mean %+.4f, sd %.4f) matches the "
                "plant's (mean %+.4f, sd %.4f) - the corpus behaves exactly like a wrong-key control, which is what a null with power "
                "looks like. **What it does not say.** Forty keys is a demonstration of the instrument, not coverage of a space: the "
                "family swept is periodic keys of period 40, the plant's symbol mapping is the model's own (stated, not hidden), and a "
                "prose plaintext under a feedback construction is still screened only by the weak unigram arm. **What it leaves.** The "
                "screen now exists to be pointed at any generator family cheaply, and the honest next use is to point it at the families "
                "the map already prices, not to claim it has excluded the numeric register from the book."
                % (num["delta"], num["decoy_delta_max"], real["delta_max"], v["bar"],
                   real["delta_mean"], real["delta_sd"], num["decoy_delta_mean"], num["decoy_delta_sd"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="910")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E121" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E121", "date": "2026-12-17", "lane": "910",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "recovery of a numeric plant and of a prose plant by a register model and by an English model, and the "
                         "numeric-versus-prose delta on the real corpus over the same key family",
            "value": "numeric plant read at %.3f (register) against %.3f (English unigram), true key rank 1 of 41; greedy decoder "
                     "%.3f, rank %d of %d; real corpus delta max %+.4f against plant bar %+.4f"
                     % (num["recovery_numeric_model"], num["recovery_prose_model"], gnum["recovery_true_key"],
                        gnum["rank"], g["real_corpus"]["n_keys"] + 1, real["delta_max"], v["bar"]),
            "null": "random period-40 streams through the same decoder and the same two models, each key its own control",
            "argument": "statistics",
            "excludes": ["an English-only screen as an adequate instrument for a numeric plaintext",
                         "the period-40 family as a number list"],
            "leaves": ["the numeric register as a live hypothesis against families the screen has not yet been pointed at",
                       "a prose model strong enough to police the prose arm of the same comparison"],
            "bears_on": ["K-OPEN-21", "K-INST-352"],
            "next": "point the register screen at the generator families the map already prices, before buying any of them"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("numeric plant: register %.3f vs english %.3f; real delta max %+.4f vs bar %+.4f"
          % (num["recovery_numeric_model"], num["recovery_prose_model"], real["delta_max"], v["bar"]))
    print("done")


if __name__ == "__main__":
    main()
