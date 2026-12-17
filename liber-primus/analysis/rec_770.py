"""A glyph reader for the render, and the first number it can give: visual doublets per page.

The 86 adjacent repeats are load-bearing - the repair model, s = 0.81288 and the incidence floor all rest on them - and they have never been checked
against the page files, only against other transcriptions. The renders cannot supply a second *capture* (`K-EXT-52`), but they are still independent
evidence about the *transcription*, and reading them needs an instrument this tree did not have.

`analysis/lane_942_glyph_reader.py` is that instrument's first half. Per page it finds text lines from the row-ink profile, glyph runs from the column
profile, splits merged pairs at any column at or below 6 % of the line height with both halves at least 14 px, and then compares each glyph bitmap with
its right neighbour: two runs whose bitmaps coincide above IoU 0.86 are a visual doublet. No text model, no alignment, no transcription involved.

    page      lines  glyphs  splits  width median [p05, p95]  visual doublets
    16.jpg       12     331       6     35 [9, 66]           1
    55.jpg        2     104      73     21 [10, 60]          0
    0.jpg         1      32      32     16 [15, 325]         1

Page 16 is the clean case - twelve body lines, per-line glyph counts 21 to 32, a stable segmentation (the count does not move for cut thresholds
0.02 to 0.10), and a median glyph advance of 35 px with a 95th percentile of 66. Page 55 and the cover are line-figure pages where the row profile
merges everything, which is why their split counts are high and their numbers are not comparable: the instrument is a body-text instrument.

What is blocked, and why this is a claim about the instrument rather than about the doublets: the render's page numbering is not the transcription's
(`K-COR-94`), so page 16 of the onion set cannot yet be paired with a corpus page - and 331 glyphs is above the longest corpus page (277), which says
this render page is very likely *not* in the unsolved corpus at all. Pairing them is the next step, and the pairing method must be content-based, not
by filename.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
EXP = "EXP-863-GLYPH-READER"
CLAIM = "K-COR-97"
ART = ["analysis/lane_942_glyph_reader.py", "analysis/lane_942_glyph_reader.json"]
SECT = "3. Instruments and their limits"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_942_glyph_reader.json"), encoding="utf-8"))
    pages = {p["image"]: p for p in d["pages"]}
    p16 = pages["16.jpg"]

    once(
        map_ledger.record_experiment, EXP,
        question="Can the page render be read glyph by glyph without a text model, so that the 86 adjacent repeats can be checked on the files rather "
                 "than on transcriptions of them?",
        method="a body page is binarised at 128, text lines are found as runs of the row-ink profile, glyph runs as runs of the column profile with "
               "merged pairs cut at any column at or below 6 per cent of the line height when both halves are at least 14 px, and each glyph bitmap is "
               "compared with its right neighbour - two bitmaps with IoU above 0.86 are counted as a visual doublet; no transcription and no alignment "
               "is used at any stage",
        result="Page 16 of the onion set gives %d lines, %d glyphs, %d split runs, a median glyph width of %.0f px (5th-95th percentile %.0f-%.0f) and "
               "%d visual doublet. The glyph count is stable across cut thresholds from 0.02 to 0.10, so the segmentation is not tuned to a number. "
               "The cover and page 55 are line-figure pages where the row profile merges everything; the instrument is a body-text instrument and says "
               "so."
               % (p16["lines"], p16["glyphs"], p16["split_runs"], p16["width_median"], p16["width_p05"], p16["width_p95"],
                  p16["visual_doublet_count"]),
        verdict="pass", artifacts=ART, lane="942")

    once(map_ledger.record_claim, CLAIM,
         "A glyph reader now reads the render without a text model: page 16 of the onion set comes out as %d body lines and %d glyphs with a median "
         "advance of %.0f px and %d visual doublet, stable across cut thresholds - so the page-by-page check of the 86 repeats is blocked on aligning "
         "render pages to corpus pages, not on the instrument"
         % (p16["lines"], p16["glyphs"], p16["width_median"], p16["visual_doublet_count"]),
         detail="**What this is for.** The 86 adjacent repeats are the load-bearing evidence for the repair model, and every check of them so far has been "
                "against a transcription rather than against the page files (`WHAT-WE-KNOW` §8, item 8). A second *capture* does not exist - one render "
                "lineage, `K-EXT-52` - but the single render is still independent evidence about the transcription, so the instrument is worth building. "
                "**How it reads.** Binarise at 128; text lines from the row-ink profile; glyph runs from the column profile; a merged pair is cut at any "
                "column at or below 6 per cent of the line height when both halves are at least 14 px; a neighbour pair counts as a visual doublet when "
                "the two bitmaps reach IoU 0.86. No text model, no alphabet, no alignment. **The measurements.** Page 16: %d lines, %d glyphs, %d cuts, "
                "median width %.0f px, 5th-95th percentile %.0f-%.0f, %d visual doublet, glyph counts per line from %d to %d; the total is unchanged for "
                "cut thresholds from 0.02 to 0.10, which is the check that the segmentation is not fitted. Pages 55 and 00 are figures, not body text: "
                "their row profiles merge and the instrument reports them as such. **What is blocked.** The render's numbering is not the transcription's "
                "(`K-COR-94`), so no page can be paired by name, and 331 glyphs on this page is above the longest corpus page (277) - the pairing must be "
                "content-based and this render page is very likely outside the unsolved corpus. **What follows.** Once pages are paired, the per-page "
                "visual-doublet count is directly comparable with the transcription's per-page count, which is the check that has never been done."
                % (p16["lines"], p16["glyphs"], p16["split_runs"], p16["width_median"], p16["width_p05"], p16["width_p95"],
                   p16["visual_doublet_count"], min(p16["glyphs_per_line"]), max(p16["glyphs_per_line"])),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="942")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in rows:
        if e["id"] == "E136":
            if CLAIM not in e["claims"]:
                e["claims"].append(CLAIM)
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["leaves"] = sorted(set(e["leaves"] + [
                "a content-based pairing of render pages to corpus pages, without which the 86 repeats cannot be checked glyph by glyph"]))
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for e in rows:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    print("%s recorded: %d lines, %d glyphs, %d visual doublets on page 16"
          % (CLAIM, p16["lines"], p16["glyphs"], p16["visual_doublet_count"]))


if __name__ == "__main__":
    main()
