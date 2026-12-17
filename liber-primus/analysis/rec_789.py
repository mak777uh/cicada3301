"""record lane 969: no LSB-replacement signature in the renders, and what that does not cover."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_969_pixel_channel.py", "analysis/lane_969_pixel_channel.json"]

L.record_experiment(
    "EXP-894-PIXEL-CHANNEL",
    "Lanes 967-968 closed the layout and the ornaments and left the pixel channel untested: the ledger has no record mentioning a least-significant-bit test. Does the render carry an LSB payload?",
    "The Westfeld-Pfitzmann chi-square attack, which detects LSB *replacement* by testing whether the value pairs (2k, 2k+1) have been driven to equal frequency; run on ten pages of the drop, each compared with a control made by putting the same page through the same quantiser again, because JPEG compresses the low bit planes and a random-pixel control would be meaningless. Bit-plane entropies of planes 0-3 reported beside it",
    "No payload signature. The pair histograms are strongly asymmetric on every page - the attack's p-value is 0.000 on all ten, and 0.000 on every re-encoded control as well - and the low planes are nowhere near uniform: bit-0 entropy 0.3006-0.4575 bits and bit-1 entropy 0.2979-0.4627, where a plane carrying a replacement payload sits at 1.0. The ratio H(bit0)/H(bit1) is 0.974-1.075 across the ten pages, i.e. the lowest two planes look like each other as clean JPEG-quantised text should.",
    "negative", A, lane="969")

L.record_claim(
    "K-COR-110",
    "The renders carry no LSB-replacement payload: the Westfeld-Pfitzmann pair test returns p = 0.000 on all ten pages tested and on every re-encoded control, and the lowest two bit planes hold 0.30-0.46 bits of entropy each where a replacement-embedded plane sits at 1.0 - which closes the pixel channel against the class of LSB-replacement schemes, and leaves DCT-coefficient embedding untested because the published files are first-generation renders and a payload written into the coefficients would survive exactly as this test cannot see it",
    detail="**Why this test and not a look at the bits.** An LSB *replacement* payload leaves a specific statistical footprint - the pairs (2k, 2k+1) become equally frequent - and the attack that measures it is decisive in the negative direction: if the pairs are as asymmetric as clean quantisation makes them, no replacement payload is there. **The numbers.** Ten pages, p = 0.000 on each; the same pages re-encoded through the same quantiser also return 0.000, which is the control that matters, since JPEG alone structures these planes. Bit-0 entropy 0.3006-0.4575 and bit-1 0.2979-0.4627, both far from the 1.0 a payload-carrying plane shows. **What this does not cover, and why the boundary matters.** Ciphers do not embed in the pixel values when the carrier is a JPEG render: the surviving family is DCT-coefficient embedding, and this project's own forensics (`K-EXT-50`) say the published pages are first-generation Ghostscript renders with a custom quantiser - not re-saves - so a payload written into the coefficients at render time would be intact and invisible to a spatial-domain test. That residual is named, not closed, and the instrument for it is a coefficient-histogram test (shrinkage and pair-of-values artefacts in the DCT domain).",
    epistemic="bounded", evidence=A, experiment="EXP-894-PIXEL-CHANNEL",
    section="1. Corpus and provenance", lane="969")
print("recorded 1 experiment and 1 claim")
