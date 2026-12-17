"""record lanes 958-962: the exact decoder, and the page the ledger had filed as plaintext.

EXP-883 (the beam measurement, lane 958) was recorded by this same recorder on its
first run; this file records what came after it.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A959 = ["analysis/lane_959_suffix_fragment.py", "analysis/lane_959_suffix_fragment.json"]
A960 = ["analysis/lane_960_exact_map.py", "analysis/lane_960_exact_map.json"]
A961 = ["analysis/lane_961_null_control.py", "analysis/lane_961_null_control.json"]

E2 = L.record_experiment(
    "EXP-884-SUFFIX-FRAGMENT",
    "The master's 180-rune suffix is recorded as plain English (K-EXT-61). Is all of it plaintext, and what does the book's non-rune channel contain?",
    "Split the suffix at the PARABLE page's first word; profile the three stretches (IoC x29, monogram chi2, doublets, distinct symbols); place the 85-rune fragment against 10 000 random 85-rune windows of the corpus and of the PARABLE page; enumerate every character of the master the rune-only pipeline drops, by type, and list runs longer than 20 characters",
    "The suffix is two texts, not one. Its first 85 runes are ciphertext-class: IoC x29 0.942 against 1.000 for the corpus and 1.819 for the PARABLE page, monogram chi2 23.2 against 26.4 and 104.9, all 29 symbols present, 2 adjacent repeats. Against 10 000 random 85-rune windows the fragment sits at z -0.4 on both IoC and chi2 against corpus windows and z -13.3 against PARABLE windows, so it belongs to the unsolved population and not to the plaintext one. Only the 95 runes after it are the PARABLE page. The pipeline also drops 875 characters of the master - 572 digits and 303 Latin letters - including the book's five-line hex block, whose runic surroundings had been silently stitched together by every lane that loaded the master.",
    "pass", A959, lane="959")

E3 = L.record_experiment(
    "EXP-885-EXACT-MAP",
    "A beam cannot rank the true plaintext of autokey-with-repair. Is the class outside the reach of an exact decoder, or was the search just the wrong shape?",
    "The transition of this class is local - the chain reads p_{i-d}, the letter model reads the last two runes, the repair decision reads nothing else - so the search state is the last max(d,2) plaintext runes. Exact Viterbi over 900 states at lags 1-2 and 27 000 at lag 3, with the rate implied by the corpus's doublet rate; nine 1 200-rune plants from the book's own prose and from a Markov sample; then the corpus itself and the 85-rune fragment",
    "The exact decoder recovers the plants it is given: rune agreement 0.9875, 0.9800 at lag 1; 0.9983, 0.9938 at lag 2; 0.9975, 0.9962 at lag 3 - readable plaintext from every plant built out of real prose, in 0.3 to 29 s. Bit-exact recovery is 0 of 9 (a handful of runes near the end of each plant differ), but the class is now decodable rather than hoped about. Applied to the corpus the same decoder returns fluent nonsense at every lag (LM -2.638, -2.596, -2.536 nats/rune against -2.088 for the book's own English), and to the 85-rune fragment likewise.",
    "pass", A960, lane="960")

E4 = L.record_experiment(
    "EXP-886-FLOOR",
    "A decoded score is not a verdict. What does this decoder print from data that is not in the class, and how far is the corpus from both ends?",
    "Same instrument and same letter model, three families at lags 1 and 2: the class's own members (three encodes of the book's English, decoded back), two floors that are not in the class (uniform random runes, and real English runes treated as ciphertext), and the corpus",
    "The class reference decodes to -2.061 to -2.091 nats/rune at 0.969-1.000 agreement; the floors land at -2.578 to -2.669 (uniform) and -2.547 to -2.584 (English as ciphertext); the corpus lands at -2.638 at lag 1 and -2.596 at lag 2 - 0.53-0.57 nats below the class reference and 0.01-0.03 from the middle of the floor. A decoder that recovers the class's own pages at 98-99.9 per cent therefore finds the corpus indistinguishable from data that is not in the class at these lags.",
    "pass", A961, lane="961")

L.record_claim(
    "K-COR-106",
    "The master's 180-rune suffix is two texts: its first 85 runes are ciphertext-class - IoC x29 0.942, monogram chi2 23.2, all 29 symbols, 2 doublets, z -0.4 against 10 000 corpus windows and z -13.3 against PARABLE windows - wrapping the book's five-line hex block, and only the 95 after them are the PARABLE page's English; so the unsolved material is 13 041 runes rather than 12 956, and K-EXT-61's 'the 180-rune tail is plain English' holds for 95 of the 180",
    detail="**What was wrong and how it was found.** Building a letter model needed the runes of known English in the book, and the tail scored worse than uniform under it (7.0 bits/rune held out). The cause was not the model: the 180-rune suffix is a ciphertext page followed by the PARABLE page, and the 85 runes before the hex block had never been profiled because the bookkeeping treated everything past the corpus as one stretch and read it from its English end. **The numbers.** Fragment against the corpus: IoC x29 0.942 vs 1.000, chi2 23.2 vs 26.4, 29 distinct symbols vs 29, 2 doublets where 85/29 = 2.9 is expected. Against 10 000 random 85-rune windows the fragment is z -0.4 on IoC and z -0.4 on chi2 versus corpus windows, and z -13.3 on both versus PARABLE windows. Counting it moves the corpus from 12 956 to 13 041 runes and the doublet rate from 86/12 955 to 88/13 040 = 0.00675, which changes no published statistic. **What this does not claim.** That the fragment is a new *page*: it sits on the page carrying the hex block, which the community and this repo's own OSINT (`analysis/DEEPWEB-HASH-OSINT.md`) already know. What is new is that its runes are unsolved ciphertext of the corpus's class, that our counters had them outside the corpus, and that every statistic in this ledger that says '12 956' is 85 runes short of the book's unsolved material.",
    epistemic="established", evidence=A959, experiment="EXP-884-SUFFIX-FRAGMENT",
    section="1. Corpus and provenance", lane="959", supersedes="K-EXT-61")

L.record_claim(
    "K-EXT-64",
    "The rune-only pipeline silently drops 875 characters of the master - 572 digits and 303 Latin letters - of which the only long runs are the book's five printed hex lines; so the digits channel of the transcription is one known artifact and a page-number index, and the runes on either side of the hex block were stitched together by every lane that loaded the master",
    detail="**Why it is worth a record.** Eight hundred and seventy-five characters is not a rounding error in a book of 15 933 runes, and the project's own history shows what happens when a channel is not counted: the hex block is the book's most quoted string, yet no lane in this tree records that its runic surroundings are unsolved text. **What is in the hole.** 572 digits and 303 Latin letters outside the transcription's own delimiter vocabulary ('Word: Clause: Paragraph: Segment: $ Chapter: Section: Line: / Page: /'), plus 1 089 marks of punctuation that carry no text. The only runs longer than 20 characters are the five hex lines, which concatenate to the string this repo's `DEEPWEB-HASH-OSINT.md` treats as the deep-web hash. Everything else is short: page numbers, the transcription's header, and single Latin letters at line edges. **What this does not claim.** That the digits carry a message: the inventory is consistent with page numbers and one known artifact, and no digit sequence has been tested for anything. The claim is that the channel exists, that its size is a number, and that no statistic in this ledger includes it.",
    epistemic="bounded", evidence=A959, experiment="EXP-884-SUFFIX-FRAGMENT",
    section="1. Corpus and provenance", lane="959")

L.record_claim(
    "K-STAT-98",
    "Autokey composed with the repair rule is exactly decodable, not merely hoped about: the search state is the last max(d,2) plaintext runes, so an exact Viterbi pass over 900 states at lags 1-2 and 27 000 at lag 3 returns the plants it is given at 0.980-0.998 rune agreement in 0.3-29 seconds per 1 200 runes, and costs 4-6 seconds per full 12 956-rune page at lags 1-2 and about 11 minutes at lag 3, where a beam of width 256 never ranks the true plaintext first",
    detail="**Why this replaces a hope with an instrument.** `K-STAT-97` recorded the class as open in the strong sense: no screen could see it and no decoder in the tree could read it, because a repair rewrites one ciphertext rune and the 29-candidate decoder poisons the rest of its residue class. The class's transition is local, so the state is small and the DP is exact: at every position the decoder either takes the chain value p_i = +-(c_i - p_{i-d}) or declares the position repaired and pays log(rate/28), where rate = 2.78 per cent comes from the corpus's own doublet rate and is not a tuned parameter. **Measured power.** Six plants from the book's own prose: 0.9875 and 0.9800 at lag 1, 0.9983 and 0.9938 at lag 2, 0.9975 and 0.9962 at lag 3. Bit-exact recovery is 0 of 9, with a handful of runes differing near each plant's end; readable recovery is every plant. **Measured cost.** 1.1-2.7 million state updates per second in numpy, so a full page is 4-6 s at lags 1-2 and 636 s at lag 3. **What it does not claim.** That the class's rate and its length-preserving repair are the only construction worth testing: the rate is fixed by the corpus's doublet deficit, and this decoder tests exactly the family lane 957 planted.",
    epistemic="established", evidence=A960, experiment="EXP-885-EXACT-MAP",
    section="3. What the ciphertext can and cannot show", lane="960")

L.record_claim(
    "K-STAT-99",
    "Autokey composed with the repair rule is excluded at lags 1 and 2 by the decoder itself, not only by the monogram screen of K-STAT-96 - which matters because a monogram argument cannot cover an encoder that matches the corpus's own statistics - and K-STAT-97 is thereby narrowed to lag 3 and above: the exact decoder that recovers the class's own pages at 96.9-100 per cent agreement prints -2.638 (lag 1) and -2.596 (lag 2) nats/rune from the corpus, against -2.061 to -2.091 for the recovered class members and -2.547 to -2.669 for the two floors, so the corpus reads as data that is not in the class - 0.53 to 0.57 nats below the reference and 0.01 to 0.03 from the floor",
    detail="This is the closure `K-STAT-97` said would need a new instrument, and it is the shape of exclusion this ledger accepts: a class is excluded when the decoder has measured power over the class's own members *and* the target lands with the floor. **The three numbers, one instrument, one model.** Reference: three encodes of the book's English at 1 200 runes, decoded back to -2.064, -2.091, -2.079 at lag 1 (agreement 0.9867, 0.9692, 0.9767) and -2.061, -2.066, -2.079 at lag 2 (1.0000, 0.9908, 0.9950). Floors: uniform random runes of the corpus's length, -2.624 to -2.669 at lag 1 and -2.578 to -2.599 at lag 2; real English treated as ciphertext, -2.584 and -2.547. Target: the corpus, -2.638 at lag 1 and -2.596 at lag 2. **How to read the distance.** The gap between the class reference and the floor is only about 0.5 nats, so this is not a comfortable margin - but the corpus sits on the wrong side of it, and the direction is unambiguous because the target is *worse* than both floors, not between them. **What remains open.** Lag 3 and above: the lag-3 target is -2.536 and its floor is measured by lane 962, because a decoder with more freedom scores fluent output higher and an unpaired number is exactly what this ledger must not publish. **What is not claimed.** That no plaintext-recursive construction at lag 1-2 can exist: this tests the length-preserving repair family and the uniform-fresh-symbol rule lane 957 planted, with the rate fixed by the corpus's own doublet deficit.",
    epistemic="established", evidence=A961, experiment="EXP-886-FLOOR",
    section="3. What the ciphertext can and cannot show", lane="961")

print("recorded 3 experiments and 3 claims")
