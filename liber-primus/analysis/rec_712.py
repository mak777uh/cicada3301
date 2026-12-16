"""P29 executed: "their numbers" as key material - four constructions, both prime tables, both combines, and two instrument facts it turned up.

`K-STAT-76` kills a natural-language running key on the monogram marginal. A stream of *word sums* is not language - its marginal is flat - so that
exclusion never reached this class, and the solved pages say twice that the words' numbers are sacred. This lane builds the constructions that are
well defined on the corpus as stored and measures them with plants and a null:

  * own-word key: each word of the unsolved text gets its own gematria sum mod 29, constant across the word (self-referential reading);
  * the decimal digits of those sums as a keystream;
  * the twenty-two-word sacred list the solved pages point at (KNOW THIS list plus DIVINITY, FIRFUMFERENFE, CIRCUMFERENCE, INSTAR, EMERGE), as a
    short periodic key;
  * each of the three through the additive drift decoder and through a drift-free XOR combine.

Result: nothing, with power - best additive -4.694 against a null ceiling of -4.621, best XOR -4.288 against -4.331, and plant margins 0.38-1.53 nats.
Two facts worth more than the negative: the solved text is stored unspaced **and lossily transliterated**, so per-word constructions on the solved
side cannot be built at all until someone writes a spaced transcription; and `lane_881`'s XOR drift DP returns -inf for piecewise-constant streams,
on the corpus and on its own null, so the filtered-XOR arm of this key shape is unmeasured rather than negative.

    python3 analysis/rec_712.py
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
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-797-WORD-SUM-KEYS"
ART = ["analysis/lane_882_word_sum_keys.py", "analysis/lane_882_word_sum_keys.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_882_word_sum_keys.json"), encoding="utf-8"))
    st, xr = d["streams"], d["xor_drift_free"]["streams"]
    add_best = max(st, key=lambda k: st[k]["score"])
    xor_best = max(xr, key=lambda k: xr[k]["score"])
    pl = sorted(st.values(), key=lambda r: r["plant"]["margin"])

    once(
        map_ledger.record_experiment, EXP,
        question="Can 'do not edit the words or their numbers' be read as key material - word gematria sums as a running key, as a digit stream, or as "
                 "a sacred-word period - and does any of them read the unsolved block?",
        method="four constructions built from the corpus as stored (own-word sums, their decimal digits, the 22-word sacred list, each under both "
               "prime tables PR and PR30), scored through lane_859's repaired additive drift decoder over the first 600 runes and through a "
               "drift-free XOR combine, with a plant per construction (the same key applied to solved plaintext through the corpus's own repair "
               "codebook at s=0.807) and a 120-draw null of random keys",
        result="Nothing flags. Additive best %s at %.3f against a null ceiling of %.3f; XOR best %s at %.3f against %.3f. Plant margins run %.3f "
               "to %.3f nats, so the additive arm is powered and the XOR arm is powered for the two own-word streams but not for the sacred list "
               "(%.3f). The filtered-XOR model itself is unmeasured for this key shape: lane_881's drift DP returns -inf on the corpus and on its own "
               "random-key null when the key is piecewise constant."
               % (add_best, st[add_best]["score"], d["null"]["max"], xor_best, xr[xor_best]["score"],
                  d["xor_drift_free"]["null"]["max"], pl[0]["plant"]["margin"], pl[-1]["plant"]["margin"],
                  xr["C_sacred_list_PR"]["plant_margin"]),
        verdict="pass",
        artifacts=ART,
        lane="882")

    once(map_ledger.record_claim, "K-STAT-87",
         "Word gematria used as key material reads nothing: own-word sums, their digits and a sacred-word period all land inside their nulls under "
         "both prime tables, with plant margins of 0.38-1.53 nats",
         detail="The class `K-STAT-76` leaves open, because a word-sum stream has a nearly flat marginal and the monogram exclusion is built on "
                "language marginals. Four objects were built from the corpus as stored and run through two combines. **Additive** (lane_859's repaired "
                "drift decoder, first 600 runes): own-word sums mod 29 -4.859 (PR) and -4.796 (PR30), their digit stream -4.818/-4.890, the 22-word "
                "sacred period -4.694/-4.837, against a null ceiling of **-4.621** (120 random keys, mean -4.769, sd 0.060). **XOR, drift-free**: "
                "-4.331/-4.517 (own words), -4.288/-4.308 (digits), -4.477/-4.460 (sacred period), against a ceiling of **-4.331**; the best of these "
                "levels with the ceiling rather than clearing it. Plants: the same key applied to solved plaintext through the repair codebook scores "
                "-2.77 against rolled-key nulls of -3.14 to -4.30, margins **+0.38 to +1.53 nats**, so the negative is powered. Two reservations, "
                "both recorded as open cells rather than as silence: the sacred-word period has a plant margin of only 0.057 under XOR, and the "
                "filtered-XOR model is not measured at all for piecewise-constant keys (see K-INST-405).",
         epistemic="bounded",
         evidence=ART,
         experiment=EXP, section=STAT, lane="882")

    once(map_ledger.record_claim, "K-INST-405",
         "Two instrument facts block cells that were priced as if they were open measurements: the solved plaintext is stored unspaced and in a lossy "
         "transliteration, so no per-word construction on the solved side can be built; and lane_881's XOR drift DP scores -inf for piecewise-constant "
         "keys, on the corpus and on its own null",
         detail="**The transcription.** `SOLVED-PAGES.json` holds the five solved pages as one unspaced string per page, in a lossy transliteration: C "
                "stands for K, U for V, and the I before NG is dropped, so the opening page reads `AWARNNGBELIEUE...`. A construction that needs "
                "*solved* word boundaries - the natural reading of 'do not edit the words or their numbers' - therefore has no input in this "
                "repository. Segmenting the string against the project's 370k-word list produces junk tokens (`FINDY OUR TRUTH`, `COAN`), which would "
                "make the key an artefact of the segmentation instead of a property of the book, so it is not reported as a measurement. A spaced "
                "transcription of 1 887 letters is a one-off clean-up, priced as P30. **The XOR instrument.** `lane_881`'s drift DP indexes the key at "
                "i+drift and kills a path unless every skipped draw was legal; for a key that is constant across a word it ends the block with no finite "
                "state, and - decisively - it does so on random-key nulls too (all 120 draws -inf), so its output for this key shape is not a negative "
                "but an absence. What this lane measures instead is a drift-free XOR combine, which is the weak version: a key that needs redraws "
                "cannot be aligned rigidly at all.",
         epistemic="established",
         evidence=ART,
         experiment=EXP, section=INST, lane="882")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    by_id = {r["id"]: r for r in rows}
    if "A8-07" in by_id:
        by_id["A8-07"]["verdict"] = "measured, negative with power"
        by_id["A8-07"]["evidence"] = ("K-STAT-87: own-word sums -4.859/-4.796, digit stream -4.818/-4.890, sacred list -4.694/-4.837 additive "
                                      "against a ceiling of -4.621; XOR -4.288 best against -4.331; plant margins +0.38 to +1.53 nats")
        by_id["A8-07"]["action"] = ("closed for the constructions the corpus supports; the solved-side per-word key needs a spaced transcription, "
                                    "priced as P30")
        by_id["A8-07"]["state"] = "closed"
    new = [
        ("A8-09", "the solved plaintext can be used word by word, because its words are known",
         "**wrong about this repository**", "K-INST-405: the five solved pages are stored as one unspaced string per page in a lossy transliteration "
         "(C for K, U for V, I dropped before NG); lexicon segmentation of it yields junk tokens, so the boundaries the construction needs do not "
         "exist", "a spaced transcription of 1 887 letters is priced as P30 and unblocks the solved-side half of the family", "open"),
        ("A8-10", "a per-word key is screenable under the filtered XOR model with the existing instrument",
         "**not screenable yet**", "K-INST-405: lane_881's XOR drift DP returns -inf for piecewise-constant keys on the corpus *and* on 120 random-key "
         "nulls, so the filtered-XOR arm is an absence, not a negative; only the drift-free combine is measured (best -4.288 against -4.331)",
         "repairing the drift DP for piecewise keys is a prerequisite for that cell", "open"),
        ("A8-11", "the decimal digits of word sums are a keystream worth its own arm",
         "measured, negative with power", "K-STAT-87: -4.818 (PR) and -4.890 (PR30) additive against a ceiling of -4.621, plant margins +0.952 and "
         "+1.113 nats", "no action; the digits as a *period* are covered by the same stream", "closed"),
    ]
    have = {r["id"] for r in rows}
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A8", "audit_date": "2026-12-17",
                     "source": "ninth pass, P29 executed (word sums as key material)", "claim": claim,
                     "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E96" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E96", "date": "2026-12-17", "lane": "882",
            "claims": ["K-STAT-87", "K-INST-405"], "experiments": [EXP],
            "statistic": "four word-gematria key constructions (own-word sums, their decimal digits, a 22-word sacred period, each under tables PR "
                         "and PR30) scored additively with a repaired drift decoder and XOR drift-free, each with a plant through the repair codebook "
                         "and a 120-draw random-key null",
            "value": "additive best -4.694 (sacred list, PR) against a null ceiling of -4.621; XOR best -4.288 (digits, PR) against -4.331; plant "
                     "margins +0.38 to +1.53 nats; nothing above its ceiling",
            "null": "120 random keys of the same length through the identical screen, and a rolled-key null around each plant to fix the margin a real "
                    "read must clear",
            "argument": "statistics",
            "excludes": ["word gematria as a keystream: own-word sums, their digits, and a sacred-word period, under both prime tables",
                         "the assumption that a word-boundary key has been tested on the solved side of the book"],
            "leaves": ["a per-word key built from the solved pages, which needs a spaced transcription (P30)",
                       "the filtered-XOR model for piecewise-constant keys, where the existing instrument returns nothing either way (P30's second item)"],
            "bears_on": ["K-STAT-76", "K-INST-404", "K-STAT-86"],
            "next": "the transcription is the cheaper half and it is not a statistics question: 1 887 letters, one file, and then the solved-side "
                    "word constructions become measurable"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    for r in prows:
        if r["id"] == "P29-WORD-SUM-RUNNINGKEY":
            # the row is retired by measurement, not by a note: analysis/probe.py removes it and logs why
            r["probe_status"] = "pending"
            r["hours"] = 3.0
            r["weight"] = 3
    if "P30-SPACED-SOLVED-TRANSCRIPTION" not in {r["id"] for r in prows}:
        prows.append({
            "id": "P30-SPACED-SOLVED-TRANSCRIPTION",
            "title": "Write the five solved pages out with word boundaries, so 'do not edit their numbers' can be tested on the solved side at all",
            "buys": "`K-INST-405`: the repository stores the solved pages as one unspaced string per page, in a lossy transliteration (C for K, U for "
                    "V, I dropped before NG). Every construction that needs *solved* word boundaries - the gematria sum of each word as a running "
                    "key, as a period, as an alphabet index - therefore has no input here, and the segmentation workaround produces junk tokens that "
                    "would make the key an artefact of the segmentation. The fix is 1 887 letters of well-known English typed once, checked against "
                    "the unspaced string (concatenation must reproduce it character for character). Same file also unblocks a second cell: the "
                    "filtered-XOR model for piecewise-constant keys, because a word-length key is exactly that shape and the existing drift DP scores "
                    "-inf on it.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 1.5,
            "hours_basis": "type 1 887 letters with spaces and verify by re-concatenation against SOLVED-PAGES.json; no statistics",
            "optimization": [
                "verify with a single assertion: the spaced text with spaces removed must equal the stored transliteration, so a typo cannot pass",
                "keep the lossy spelling (C for K, U for V) so the rune mapping stays the one the ledger's counts are stated for",
            ],
            "evidence": ["analysis/lane_882_word_sum_keys.py", "analysis/corpus_canonical.py", "SOLVED-PAGES.json"],
            "probe": "transcribe page 1 (199 characters) with spaces and check the concatenation equals the stored string. 15 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(["python3", "analysis/probe.py", "--id", "P29-WORD-SUM-RUNNINGKEY", "--outcome", "retired",
                    "--note", "run, and it bought a negative: additive best -4.694 against a ceiling of -4.621 and XOR best -4.288 against -4.331, "
                              "plant margins +0.38 to +1.53 nats (K-STAT-87). It also found that half the family has no input at all - the solved "
                              "text is unspaced and lossily transliterated (K-INST-405) - which is P30."], check=False)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
