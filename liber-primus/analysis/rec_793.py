"""record lane 972: the chroma channel has almost no capacity, which is why it holds nothing."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_972_chroma.py", "analysis/lane_972_chroma.json"]

L.record_experiment(
    "EXP-897-CHROMA",
    "Lane 971 closed the luma coefficients for payloads above 6 kB and named the chroma components as unread - the place a payload would naturally go, since the eye is least sensitive to colour detail. Does the chroma carry anything?",
    "Coefficient-level reading of Cb and Cr on the same pages, with the same pair-imbalance statistic and the same calibration: synthetic payloads of 20 000 and 80 000 bits planted into each component, written back through the reader and re-read, then the pages themselves. Plus a direct capacity census - how many non-zero AC coefficients each component actually has - because a channel with no coefficients to write into cannot carry a payload whatever the detector says",
    "The chroma has almost no capacity, so there is nothing to find there. Eligible AC coefficients per page: luma 221 155-399 216, Cb 0-2 066, Cr 0-4 786 - and on several pages exactly zero, the page rendered as pure greyscale with Cb and Cr identically empty. Where coefficients exist the detector does fire as calibrated (page 0: Cb 0.1695 -> 0.0962 at 20 000 bits, Cr 0.3437 -> 0.0623), so the empty readings are capacity, not blindness. A channel bounded at a few thousand coefficients can hold a few hundred bytes at most, on a handful of pages.",
    "negative", A, lane="972")

L.record_claim(
    "K-COR-114",
    "The chroma channel cannot carry a payload of any consequence: Cb and Cr have 0 to 2 066 and 0 to 4 786 eligible AC coefficients per page against the luma's 221 155-399 216, and on several pages exactly zero because those pages are rendered as pure greyscale - so the chroma is bounded at a few hundred bytes per page by capacity rather than by any detector's power, which closes the residual lane 971 named",
    detail="**Why capacity is the right answer here.** For the luma the question was whether a payload hides among hundreds of thousands of coefficients, and that needed a calibrated statistic. For the chroma the census settles it before any statistic: at most about five thousand coefficients exist to write into, on the pages that have any at all, so the channel is capped at a few hundred bytes and is empty outright wherever the page is grey. **The detector still fires where there is capacity** - on page 0, the one page with a real colour cast, planting 20 000 bits moves Cb from 0.1695 to 0.0962 and Cr from 0.3437 to 0.0623 - so this is not blindness being reported as emptiness. **What it opens rather than closes.** The zero-chroma pages are a difference in how the pages were produced, not a difference in what they contain: same dimensions, same quantiser family, but Cb and Cr exactly empty. `K-EXT-50` treats the drop as one render lineage, and this is the first measurement in the tree that separates pages inside it, so it is worth a provenance lane of its own.",
    epistemic="established", evidence=A, experiment="EXP-897-CHROMA",
    section="1. Corpus and provenance", lane="972")
print("recorded 1 experiment and 1 claim")
