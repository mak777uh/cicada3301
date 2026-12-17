"""record lane 970: the DCT pair test says no equalisation; my provenance test had no power."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_970_dct_domain.py", "analysis/lane_970_dct_domain.json"]

L.record_experiment(
    "EXP-895-DCT-DOMAIN",
    "K-COR-110 left one residual open and named its instrument: a payload in the JPEG's DCT coefficients would survive a first-generation render intact and is invisible to any pixel-domain test. Does the coefficient domain carry one, and does the file's grid geometry confirm the first-generation claim?",
    "Blockwise orthonormal DCT of the decompressed luma over 8x8 blocks, divided by the file's own quantisation table read from the JPEG header and mapped from zigzag order; then (a) the mean distance of each normalised coefficient from its nearest integer, as a provenance test, and (b) the pair chi-square on AC values, the coefficient-domain form of the LSB-equalisation attack. Six pages, each with a quality-92 re-save of itself as the control",
    "The pair test gives p = 0.000 on all six pages and on all six controls: the AC histogram is as sharply peaked as clean quantisation makes it and shows no equalisation, so no JSteg-style parity payload is present in the coefficients of these files. The provenance half of the lane failed its own control: the mean grid distance is 0.0237 on the files and 0.0237 on the re-saves, i.e. the test cannot tell a first generation from a re-save, because each file was normalised by its own table and therefore lands on its own grid by construction. That half is reported as a null instrument, not as evidence.",
    "negative", A, lane="970")

L.record_claim(
    "K-COR-111",
    "The DCT coefficients of the published pages show no pair-equalisation signature (chi-square p = 0.000 on all six pages and on all six re-saved controls), so no JSteg-style parity payload is in the coefficient domain of these files - and the lane's provenance test had no discriminating power at all (grid distance 0.0237 on files and controls alike), so it adds nothing to K-EXT-50 either way",
    detail="**What is measured.** Six pages, blockwise DCT over the file's own quantisation table, pair chi-square over AC values within ±33: p = 0.000 everywhere, including controls. An equalised histogram is what coefficient-domain embedding produces, and this histogram is nowhere near equalised. **What failed.** The provenance test compared the normalised coefficient's distance to the nearest integer and found 0.0237 on the files and 0.0237 on their re-saves, because dividing by each file's *own* table puts every file on its own grid - so the test cannot distinguish anything and is reported as a null instrument rather than as a confirmation of the first-generation claim. A version with power would normalise the re-save by the *original* file's table. **What remains open.** F5-class embedding uses matrix encoding and shrinkage rather than plain parity and leaves a different footprint; this lane's pair test would not see it, and neither would it see a spread-spectrum payload in low-amplitude coefficients. The honest status is: the crudest coefficient-domain payload is absent, the subtler families are untested.",
    epistemic="bounded", evidence=A, experiment="EXP-895-DCT-DOMAIN",
    section="1. Corpus and provenance", lane="970")
print("recorded 1 experiment and 1 claim")
