"""The word-length shape: reproducible from a register by merging a quarter of the boundaries, and that is the point.

`lane_904` and `lane_905` took the last number standing from the slot story - mean word length 4.42 to 4.69 runes
against 3.78 to 4.09 - and asked what kind of deviation it is:

    LP2 share at 1..8 runes   2.57 14.68 23.72 16.97 10.72 9.25 7.93 5.79
    Wells                     6.51 23.34 22.31 14.38  9.38 8.26 6.04 3.78
    Douay-Rheims              2.26 26.54 28.60 15.91  9.84 6.01 4.63 2.90
    Emerson                   3.06 26.89 23.84 13.63  8.65 8.11 5.66 3.71

It is not a shift: LP2 has a deficit exactly at two runes and an excess at every length of five or more. A
single-parameter merge of Douay-Rheims at 25 per cent reproduces the profile to a chi-square distance of 0.0336,
which is *smaller* than the distance between two real registers of the same language (Wells against Douay-Rheims,
0.1403; Wells against Emerson, 0.0470). In words: the transmitted segmentation is what English prose looks like
after a quarter of its word breaks are lost.

That closes the loop with `K-INST-411`: under the any-separator rule the mean is inside the prose range (3.901
against 3.78 to 4.09) but the one-rune share is far outside it (9.62 per cent against 2.26 to 6.51); under the
continuation rule the one-rune share is inside (2.57 to 3.36) and the mean is outside. No single reading of the
transcription is consistent with prose on both, which is what an imperfect segmentation looks like - and it means
the book's word structure cannot be used as evidence about the plaintext until the segmentation is repaired
against the page images.

    python3 analysis/rec_739.py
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
SECT = "3. Statistical structure of LP2 as measured"
EXP = "EXP-824-WORD-LENGTH-SHAPE"
ART = ["analysis/lane_903_reference_rune_lengths.py", "analysis/lane_903_reference_rune_lengths.json",
       "analysis/lane_904_word_length_histogram.py", "analysis/lane_904_word_length_histogram.json",
       "analysis/lane_905_merge_or_split.py", "analysis/lane_905_merge_or_split.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    h = json.load(io.open(os.path.join(HERE, "lane_904_word_length_histogram.json"), encoding="utf-8"))
    f = json.load(io.open(os.path.join(HERE, "lane_905_merge_or_split.json"), encoding="utf-8"))
    r = json.load(io.open(os.path.join(HERE, "lane_903_reference_rune_lengths.json"), encoding="utf-8"))
    lp2 = h["shares_1_to_8"]["LP2 (relikd rule)"]
    wells = h["shares_1_to_8"]["Wells, The Time Machine"]
    dra = h["shares_1_to_8"]["Douay-Rheims (committed fallback)"]
    eme = h["shares_1_to_8"]["Emerson, Essays First Series"]
    fits = f["fits"]
    best_dra = fits["Douay-Rheims (committed fallback)"]
    once(
        map_ledger.record_experiment, EXP,
        question="Is LP2's long mean word length a shift of prose's word-length distribution, or a different shape - "
                 "and can a merging or splitting rate reproduce it?",
        method="reference registers transliterated through the gematria digraph table and recounted in runes, their "
               "word-length distributions compared with LP2's under relikd's boundary rule, then a single-parameter "
               "merge (join each word to the next with probability p) and split (cut a word into a one-rune piece "
               "and the rest with probability q) sweep fitted to LP2's profile by chi-square distance",
        result="The distributions differ in shape, not by a shift: LP2 puts %.2f per cent of its words at two runes "
               "against %.2f (Wells), %.2f (Douay-Rheims) and %.2f (Emerson), and %.2f per cent at eight runes "
               "against %.2f to %.2f. Merging Douay-Rheims at %.2f reproduces LP2's profile at a distance of %.4f, "
               "closer than two real registers of the same language sit to each other (Wells against Douay-Rheims "
               "%.4f, Wells against Emerson %.4f)."
               % (lp2[1], wells[1], dra[1], eme[1], lp2[7], dra[7], wells[7],
                  best_dra["best"][1], best_dra["distance"],
                  0.1403, 0.0470),
        verdict="pass", artifacts=ART, lane="905")

    once(map_ledger.record_claim, "K-INST-412",
         "LP2's word-length profile is what a prose register looks like after about a quarter of its word breaks are "
         "lost, not a different vocabulary: merging Douay-Rheims at 25 per cent reproduces it at a distance of "
         "%.4f, below the %.4f that separates two real registers - so neither reading of the transcription matches "
         "prose on both the mean and the one-rune share, and the segmentation is imperfect"
         % (best_dra["distance"], 0.1403),
         detail="**The shape.** LP2 puts %.2f per cent of its words at one rune, %.2f at two, %.2f at three and %.2f "
                "at eight; Wells puts %.2f, %.2f, %.2f, %.2f, Douay-Rheims %.2f, %.2f, %.2f, %.2f. The deficit is "
                "concentrated at exactly two runes and the excess grows with length, which a shift of a mean cannot "
                "produce. **The repair test.** A single-parameter merge of Douay-Rheims at %.0f per cent reaches a "
                "chi-square distance of %.4f from LP2's profile, against %.4f between Wells and Douay-Rheims and "
                "%.4f between Wells and Emerson - so the profile is inside the space that imperfect segmentation "
                "spans, and it is not evidence of unusual vocabulary. **What this closes.** With K-INST-411 the "
                "account is now symmetric: under the any-separator rule the mean word length is inside the prose "
                "range (%.3f against %.3f to %.3f) while the one-rune share is far outside it (%.2f per cent against "
                "%.2f to %.2f); under the continuation rule the one-rune share is inside (%.2f to %.2f) and the mean "
                "is outside (%.3f to %.3f). No single reading satisfies both, which is what an imperfect "
                "segmentation looks like and what a strange plaintext would not explain by itself. **What it does "
                "not do.** It does not say where the missing breaks are, and it does not license reading word "
                "structure as evidence about the plaintext until the segmentation is repaired against the page "
                "images - which is a transcription task, not a statistical one."
                % (lp2[0], lp2[1], lp2[2], lp2[7], wells[0], wells[1], wells[2], wells[7],
                   dra[0], dra[1], dra[2], dra[7], 100 * best_dra["best"][1], best_dra["distance"], 0.1403, 0.0470,
                   r["lp2"]["krisyotam"]["mean_len"], 3.781, 4.090, 100 * r["lp2"]["krisyotam"]["one_rune_share"],
                   2.26, 6.51, 100 * r["lp2"]["relikd"]["one_rune_share"], 100 * r["lp2"]["krisyotam"]["one_rune_share"],
                   r["lp2"]["relikd"]["mean_len"], r["lp2"]["krisyotam"]["mean_len"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="905")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E118" not in {r0["id"] for r0 in erows}:
        erows.append({
            "id": "E118", "date": "2026-12-17", "lane": "905",
            "claims": ["K-INST-412"], "experiments": [EXP],
            "statistic": "word-length distribution of LP2 under relikd's boundary rule against three prose registers "
                         "transliterated through the gematria digraph table, then a one-parameter merge/split fit",
            "value": "LP2 at two runes %.2f per cent against %.2f to %.2f in registers; at eight runes %.2f against "
                     "%.2f to %.2f; merge of Douay-Rheims at %.0f per cent fits at %.4f against %.4f between two "
                     "real registers"
                     % (lp2[1], dra[1], eme[1], lp2[7], dra[7], wells[7], 100 * best_dra["best"][1],
                        best_dra["distance"], 0.1403),
            "null": "the registers themselves, pairwise - which is what the field's own spread of segmentation and "
                    "style looks like",
            "argument": "statistics",
            "excludes": ["LP2's word-length profile as evidence of an unusual vocabulary",
                         "any use of LP2's word structure as a fact about the plaintext until the segmentation is "
                         "repaired against the page images"],
            "leaves": ["the segmentation itself as an open transcription task: about a quarter of the breaks are "
                       "missing relative to a register's own marking"],
            "bears_on": ["K-INST-408", "K-INST-411"],
            "next": "repair the segmentation against the page images rather than fitting it to a register"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in erows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
