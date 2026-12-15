"""Is any *stretch* of the block in the clear, or under a simpler method? Measured at window resolution for the first time.

The question that started this lane: the corpus has already handed us one segment that is not ciphertext - the 180-rune tail (`K-COR-88`) -
and no page-level statistic ever flagged it, because it is not a page. Every "no plaintext here" in this tree (`K-STAT-16`, lane 193b, lane 349)
was measured on whole pages of 93-270 runes, and a page-level instrument cannot see a segment-level fact: a clear paragraph of 100 runes lifts
its page's doublet ratio to 1.8 % (z +1.5) and its word validity to 12 % - both invisible.

`lane_857` scans windows instead, at four channels, and the answer is a clean negative *with a measured floor*:

  * **Clear text** (`K-STAT-65`). Best window anywhere in 12 956 runes, over 8 widths and all 29 constant rune shifts: **-5.2797** nats per
    quadgram, against a same-family shuffle null of -5.2944 +- 0.1384 (400 draws) - z 0.11, p 0.42. Plants of English turned into runes are
    found **30/30** at 45, 60, 120 and 240 runes (29/30 at 30), and the corpus's own tail is found at -4.35. So the statement is: no clear
    stretch of 45 runes or more, anywhere, with or without a Caesar shift of the rune alphabet.
  * **A relabelled or reordered stretch** (`K-STAT-66`). A substitution or a columnar read keeps English's unigram distribution, which is why the
    quadgram cannot see it and why the local coincidence rate can: IoC x29 stays near 1.06 against the block's 1.00. Scanned at 60-360 runes,
    the largest local value is **2.1627** at 60 runes (p 0.27 against 200 shuffles) and at 120, 240 and 360 the corpus's maximum is *below* the
    null mean. Substitution plants are found 100 % at 120 and above, 53 % at 60.
  * **Word hits** (supporting, not separate). The 200 commonest English words transliterated into runes: 38 hits in the whole block against a
    shuffle mean of 33.8, and no window exceeds its own shuffled counterpart (p 0.5-1.0).
  * **Doublet excess** (supporting). No window carries an excess; the deficit is uniform to the window (`K-INST-331` restated at sub-page
    resolution).

What this does not touch: a segment under a polyalphabetic or autokey scheme (that is `P18-AUTOKEY-BEAM`), a segment in a language other than
English, and a homophonic relabelling, which is not injective and therefore has no unigram fingerprint to find.

    python3 analysis/rec_697.py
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
SRC = os.path.join(HERE, "lane_857_clear_windows.json")
STAT = "2. Statistics of the corpus and what they exclude"
E = "EXP-785-CLEAR-WINDOWS"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    n = s["null"]["by_width"]
    best = s["best"]
    best0 = s["best_shift0"]
    pw = s["power"]
    lu = s["local_unigram"]
    wh = s["word_hits"]
    dh = s["doublet_excess"]

    result = ("Clear-text channel: best window %s nats/quadgram at width %d, shift %d, offset %d; null over the same 8 widths and 29 shifts "
              "= %.4f +- %.4f (400 shuffles), z %.2f, p %.4f. Best unshifted window %s at offset %d; per-width z from %+.2f to %+.2f, no "
              "width surviving 8 widths x 2 readings. Plants of English->runes recovered %s. The corpus's own 180-rune tail is recovered at %.4f "
              "when it is appended (offset %d), so the scan sees text it should see. Local unigram channel: max IoC x29 = %.4f at 60 runes "
              "(null max %.3f +- , p %.2f), and the corpus's maximum is below the null mean at 120, 240 and 360 runes; substitution plants found "
              "%s. Word hits: %d in the block against %.2f for a shuffle; no window beats its own shuffled counterpart."
              % (best["score"], best["width"], best["shift"], best["start"],
                 n[str(best["width"])]["all_shifts"]["mean"], n[str(best["width"])]["all_shifts"]["sd"],
                 n[str(best["width"])]["all_shifts"]["z"], n[str(best["width"])]["all_shifts"]["p_value"],
                 best0["score"], best0["start"],
                 min(n[str(w)]["shift0_only"]["z"] for w in n), max(n[str(w)]["shift0_only"]["z"] for w in n),
                 {k: v["rate"] for k, v in pw.items()},
                 s["tail_control"]["best"]["score"], s["tail_control"]["best"]["start"],
                 lu["by_width"]["60"]["max"], lu["by_width"]["60"]["null_max_mean"], lu["by_width"]["60"]["p_value"],
                 lu["plant_rate"], wh["whole_stream_hits"], wh["whole_stream_shuffle_mean"]))

    def once(fn, *a, **kw):
        """Append-only ledger: re-running this recorder must not append the same id twice."""
        try:
            return fn(*a, **kw)
        except ValueError as exc:
            if "already" not in str(exc):
                raise
            print("  (already recorded, kept)", flush=True)
            return None

    exp = once(map_ledger.record_experiment,
        E,
        question="Is any stretch of the enciphered block in the clear, or under a simpler method than the corpus?",
        method="quadgram score of every window at 8 widths and 29 constant rune shifts against a same-family "
               "shuffle null; local IoC x29 windows for relabelled/reordered text; word-hit and doublet-excess "
               "channels; power from English plants at each width and a positive control on the corpus's own tail",
        result=result,
        verdict="pass",
        artifacts=["analysis/lane_857_clear_windows.py", "analysis/lane_857_clear_windows.json"],
        lane="857")
    print("experiment", exp["id"] if exp else E, "recorded", flush=True)

    once(map_ledger.record_claim,
        "K-STAT-65",
        "No stretch of the enciphered block of 45 runes or longer is in the clear, under any of the 29 constant rune shifts",
        detail=(
            "Measured at window resolution, which is the resolution the question needs: every page-level instrument in "
            "this tree (K-STAT-16, lane 193b, lane 349) works on pages of 93-270 runes and cannot see a segment inside "
            "one, and the corpus has already given one counter-example - the 180-rune tail (K-COR-88), a plaintext unit "
            "that is not a page and that no page statistic flagged. lane_857 scans every window of 12 956 runes at "
            "widths 30/45/60/90/120/180/240/360, under all 29 constant rune shifts (a Caesar shift on runes is the "
            "cheapest 'simpler method' and nothing in this tree looked for it inside a segment). Best window: -5.2797 "
            "nats per quadgram at width 30, shift 1, offset 3527, against a null over the same eight widths and "
            "twenty-nine shifts of -5.2944 +- 0.1384 from 400 shuffles of the same stream - z 0.11, p 0.4168. The best "
            "unshifted window is -5.6389 (offset 1028); per-width z runs -1.00 to +1.94 and no width survives eight "
            "widths times two readings at 0.05. Powers: plants of English turned into runes through the same Gematria "
            "table are recovered 30/30 at 45, 60, 120 and 240 runes and 29/30 at 30 runes; the corpus's own 180-rune "
            "tail, appended to the stream as a positive control, is recovered at -4.3495 at offset 13 066. Supporting "
            "channels agree: 38 word hits in the whole block against a shuffle mean of 33.8, no window beating its own "
            "shuffled counterpart (p 0.50-1.00), and no window with an excess of doublets (p 1.00 at every width). The "
            "floor is 45 runes at 100 % and 30 runes at 96.7 %; below that the scan cannot distinguish."),
        epistemic="bounded",
        evidence=["analysis/lane_857_clear_windows.py", "analysis/lane_857_clear_windows.json"],
        experiment=E,
        section=STAT,
        lane="857")
    print("claim K-STAT-65 recorded", flush=True)

    once(map_ledger.record_claim,
        "K-STAT-66",
        "No stretch of the block of 120 runes or longer is English relabelled by a substitution or reordered by a reading transposition",
        detail=(
            "This is the channel the quadgram cannot serve, and it matters because a 'simpler segment' need not be "
            "readable: a monoalphabetic substitution or a columnar read of English destroys letter identity but "
            "preserves the unigram distribution, so IoC x29 stays near English's 1.06 while a pad against a uniform key "
            "drives the block to 1.00. Measured in windows of 60, 120, 240 and 360 runes over all 12 956 offsets: the "
            "largest local IoC x29 anywhere is 2.1627 at 60 runes (offset 9458), against a shuffle null maximum of 2.117 "
            "on average (best 2.49) - p 0.27; at 120, 240 and 360 runes the corpus's maximum (1.4622, 1.2316, 1.1484) is "
            "*below* the null mean (1.527, 1.250, 1.161), p 0.93, 0.76, 0.81. Plants made by English -> runes -> a "
            "random relabelling of the 29 rune labels are found in 100 % of cases at 120, 240 and 360 runes and 53 % at "
            "60. So no such stretch of 120 runes exists; below 60 runes the channel has no power and this bound does not "
            "speak for it."),
        epistemic="bounded",
        evidence=["analysis/lane_857_clear_windows.py", "analysis/lane_857_clear_windows.json"],
        experiment=E,
        section=STAT,
        lane="857")
    print("claim K-STAT-66 recorded", flush=True)

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "E77" not in have:
        rows.append({
            "id": "E77", "date": "2026-12-16", "lane": "857",
            "claims": ["K-STAT-65"], "experiments": [E],
            "statistic": "mean quadgram log10-probability per 4-gram, over every window of 30-360 runes and all 29 constant rune shifts",
            "value": "best window -5.2797 (width 30, shift 1, offset 3527); best unshifted -5.6389 (offset 1028); 38 word hits in the "
                     "block against a shuffle mean of 33.8; no window with a doublet excess",
            "null": "400 shuffles of the same stream over the same eight widths and twenty-nine shifts (-5.2944 +- 0.1384), 30 English "
                    "plants per width (30/30 recovered at 45-240 runes, 29/30 at 30), and the corpus's own 180-rune tail as a positive "
                    "control (recovered at -4.3495, offset 13 066)",
            "argument": "statistics",
            "excludes": ["a clear stretch of 45 runes or more anywhere in the block, with or without a constant rune shift",
                         "a Caesar-shifted segment of 45 runes or more"],
            "leaves": ["a segment under a polyalphabetic or autokey scheme (P18-AUTOKEY-BEAM)",
                       "a segment in a language other than English",
                       "a clear stretch shorter than 45 runes, which no instrument here can certify"],
            "bears_on": ["K-INST-331", "K-STAT-16", "K-COR-88", "E53"],
            "next": "run the same scan with the plaintext model drawn from the corpus's own tail instead of a Latin Bible, and with the "
                    "repair rule in the decode path rather than only in the encode direction"})
    if "E78" not in have:
        rows.append({
            "id": "E78", "date": "2026-12-16", "lane": "857",
            "claims": ["K-STAT-66"], "experiments": [E],
            "statistic": "local IoC x 29 in windows of 60, 120, 240 and 360 runes, every offset",
            "value": "maximum 2.1627 at 60 runes (offset 9458, p 0.27); at 120/240/360 the block's maximum is below the null mean "
                     "(1.4622 vs 1.527, 1.2316 vs 1.250, 1.1484 vs 1.161)",
            "null": "200 shuffles of the same stream (maximum over the same windows), and 30 plants per width made by English -> runes -> "
                    "a random relabelling of the 29 labels: 100 % recovered at 120, 240 and 360 runes, 53 % at 60",
            "argument": "statistics",
            "excludes": ["a stretch of 120 runes or more that is English under a monoalphabetic substitution",
                         "a stretch of 120 runes or more that is English read in a transposed order (columnar, reversal)"],
            "leaves": ["a homophonic relabelling, which is not injective and has no unigram fingerprint",
                       "a relabelled stretch shorter than 120 runes"],
            "bears_on": ["K-STAT-20", "K-STAT-42", "K-STAT-65"],
            "next": "point the same local-unigram instrument at the doublet-clustering segments of K-STAT-62, where a change of regime "
                    "would have to show up if T7 is structure rather than an artefact of the gap count"})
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
