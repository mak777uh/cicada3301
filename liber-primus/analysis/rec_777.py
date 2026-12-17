"""record lanes 952-953: the front matter read, the mirror decode, and the project's first positive control."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A52 = ["analysis/lane_952_prefix_text.py", "analysis/lane_952_prefix_text.json"]
A53 = ["analysis/lane_953_prefix_transform.py", "analysis/lane_953_prefix_transform.json"]

E1 = L.record_experiment(
    "EXP-874-PREFIX-TEXT",
    "The master's 2 797-rune prefix was identified as the book's front matter by lane 951 but has never been read as text. What is in it, and can it be read?",
    "The prefix split off the master at the corpus offset and examined as text: IoC x29, doublet rate, monogram chi-square, the lag spectrum, a 400-rune sliding IoC profile, a straight transliteration by the 29-rune alphabet, and a 200-rune window map in which every window is scored by the certified unigram instrument both as transcribed and under the 29-rune mirror (v -> 28 - v), with the solved pages' English at -2.965 and uniform at -3.995 as the reference points",
    "The prefix is not one thing. Runes 0-200 under the mirror read 'A WARNING BELIEVE NOTHING FROM THIS BOOK EXCEPT WHAT YOU KNOW TO BE TRUE TEST THE KNOWLEDGE FIND YOUR TRUTH EXPERIENCE YOUR DEATH DO NOT EDIT OR CHANGE THIS BOOK OR THE MESSAGE CONTAINED WITHIN EITHER THE WORDS OR THEIR NUMBERS FOR ALL IS SACRED' and score -3.073, against -3.973 as transcribed. Runes 1600-2400 read as plain English in runes at -2.97 to -3.16 with IoC 1.6-2.0: the 'SOME WISDOM THE PRIMES ARE SACRED THE TOTIENT FUNCTION IS SACRED...' formula and a list of single words (SHADOWS, AETHERIOL, BUFFERS, CARNAL, OBSCURA, FORM, MOBIUS, ANALOGUOID, MOURNFUL, CABAL). Runes 1000-1600 have IoC 1.74-1.90 - English-like letter profusion - but score below uniform as transcribed and under the mirror. Runes 200-1000 and 2400-2797 read under neither, and the 180-rune suffix carries the strongest periodicity in the whole master (lag max 0.3214 against 0.0404 for the corpus).",
    "pass", A52 + A53, lane="952")

E2 = L.record_experiment(
    "EXP-875-PREFIX-SUBSTITUTION",
    "Runes 1000-1600 of the front matter have an IoC of 1.74-1.90 and no readable marginals. Is that a monoalphabetic substitution of English, and does a frequency-aligned reading produce text?",
    "The 600-rune stretch mapped by aligning its symbol-frequency order to the solved pages' English frequency order, then transliterated and scored with the certified unigram instrument alongside the identity and mirror readings",
    "The frequency-aligned reading scores -2.896, above the English reference of -2.965 - and that number is not evidence, because the mapping was chosen to maximise exactly that statistic. What can be read off it is the shape of the text it produces: fragments such as 'WASNT', 'PROCETTOR', 'REPMNEH' and long runs that repeat verbatim ('...THODARELIOARETHODLIOLNTIETSOTSDHTHIERE...' occurs three times), which is what a substitution with a systematic displacement or a word-order scramble looks like, not what a clean passage looks like. The stretch is therefore a live lead and not a result: it is monalphabetic-looking and it is not readable as it stands.",
    "inconclusive", A53, lane="953")

L.record_claim(
    "K-EXT-58",
    "The front matter's first 220 runes are a mirror substitution over the 29 runes and decode to the book's own warning text - 'A WARNING BELIEVE NOTHING FROM THIS BOOK EXCEPT WHAT YOU KNOW TO BE TRUE ... DO NOT EDIT OR CHANGE THIS BOOK' - at -3.073 against -2.965 for English and -3.995 for uniform, which is the first positive control this project has that its instruments can read a real plaintext out of a real ciphertext",
    detail="**What it settles.** The auditors asked for a positive control: evidence that this instrument, on this alphabet, can read something. The book supplies one in its own front matter, and it went unnoticed because the 2 797 runes before the corpus were carried as an unexplained remainder. Under the mirror v -> 28 - v, runes 0-200 read as the warning formula, at -3.073 over 200 runes, against -3.973 for the same stretch read straight. **Why the mirror is not a guess.** It was the best of sixty-one candidates - identity, reversal, complement, complement reversed, and all fifty-six non-zero shifts - scored by how much of the reading's bigram mass falls inside the author's own English bigram distribution taken from the front matter's plaintext section; the complement won at z +7.0 over a random-rune null and the shifts trailed at z +3.2 and below. **What it does not say.** Nothing about the corpus: the corpus is a uniform random walk with a repeat deficit and is unaffected by a symbol permutation, which is why atbash is already among the ledger's excluded shifts. **What it is worth.** A 200-rune known-plaintext passage in the author's own hand, a working decoder for the book's substitution pages, and the calibration point the instrument audit was missing.",
    epistemic="established", evidence=A53, experiment="EXP-874-PREFIX-TEXT",
    section="5. Key provenance and exclusion", lane="952")

L.record_claim(
    "K-EXT-59",
    "The 2 797-rune front matter is four different things, and the boundaries are measured: runes 0-200 a mirror substitution of English, 200-1000 unreadable under identity or mirror, 1000-1600 monoalphabetic-looking but unreadable (IoC 1.74-1.90), 1600-2400 plain English in runes, 2400-2797 unreadable again - with the 180-rune suffix carrying the master's strongest periodicity at lag max 0.3214 against the corpus's 0.0404",
    detail="**The map.** A 200-rune window map, every window scored as transcribed and under the mirror against English -2.965 and uniform -3.995: 0-200 ATBASH -3.073; 200-400 -4.174/-3.769; 400-600 -4.067/-3.817; 600-800 -3.586 mixed; 800-1000 -3.777; 1000-1200 -4.050 with IoC 1.894; 1200-1400 -4.174 with IoC 1.739; 1400-1600 -4.064 with IoC 1.899; 1600-1800 -3.157; 1800-2000 -2.972 with IoC 2.049; 2000-2200 -3.075; 2200-2400 -3.030; 2400-2600 -3.857 with IoC 1.036. **What the pattern says.** The high-IoC, low-score windows are the signature of a symbol permutation of English - letter profusion without English marginals - which is a substitution and not a pad; the plain windows are the author's own rune spelling; the 2400-2600 window at IoC 1.036 is the only stretch of the front matter that looks like the corpus's kind of construction. **What it changes for the queue.** There are 2 797 runes of book material here that no screen in this ledger has ever touched, most of it apparently in substitution ciphers rather than in the corpus's cipher, and the 180-rune suffix is periodic at a strength seen nowhere else - three separate, tractable objects where the ledger previously had one unexplained remainder.",
    epistemic="established", evidence=A52, experiment="EXP-874-PREFIX-TEXT",
    section="5. Key provenance and exclusion", lane="952")

L.record_claim(
    "K-EXT-60",
    "The front matter's stretch at runes 1000-1600 is an open lead, not a result: it has IoC 1.74-1.90 with symbol frequencies that do not line up with English, and a frequency-aligned reading yields repeated fragments ('...THODARELIOARETHODLIOLNTIETSOTSDHTHIERE...' three times) rather than prose - so it is monoalphabetic-looking and unread",
    detail="**What was tried.** The 600-rune stretch frequency-aligned to the solved pages' English profile, transliterated and scored. It reads -2.896, above English's -2.965, and that number must not be quoted as evidence: the mapping was chosen to maximise the unigram likelihood, so the score is optimised by construction. This is recorded as a limitation of the instrument, not a property of the text. **What the text itself shows.** Repeated verbatim runs and fragments like 'WASNT', 'PROCETTOR', 'REPMNEH', 'LIOARETHOD' - the shape of a systematic displacement or a word-order scramble. **What follows.** Two cheap next steps, in order: test whether the stretch is a *periodic* displacement (the repeating run has a spacing that a lag profile will name), and if it is not, treat it as a word-order scramble and score candidate readings with the word-anchored instrument of lane 934 rather than the unigram one, which cannot tell a substitution from a pad.",
    epistemic="open", evidence=A53, experiment="EXP-875-PREFIX-SUBSTITUTION",
    section="5. Key provenance and exclusion", lane="953")

print("recorded 2 experiments and 3 claims")
