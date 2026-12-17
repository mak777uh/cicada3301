"""record lane 968: the left-of-measure elements are reused graphics, identical to the pixel."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_968_ornaments.py", "analysis/lane_968_ornaments.json"]

L.record_experiment(
    "EXP-893-LEFT-ELEMENTS",
    "Lane 967 closed the layout channel and left one lead open: something drawn at x = 65, far left of the 601-px measure, on several pages. Is it decoration or a channel?",
    "Connected-component analysis of every pixel left of the text measure on all 58 pages of the drop (threshold 128, components below 40 px dropped), then for the element classes that recur, a pixel comparison of their ink across every occurrence - IoU against the first occurrence, so 'same graphic' and 'same size, different content' are distinguishable",
    "There is no series. Five element classes recur sixteen times each - a 532x2034 block, a 113x108 mark, and 24x24, 24x26 and 22x21 ornaments - and within every class the ink is identical to IoU 1.0000 (minimum 1.0000) across all sixteen occurrences. Reused graphics, placed by the layout, not a per-page value. The remaining left-of-measure ink is on the four artwork pages, which carry 80-90 components of drawn illustration rather than text; that artwork and the pixel channel proper are what this lane bounds rather than closes.",
    "negative", A, lane="968")

L.record_claim(
    "K-COR-109",
    "The drawn elements left of the text measure are reused graphics rather than a channel: five classes recur sixteen times each across the drop and within every class the ink is pixel-identical (IoU 1.0000, minimum 1.0000), so their size, shape and position are properties of the page layout and carry no per-page value - which closes the lead lane 967 left open and leaves only the four artwork pages and the pixel channel as container candidates",
    detail="**Why this is the right test.** A channel needs a value that varies, and a decoration needs one that does not; comparing the *ink* rather than the bounding box separates the two at once, and at 16 occurrences per class the test has no room for a fluke. **The numbers.** 58 pages analysed; five recurring classes with sixteen occurrences each; median and minimum IoU 1.0000 within every class. That is stronger than the layout result, where the margin moved by one pixel - here nothing moves at all. **What this does not close.** The four artwork pages (80-90 components each) hold drawn illustration, and an illustration can carry a signal that a repeated ornament cannot; but it is also the most JPEG-damaged material in the drop, since the renders are re-encodings (`K-EXT-50`), so any pixel-level reading of it needs a source file this project does not have. The pixel channel proper is untested, not closed.",
    epistemic="established", evidence=A, experiment="EXP-893-LEFT-ELEMENTS",
    section="1. Corpus and provenance", lane="968")
print("recorded 1 experiment and 1 claim")
