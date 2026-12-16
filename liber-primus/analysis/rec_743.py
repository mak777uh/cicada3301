"""Both arms of the register question now read their own register, and the bigram costs no extra state.

`lane_910` gave the number-list screen power on the numeric side (94.2 per cent of a plant) and almost none on the prose side (16.2 per
cent), because a unigram prose model is barely a decoder. That asymmetry made the screen one-sided: it could say "this is a number list"
when the numeric model happened to win, but it could not tell a prose ciphertext from a numeric one on the merits.

The fix is inherent in the drift DP rather than bolted onto it. With a periodic stream the plaintext is p = (c_i - k_{i+r}) mod 29, so the
*previous* plaintext is a function of (i-1, r-b) where b is the number of draws burned at i. The bigram therefore costs no extra state - the
residue stays the only hidden variable and the burn count moves into the emission - so both arms get a bigram for the price of one:

    plant          numeric bigram      prose bigram     delta vs decoys        rank of the true key
    numeric        0.9815              0.0686           +0.1823 / +0.0246      1 of 41
    prose          0.0602              0.3865           -0.2475 / -0.0259      32 of 41

The numeric arm improved from 94.2 to 98.2 per cent and still ranks the true key first, now at 5.6 standard deviations above the decoy mean.
The prose arm improved from 16.2 to 38.6 per cent - measured, still weak, and its rank of 32 is the honest consequence of that weakness: on a
prose ciphertext the discriminating statistic is the prose score rather than the delta, and 38.6 per cent recovery is not enough to make the
true key the single best of 41.

On the real corpus over 40 keys of the same period-40 family the delta maximum is -0.0164 against a plant bar of +0.0246, and the best
prose-read of those 40 decodes is -2.3441: the corpus sits on the prose side of the fence and below the numeric bar, which is what a
non-numeric, non-readable-to-bigram-key stream looks like at this instrument's power.

    python3 analysis/lane_911_register_bigram.py
    python3 analysis/rec_743.py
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
EXP = "EXP-828-REGISTER-BIGRAM"
CLAIM = "K-INST-415"
ART = ["analysis/lane_911_register_bigram.py", "analysis/lane_911_register_bigram.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_911_register_bigram.json"), encoding="utf-8"))
    num, pro, real = d["plants"]["numeric"], d["plants"]["prose"], d["real_corpus"]
    z_num = (num["delta"] - num["decoy_delta_mean"]) / num["decoy_delta_sd"]
    z_pro = (pro["delta"] - pro["decoy_delta_mean"]) / pro["decoy_delta_sd"]

    once(
        map_ledger.record_experiment, EXP,
        question="Can the bigram be carried by the same residue DP that carries the repair, so that the prose arm of the register screen "
                 "is as readable as the numeric arm rather than four times weaker?",
        method="the previous plaintext written as a function of the residue and the burn count, so the emission becomes a bigram with no "
               "extra state; both arms rebuilt as bigrams over the same 29-value alphabet and re-measured on the same two plants, with "
               "random period-40 decoys as the bar",
        result="Yes, and it costs nothing in state. The numeric plant is read at %.4f by the numeric bigram against %.4f by the prose "
               "bigram, true key %d of 41, delta %+.4f against a decoy mean of %+.4f (sd %.4f). The prose plant is read at %.4f against "
               "%.4f, and its delta %+.4f sits %+.2f sd from the decoy mean, which is why its rank is %d of 41: the prose arm improves "
               "from the unigram's 0.162 to 0.387 and is still the weak arm. On the real corpus over %d keys the delta maximum is %+.4f "
               "against a bar of %+.4f, and the best prose-read of those decodes is %+.4f."
               % (num["recovery_numeric_model"], num["recovery_prose_model"], num["rank_of_true_key"],
                  num["delta"], num["decoy_delta_mean"], num["decoy_delta_sd"],
                  pro["recovery_prose_model"], pro["recovery_numeric_model"], pro["delta"], z_pro,
                  pro["rank_of_true_key"], real["n_keys"], real["delta_max"], d["bar"],
                  real["read_prose_decode_under_prose_max"]),
        verdict="pass", artifacts=ART, lane="911")

    once(map_ledger.record_claim, CLAIM,
         "The register screen is now symmetric in what the arms know rather than in how well they decode: the numeric bigram reads %.1f "
         "per cent of a number-list plant and the prose bigram %.1f per cent of a prose plant, against %.1f and %.1f for the mismatched "
         "arm, and on %d keys of the same period-40 family the real corpus stays at delta %+.4f against a plant bar of %+.4f"
         % (100 * num["recovery_numeric_model"], 100 * pro["recovery_prose_model"],
            100 * num["recovery_prose_model"], 100 * pro["recovery_numeric_model"],
            real["n_keys"], real["delta_max"], d["bar"]),
         detail="**The instrument.** The bigram costs no state, because with a periodic stream the previous plaintext is a function of the "
                "residue and the number of draws burned at the current position: p_{i-1} = (c_{i-1} - k_{i-1+r-b}) mod 29. So the residue "
                "stays the only hidden variable, the burn count moves into the emission, and the decoder that carries the repair also "
                "carries a bigram. That is why the prose arm improves from 0.162 to 0.387 without touching the search. **Power.** The "
                "numeric arm reads a Benford number list at %.4f with the true key %d of 41, %+.2f sd above the decoy mean; the prose arm "
                "reads transliterated KJV prose at %.4f with its delta %+.2f sd below the decoy mean and rank %d of 41. The mismatched "
                "arms read %.4f and %.4f, so neither model is a general-purpose decoder - each is a register. **The asymmetry that "
                "remains.** A 0.387 decoder cannot make the true key the single best of 41 on prose, and that is the honest statement of "
                "the instrument's prose power rather than a null. **The corpus.** Over %d keys the delta maximum is %+.4f, below the "
                "plant bar %+.4f, and the best prose-read is %+.4f: the corpus is neither a number list by this screen nor readable "
                "prose to it, which is exactly the shape a feedback construction leaves. **What it does not do.** Forty keys is a "
                "demonstration, the plant's symbol mapping is the model's own, and the prose arm still needs a trigram before a null "
                "drawn on it can be published."
                % (num["recovery_numeric_model"], num["rank_of_true_key"], z_num,
                   pro["recovery_prose_model"], z_pro, pro["rank_of_true_key"],
                   num["recovery_prose_model"], pro["recovery_numeric_model"],
                   real["n_keys"], real["delta_max"], d["bar"], real["read_prose_decode_under_prose_max"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="911")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E122" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E122", "date": "2026-12-17", "lane": "911",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "recovery of a number-list plant and of a prose plant by two bigram models carried by the same residue DP, and "
                         "the same delta on the real corpus",
            "value": "numeric plant %.4f / prose arm %.4f (mismatched %.4f / %.4f), true key 1 of 41 and %d of 41; real corpus delta max "
                     "%+.4f against plant bar %+.4f"
                     % (num["recovery_numeric_model"], pro["recovery_prose_model"], num["recovery_prose_model"],
                        pro["recovery_numeric_model"], pro["rank_of_true_key"], real["delta_max"], d["bar"]),
            "null": "random period-40 streams, each key its own control, with the plants' decoy distributions as the bar",
            "argument": "statistics",
            "excludes": ["a unigram prose model as sufficient for a register screen",
                         "the period-40 family as a number list or as bigram-readable prose"],
            "leaves": ["the prose arm's power as the limit: 0.387 recovery is not enough for a published null on prose",
                       "a trigram emission, which costs one more burn dimension of state"],
            "bears_on": ["K-OPEN-21", "K-INST-414"],
            "next": "trigram emission for the prose arm, then point the screen at a priced generator family"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("numeric %.4f vs prose arm %.4f; prose %.4f; real delta max %+.4f vs bar %+.4f"
          % (num["recovery_numeric_model"], num["recovery_prose_model"], pro["recovery_prose_model"],
             real["delta_max"], d["bar"]))
    print("done")


if __name__ == "__main__":
    main()
