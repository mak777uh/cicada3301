"""record lane 943-946: the closure priced, the repeat rate placed, the render read, the lineage counted."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

E1 = L.record_experiment(
    "EXP-864-CLOSURE-BATTERY",
    "The map says the corpus is one law with one free parameter, so no test of it can say anything about the key. How much of that closure survives an instrument whose null is simulated from the model itself, and what is its resolution?",
    "A G-test of the 29x29 transition table against P(v|u) = rho if v == u else (1-rho)/28 with rho fitted (12 956 runes, 12 955 pairs, 86 repeats, rho 0.00664); the same test with the repeat cell removed; the conditional mutual information I(c_{i-2};c_i|c_{i-1}) against 400 replicates generated from the fitted chain itself at a fixed seed, which is the only honest way to ask a second-order question at this length (the 29x29x29 table has 24 389 cells for 12 954 trigrams); and the resolution of a coincidence rate at one lag, so the absence is a number rather than a word",
    "Bigram against the one-parameter model: G 828.0 on 782 df, p 0.124. Without the repeat cell: G 827.8 on 783 df, p 0.130. Conditional MI 0.875113 nats against a simulated null of 0.878978 +- 0.004938, p 0.772 - the observed value is *below* the null mean, which is what a corpus with no second-order structure looks like. Resolution: the standard error of a coincidence rate at one lag is 0.00160, so a 1 per cent excess would read at z +6.2 and a 2 per cent excess at z +12.5; the doublet rate itself is known to 10.7 per cent. The corpus's closure is therefore measured, and its resolution is stated.",
    "pass",
    ["analysis/lane_945_closure_battery.py", "analysis/lane_945_closure_battery.json"],
    lane="945")

L.record_claim(
    "K-STAT-94",
    "The corpus's closure holds under a null simulated from the model itself: the transition table is the one-parameter law (G 828.0 on 782 df, p 0.124), the second-order conditional information is 0.8751 nats against 0.8790 +- 0.0049 (p 0.772), and the resolution of any future lag test is now stated at 0.16 per cent - a 1 per cent coincidence excess would read at z +6.2",
    detail="**What this adds.** The closure was assembled out of many separate negatives. This states it once, with the null generated from the fitted chain rather than from an asymptotic formula, and with the resolution attached - which is the part that was missing: a negative with no resolution is a statement about the instrument, not about the corpus. **The three numbers.** The 29x29 transition table against P(v|u) = rho if v == u else (1-rho)/28, rho = 86/12955 fitted: G 828.0, 782 df, p 0.124; drop the repeat cell so the deficit cannot carry the test and it is G 827.8, 783 df, p 0.130. The conditional mutual information I(c_{i-2};c_i|c_{i-1}) is 0.875113 nats where 400 replicates of the fitted chain give 0.878978 +- 0.004938, p 0.772: the corpus is *below* the null mean, and a sparse 29x29x29 table is exactly why this had to be simulated rather than chi-squared. **The resolution.** The standard error of a coincidence rate at one lag on 12 954 pairs is 0.00160, so a 1 per cent excess reads at z +6.2, a 2 per cent excess at z +12.5, and the doublet rate itself is pinned to 10.7 per cent. **What it does not say.** Nothing about the key. It says that a test of the ciphertext shorter than the whole book cannot see less than a 1 per cent coincidence excess, and that every internal negative this ledger publishes was, on this instrument, powered enough to see one.",
    epistemic="established",
    evidence=["analysis/lane_945_closure_battery.py", "analysis/lane_945_closure_battery.json"],
    experiment="EXP-864-CLOSURE-BATTERY", section="3. Structural conclusions about the mechanism", lane="945")

E2 = L.record_experiment(
    "EXP-865-REPEAT-STATIONARITY",
    "T7 is the last unexplained fact in the corpus: the 86 doublets' inter-doublet gaps carry lag-1 autocorrelation +0.380 where the fitted chain gives -0.010 +- 0.098. Is there a contiguous stretch of the book where the repeat rate is different - a regime, a seam, a changed encoder - or is the rate flat and the clustering is something else?",
    "A scan statistic calibrated by 400 simulations of the fitted one-parameter chain: the number of repeats inside every sliding 1 200-rune window (about eight events, eight pages), both extremes read against the null; plus the same gap-autocorrelation null; plus the localisation of the anomaly by its own contribution to the lag-1 covariance",
    "The scan is clean at both ends. The emptiest 1 200-rune window holds 1 repeat where the null gives 2 +- 1 (z -1.48, p 0.158, runes 3 140-4 340, pages 12-18); the fullest holds 16 where the null gives 14 +- 2 (z +0.69, p 0.295, runes 5 450-6 650, pages 22-27). The rate is stationary in position. The gap autocorrelation reproduces exactly: +0.380 against -0.014 +- 0.098, z +4.03, p < 0.003, and eight gap pairs carry 65 per cent of that covariance, so the anomaly is a local arrangement of a few events and not a rate regime anywhere in the book.",
    "pass",
    ["analysis/lane_943_repeat_stationarity.py", "analysis/lane_943_repeat_stationarity.json"],
    lane="943")

L.record_claim(
    "K-INST-443",
    "T7's clustering is not a repeat-rate regime and not a seam: the emptiest 1 200-rune window of the book carries 1 repeat against a null of 2 +- 1 (p 0.158) and the fullest 16 against 14 +- 2 (p 0.295), while the gap autocorrelation reproduces at +0.380 (z +4.03) with 65 per cent of it carried by eight gap pairs - so the rate is flat over position and the anomaly lives in the arrangement of a few events",
    detail="**Why it matters.** A rate regime would have been a structural fact - a changed encoder, a section boundary, a second construction - and the ledger has already retired the seam family on other statistics (`K-STAT-79`, `K-STAT-80`, `K-STAT-34`). What was never measured is the repeat rate as a *scan*, which is the statistic with power at the eight-event scale. **The measurement.** Sliding 1 200-rune windows over the whole corpus, both extremes read against 400 replicates of the fitted chain: the emptiest window (runes 3 140-4 340, pages 12-18) holds 1 repeat where the null holds 2 +- 1, p 0.158; the fullest (runes 5 450-6 650, pages 22-27) holds 16 where the null holds 14 +- 2, p 0.295. Neither end is outside the model. The gap autocorrelation is +0.3800 against -0.0140 +- 0.0977, p < 0.003, and eight of the 85 gap pairs carry 65 per cent of its covariance, which is the same conclusion `K-STAT-49` reached from the other direction. **What follows.** T7 is a local arrangement of a few events at one place in the book, with a flat rate everywhere else. Every explanation that needs a *regime* - a session, a burst, a smoothed profile, a change point - is now excluded by a statistic that would have seen it, and the remaining candidates are those that change how the encoder behaves for a few consecutive events, which is what `K-STAT-91` found no standard filter semantics doing.",
    epistemic="established",
    evidence=["analysis/lane_943_repeat_stationarity.py", "analysis/lane_943_repeat_stationarity.json"],
    experiment="EXP-865-REPEAT-STATIONARITY", section="3. Structural conclusions about the mechanism", lane="943")

E3 = L.record_experiment(
    "EXP-866-RENDER-CENSUS",
    "Both audits asked for the same thing: the 86 doublets have never been checked against the page files, only against the transcription. `K-COR-97` blocked that on page pairing, because the glyph reader counted 331 boxes on render page 16 and no corpus page is longer than 277. Is the block real, and can the check now be run?",
    "The reader of lane 942 applied to all 58 pages of the 2014 onion set, with the box population split by width (word marks versus runes), visual doublets counted only between neighbouring rune boxes with a word mark or a reader cut in between excluded, and the render's rune-count sequence aligned to the transcription's page-length sequence - first by dynamic programming, then, once the DP proved to be matching on length alone, by testing the plain index correspondence (render page k against corpus page k) against 20 000 permutations",
    "The block was the box count, not the page. On every body page the box population is two clean modes with an empty band between them: word marks at 8-12 px, runes at 32-60 px, nothing in 16-32 px. Page 16 is 331 boxes = 258 runes + 73 marks, and 258 is inside the transcription's page range (66-277). The 58 files are 26 body pages carrying 5 650 runes - 43.6 per cent of the corpus - plus 32 figure, title and chapter pages carrying 980. Against the corpus, the index correspondence is real (rune counts correlate 0.760, permutation p < 0.0001; doublet counts 0.425, p 0.020) and on the 18 pages whose rune counts agree within 20 the reader loses 5.9 +- 7.8 boxes a page and the doublet counts agree within 1 on 15 of 18 pages: 34 visual doublets where the transcription has 27 on 4 328 runes.",
    "pass",
    ["analysis/lane_944_render_rune_counts.py", "analysis/lane_944_render_rune_counts.json"],
    lane="944")

L.record_claim(
    "K-COR-98",
    "The render's glyph population is two modes with an empty band between them - word marks at 8-12 px, runes at 32-60 px, nothing in 16-32 px - so runes can be counted without a threshold or a text model, and the 331 boxes that blocked page pairing were 258 runes plus 73 marks",
    detail="**The block and its cause.** `K-COR-97` reported 331 glyphs on render page 16 and concluded that no corpus page (longest 277) could be its match. The count was right and the comparison was wrong: the reader had been counting the book's word marks as glyphs. At 400 dpi the width distribution on a body page is 73 boxes in 8-12 px, 94 in 32-40 px, 143 in 40-60 px, 21 above 60 px, and **nothing** between 12 and 32 px - one gap, no overlap, so the split needs no tuned threshold and no alphabet. **What this enables.** A render page's rune count is a measurable number comparable with the transcription's page lengths, which is the quantity page pairing needs. It also gives the reader a second calibration it did not have: 1 692 marks against 5 650 runes on the body pages is 23 per cent, in the range the transcription's own word structure predicts.",
    epistemic="established",
    evidence=["analysis/lane_944_render_rune_counts.py", "analysis/lane_944_render_rune_counts.json"],
    experiment="EXP-866-RENDER-CENSUS", section="3. Instruments and their limits", lane="944")

L.record_claim(
    "K-EXT-53",
    "The 2014 onion drop is not the book: its 58 files are 26 body pages carrying 5 650 runes, 43.6 per cent of the unsolved corpus, plus 32 figure and chapter pages - so the glyph-level check of the 86 repeats can cover at most 43.6 per cent of them, and the render's page k is the transcription's page k (rune counts correlate 0.760, permutation p < 0.0001)",
    detail="**What the set is.** Fifty-eight files, read one by one without a text model: 26 pages of body text at 124-262 runes and 289 lines in total, and 32 pages that are figures, title pages and chapter openers at 6-69 runes, which is why the render has 32 pages below 100 runes where the transcription has 3. **The pairing.** Dynamic programming on lengths alone was under-determined - page lengths cluster at 228-262, so several alignments fit - and it paired 22 pages at a mean cost of 6 runes while skipping three and four corpus pages at a time. The plain index correspondence (render page k against corpus page k) is the better hypothesis and it is testable: rune counts correlate 0.760 against a permutation null of 0.000 +- 0.201, p < 0.0001, and doublet counts 0.425 against 0.002 +- 0.200, p 0.020. Eight pages break the correspondence, all of them render pages of 8-10 lines carrying 144-201 runes where the transcription has 213-270: those are the chapter pages, and the magazine-style short pages of the transcription (pages 15, 22, 32 at 159, 131, 121 runes) do correspond, at the same index, to 176, 132 and 124. **What it costs.** The check of the 86 repeats is now possible on 26 pages, 43.6 per cent of the runes, and not on the other 56.4 per cent until a second drop or the source document is found.",
    epistemic="established",
    evidence=["analysis/lane_944_render_rune_counts.py", "analysis/lane_944_render_rune_counts.json"],
    experiment="EXP-866-RENDER-CENSUS", section="5. Key provenance and exclusion", lane="944")

L.record_claim(
    "K-COR-99",
    "The 86 repeats survive their first check against the page files: on the 18 render pages whose rune counts match the transcription within 20, the reader counts 34 visual doublets where the transcription has 27 on 4 328 runes and agrees within 1 on 15 of those pages, so the repeat evidence is not a transcription artefact",
    detail="**The check that had never been run.** Every lane downstream of the doublet law - the filter, the retention, the repair family, the exclusion of periodic keys - rests on 86 adjacent repeats read off a transcription. Two audits named this as the cheapest unverified thing in the tree. **The measurement.** Visual doublets are counted as neighbouring rune boxes (no word mark, no reader cut between them) whose bitmaps reach IoU 0.86, which needs no alphabet and no alignment. On the 18 pages where the pairing is confirmed by rune count (4 328 corpus runes against 4 222 read), the reader finds 34 against the transcription's 27; per page the difference is +0.39 and within 1 on 15 of 18. The reader loses 5.9 +- 7.8 boxes a page, about 2 per cent, so its totals are a lower bound on what is printed. **The reading of it.** A +26 per cent excess on 27 events is inside its own sampling error (Poisson sd about 5.5, z +1.3), and the per-page agreement at this scale is what the transcription would look like if it were right; a transcription that had invented the repeats would not track the render page by page. **What it does not do.** It does not identify which runes repeat, so it cannot yet say whether the transcription missed a repeat or the reader found one - that needs glyph identity, which is one classifier away.",
    epistemic="bounded",
    evidence=["analysis/lane_944_render_rune_counts.py", "analysis/lane_944_render_rune_counts.json"],
    experiment="EXP-866-RENDER-CENSUS", section="3. Instruments and their limits", lane="944")

E4 = L.record_experiment(
    "EXP-867-TRANSCRIPTION-LINEAGE",
    "How many independent transcriptions of the unsolved pages exist in public use? If the answer is one, then the community's agreement about the 86 doublets is one reading repeated, and the render is the only second witness.",
    "Both masters that public tooling actually reads are fetched and reduced to rune indices: Taiiwo/cicada's liber_primus.txt, and the rtkd/iddqd master at the commit open-liber-primus pins in its corpus/SOURCE.json. Each is reported with its rune count, its doublet count, the best offset against our corpus and the per-rune agreement inside that window, and the published cross-check of the two is recorded with its own caveat",
    "Both files are 15 933 runes with 163 doublets, and our 12 956-rune corpus sits at offset 2 797 in both with agreement 1.000000 and 0 mismatches - the same sha256 over the index bytes. open-liber-primus, which pins the second file, publishes the same result against the first and states the caveat itself: the two share a lineage, so agreement is consistency, not independent confirmation. There is therefore one transcription lineage in public use, and the 86 doublets have exactly one independent witness, the render.",
    "pass",
    ["analysis/lane_946_transcription_lineage.py", "analysis/lane_946_transcription_lineage.json"],
    lane="946")

L.record_claim(
    "K-EXT-54",
    "There is one transcription lineage in public use, not several: both masters the community's tooling reads are 15 933 runes with 163 doublets, our 12 956-rune corpus sits at offset 2 797 in both with zero mismatches, and the project that pins one of them calls the pair rune-identical while warning that a shared lineage is consistency, not confirmation - so the render is the only independent witness to the 86 repeats",
    detail="**Why this needed measuring.** 'The community's transcription' is quoted in every lane as if it were a fact with several witnesses. It is one file, copied. **The measurement.** Taiiwo/cicada at master and rtkd/iddqd at the commit open-liber-primus pins: 15 933 runes each, 163 doublets each, and our corpus byte-identical at offset 2 797 in both, sha256 of the index bytes equal to the corpus's own. open-liber-primus's corpus/SOURCE.json describes the same pair as rune-identical with 0 differences over 15 933 runes and then says what it is worth: the two files share a lineage, so agreement shows consistency, not independent confirmation. **What it changes.** The doublet evidence has one independent witness and it is the render, which covers 43.6 per cent of the runes (`K-EXT-53`) and now agrees with the transcription page by page (`K-COR-99`). The provenance priority that follows is sharper than before: a second *transcription* would buy nothing, and the next artefact worth hunting is a page file outside the 2014 render - not another copy of the text.",
    epistemic="established",
    evidence=["analysis/lane_946_transcription_lineage.py", "analysis/lane_946_transcription_lineage.json"],
    experiment="EXP-867-TRANSCRIPTION-LINEAGE", section="5. Key provenance and exclusion", lane="946")

print("recorded 4 experiments and 6 claims")
