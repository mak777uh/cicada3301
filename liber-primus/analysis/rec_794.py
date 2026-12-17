"""record lane 973: the drop carries four encoder paths, and the split is not content."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_973_provenance_split.py", "analysis/lane_973_provenance_split.out"]

L.record_experiment(
    "EXP-898-PROVENANCE-SPLIT",
    "Lane 972 found that some pages carry no chroma at all and others do. Is that a difference in content, or does the drop in fact carry more than one encoder path?",
    "Every file in the drop, read at the coefficient level: the quantisation tables hashed, the chroma AC census, and the text-line census of lane 967 joined in, so that 'which path' and 'which page type' can be compared directly",
    "Four quantisation-table classes across 75 files. Class 47a34ca1 holds 43 pages with chroma present (3 exceptions); class e1d5a316 holds 23 pages of which **all 23 are chroma-empty**; two more classes hold 5 and 4 pages, all with one or two text lines. The split does not follow page type: 18 of the 31 text pages sit in 47a34ca1 and 12 in e1d5a316, so two encoder paths both carry rune text. What is perfect is the chroma law: no page carrying e1d5a316 has a single non-zero chroma coefficient.",
    "pass", A, lane="973")

L.record_claim(
    "K-EXT-66",
    "The drop is not one encoder path: 75 files fall into four quantisation-table classes, the largest two being 47a34ca1 (43 pages, chroma present) and e1d5a316 (23 pages, every one of them with zero chroma coefficients), and the split does not follow page type - 18 of the 31 text pages sit in the first class and 12 in the second - so a subset of pages was produced or re-exported by a different path, which makes 'one render lineage' too strong for the pixel domain and requires every pixel statistic to be split by class",
    detail="**Why this changes what the pixel work means.** `K-EXT-50` established that the pages are Ghostscript renders with a custom quantiser and no EXIF, and the tree has been treating that as one lineage. The tables say otherwise: four distinct table sets, one of which (23 pages) has its chroma discarded entirely. A re-export that drops colour is the ordinary explanation and no tampering is implied - but the consequences are concrete: `K-COR-114`'s capacity census is path-specific, and every pixel-domain statistic in lanes 967-972 mixes pages from two paths, so a difference between them would have shown up as noise rather than as a signal. **The numbers.** 47a34ca1: 43 pages, median 2 text lines, 3 chroma-empty. e1d5a316: 23 pages, median 7 text lines, 23 chroma-empty. daf4e31c: 5 pages, 1 line each. 8ca36e68: 4 pages, 1-2 lines. Text pages (>=6 lines): 18 in 47a34ca1, 12 in e1d5a316. **What is not claimed.** That the split is by date, by source archive or by content - this lane measures which path each file came from, not why, and the two filesets in the drop are not indexed by page number in any order that would settle it.",
    epistemic="established", evidence=A, experiment="EXP-898-PROVENANCE-SPLIT",
    section="1. Corpus and provenance", lane="973")
print("recorded 1 experiment and 1 claim")
