"""The last self-key the drift does not kill, and it is excluded too: the chain shifted by the fire count.

`K-INST-436` excluded every fixed-lag derivation. One self-referential form survives that argument, because the drift is part of it: the chain
index shifted by the filter, c_i = p_i + c_{i-L-F(i)} where F(i) counts the fires before i - and F is visible, because every fire prints a
doublet. The decoder needs no search: the index is always earlier, so the chain runs forward.

The plant is built by the same rule in the same order and recovers exactly at its own lag, scoring -2.965 per rune against -3.995 for a uniform
sequence. On the corpus, over every lag from 1 to 300:

    fire-shifted chaining    best L 271 at -3.966, median -3.998
    fire-shifted Beaufort    best L 150 at -3.965, median -3.996

Both sit at the uniform value, not at the English one, so the fire-shifted self-key is excluded with the same margin as the fixed-lag
family: this is now every construction of the form "key at i = ciphertext at a lag", with or without the filter in the index.

    EXP-851-FIRE-SHIFTED      pass
    K-INST-437                established
    map row E135              updated
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-851-FIRE-SHIFTED"
CLAIM = "K-INST-437"
ART = ["analysis/lane_932_fire_shifted_chain.py", "analysis/lane_932_fire_shifted_chain.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_932_fire_shifted_chain.json"), encoding="utf-8"))
    pl, fam, ref = d["plant"], d["families"], d["reference"]
    a, b = fam["fire_shifted_chain"], fam["fire_shifted_beaufort"]

    once(
        map_ledger.record_experiment, EXP,
        question="Is the key the ciphertext at a lag *in key positions*, i.e. shifted by the filter's fire count, at any lag?",
        method="the construction c_i = p_i + c_{i-L-F(i)} and its Beaufort twin, decoded by arithmetic for every lag from 1 to 300 using the "
               "fire count the ciphertext itself shows; a plant built by the same rule from solved-page plaintext must recover exactly before "
               "the corpus is read",
        result="The plant recovers exactly at its own lag and scores %.3f per rune against %.3f for a uniform sequence, so the decode and the "
               "metric are both certified. On the corpus the best lag is %d at %.3f (median %.3f) for the additive form and %d at %.3f for the "
               "Beaufort form - both at the uniform value, not the English one."
               % (pl["score_at_true_L"], ref["uniform_sequence"], a["best_L"], a["best_score"], a["median_score"],
                  b["best_L"], b["best_score"]),
        verdict="pass", artifacts=ART, lane="932")

    once(map_ledger.record_claim, CLAIM,
         "The fire-shifted self-key is excluded: no lag from 1 to 300 makes c_i = p_i + c_{i-L-F(i)} or its Beaufort twin read as English "
         "(best %.3f and %.3f per rune against -2.965 for a certified chain of English and -3.995 for uniform) - so every construction of the "
         "form 'key at i = ciphertext at a lag' is now excluded, with the filter in the index or without it"
         % (a["best_score"], b["best_score"]),
         detail="**Why this one mattered.** The map's drift theorem kills fixed-lag periodicity because the filter moves the key index by one at "
                "every fire. A derivation that uses the *ciphertext* at a lag in key positions is immune to that argument: the shift is what the "
                "drift is made of, and the decoder can compute it, because every fire prints a doublet and so the cumulative count is visible "
                "from the corpus alone. That made it the last self-referential form standing. **The test.** For every lag the plaintext is "
                "computed by arithmetic - no search, no key space - and scored under the English unigram. The plant, built by the identical rule "
                "from solved-page runes, recovers byte for byte and scores %.3f against %.3f for uniform, which certifies both the inverse and "
                "the metric. The corpus reaches %.3f at its best of 300 lags, with a median of %.3f, and the Beaufort sign %.3f. **What it "
                "closes.** Together with `K-INST-436` this excludes the whole class: key at i equal to the ciphertext at a lag, fixed or "
                "fire-shifted, in both signs. **What it leaves.** A derivation anchored to pages or words rather than to positions, a "
                "derivation from the plaintext rather than the ciphertext (whose certification would need a crib), and a key drawn from outside "
                "the corpus - which remains where the map says the answer is."
                % (pl["score_at_true_L"], ref["uniform_sequence"], a["best_score"], a["median_score"], b["best_score"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="932")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in erows:
        if e["id"] == "E135":
            e["claims"] = sorted(set(e["claims"] + [CLAIM]))
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = (e["value"] + "; the fire-shifted form %.3f additive and %.3f Beaufort at its best of 300 lags, with a plant that "
                                     "recovers exactly and scores -2.965" % (a["best_score"], b["best_score"]))
            e["leaves"] = ["a derivation anchored to pages or words rather than to positions",
                           "a derivation from the plaintext, whose certification would need a crib",
                           "the key's provenance outside the corpus"]
            e["next"] = ("take the page- and word-anchored derivations next - the corpus's own words and pages are the only structures the map "
                         "has not used as index material")
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for r in erows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("fire-shifted: best %.3f / %.3f vs plant %.3f" % (a["best_score"], b["best_score"], pl["score_at_true_L"]))
    print("done")


if __name__ == "__main__":
    main()
