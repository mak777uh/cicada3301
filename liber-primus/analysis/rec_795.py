"""record lane 974: two export passes that tile the page range exactly."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_974_export_runs.py", "analysis/lane_974_export_runs.out"]

L.record_experiment(
    "EXP-899-EXPORT-RUNS",
    "K-EXT-66 established that the drop carries four quantisation-table classes and that the split does not follow page type. Is the split scattered, which would mean individual pages were re-exported, or does it come in contiguous runs, which would mean the drop was assembled in passes?",
    "Every file's quantisation tables hashed, the pages grouped by class and directory, and the page numbers of each class collapsed into contiguous runs, so the shape of the split is visible directly",
    "The two big classes are complements that tile the range. In the 58-page drop: class 47a34ca1 holds 35 pages in runs 0-15, 22-23, 26-27, 32-40, 49, 53-57, and class e1d5a316 holds 23 pages in runs 16-21, 24-25, 28-31, 41-48, 50-52. Together they cover 0-57 with no gap and no overlap, alternating in blocks. The 17-page second set carries three classes instead (47a34ca1 in 4-7, 9, 14-16; 8ca36e68 in 0-2, 13; daf4e31c in 3, 8, 10-12) and none of the chroma-empty class.",
    "pass", A, lane="974")

L.record_claim(
    "K-EXT-67",
    "The 58-page drop was assembled from two export passes over contiguous page ranges that tile the range exactly: class 47a34ca1 covers 0-15, 22-23, 26-27, 32-40, 49 and 53-57 while class e1d5a316 covers 16-21, 24-25, 28-31, 41-48 and 50-52, with no gap and no overlap between them - so the split is a batch structure and not a scattered re-export of individual pages, and the second 17-page set is a third assembly altogether (three classes, none of them the chroma-empty one)",
    detail="**Why the shape matters.** `K-EXT-66` established that the drop is not one encoder path. A scattered split would suggest individual pages were touched, which is what a tampering story looks like; a complementary split into contiguous blocks is what a batch looks like - two fetches, two exports, two partial scans merged in page order. The measurement settles which: the runs are contiguous, the two classes do not overlap anywhere, and together they cover 0-57 with no gap at all. **The numbers.** 47a34ca1: 35 pages, runs (0-15), (22-23), (26-27), (32-40), (49), (53-57). e1d5a316: 23 pages, runs (16-21), (24-25), (28-31), (41-48), (50-52). lp_full: 47a34ca1 (4-7), (9), (14-16); 8ca36e68 (0-2), (13); daf4e31c (3), (8), (10-12). **What is not claimed.** Why there are two passes: date, archive, damage, or deliberate staging are all consistent with this measurement and none of them is tested here. What is excluded is the reading that pages were re-exported individually, since that would leave the ranges interleaved rather than tiled.",
    epistemic="established", evidence=A, experiment="EXP-899-EXPORT-RUNS",
    section="1. Corpus and provenance", lane="974")
print("recorded 1 experiment and 1 claim")
