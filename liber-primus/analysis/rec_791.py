"""record lane 970's correction: the DCT instrument is not validated, so its result is withdrawn."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_970_dct_domain.py", "analysis/lane_970_dct_domain.json"]

L.record_claim(
    "K-COR-112",
    "K-COR-111's coefficient-domain negative is withdrawn: the DCT instrument it rests on is not validated, because its own re-save control behaves identically to the pages it is meant to judge - grid distance 0.0237 on the files against 0.0230 on the re-saves, and pair chi-square p = 0.000 on both - so this lane yields no coefficient-domain conclusion in either direction, and the residual K-COR-110 named stays open",
    detail="**What happened.** The lane recomputed 8x8 DCT coefficients from the decompressed pixels and divided by the quantisation table read from the JPEG header, intending two tests: whether the coefficients sit on the encoder's grid (a provenance test) and whether their histogram is equalised (an embedding test). The first version divided by four times the table, which is not the JPEG convention; corrected, the numbers barely move, and more importantly the **control does not separate**: a re-save of the same page at quality 92 should sit visibly off the original grid, and it lands within 0.0007 of it. **Why that matters more than the number.** A detector whose control looks like its subject measures nothing, and a negative published on such an instrument is worse than no record - it tells the next reader that a family was tested when it was not. So the claim is withdrawn rather than softened. **What a valid instrument needs.** The file's coefficients as the encoder wrote them, not as they can be reconstructed from dequantised pixels: that means parsing the entropy-coded scan (a JPEG coefficient reader such as jpegio or a hand-written huffman pass), because the round-trip through the quantiser loses exactly the place the test looks. **What survives.** K-COR-110's spatial result stands on its own control - the Westfeld-Pfitzmann test does separate there, since its control is a re-encode and both give p = 0.000 with bit-plane entropies of 0.30-0.46 against 1.0 - and the coefficient-domain residual it named remains exactly as open as it was.",
    epistemic="bounded", evidence=A, experiment="EXP-895-DCT-DOMAIN",
    section="1. Corpus and provenance", lane="970", supersedes="K-COR-111")
print("recorded 1 corrective claim")
