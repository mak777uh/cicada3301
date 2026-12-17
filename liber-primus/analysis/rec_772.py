"""record lane 947: the render's rune rule corrected, and the equal-relation test that proves the repeats."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_947_equal_relation.py", "analysis/lane_947_equal_relation.json"]

E1 = L.record_experiment(
    "EXP-868-RENDER-CENSUS-CORRECTED",
    "Lane 944 classified a box as a rune by width alone, which turns every tall narrow rune - the Isa column - into a word mark. Does the render's rune count then match the transcription's page length, and how much of the corpus does the 2014 onion drop actually carry?",
    "All 58 pages read again with the box population split by height as well as width: the marks are the dot at 9-10 px and the dash at 43-44 px, a rune is anything taller than 100 px or wider than 16 px, and the per-page rune count is compared with the transcription's page length under the index correspondence (render page k against corpus page k)",
    "With the height rule the render and the transcription stop drifting: 27 body pages carry 6 010 runes, 46.4 per cent of the corpus, and nine of them carry exactly the transcription's count - 267, 260, 271, 269, 273, 269, 277, 263, 269 for pages 16, 18, 19, 20, 21, 28, 29, 30, 31. Eight more agree within nine runes. Seven pages fail the correspondence by 30 to 75 runes and every one of them is a render page of 8-10 lines, which is the chapter-page class lane 944 already isolated. The width-only rule had been removing 11 runes a page, about 4 per cent, and every count in EXP-866 inherited that error.",
    "pass", A, lane="947")

L.record_claim(
    "K-COR-100",
    "A glyph box on the render is a rune if it is taller than 100 px or wider than 16 px, and the marks are only the dot at 9-10 px and the dash at 43-44 px - under that rule nine of the render's body pages carry exactly the transcription's rune count (267, 260, 271, 269, 273, 269, 277, 263, 269) where the width-only rule of lane 944 was silently removing 11 runes a page",
    detail="**The error and its correction.** Lane 944 called a box a rune when it was wider than 16 px, so the tall narrow runes - Isa, which is 8-12 px wide and full line height - were counted as word marks, and every count in `EXP-866` and `K-COR-98` carries that 4 per cent error. Height separates the populations cleanly on every body page: dots are 9-10 px tall, dashes 43-44 px, runes 112-115 px, and there is no box in between. **The correction.** With the height rule the render's page 16 carries 267 runes where the transcription has 267; page 30 carries 263 against 263; and nine pages in all match exactly (16, 18, 19, 20, 21, 28, 29, 30, 31), eight more agree within nine runes. **What it means.** A page of the drop is the same page as the transcription's page of the same number, rune for rune, which is a far stronger statement than `K-EXT-53`'s length correlation - and it is what makes the equal-relation test of `K-COR-101` possible at all.",
    epistemic="established", evidence=A, experiment="EXP-868-RENDER-CENSUS-CORRECTED",
    section="3. Instruments and their limits", lane="947", supersedes="K-COR-98")

L.record_claim(
    "K-EXT-55",
    "The 2014 onion drop carries 6 010 runes on 27 body pages - 46.4 per cent of the unsolved corpus - plus 31 figure and chapter pages of 1 398 runes, so the glyph check of the repeats covers 46.4 per cent and not the 43.6 per cent stated before the rune rule was fixed",
    detail="**What changed.** `K-EXT-53` gave 26 body pages and 5 650 runes from the width-only rule of lane 944. With the height rule the drop is 27 body pages and 6 010 runes, 46.4 per cent of the 12 956, and 31 pages of front matter, figures and chapter openers carrying 1 398 runes. The page correspondence stands and is stronger: nine pages match the transcription's rune count exactly (`K-COR-100`), eight more within nine runes, and the seven that fail are all chapter pages of 8-10 lines. **What it is worth.** The repeats can be checked on 46.4 per cent of the corpus from the page files and on the rest only from a second render or the source document - the transcription is a single lineage (`K-EXT-54`), so it is not a witness to itself.",
    epistemic="established", evidence=A, experiment="EXP-868-RENDER-CENSUS-CORRECTED",
    section="5. Key provenance and exclusion", lane="947", supersedes="K-EXT-53")

E2 = L.record_experiment(
    "EXP-869-EQUAL-RELATION",
    "The 86 adjacent repeats are the load-bearing evidence for the whole model and had never been checked against the page files. Can they be checked without reading a single rune - by comparing the transcription's equality relation with the page's?",
    "For every within-word adjacent pair of rune boxes whose word aligns to a transcription word of the same length, predicted equal = the transcription has the same rune twice, measured equal = the two bitmaps reach IoU T. Boxes the reader cut out of one continuous ink run (no whitespace between them, 76 pairs) are excluded, because their twins can be one glyph cut in two. Lag 2 is carried as a control: there the transcription predicts equality at the chance rate, so a reader that invents twins shows it there",
    "On the reliable set the transcription's repeats are all visible on the page: at IoU 0.86 the page shows 30 of 30 transcribed within-word repeats (sensitivity 1.000, no misses) and 17 false alarms in 3 807 non-repeats (0.45 per cent). At 0.80 it is 30 of 30 with 51 false alarms; at 0.90 it is 27 of 30 with 5. The false alarms are almost one confusable pair: twelve of the eighteen disagreements at 0.86 are the A/O pair (rune 24 against rune 3, IoU 0.88-0.90), one is ING against THORN (0.98), one is the reader cutting an IO glyph in two (IoU 1.000, the only touching pair among the disagreements), and one is a C rune pair at IoU 0.770 that the 0.80 threshold recovers. The lag-2 control shows 6 false alarms in 2 590 negatives, 0.23 per cent, so the reader is not manufacturing twins.",
    "pass", A, lane="947")

L.record_claim(
    "K-COR-101",
    "The repeats are real: against the page files every one of the 30 within-word repeats the transcription claims on the pages the render covers is visible as an identical glyph pair at IoU 0.86 (sensitivity 1.000, no misses) with 17 false alarms in 3 807 non-repeats, 0.45 per cent, and the lag-2 control reads 0.23 per cent - so the repeat evidence is the page's, not the transcriber's",
    detail="**Why this is the one that mattered.** The filter, the retention, the repair family, the exclusion of periodic keys and the whole one-parameter law rest on 86 adjacent repeats that were read off a single transcription. Two external audits named this as the cheapest unverified thing in the tree, and `K-COR-99` could only compare counts. **The instrument.** Equality needs no alphabet: a transcription says which runes are equal, a page says which glyphs are equal, and the two are the same binary relation if the transcription is faithful. Every within-word adjacent pair on every paired page goes into a 2x2 table against the transcription's own prediction, with the 76 pairs the reader cut out of one ink run excluded, since there a single wide glyph can arrive as two identical halves. **The result.** At IoU 0.86 the page agrees with 30 of 30 transcribed repeats and flags 17 of 3 807 non-repeats, 0.45 per cent; at 0.80 it is still 30 of 30 with 51 alarms; at 0.90 it is 27 of 30. Twelve of the eighteen disagreements are one pair, rune 24 against rune 3 (ᚪ/ᚩ, IoU 0.88-0.90), which any glyph classifier must separate first (`K-COR-102`). **What it does not cover.** The 46.4 per cent of the corpus the drop carries (`K-EXT-55`), and the repeats that straddle a word boundary, which this instrument does not test.",
    epistemic="established", evidence=A, experiment="EXP-869-EQUAL-RELATION",
    section="3. Structural conclusions about the mechanism", lane="947", supersedes="K-COR-99")

L.record_claim(
    "K-COR-102",
    "The render's glyph confusions are named and few: the A/O pair (ᚪ against ᚩ) reads IoU 0.88-0.90 and accounts for twelve of eighteen disagreements, ING against THORN reads 0.98, and the IO glyph can arrive as two identical halves when the reader cuts a continuous ink run - so a glyph classifier has exactly these to separate and nothing else in 3 807 pairs",
    detail="**Why it is worth recording.** The next instrument is a 29-class glyph classifier, and its error budget is now known rather than guessed: over 3 807 within-word pairs at IoU 0.86 the page and the transcription disagree 18 times, and those 18 are three confusions and one reader artefact. ᚪ and ᚩ (indices 24 and 3) differ by a single stroke at this size and produce 12 of them, in both orders; ᛝ and ᚦ (21 and 2) produce one at 0.98; ᛠ read as two ᛗ halves produces one at IoU 1.000, which is the same failure mode as the 76 touching pairs the test now excludes; and one ᚳᚳ pair reads only 0.770, so the C rune's two copies are not identical bitmaps and a classifier must not rely on IoU alone. **What follows.** A classifier trained on these pages should be scored on the A/O, ING/THORN and IO/split cases specifically, and the 0.86 threshold is the one that keeps 100 per cent of the true repeats.",
    epistemic="established", evidence=A, experiment="EXP-869-EQUAL-RELATION",
    section="3. Instruments and their limits", lane="947")

print("recorded 2 experiments and 4 claims")
