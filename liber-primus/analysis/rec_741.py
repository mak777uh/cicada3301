"""The two-rune deficit is real under every tokenization; the one-rune share is an artefact of where you split.

`K-INST-412` fitted a merge of Douay-Rheims at 25 per cent to LP2's word-length profile and read the result as a
quarter of the word breaks being lost. `K-INST-408` and `K-INST-411` had already shown that the *one-rune* share moves
between 2.57 and 9.62 per cent depending on whether the transcription is split at every non-rune character or at its
own word marks, so the profile is not one object: it is a one-parameter family. This lane runs the family out and asks
which of the profile's features survive it.

The parameter is the rate at which a line break is treated as a word boundary. At 0 every line break ends a word (the
canonical text split at every non-rune character, 3 316 words); at 1 no line break ends one unless a dash says so (the
dash-only parse, 2 777 words, which is where the independent transcription's 2 769 marks sit). The profile is computed
at every step and compared by chi-square distance with the three registers, so the registers are the fixed reference.

    two-rune share   18.73 (all breaks)  ->  15.05 (dash only)   registers 23.34 to 26.89
    one-rune share    9.59              ->   3.20               registers  2.26 to  6.51
    distance to Wells 0.0046            ->   0.0102             registers sit 0.0028 to 0.0085 apart

So the deficit at exactly two runes does not belong to the tokenization: it is present at both ends of the sweep and it
is the only feature that is. The one-rune share is the feature the sweep owns. `lane_907` adds the positional half: with
word lengths shuffled inside each line, a merge concentrated at line ends moves that statistic +2.69 sigma at a quarter
of the boundaries and +20.19 sigma at all of them, while the observed edge statistic is -3.97 sigma, so the breaks
K-INST-412 fits are uniform in position and not a layout effect.

    python3 analysis/lane_908_linebreak_fragments.py
    python3 analysis/lane_907_line_positions.py
    python3 analysis/rec_741.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "3. Statistical structure of LP2 as measured"
EXP = "EXP-826-TOKENIZATION-SPAN"
CLAIM = "K-INST-413"
ART = ["analysis/lane_907_line_positions.py", "analysis/lane_907_line_positions.json",
       "analysis/lane_908_linebreak_fragments.py", "analysis/lane_908_linebreak_fragments.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    s = json.load(io.open(os.path.join(HERE, "lane_908_linebreak_fragments.json"), encoding="utf-8"))
    p = json.load(io.open(os.path.join(HERE, "lane_907_line_positions.json"), encoding="utf-8"))
    q0, q1 = s["q0"], s["q1"]
    regs = s["register_profiles"]
    wells, dra, eme = (regs["Wells, The Time Machine"], regs["Douay-Rheims (committed fallback)"],
                       regs["Emerson, Essays First Series"])
    plants = p["plants"]
    obs_z = p["calibration"]["long_last"]["z"]

    once(
        map_ledger.record_experiment, EXP,
        question="Which features of LP2's word-length profile survive the choice of tokenization, and is the merge the "
                 "profile implies uniform in position or concentrated where the transcription breaks its lines?",
        method="the line-break-as-boundary rate swept from 0 (every line break ends a word) to 1 (only a dash ends "
               "one), the profile at each step compared by chi-square distance with three prose registers; and word "
               "lengths shuffled inside each line so a line-final merge can be planted at a known rate",
        result="The deficit at two runes survives everything. It is %.2f per cent when every line break is a boundary "
               "(%.0f words, mean %.3f) and %.2f per cent when only a dash is (%.0f words, mean %.3f), against %.2f to "
               "%.2f in the registers, while the one-rune share moves %.2f to %.2f across the same sweep, spanning the "
               "registers' %.2f to %.2f. The distance to Wells runs %.4f to %.4f across the sweep against %.4f to "
               "%.4f between registers. Position: a merge at a quarter of the line ends would put the edge statistic "
               "at z = %+.2f and at all of them z = %+.2f, and the observed value is z = %+.2f."
               % (q0["profile"][1] * 100, q0["words"], q0["mean"], q1["profile"][1] * 100, q1["words"], q1["mean"],
                  min(r[1] for r in (wells, dra, eme)) * 100, max(r[1] for r in (wells, dra, eme)) * 100,
                  q0["profile"][0] * 100, q1["profile"][0] * 100,
                  min(r[0] for r in (wells, dra, eme)) * 100, max(r[0] for r in (wells, dra, eme)) * 100,
                  q0["distance"]["Wells, The Time Machine"], q1["distance"]["Wells, The Time Machine"],
                  s["wells_vs_eme"], s["wells_vs_dra"],
                  plants["line_end_25"]["long_last"]["z"], plants["line_end_all"]["long_last"]["z"], obs_z),
        verdict="pass", artifacts=ART, lane="908")

    once(map_ledger.record_claim, CLAIM,
         "LP2's word-length profile has one tokenization-independent feature and one that belongs to the tokenization: "
         "the deficit at exactly two runes is %.2f per cent when every line break is a word boundary and %.2f per cent "
         "when only a dash is, against %.2f to %.2f in prose registers, while the one-rune share moves %.2f to %.2f "
         "across the same sweep; and the breaks K-INST-412 fits are uniform in position, since a merge concentrated at "
         "line ends would move the edge statistic by +%.2f sigma and the observed value is %.2f"
         % (q0["profile"][1] * 100, q1["profile"][1] * 100,
            min(r[1] for r in (wells, dra, eme)) * 100, max(r[1] for r in (wells, dra, eme)) * 100,
            q1["profile"][0] * 100, q0["profile"][0] * 100,
            plants["line_end_25"]["long_last"]["z"], obs_z),
         detail="**The sweep.** The parameter is the rate at which a line break is treated as a word boundary. At 0 the "
                "canonical text is split at every non-rune character: %.0f words, mean %.3f, shares at one to eight "
                "runes of %s. At 1 only a dash ends a word: %.0f words, mean %.3f, shares %s - which is where the "
                "independent transcription's 2 769 marks sit, so the sweep's far end is a real transcription and not a "
                "model. The registers, untouched by the parameter, are Wells %s, Douay-Rheims %s and Emerson %s. "
                "**What survives.** The two-rune share is below every register at both ends of the sweep, so the "
                "deficit K-INST-412 fitted is not an artefact of splitting, and the merge-like reading of the profile "
                "stands on that one bin. **What does not.** The one-rune share is 9.59 per cent at one end and 3.20 at "
                "the other, which spans the register range 2.26 to 6.51 from outside to middle: any conclusion that "
                "leans on one-rune slots is a conclusion about the tokenization, exactly as K-INST-411 said. The tail "
                "above eight runes moves 3.98 to 8.50 the same way. **Where the breaks are not.** With word lengths "
                "shuffled inside each line, planting a merge at a quarter of the line ends gives an edge statistic of "
                "+2.69 sigma and planting it at every line end gives +20.19, against an observed %.2f: so the merge the "
                "profile implies is uniform in position, and the short edge tokens that lane_907 measures (mean 3.42 "
                "at a line start against 4.17 inside, one-rune share 21.4 against 3.3 per cent) are the stub words "
                "K-INST-408 already found to be genuine rather than halves of split words. **What this leaves.** The "
                "magnitude of the merge rate is not identifiable from the transcription alone: 15 per cent of the "
                "two-rune bin or 25 per cent of a register's breaks are the same observation seen through two "
                "conventions, and settling it needs the page images, not another statistic."
                % (q0["words"], q0["mean"], [round(x * 100, 2) for x in q0["profile"]],
                   q1["words"], q1["mean"], [round(x * 100, 2) for x in q1["profile"]],
                   [round(x * 100, 2) for x in wells], [round(x * 100, 2) for x in dra],
                   [round(x * 100, 2) for x in eme], obs_z),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="908")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E120" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E120", "date": "2026-12-17", "lane": "908",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "LP2's word-length profile swept over the line-break-as-boundary rate, compared with three "
                         "prose registers; and the position of a line-final merge in the same statistic",
            "value": "two-rune share %.2f to %.2f per cent against registers %.2f to %.2f; one-rune share %.2f to "
                     "%.2f against %.2f to %.2f; distance to Wells %.4f to %.4f against %.4f to %.4f between "
                     "registers; a line-end merge plant moves the edge statistic to +%.2f sigma at a quarter of the "
                     "boundaries, observed %.2f"
                     % (q1["profile"][1] * 100, q0["profile"][1] * 100,
                        min(r[1] for r in (wells, dra, eme)) * 100, max(r[1] for r in (wells, dra, eme)) * 100,
                        q1["profile"][0] * 100, q0["profile"][0] * 100,
                        min(r[0] for r in (wells, dra, eme)) * 100, max(r[0] for r in (wells, dra, eme)) * 100,
                        q0["distance"]["Wells, The Time Machine"], q1["distance"]["Wells, The Time Machine"],
                        s["wells_vs_eme"], s["wells_vs_dra"],
                        plants["line_end_25"]["long_last"]["z"], obs_z),
            "null": "the three prose registers, pairwise, which is the field's own spread of style and segmentation",
            "argument": "statistics",
            "excludes": ["any word-shape conclusion that rests on the one-rune or long-word tail of LP2's profile",
                         "a merge concentrated at line ends as the source of the two-rune deficit"],
            "leaves": ["the two-rune deficit as the only tokenization-stable word-shape fact, with a merge rate "
                       "somewhere between 15 and 25 per cent depending on convention",
                       "the page images as the only way to fix the convention"],
            "bears_on": ["K-INST-408", "K-INST-411", "K-INST-412"],
            "next": "stop fitting the profile; read the page images if the convention has to be fixed"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("two-rune share %.2f -> %.2f ; one-rune %.2f -> %.2f ; plants %+.2f / %+.2f ; observed %+.2f"
          % (q0["profile"][1] * 100, q1["profile"][1] * 100, q0["profile"][0] * 100, q1["profile"][0] * 100,
             plants["line_end_25"]["long_last"]["z"], plants["line_end_all"]["long_last"]["z"], obs_z))
    print("done")


if __name__ == "__main__":
    main()
