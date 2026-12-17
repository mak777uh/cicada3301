"""record lane 948: a certified glyph reader for the 46.4 per cent of the corpus the drop carries."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_948_glyph_classifier.py", "analysis/lane_948_glyph_classifier.json"]

E = L.record_experiment(
    "EXP-870-GLYPH-CLASSIFIER",
    "Once the page correspondence is exact, the transcription itself labels every glyph of a matched page with its rune. Does that bootstrapped label set produce a reader that reads pages it was not trained on - and does the transcription survive a position-by-position check?",
    "Bitmaps resampled to 24x24, one prototype per rune as the mean bitmap of the glyphs the transcription assigns to it, and a glyph read as the prototype with the highest IoU. Trained on the pages of one parity (16, 18, 20, 22, 29, 31, 34, 36, 38) and scored on the other (17, 19, 21, 28, 30, 32, 35, 37); separately, the nine pages whose rune count matches exactly compared position by position against the transcription",
    "All 29 prototypes build from 4 100 aligned glyphs on 17 pages. Held out, the reader agrees with the transcription on 1 934 of 1 934 glyphs over 8 unseen pages, with recall 1.000 for every rune that has at least 8 instances. Position by position on the nine exactly matching pages it reads 2 391 glyphs with zero disagreements. The A/O pair that the equal-relation test could not separate at IoU 0.86 is separated perfectly once both prototypes exist, which is why the crude adjacent test and the 29-way reader disagree about that one pair and nothing else.",
    "pass", A, lane="948")

L.record_claim(
    "K-COR-103",
    "A reader built only from the page files - one prototype per rune, nearest prototype by IoU - reads all 29 runes and agrees with the transcription on every one of 1 934 held-out glyphs across 8 unseen pages, and on 2 391 glyphs of the nine exactly matching pages position by position with zero disagreements, so the transcription of the 46.4 per cent the drop covers is verified rather than assumed",
    detail="**Why it matters.** The transcription is one lineage (`K-EXT-54`) and the drop covers 46.4 per cent of the corpus (`K-EXT-55`). Until now that 46.4 per cent was verified only for its repeat count (`K-COR-101`). This carries it to every glyph. **How.** The transcription supplies the labels for the pages that match it in count, one prototype per rune is the mean of those bitmaps resampled to 24x24, and a glyph is read as the nearest prototype. Trained on one parity of the pages and scored on the other, it reads 1 934 of 1 934 held-out glyphs; on the nine exactly matching pages the positional comparison is 2 391 to 2 391 with zero disagreements, page by page. **What the zero means and does not mean.** The font is a render, not a scan: the same rune at the same size produces the same pixels, so a held-out score of 1.000 is the expected result and not a surprise - its value is that it certifies the transcription position by position, ruling out local slips, misorderings and count errors on the pages the drop covers. It does not rule out a systematic misreading applied consistently everywhere, because the labels come from the transcription itself; only a reading against a *different* capture could do that, and no second capture exists (`K-EXT-52`). **What it unlocks.** A certified per-position reader on 46.4 per cent of the corpus, which is the instrument every future statistical claim about layout, spacing or glyph order can be scored against.",
    epistemic="bounded", evidence=A, experiment="EXP-870-GLYPH-CLASSIFIER",
    section="3. Instruments and their limits", lane="948")

print("recorded 1 experiment and 1 claim")
