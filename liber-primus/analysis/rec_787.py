"""record lane 967: the layout channel - no indent code, no leading code."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_967_layout_channel.py", "analysis/lane_967_layout_channel.json"]

L.record_experiment(
    "EXP-892-LAYOUT-CHANNEL",
    "The map's own decision rule sends activity off the ciphertext to the container, and the ledger has no record at all on the container's geometry: nothing mentions indentation, nothing mentions the left margin, nothing a pixel channel. Do the pages' margins or their leading carry anything?",
    "All 58 page images the project holds, thresholded at 128 and banded into text lines by row projection (a 12-px white gap separates lines at 400 dpi), then for every line: leftmost ink, rightmost ink, top and bottom. 30 pages carry text; for each, the modal left margin and the leading, and - the measurement that matters - the left margin of *continuation* lines only, i.e. lines that follow the previous one by exactly one leading, so no paragraph space is in between and no indentation could be typographic",
    "The left margin is a single value: 601 px on 29 of the 30 text pages, and across every continuation line of every page the spread is 600..601 px - one pixel, which is the antialiasing of the first glyph, not a code. There is no paragraph indentation either: paragraphs are separated by blank space of one or more leadings, never by an indent. The leading is constant at 188 px (33.8 pt at 400 dpi), with extra blank space at paragraph and chapter breaks. The one page that differs is a derivative edition at another scale (591 px, `K-EXT-63`). The two lines that sit at x = 65 on four pages are a drawn element at the far left of the measure, not text.",
    "negative", A, lane="967")

L.record_claim(
    "K-COR-108",
    "The page layout carries nothing: across 30 text pages of the 58-page drop the left margin is one value (601 px) and its spread over continuation lines is 1 px in every case, the leading is constant at 188 px, and no line is indented - so there is no indentation code, no leading code and no per-line margin code, and the container's geometry is a single typographic setting reproduced by the render",
    detail="**Why it was worth measuring.** Section 5b of the map says that when the bounded key spaces close, the search moves off the ciphertext to the container - artwork, drop caps, hint channels - and the ledger could not say a single word about the container's geometry: zero records mention indentation, zero the left margin, zero a pixel channel. The classical layout steganographies (indent coding, leading coding, margin drift) all need a quantity that takes *many* values where typography takes one or two, so the distribution settles it. **The numbers.** 30 of 58 pages carry text lines. Modal left margin 601 px on 29 of them, 591 on the one derivative edition (`K-EXT-63`). Continuation lines - the strict subset with exactly one leading above them, where an indent could only come from the encoder - span 600..601 px, i.e. one pixel, on every page. Modal leading 188 px on 26 of 30 pages, with the rest having different pagination geometry (headings, artwork pages) rather than a different setting. **What this does not close.** The drawn element at x = 65 on four pages: an ornament or a drop cap at the far left of the measure, drawn rather than transcribed, and therefore a real candidate for the container channel that this lane bounds rather than tests. Also unmeasured here: the pixel channel proper (an LSB test), which the derived renders make weak but not impossible.",
    epistemic="established", evidence=A, experiment="EXP-892-LAYOUT-CHANNEL",
    section="1. Corpus and provenance", lane="967")
print("recorded 1 experiment and 1 claim")
