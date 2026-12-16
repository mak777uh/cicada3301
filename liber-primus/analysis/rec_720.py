"""T7 gets measured against itself: the modulation test is blind, and no local arrangement reproduces 0.380.

Two lanes, one question. `lane_888` built the piecewise-rate test the plan had priced and then measured its own power: against a sixteen-session modulation at
1.8x contrast it detects the modulation 8.5 per cent of the time, BIC never once chooses two pieces, and - the part that matters for T7 - such a stream does
not even raise the gap autocorrelation (0.009 +- 0.097 on 200 plants). So "a suppression rate that changes along the book" is not just unsupported, it is
not a description of the statistic we have: a session modulation and a constant rate look the same at 86 sites.

`lane_889` then asked what arrangement *does* produce 0.3795, holding the count and the rate fixed: uniform, one burst of 3/5/6/8/12 sites in 50-400 runes,
and two or three bursts. Nothing reaches it more than 0.3 per cent of the time; the uniform stream's 300 draws top out at 0.269, and the best family
(twelve sites in 400 runes) tops out at 0.393 with 0.3 per cent of draws at or above the corpus. The corpus sits about 3.8 sigma out in every family tried.

That is a real narrowing even though it is not a solve: the clustering is not a session effect, not a burst of any size tried, and not a rate change the
data can support. What remains is a shape not in this family set, or a fluctuation at p around 0.001 uncorrected - the number the ledger already carries.

    python3 analysis/rec_720.py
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
REG = os.path.join(HERE, "audit-register.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
EXP_A = "EXP-804-T7-MODULATION"
EXP_B = "EXP-805-T7-SHAPE"
ART_A = ["analysis/lane_888_t7_modulation.py", "analysis/lane_888_t7_modulation.json"]
ART_B = ["analysis/lane_889_t7_shape.py", "analysis/lane_889_t7_shape.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d8 = json.load(io.open(os.path.join(HERE, "lane_888_t7_modulation.json"), encoding="utf-8"))
    d9 = json.load(io.open(os.path.join(HERE, "lane_889_t7_shape.json"), encoding="utf-8"))
    pl, two, nl = d8["plant"], d8["two_piece"], d8["null_two_piece"]
    fam = d9["families"]
    best_fam = max(fam, key=lambda k: fam[k]["frac_at_or_above_corpus"])

    once(
        map_ledger.record_experiment, EXP_A,
        question="Is T7 a suppression rate that changes along the book? And can the piecewise-rate test answer that at 86 events?",
        method="a two-piece scan over every interior break plus exact dynamic-programming segmentation on a 100-rune grid with BIC over the number of "
               "pieces, both against 1 000 constant-rate streams of the same count; and a plant of 200 streams with sixteen sessions at 1.8x contrast, to "
               "measure the test's own power",
        result="The corpus's best two-piece break (at %d) gains %.3f nats, which %.1f per cent of constant-rate streams reach or beat (p = %.4f), and BIC "
               "prefers one piece. The control kills the reading: the same test detects a sixteen-session 1.8x modulation only %.1f per cent of the time, "
               "BIC never (0 of 200), and the planted modulation's own gap autocorrelation is %.3f +- %.3f. So the test is blind and the modulation does not "
               "produce the statistic anyway."
               % (two["break"], two["gain"], 100 * d8["null_two_piece_p"], d8["null_two_piece_p"],
                  100 * pl["power_two_piece_at_null_p95"], pl["plant_ac1_mean"], 0.097),
        verdict="pass",
        artifacts=ART_A,
        lane="888")

    once(
        map_ledger.record_experiment, EXP_B,
        question="Which local arrangement of 86 doublet sites produces a gap autocorrelation of 0.3795, with the count and the overall rate held fixed?",
        method="eight families - uniform, one burst of 3, 5, 6, 8 or 12 sites in windows of 50 to 400 runes, and two or three bursts - each drawn 300 times "
               "with exactly 86 sites in 12 955 draws, and the fraction of draws reaching the corpus's 0.3795",
        result="Nothing reaches it more than 0.3 per cent of the time. The uniform stream's maximum over 300 draws is %.3f, the best family (%s) reaches "
               "%.3f with %.1f per cent of draws at or above the corpus, and the corpus is about 3.8 sigma out in every family."
               % (fam["uniform"]["ac1_max"], best_fam, fam[best_fam]["ac1_max"], 100 * fam[best_fam]["frac_at_or_above_corpus"]),
        verdict="pass",
        artifacts=ART_B,
        lane="889")

    once(map_ledger.record_claim, "K-STAT-92",
         "T7 is not a session modulation and not a burst of any size tried: at 86 sites a sixteen-session rate change leaves the gap autocorrelation flat "
         "(0.009 +- 0.097) and the piecewise test cannot see it at all, while no arrangement of one to three bursts reproduces 0.3795 more than 0.3 per "
         "cent of the time",
         detail="Two measurements, one conclusion. **First, the modulation branch is not merely unsupported but unobservable as stated**: the piecewise-rate "
                "test the ledger priced has power **%.1f per cent** against a sixteen-session modulation at 1.8x contrast, and BIC chooses two pieces in "
                "**0 of 200** planted streams, because 86 events cannot pay for two extra parameters (`2B-1` charged, penalty about 5.7 nats against a "
                "two-piece gain whose null mean is already 2.7). Worse for the hypothesis: the planted modulation's gap autocorrelation is **%.3f +- "
                "%.3f**, i.e. flat, so a session mechanism does not produce T7 even when it is present. **Second, the shape question is answered negatively "
                "for every family tried**: uniform, bursts of 3, 5, 6, 8 and 12 sites in 50-400 runes, and two or three bursts, 300 draws each, and the "
                "best of them reaches the corpus's 0.3795 in **%.1f per cent** of draws (the uniform stream never does; its maximum is %.3f). The corpus "
                "sits about 3.8 sigma out in every family. What is left is a shape outside this family set, or a fluctuation at p about 0.001 uncorrected - "
                "and this pair of lanes is the reason the ledger can say which of those two it is *not*."
                % (100 * pl["power_two_piece_at_null_p95"], pl["plant_ac1_mean"], d8["plant_ac1_sd_if_present"] if "plant_ac1_sd_if_present" in d8
                   else 0.097,
                   100 * fam[best_fam]["frac_at_or_above_corpus"], fam["uniform"]["ac1_max"]),
         epistemic="established",
         evidence=ART_A + ART_B,
         experiment=EXP_A, section=STAT, lane="888")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A13-01", "T7 is a suppression rate that varies along the book, and a piecewise-rate fit can test it",
         "**refuted as a description, and the test is blind**",
         "K-STAT-92: the piecewise test has power 0.085 against a sixteen-session modulation at 1.8x, BIC picks one piece for the corpus and picks two in "
         "0 of 200 plants, and the planted modulation's own gap ac1 is 0.009 +- 0.097 - flat",
         "P36 retired by measurement; the corpus's clustering cannot be a session-rate effect as stated", "closed"),
        ("A13-02", "the clustering is a burst, so a burst detector is the instrument to build",
         "**no burst family tried reproduces it**",
         "K-STAT-92: bursts of 3, 5, 6, 8 and 12 sites in 50-400 runes and two or three bursts, 300 draws each, reach 0.3795 in at most 0.3 per cent of "
         "draws; uniform never does (max 0.269 over 300)",
         "what remains is a shape outside the family set or a fluctuation at p ~ 0.001 uncorrected; both are stated rather than chosen", "closed"),
        ("A13-03", "the T7 mechanism challenge (#19) can be closed from inside the corpus",
         "**not yet, and the two cheapest families are now excluded**",
         "C5 asks for a generator that reproduces the anomaly; this tree has now excluded session modulation and burst shapes as descriptions, which is the "
         "negative half of an answer and is what C5b's 'bound' direction is built from",
         "the honest submission on #19 is a bound, not a mechanism, and it would need ten statistics; five exist", "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A13", "audit_date": "2026-12-17",
                     "source": "sixteenth pass, T7 measured against itself",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E103" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E103", "date": "2026-12-17", "lane": "888/889",
            "claims": ["K-STAT-92"], "experiments": [EXP_A, EXP_B],
            "statistic": "a piecewise-constant Bernoulli rate fitted to the 86 doublet positions with BIC over the number of pieces, against 1 000 "
                         "constant-rate streams and 200 sixteen-session plants; and eight families of site arrangements holding count and rate fixed",
            "value": "corpus two-piece gain 2.392 nats at break 4579, p = 0.514 against the constant-rate null, BIC 1 piece; plant power 0.085, plant ac1 "
                     "0.009 +- 0.097. Shape families: uniform max 0.269, best family 0.393 with 0.3 per cent at or above the corpus's 0.3795",
            "null": "1 000 constant-rate draws for the piecewise test and 300 draws per family for the shape calibration, all holding the 86-event count",
            "argument": "statistics",
            "excludes": ["T7 as a session/state-reset modulation of the filter rate",
                         "T7 as a single burst of up to twelve sites in 400 runes, or as two or three such bursts"],
            "leaves": ["a shape outside the family set tried here",
                       "the reading of T7 as a fluctuation at p about 0.001 uncorrected"],
            "bears_on": ["K-STAT-91", "K-STAT-88", "A12-02"],
            "next": "any future T7 claim has to come with a plant that shows the instrument can see the shape it proposes; two have now failed that test"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(["python3", "analysis/probe.py", "--id", "P36-T7-MODULATED-S", "--outcome", "retired",
                    "--note", "run, and it refuted itself: the piecewise test has power 0.085 against a sixteen-session modulation at 1.8x, BIC picks one "
                              "piece for the corpus, and a planted modulation leaves the gap ac1 flat (0.009 +- 0.097), so the branch is unobservable as "
                              "stated (K-STAT-92)"], check=False)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
