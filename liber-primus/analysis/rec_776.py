"""record lane 951: the archive's complete set is 75 pages, 17 were never read, and they are the master's prefix."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_951_complete_set.py", "analysis/lane_951_complete_set.json"]

E = L.record_experiment(
    "EXP-873-COMPLETE-SET",
    "Every lane so far read the 58 pages of 2014onion7, and K-EXT-52 parsed the JPEG headers of a 75-file 'complete' set without ever looking at what is printed on its other pages. Do those 17 unread pages carry anything, and what does that make the master's 2 797-rune prefix?",
    "The 17 pages 00-16 of 'liber primus images full' read with the lane-947/948 instrument (rune boxes by height and width, 29 prototypes bootstrapped from the pages whose rune count matches the transcription, per-glyph IoU against the best prototype); each page's text at IoU 0.75 or better searched against the full 15 933-rune master, whose corpus offset was located at 2 797 in the same run",
    "Four of the 17 pages carry text. Page 05 reads 'SOME WISDOM THE PRIMES ARE SACRED THE TOTIENT FUNCTION IS SACRED ALL THINGS SHOULD BE ENCRYPTED KNOW THIS' - English written in runes - and is found in the master at offset 699, 81 of 81 read runes. Page 14, mean confidence 0.802, reads as non-English and is found at 2446, 169 of 170 runes. Page 15, 0.831, at 2615. Page 16 reads 'A THING ... NO THING ON OTHERS KNOW THIS' and is found at 2772, 25 of 26. All four offsets are inside the 2 797-rune prefix that K-COR-96 reported as not solved-page text and left unidentified, and the identity full/17.jpg == onion7/0.jpg (identical byte size) fixes the 58 known pages as pages 17-74 of the set.",
    "pass", A, lane="951")

L.record_claim(
    "K-EXT-57",
    "The master's 2 797-rune prefix is the book's front matter, and it was carried by 17 pages of the archive's 75-page complete set that no lane had read: page 05 is plain English written in runes ('SOME WISDOM THE PRIMES ARE SACRED...', 81 of 81 runes at master offset 699), page 16 is the same kind of matter at 2772, and page 14 is *not* English and is still found at 2446 - so the book contains a 2 797-rune stretch, part plaintext and part enciphered, that this project has never treated as text",
    detail="**What was wrong before.** `K-COR-96` established that the 2 977 runes flanking the corpus are not solved-page text, and every record since has carried them as an unexplained remainder. They were not unexplained: they were never read, because the project had only ever looked at the 58 pages of one drop, and the archive's 'complete' set has 75. **The identification.** `liber primus images full/17.jpg` is byte-identical in size to `2014onion7/0.jpg` and the sizes agree page for page, so the known 58 pages are pages 17-74 and 17 pages were never read. Read with the lane-948 reader, page 05 gives 'SOME WISDOM THE PRIMES ARE SACRED THE TOTIENT FUNCTION IS SACRED ALL THINGS SHOULD BE ENCRYPTED KNOW THIS' - the book's own known-plaintext formula, set in runes - and lands at master offset 699 with 81 of 81 readable runes; page 16 lands at 2772; page 14, which reads as non-English at 0.802 mean confidence, lands at 2446 with 169 of 170. **What it means.** The prefix is front matter that mixes plaintext and ciphertext. Two consequences: the author's own rune spelling of English is now available as a lexicon in his own hand (a resource the scorer never had), and there is a 2 797-rune enciphered stretch outside the corpus that no screen in this ledger has ever been pointed at. **What it does not mean.** No key. The pages identified here are not the unsolved corpus and cannot decrypt it; what they change is what 'the book' means for measurement, and they add a second, smaller ciphertext to test instruments on.",
    epistemic="established", evidence=A, experiment="EXP-873-COMPLETE-SET",
    section="5. Key provenance and exclusion", lane="951")

print("recorded 1 experiment and 1 claim")
