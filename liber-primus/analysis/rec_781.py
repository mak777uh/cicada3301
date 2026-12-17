"""record the reconciliation of the corpus's three counts."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_959_suffix_fragment.py", "analysis/lane_959_suffix_fragment.json"]
L.record_claim(
    "K-COR-107",
    "The three counts of the unsolved material now have names rather than a disagreement: 12 956 is the pages the transcription marks unsolved, 13 041 is that plus the 85-rune ciphertext-class fragment on the hex page (K-COR-106), and 13 556 (K-INST-361) is a third definition whose extra 515 runes no lane has identified - so any statistic on 'the corpus' must name its count, and the 85-rune step is the only one this tree can justify from measurement",
    detail="**Why a second record.** `K-COR-106` says the 85-rune fragment is unsolved ciphertext, and `K-INST-361` already warned that the tree carries two corpus definitions without saying which one a statistic used. K-COR-15's arithmetic (12 956 enciphered inside a 13 136-rune book) is therefore older than the measurement, and the honest position must separate what was counted from what was classified. **The arithmetic.** 12 956 canonical + 85 fragment + 95 PARABLE page = 13 136, which is the book the transcription presents, so K-COR-15 is consistent with the fragment being counted inside the book but outside the enciphered stretch. **What is new here.** Only the classification: the 85 runes are ciphertext-class at z -0.4 against the corpus's own 85-rune windows and z -13.3 against the PARABLE page's, so a count of 12 956 is 85 runes short of the material that behaves like ciphertext, and a count of 13 041 is what the measurement supports. **What is not settled.** The 13 556 figure: 515 runes above 13 041 that this lane did not look for, and no conclusion in the ledger should move on the assumption that they are or are not ciphertext until some lane profiles them.",
    epistemic="established", evidence=A, experiment="EXP-884-SUFFIX-FRAGMENT",
    section="1. Corpus and provenance", lane="959")
print("recorded 1 claim")
