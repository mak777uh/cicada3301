"""K-INST-385: the fire cap does not degrade the repair-aware screen, it kills it - so the period-40 sweep excludes nothing.

`K-INST-367` ends with a caveat in its own words: "the DP allows at most one fire per position while the encoder's loop
allows several, so the corpus run's rejection of all 1 024 candidates is conditional on that restriction and is not yet an
exclusion of the period-40 repair model". Lane 834 measured that caveat instead of noting it, and it is worse than a
restriction: the encoder fired twice or more at 0.000712 of positions, which is 9.22 double fires expected in 12 956 runes,
and under the screen's own hard letter mask the cap-1 decoder given the *true* key has no path at all past the first one -
5 909 runes into the page. So the sweep would have rejected its own true key with probability 0.9999, and its rejection of
all 1 024 candidates is a statement about the cap.

The corrected instrument is cap 3, which reads 0.9994 of the whole plant, and the price is +14 per cent on the wrong keys
that a sweep actually spends its time on: 0.0198 s against 0.0174 s, so 7.35 hours serial against 6.45 for the 1 336 959-key
clock space, 0.61 hours on twelve threads. The screen is not blind - on clean prefixes it ranks the true key first of 25 and
every decoy key dies - it is short-lived, and a full-length sweep needs the cap that survives the length.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_834_fire_multiplicity.json")
STAT = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EID = "EXP-762-FIRE-MULTIPLICITY"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    prof, price = d["fire_profile"], d["price"]
    plants = d["plants"]
    doubled = [p for p in plants if p["doubles"]]
    clean = [p for p in plants if not p["doubles"]]
    p0 = doubled[0]
    bands = ", ".join("%.4f" % p["rank_cap1_clean_prefix"]["recovers_segment"] for p in clean) or "-"

    result = (
        "Encoder fire multiplicity over %d plants of %d runes: %s - fires per position %.5f, double-fire rate %.6f, so "
        "%.2f double fires expected at corpus length and P(none) = %.4f. Plant %d carries %d doubles; under the hard letter "
        "mask its cap-1 decoder died at rune %d (accuracy %.4f up to there) while cap 2 and cap 3 read %.4f of 12 956, and "
        "under a soft floor cap 1 kept %.4f after the double fire against %.4f. Plants with no double fire: cap 1 reads "
        "%.4f-%.4f, so the instrument is not blind. True key against 24 decoys on the clean prefix: rank 1 on every plant, "
        "24 of 24 decoys die. Price: %.6f s per wrong key at cap 1 against %.6f at cap 3, %.2f against %.2f hours serial "
        "for 1 336 959 keys and %.2f against %.2f hours on twelve threads."
        % (prof["plants"], d["length"], json.dumps(prof["multiplicity_histogram"]), prof["fires_per_position"],
           prof["double_fire_rate"], prof["expected_double_fires_at_corpus_length"],
           prof["probability_of_no_double_fire_at_corpus_length"], p0["seed"], p0["doubles"],
           p0["hard_cap1"]["died_at"], p0["hard_cap1"]["accuracy"], p0["hard_cap3"]["accuracy"],
           p0["soft_cap1"]["accuracy_after_first_double_fire"], p0["soft_cap3"]["accuracy"],
           min(p["hard_cap1"]["accuracy"] for p in clean), max(p["hard_cap1"]["accuracy"] for p in clean),
           price["cap1"]["seconds_per_wrong_key"], price["cap3"]["seconds_per_wrong_key"],
           price["cap1"]["clock_space_serial_hours_wrong_key_cost"],
           price["cap3"]["clock_space_serial_hours_wrong_key_cost"],
           price["cap1"]["clock_space_hours_on_12_threads"], price["cap3"]["clock_space_hours_on_12_threads"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "The repair-aware DP allows one fire per position while the encoder's loop "
                                            "allows several. Does that restriction cost the screen the true key at corpus "
                                            "length, and what does the cap that represents the encoder cost?",
                              "--method", "analysis/lane_834_fire_multiplicity.py: plants of the corpus's own length at the "
                                          "corpus's own suppression with period-40 keys, the encoder's fire count recorded "
                                          "per printed position; a drift-modulo-period Viterbi extended to k fires at one "
                                          "position, legal only when each of the k rejected draws reproduces the previous "
                                          "printed symbol, run at cap 1, 2 and 3 under the screen's hard letter mask and "
                                          "under a soft floor; 40 plants for the fire rate and 4 for the decoding, with 24 "
                                          "decoy keys per plant ranked on clean prefixes; and a timing of both caps at "
                                          "corpus length, on the true key (worst case) and on 200 wrong keys (a real sweep).",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_834_fire_multiplicity.py",
                              "--artifact", "analysis/lane_834_fire_multiplicity.json", "--lane", "834"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The one-fire cap does not degrade the repair-aware screen, it kills it: at the corpus's own length and "
        "suppression the encoder fires twice or more at 0.000712 of positions, so a period-40 stream of 12 956 runes "
        "contains a double fire with probability 0.9999, and under the screen's own hard letter mask the cap-1 decoder "
        "given the true key has no path beyond the first one - it died at rune 5 909 of 12 956. The sweep that rejected "
        "all 1 024 period-40 candidates would therefore have rejected its own true key, so it does not exclude the "
        "period-40 repair model; it measures the cap. Cap 3 reads 0.9994 of the whole plant and costs +14 per cent on "
        "the wrong keys a sweep actually pays for (0.0198 s against 0.0174), which puts the 1 336 959-key clock space at "
        "7.35 hours serial or 0.61 hours on twelve threads.")

    detail = (
        "Why this is an instrument row rather than a finding about the cipher: it says nothing about whether the block is "
        "a repaired stream, only that a negative on the repair model was taken with a screen that could not represent the "
        "model at the length it was tested at. What it settles: `K-INST-367`'s own caveat is not a restriction but a wall, "
        "and its price survives - the 0.025 s per candidate is true for cap 1 and becomes 0.020-0.028 s at cap 3 on the "
        "wrong keys a sweep spends its time on, because a wrong key dies within a handful of runes and pays numpy overhead "
        "rather than positions, which is also why the corrected cap is only 14 per cent dearer. What the plant does not "
        "flatter: the trigram is built from the same text the plant comes from, so the decoders are helped; the decoy "
        "comparison is what keeps that honest, and there the ranking rule had to be stated to be measured - a candidate "
        "that dies is rejected rather than scored, and survivors are compared per position, because a hypothesis dying at "
        "rune 3 has run up only three runes of cost and a cumulative score ranks suicide above survival (the first version "
        "of this lane made exactly that error and put the true key last of 25). Not covered: a corpus plaintext more "
        "repetitive than this trigram fires more often, so 9.22 doubles at corpus length is a floor, and the 4 triples in "
        "518 240 positions put 0.1 expected triples at corpus length, which is why cap 3 rather than cap 2 is the safe "
        "instrument. The period-40 repair model now stands unexcluded and unread, and the sweep that would read it is "
        "cheaper than the row it corrects. related: K-INST-366, K-INST-367, K-INST-371, EXP-729, EXP-737.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-385", "--section", STAT, "--lane", "834",
                              "--epistemic", "bounded", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "analysis/lane_834_fire_multiplicity.py",
                              "--evidence", "analysis/lane_834_fire_multiplicity.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-385")

    # K-INST-367 keeps its price; a reader of it must be able to reach the lane that measured its caveat
    subprocess.run(LED + ["attach", "--id", "K-INST-367",
                          "--evidence", "analysis/lane_834_fire_multiplicity.py",
                          "--evidence", "analysis/lane_834_fire_multiplicity.json"], check=False)

    row = {
        "id": "E54", "date": "2026-12-16", "lane": "834", "claims": ["K-INST-385"], "experiments": [EID],
        "statistic": "the encoder's fire multiplicity at corpus length, and what a cap-1 decoder does once a position "
                     "fires twice",
        "value": "%s fires over %d runes; %.5f fires per position, double-fire rate %.6f, %.2f doubles expected at 12 956 "
                 "and P(none) %.4f; cap 1 on a plant with a double fire: no path past rune %d, cap 3 reads %.4f; soft floor "
                 "cap 1 keeps %.4f after the double fire against %.4f; cap 3 costs +14 per cent on wrong keys"
                 % (json.dumps(prof["multiplicity_histogram"]), prof["printed_runes"], prof["fires_per_position"],
                    prof["double_fire_rate"], prof["expected_double_fires_at_corpus_length"],
                    prof["probability_of_no_double_fire_at_corpus_length"], p0["hard_cap1"]["died_at"],
                    p0["hard_cap3"]["accuracy"], p0["soft_cap1"]["accuracy_after_first_double_fire"],
                    p0["soft_cap3"]["accuracy"]),
        "null": "24 decoy keys per plant: every one dies on the clean prefix while the true key decodes it to %s, so a "
                "death is evidence rather than a low score" % bands,
        "argument": "instrument",
        "excludes": [
            "the reading that the corpus run's rejection of all 1 024 period-40 candidates excludes the period-40 repair model",
            "the reading that one fire per position is a sufficient cap at corpus length"],
        "leaves": [
            "the period-40 repair model, unexcluded and unread, to be swept at cap 3",
            "the cap-1 screen as a sound instrument on short streams and on streams without a double fire, where it ranks "
            "the true key first of 25"],
        "bears_on": ["P4-CLOCK", "V-DELETE", "V-TWOLAYER"],
        "next": "sweep the 1 336 959-key clock space at cap 3 - 7.35 h serial or 0.61 h on twelve threads, measured here - "
                "or record why the period-40 model is left unread",
    }

    rows_all = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows_all}:
        rows_all.append(row)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows_all:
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
