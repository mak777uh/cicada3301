"""record lane 971: the coefficient-domain test, calibrated by its own plants."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_971_dct_coefficients.py", "analysis/lane_971_dct_coefficients.json"]

L.record_experiment(
    "EXP-896-DCT-COEFFICIENTS",
    "K-COR-112 withdrew the first attempt at the coefficient domain because its control could not separate. Can the domain be tested at all - with the coefficients as the encoder wrote them, and with a planted payload to prove the detector fires?",
    "A coefficient-level JPEG reader (jpeglib) gives the DCT coefficients of the luma component as stored, with no reconstruction from pixels. The statistic is the mean pair imbalance |a-b|/(a+b) over the pairs (2k, 2k+1), computed separately per sign, which falls towards zero under JSteg-style embedding and sits near 0.15 for clean text. Ten pages, each also carrying three synthetic payloads written into the LSB of every eligible AC coefficient's magnitude - 5 000, 50 000 and 300 000 bits among 220 000-400 000 eligible coefficients - written back through the same reader and re-read before measuring, with a round-trip check confirming the writes persist (1 000 of 1 000)",
    "The detector works and the pages read clean. Pair imbalance: pages 0.1462-0.1613 (mean 0.1545); plant of 5 000 bits 0.1521 (invisible); plant of 50 000 bits 0.1306 (separated by about 0.024); plant of 300 000 bits 0.0200 (collapsed). So the statistic has measured power from roughly 50 000 bits upward and none below about 5 000, and on every page the reading is the clean value - no coefficient-domain replacement payload larger than about 50 000 bits (6 kilobytes) is present in the ten pages tested. Two bugs of mine were found and fixed on the way, both worth recording: the first embedder shifted magnitudes instead of writing their LSB, so its plants equalised nothing, and the first test pooled both signs into one pair statistic, which mixes two natural asymmetries and swamps the effect.",
    "negative", A, lane="971")

L.record_claim(
    "K-COR-113",
    "The published pages carry no DCT-coefficient LSB-replacement payload above about 50 000 bits: with the coefficients read as the encoder wrote them and the statistic calibrated by its own plants (pages 0.146-0.161, plant 5 000 bits 0.152, plant 50 000 bits 0.131, plant 300 000 bits 0.020), ten pages read at the clean value, so the coefficient domain is closed for payloads from roughly 6 kilobytes upward and has no measured power below it",
    detail="**Why this replaces a withdrawal.** `K-COR-112` withdrew the first attempt because its re-save control looked like its subject. This version reads the coefficients directly, and - the part that makes the negative meaningful - plants payloads of known size and reports where the detector begins to see them. **The numbers.** Mean pair imbalance over the pairs (2k, 2k+1) per sign: pages 0.1545 (0.1462-0.1613); plants 0.1521 at 5 000 bits, 0.1306 at 50 000, 0.0200 at 300 000. **What the negative is worth.** It excludes JSteg-style replacement covering more than a few per cent of the eligible coefficients; it does not exclude small payloads (under about 6 kB), spread-spectrum or matrix-encoded schemes, or payloads in the chroma components, which this lane did not read. **Two of my own bugs, recorded rather than quietly fixed.** The first embedder moved magnitudes instead of writing their low bit, so its plants were not embedded at all and the detector looked broken; the first statistic pooled the two signs into one pair, mixing two natural asymmetries and drowning the signal. Both were caught by the plant and not by inspection, which is the reason the plant is in the lane.",
    epistemic="bounded", evidence=A, experiment="EXP-896-DCT-COEFFICIENTS",
    section="1. Corpus and provenance", lane="971")
print("recorded 1 experiment and 1 claim")
