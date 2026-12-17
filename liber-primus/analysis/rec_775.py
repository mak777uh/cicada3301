"""record lane 950: the 31 non-body pages read as shapes, not runes - the master's prefix is not in the drop."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_950_front_matter.py", "analysis/lane_950_front_matter.json"]

E = L.record_experiment(
    "EXP-872-FRONT-MATTER",
    "The master is 15 933 runes and the unsolved corpus is its middle 12 956: 2 797 runes precede it and 180 follow, and K-COR-96 established those flanking runes are not solved-page text. What are they, and are they carried by the 31 pages of the render set that no lane has read?",
    "The 30 non-body pages of the drop (under 100 runes each, 1 302 runes in all) read glyph by glyph with the lane-948 classifier, each page scored by its mean best IoU so that a figure cannot be mistaken for text; the body pages are read the same way as a control; and each page's 60-rune opening is then searched for in the master's 2 797-rune prefix, in the corpus and in the 180-rune tail",
    "The contrast is decisive. Body pages read as runes at a mean best IoU of 0.858 with the tenth percentile at 0.797; the front matter (pages 3, 6, 14) at 0.114; the chapter-heading pages (41, 44, 47) at 0.504. So none of the 30 pages carries body text in the body font - they are figures, headings and blank pages - and not one of them is found in the master at any threshold above 30 per cent. The 2 797-rune prefix is therefore not in the drop at all, and the drop's coverage is the middle of the book, not the book.",
    "pass", A, lane="950")

L.record_claim(
    "K-EXT-56",
    "The render set's 31 non-body pages carry no body text: they read at a mean best IoU of 0.114 (front matter) and 0.504 (chapter headings) where body pages read at 0.858, and none of their openings is found in the master at 30 per cent or better - so the master's 2 797-rune prefix is not in the drop, and the drop covers the middle of the book only",
    detail="**Why it was open.** Every ledger record carries the master, and 2 977 of its 15 933 runes are outside the corpus: `K-COR-96` showed they are not the solved pages' text and left it there. The drop's 31 non-body pages were the natural place for them to hide, and no lane had read those pages. **How it was settled.** Read them, and score each page by the mean best IoU of its glyphs against the 29 body prototypes: body pages come out at 0.858 (tenth percentile 0.797), the front matter at 0.114, the chapter-heading pages at 0.504. A figure cannot pass for text under that gate, and nothing did. Searching each page's opening against the prefix, the corpus and the tail then finds nothing above 30 per cent. **What it means.** The drop is the middle of the book: 27 body pages carrying 46.4 per cent of the corpus, surrounded by plates and headings. So the flanking 2 977 runes are carried by the transcription alone, like the other 53.6 per cent of the unsolved pages, and they stay unidentified - a chapter-title page in a display face would also read below the gate, so 'not body text in the body font' is the honest scope of the reading, not 'no text'. **What follows for provenance.** A second artefact, if it exists, has to come from outside the 2014 drop: that drop is fully read now, page by page, and it is not the whole book.",
    epistemic="bounded", evidence=A, experiment="EXP-872-FRONT-MATTER",
    section="5. Key provenance and exclusion", lane="950")

print("recorded 1 experiment and 1 claim")
