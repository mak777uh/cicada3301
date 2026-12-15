# ELIMINATED — what we tried and what happened

Generated from `analysis/map-ledger.jsonl` by `analysis/build_positive.py`; do not edit by hand.
One line per negative or failed experiment: the question it asked, and the first sentence of the answer.
This is the file that stops us re-running the same idea in six months.

- **EXP-206-FLAG-DECODE** — Are the 70 screening flags of the tex vdelete-era sweep plaintexts?
  → 70 flags decoded: readability max -6.188, median -6.333; controls max -6.264, median -6.417; English ~-2.2
- **EXP-209-WORD-STATS** — Do the word-level instruments move once the tokenisation and the alphabet are repaired?
  → word validity 0.8% of tokens longer than 2 runes (null band 0.5-1.4%) and first/interior IoC 0.998 (band
0.995-1.005) are unchanged, so K-STAT-10 and K-STAT-06 stand
- **EXP-211-PHP-SWEEP** — Does PHP's actual mt_rand stream, under the three standard reductions and both eras, produce a readable key?
  → all six lanes completed with zero flags and the best score in the -4.78..-4.80 band, which is the wrong-key
level of this instrument
- **EXP-213-PAGE-UNIFORMITY** — Is any single page of LP2 internally inconsistent with the construction the rest uses?
  → worst |z| = 2.13 over 55 pages, while the largest of 55 standard normals sits near 2.83, so nothing exceeds
chance
- **EXP-213-REPEATS** — Are there repeated substrings long enough to betray a reused key, a duplicated passage or a Kasiski-style
period?
  → longest repeat is 6 runes, and the null produces 5 or 6; doubled 8-grams are 0, the null's 0
- **EXP-214-T7-VERDICT** — Does T7 (the clustering of long inter-doublet gaps) survive every admissible null?
  → against the uniform null ac1 = 0.3800 at z = +3.6 and rho1 = 0.267 at z = +2.6, which is where the quoted p =
0.0010 comes from
- **EXP-215-ARITHMETIC** — Is the unsolved block enciphered with a number-theoretic keystream, the family the book itself demonstrates on
AN END?
  → the prefilter keeps 4 of 16: n, n^3, index*prime (IoC x 29 = 1.0023, z = +4.1) and phi(n) (1.0024, z = +4.2).
The other twelve cannot produce a flat ciphertext at all -- the primes themselves read 1.0359 (z = +63), pi(n)
1.0088, sigma(n) 1.0055, n^2 1.9656, prime gaps 3.0282, tau(n) 4.4314, n! 28.8748
- **EXP-216-INTERRUPTERS** — Does the book's own interrupter mechanism rescue the arithmetic streams?
  → no page moves: the best single page reads -6.877 (n, shift-down, page 32) against a median of -7.51 across all
pages, and readable is about -4.24
- **EXP-217-SHARED-KEY** — Does the keystream restart on every page, as it does on AN END?
  → observed 1.15658 against a uniform null of 1.15632 +- 0.00127, i.e
- **EXP-218-BEAM** — Point the rig's own interrupter beam at the arithmetic streams, so the family is closed by search instead of
by a greedy pass
  → best combination -6.768 (n^3, shift-down, page 50), nothing above -5.5, readable being -4.24
- **EXP-219-HASH** — Is the keystream a hash expansion of a short book-grounded secret?
  → best screened score -7.002 while the noise level is -7.4 with sd about 0.1, i.e
- **EXP-220-ABA** — Were the missing doublets neutralised by inserting a symbol between them?
  → 441 ABA pictures against 446.7 expected, z -0.25
- **EXP-222-CHAIN** — Is the block a chain/differential cipher, where the first difference is the plaintext?
  → first difference IoC x 29 = 1.0266 (a language needs ~1.7), score -7.463 = noise; the model also requires
freq(rune F) = 0.0067 in the plaintext against 0.022 for English, i.e
- **EXP-223-BOUNDARY** — Is the no-repeat rule lexical, i.e. does it apply inside words only?
  → within-word 64 of 10 179 (z -15.59, lexical model demands 0), across-boundary 22 of 2 722 (z -7.55, lexical
model demands 93.9)
- **EXP-224-SCHEDULE** — Are the surviving doublets at a periodic position, i.e. is the filter a schedule rather than a coin?
  → no period: m=5 gives counts 18/20/22/15/11 (p=0.378), and the largest chi2 in the sweep is m=11 at p=0.033
uncorrected over 11 tests
- **EXP-225-SYMBOLS** — Does the filter exempt some runes, which would put the survivors on a few symbols?
  → uniform: largest count 7 (rune ᚫ) against a null of 7.0 +- 1.1 (p=0.635), runes with zero survivors 1 against
1.4 +- 1.1 (p=0.801), chi-square 26.6 against 28.1 +- 7.5 (p=0.540)
- **EXP-226-ARITH** — Do the arithmetic keystreams of lane 214 decode under the skip mechanism, where the rigid decoder was blind?
  → best -7.124 (tau(n), sign -1) against a null of -7.281 mean and -7.165 as the max of 12 draws
- **EXP-226-HASH** — Do the book-grounded hash streams of lane 218 decode under the skip mechanism?
  → 1065 decodes, best -7.080 and second -7.090 (a tight cluster, the signature of a noise maximum); null mean
-7.318 +- 0.075 with a max of -7.193 over 30 draws, so the expected maximum of 1065 draws is about -7.063 --
the observed best is at chance, and readable is -4.24
- **EXP-226-HASH-ALL** — Do all three hash expansions decode under the skip mechanism, judged against a null matched to the family?
  → chain -7.080 vs an expected noise maximum of -6.998 (family p = 1.0); counter -6.981 vs -7.013 (p = 0.019,
about 0.06 after correcting for three families and two signs, and 1.4 units short of the -5.5 candidate bar);
digest29 -7.032 vs -7.004 (p = 0.38)
- **EXP-228-DECODE** — Is the page-16 magic square, reduced mod 29, the Hill key of the enciphered block?
  → best square decode -7.4718 (M^T, phase 1) against a null of -7.4955 +- 0.0159, max -7.4590
- **EXP-228B-DOUBLETS** — Can any fixed block-linear map produce the ciphertext's 86 doublets, i.e. is Hill excluded without searching
keys?
  → mean 445.5, sd 28.2, min 367, max 515 over the 200 keys; the page-16 matrix itself gives 454
- **EXP-230-PRIMES** — Does the sacred-prime theme buy anything left in the ciphertext: at page scale, as a prime-indexed self-key,
or as a positional schedule?
  → page rune counts prime 14 of 55 against 10.2 expected (z = +1.20); page total valuations prime 5 of 55 against
5.9 (z = -0.41), with 695 of 1 000 shuffles at or above the observed 5
- **EXP-236-CORRECTED** — Do the three bytes the code pages supply unlock the payload as a keystream?
  → corrected -6.732 / canonical -6.744 (difference +0.012, same page, sign and atbash); period-256 -7.242 /
-7.232
- **EXP-238-PROVENANCE** — Is the 256-byte payload one of the 2048-bit objects the operators published, or any repeated artifact in the
tree?
  → 3, 1 and 1 bytes of 256 agree with the rsahex objects (chance); 2048 bits with the top bit set but an even low
byte, so no modulus; the only in-tree hit is analysis/round18/L5-payload/payload_resolved.bin, byte-identical
- **EXP-241-INDEX** — Can a doublet be addressed on the page masters, i.e. does the PDF index map to the community page labels?
  → the doublet addressing works fine inside the transcription (149 in the raw markdown over 15 570 runes, 18 of
them on the 57.jpg section), but the page identity does not: PDF 67 is confirmed as community 66.jpg, while
PDF 58 is a short-line page with a decorative initial and PDF 34 is a plain 12-line rune page with no numeral
grid
- **EXP-242-GLYPH** — Can the printed glyphs be counted automatically on the masters, so the +360-rune prediction of K-OPEN-14 can
be tested?
  → raw component counts 234 / 214 / 243 against truths 160 / 208 / 144; after the merge pass 152 / 158 / 133,
with printed rows coming back at 11-14 glyphs where 16 are printed because digit and rune are merged across
the cell boundary
- **EXP-244-FINGERPRINT** — Can the page index be built from line geometry alone, without the community images?
  → no: the prose pages are justified to a fixed measure, so every full line measures 665-695 px and the vectors
differ only in their last entry
- **EXP-246-LINES** — With the page index settled, can the transcription be audited against the masters line by line, and does the
corpus's '%' segmentation correspond to printed pages?
  → neither detector calibrates
- **EXP-247-GLYPH300** — Does the glyph counter calibrate at the archive's native 300 dpi, where EXP-242-GLYPH failed on 200 dpi
renders?
  → no
- **EXP-250-GLYPHREAD** — Can a page be read glyph by glyph from the masters, without OCR and without the transcription?
  → the inventory itself is plausible - 27 clusters, sizes 20 down to 1, 276 components against 270 transcribed
runes - but the reading is not yet a transcription: multi-stroke runes split into several components, and
narrow full-height strokes (the stems of ᛁ) pass the small-width test that was meant for word markers, so the
page yields 18 'markers' where the masters print 57
- **EXP-256-PERIOD** — Is there a period of 256 (or a multiple) in the enciphered rune stream, as the payload-as-key reading of
K-OPEN-15 requires?
  → no period anywhere
- **EXP-264-PRIMESTREAM-LP2** — Do the unsolved LP2 pages use the AN END keystream c = p + (q_i-1) mod 29 from any start?
  → No page reaches an English score
- **EXP-266-PRIME-FAMILY** — Does any prime sub-sequence drive LP2, beyond the consecutive primes?
  → No hit
- **EXP-267-ARITH-STREAMS** — Is LP2 enciphered with a keyless arithmetic stream other than the primes?
  → No page reaches English
- **EXP-268-PAYLOADROT** — Is the 256-byte payload the repeating key of LP2, at some rotation?
  → The control recovers rotation 137 exactly (score -2.743, sign -1)
- **EXP-269-KEYLESS-CONST** — Does LP2 fall to a keyless transform of its own ciphertext, or to a constant-digit stream?
  → No keyless transform and no constant stream gives English
- **EXP-270-ANEND-FILTER** — Does the AN END encipherment avoid adjacent repeated runes, i.e. is there a redraw (F-skip) filter?
  → The plaintext has two adjacent doublets (E at positions 14 and 23, from DEEP and THERE EXISTS) and the key
stream steps normally there (13 -> 17 and 24 -> 1, ordinary steps of the prime-residue sequence, no redraw).
The ciphertext has adjacent doublets of its own (W W at 16, D D at 25)
- **EXP-271-DOTS** — Do the isolated dots on the AN END page index runes of the text, i.e. is there a second channel next to the
cipher?
  → Exactly five dots, all 69 x 70 px at fill 0.74, at normalized positions x = 0.364, 0.384, 0.460, 0.587, 0.668
and y = 0.680, 0.699, 0.746, 0.752, 0.763
- **EXP-272-ESCAPE-LP2** — Do the unsolved LP2 pages use the complete AN END generator, that is with the F-escape rule?
  → No page is English
- **EXP-274-ESCAPE-SWEEP** — Do the unsolved LP2 pages use the complete AN END generator, with the F-escape rule, from any start in the
prime stream?
  → Control: the planted page comes back at -2.7438 against its own -2.7406, i.e
- **EXP-275-ESCAPE-FINGERPRINT** — Does any unsolved page carry the F-escape rule, judged from the ciphertext alone with no key?
  → The unsolved corpus holds 9354 runes with 332 F (3.55 %) while the other runes average 3.44 %: no elevation.
The escape model predicts 548 F, so the observed count is far below it (p ~ 1 against the model, p = 0.30
against the flat 1/29)
- **EXP-276-MAGICSQUARE** — Can the page-16 magic square be read as text?
  → Both grids are real: the 3301 square has all ten lines at 3301, and the corpus also carries a second 5x5 whose
ten lines are all 1033, which the map did not record
- **EXP-280-BOOKKEYS** — Is the pad for the unsolved pages one of the book's own short objects: the AN END hash, or either 5x5 grid?
  → The control returns rotation 37 at -2.7406, identical to the planted text's own score
- **EXP-284-GRIDMIRROR** — Do the two 5x5 grids read as text, alone or through the digit reversal that ties 1033 to 3301?
  → Both grids are exact: page 5's ten lines sum to 1033 and page 16's to 3301
- **EXP-287-KEYWORD-SWEEP** — Is the key of the unsolved pages one of the book's own words?
  → No hit: the best of 552 combinations is -4.66, against -2.74 for a genuine decode and -3.10 for the calibrated
candidate threshold from EXP-290
- **EXP-288-KEY-RECOVERY** — Can the standard independent-column attack recover a key from these pages?
  → No, and the control is what settles it: on the koan page, whose key is known, the column estimate returns
length 19 at -3.93 instead of the true length 13 at -2.75, because the escapes scramble the columns
- **EXP-289-KEY-SEARCH-CLIMB** — Does a key search scored by an escape-aware decoder beat the column attack?
  → Partly
- **EXP-293-CERT-LEXICON** — Can a decode be certified by how much of it falls inside words of the book's own English?
  → Not as built: two-letter words let noise inflate
- **EXP-294-CERT-NGRAM** — Can a decode be certified by a character n-gram model of the book's English?
  → No: the margin collapses
- **EXP-296-AUTOKEY** — Is the unsolved text autokeyed from its own plaintext, at a fixed lag, rather than keyed by a word?
  → The control is exact - all three lags recover the koan rune for rune at -2.6544 - and nothing in the corpus
follows it: the best page of sixty is page 14 at -4.575, which is a page whose cipher is known and is not
autokey, and no page clears -3.5
- **EXP-300-REPAIR-SEARCH** — Does any page give up a repeating Vigenere key once the decoder is allowed to repair?
  → No page produces a decode
- **EXP-302-TWO-DRAWS** — Does a re-draw that consumes an extra step of a fixed keystream - the case the map says was never scanned -
decrypt any page?
  → The model is exact and it finds nothing new
- **EXP-303-DRAW-MODELS** — How many draws does a repair eat, and does any of those models decrypt a page with the book's own streams?
  → The controls are diagonal, so each model is recoverable by its own decoder: encoded with one extra draw,
decoded with one 0.976 overlap; encoded with two, decoded with two 0.965; three and three 0.953; zero and zero
0.765
- **EXP-307-STAGED** — Does staging help - ordinary key search first, repair likelihood second?
  → No: stage 1 recovers 0.056 of the plaintext and 0 of 13 slots, and stage 2 moves it to 0.059, which is
nothing
- **EXP-308-PREFIX-EM** — Can the phase be taken from the clean prefix before the first repair, and then carried through the page by
expectation-maximisation?
  → Not far enough
- **EXP-309-EM** — Does expectation-maximisation over the repair model beat best-path search?
  → No: overlap 0.151 on the 93-rune simulation and 0.066 on the 1 096-rune one, against a true-key likelihood of
-2.8416 and -3.0089 while the best found keys score -3.70 and -4.05
- **EXP-310-EM-INIT** — Does EM work if it starts from the column estimate instead of from noise?
  → No, and the starting point is not good either: the column estimate recovers 2 of 13 slots on the 93-rune
simulation and 0 of 13 on the long one - because a repair shifts the phase of every later position by one
slot, so the columns are not columns
- **EXP-311-COLUMN-REPAIR** — Does the estimator that works on unrepaired pages, followed by a repair-aware decode, decrypt anything - the
combination nobody ran?
  → No
- **EXP-312-EM-EXACT** — Does a correct log-sum-exp EM, with true posteriors, search the repair model?
  → No: overlap 0.022 to 0.108 on the short simulation and 0.047 to 0.060 on the long one, and key slots right
does not rise
- **EXP-313-CLOCK-TWO-DRAWS** — Do the clock-family keystreams of the eight authenticated timestamps decrypt a page once the decoder allows
the repair to cost a stream step - the case K-OPEN-18 says was never run?
  → The control holds - 223 runes recovered at 0.982 overlap, -2.8529 - so the pipeline works, and the corpus
gives nothing: of 24 family-and-seed combinations the best is drand48 at the message.txt timestamp on page 65
at -2.7163, and no combination produces a single adjacent pair of dictionary words
- **EXP-314-MERGE-MODEL** — Does the other reading of the repeat deficit - a merged doubled glyph, which costs the stream a step and loses
the plaintext there - decrypt any page with the book's own streams?
  → The corpus gives nothing new: of four stream-and-sign combinations the only page with adjacent dictionary
words is page 72, the already-solved AN END page, at -3.2598
- **EXP-316-WINDOW-PIECEWISE** — Does a repair-tolerant screen give the window sweep real power, and does that sweep find anything?
  → The screen has power: on its own ciphertext it ranks the true seed 161st of 10 001 with a gap of -1.71 to the
top, inside the 300 kept, and the dynamic program then recovers that page at 0.901 overlap
- **EXP-317-GLYPH-WIDTHS** — Can the rune count be read out of the page masters as a width distribution - a doubled glyph being a blob
about twice as wide as its neighbours - and so settle the merge question without a classifier?
  → The segmentation does not calibrate, and the numbers say why
- **EXP-318-FOUR-KEYS** — Is any page a repeating four-rune key under the repair model - a space enumeration can cover completely, where
local search cannot?
  → The control is perfect and the corpus is empty
- **EXP-319-FIVEKEYS** — Does any five-rune repeating key decode any unsolved page of the book?
  → No key decodes any page
- **EXP-320-SHORT-KEYS** — Are keys of one, two or three runes the answer, under the repair model - the lengths the map had never tried
and could try completely?
  → Empty, with power demonstrated at every length: the true key comes back at rank 1, 2 and 1 of 29, 841 and 24
389, returning 0.948, 0.937 and 0.968 of the plaintext
- **EXP-321-FIRST-LINE-KEY** — Is the short first line that opens every unsolved page the key for that page?
  → No
- **EXP-322-SELFPAD** — Is the pad for an unsolved page a slice of the book's own rune stream - the running-key reading where the key
is the text itself, taken from some offset?
  → Nothing, on all four readings and all fifty-eight pages
- **EXP-323-IMAGE-PAD** — Is the pad the bytes of the page images themselves - the one source in the artifacts whose monogram is flat by
construction?
  → Nothing
- **EXP-325-DIFFSPEC** — Is the keystream periodic with any period from 2 to 300, given that a periodogram of the full difference
distribution is more sensitive than the equality rate the earlier spectrum used?
  → The spectrum is flat where a periodic key would be unmistakable
- **EXP-328-CRIB-REPRO** — Does the stated Vigenere convention actually reproduce the book's own Vigenere pages rune for rune, as
K-COR-46 asserts?
  → Nothing reproduces either page, and the corpus's own printed pair fails like the rest
- **EXP-344-WEDGE** — What does a GPU lane that has silently died do to the sweep's own bookkeeping, and how is a real candidate
told apart from it?
  → The dying lane did not stop: it wrote one more chunk whose scores are all zero
- **EXP-346-NONPROSE** — Does the rune-bigram scorer recover a known key when the plaintext is not prose - a number list, a digit
stream, a coordinate table - and if not, which registers is it blind to?
  → It has power on prose and on one digit stream only, and none at all on the rest
- **EXP-347-REGISTER** — Can the blind spot measured in EXP-346-NONPROSE be repaired by scoring a candidate on a register metric -
entropy or alphabet size - instead of on the English bigram model?
  → Post-hoc metrics do not repair it, and the reason is visible in the numbers
- **EXP-366-FPOSITIONS** — Do F runes mark word starts in the unsolved body, as the solved pages' interrupters hint, and would that be a
usable crib?
  → F is not special
- **EXP-368-FRATE** — Does the body use the same bare-F rule? If it does, its F rate must sit above the flat term the arithmetic
alone produces.
  → The body does not use it
- **EXP-378-PAYLOADPAD** — Is the 256-byte payload the body's keystream, under the drifting mechanism that the rigid test has no power
over?
  → No
- **EXP-380-SHARDS** — Is the screen bound by cores or by memory bandwidth? If cores, more shards buy wall-clock.
  → Memory bandwidth, not cores
- **EXP-381-RESTART** — Does the keystream restart at a word or a line boundary? EXP-217 asked this of pages only.
  → No restart at either unit
- **EXP-384-PHRASEKEYS** — Are the book's own phrases the repeating key? Every key the book states is a phrase of the book.
  → The family is excluded
- **EXP-392-RESYNC** — Does the phrase family survive a decoder that may place an interrupter at any transcribed F rune?
  → The family stays excluded
- **EXP-397-CORPORAKEYS** — Is the key a phrase out of somebody else's book - the rune poem, the Mabinogion, Emerson, the KJV?
  → Excluded
- **EXP-398-INTPOS** — Do the interrupters stand at word starts, and could that give a drift correction without a key?
  → No
- **EXP-410-WORDPAIRS** — Is the key two or three of the book's own thematic words joined, which no earlier family covered?
  → Excluded, and the null comes out ahead
- **EXP-415-CRIBS** — Does any stretch of book-style English stand anywhere in the unsolved blocks, and does deriving the key from
it instead of searching find it?
  → The instrument works and the cribs are not there
- **EXP-416-SELFCRIBS** — If the book quotes itself, does any sentence of its known plaintext stand inside an unsolved block, and can
the key be read straight off it?
  → Nothing survives
- **EXP-427-WINDOWPOWER** — Does reading more windows widen the gap between a real key and the space's noise, i.e. should the sweep screen
more of each page?
  → No trend, and one clean exception
- **EXP-428-MINAGG** — If the space's maximum is set by keys that fit part of a window (K-INST-55), does scoring a key by its worst
window suppress the noise faster than the signal?
  → It does not
- **EXP-431-WORDKEYS** — Is a dictionary word of five to thirteen runes the repeating key of any block - with the screen that tolerates
the body's faults, which the earlier exclusions did not?
  → No word comes close, and the control shows the screen would have seen one
- **EXP-433-CONSENSUS** — Does an instrument that fails differently from the pool's own screen - eight windows, constrained phase paths,
and the lexicon - find a weak candidate the pool's mean-quadgram ranking underrated?
  → The four agree - and the agreement is worth nothing
- **EXP-435-CAMPAIGN** — What does the running full-space sweep of the unsolved blocks say so far, page by page?
  → Eleven blocks finished, every one negative
- **EXP-436-JOINS** — Two- and three-word joins of the puzzle's vocabulary were excluded with a fixed-phase scorer; do they stand
any better on the screen that tolerates the body's phase drift?
  → Nothing rises
- **EXP-437-CLIMB** — Can a thousand-restart coordinate ascent on the modern screen reproduce the exhaustive sweep at six runes, and
does it then reach key lengths the exhaustive space cannot?
  → Exact at six and unusable above it
- **EXP-440-WINDOWLEN** — The short blocks have a higher noise floor because they fill only three of four windows (K-INST-63); does
reading the same page in more, shorter windows tighten their bar?
  → The setting in use wins on every page
- **EXP-441-W8CLIMB** — Do eight windows - the screen bought to survive dropped runes - change any block's verdict, and does any page
show the signature of a deletion-faulted key?
  → No page changes, and none shows the signature
- **EXP-442-LEN5-CORPUS** — Does any unsolved block carry a five-rune repeating key, exhaustively?
  → Fifty-six blocks, all negative
- **EXP-445-UNIGRAM-LONGKEY** — Can a model with no context - a unigram model, which is separable and therefore gives the best key of any
length without a search - reach the periods the ladder cannot, and if not, why not?
  → No power
- **EXP-446-SHARED-KEY-EM** — The only route past a single block's ceiling is a key shared between blocks: fifty-six blocks hold 13 400
runes, so a shared key of length 20 has 672 runes per class - plenty. Is there one?
  → Powered at L=20, unpowered at L=40
- **EXP-447-SHARED-KEY-MID** — Lane 451 could not test a shared key of forty runes because its plant had 1 440 runes. Was that the plant's
fault or the search's - and if the test can be powered, is a long shared key there?
  → Powered to eighty and not to a hundred
- **EXP-448-ALIGNED-KEY** — Does the key restart at the top of every page? That is the design someone enciphering page by page would use,
it needs no phase search at all, and it pools all 12 086 runes instead of a block's 240 - which should support
a period of 250 rather than 80.
  → Powered and empty
- **EXP-449-BIGRAM-PHASE** — K-INST-69 stops at eighty runes because a block must pick one of L offsets from 240 runes, and the unigram
cannot decide it. Does a bigram model decide it? A block's offset is chosen for the whole block at once, and a
bigram reads 239 transitions rather than 240 isolated runes.
  → No movement
- **EXP-450-SMALL-OFFSET-KEY** — K-INST-70 assumes every page starts exactly at the key's first rune; K-INST-69 allows any offset but pays for
it with the phase. What about the compromise a page-by-page encipherer would actually produce - the key
restarts on every page, but up to four runes in?
  → Nothing
- **EXP-451-LINEAR-FILTER** — Is any unsolved block the output of a cipher whose key rune is a short linear function of its own preceding
ciphertext runes - cipher-block chaining, the classical running sum, or a first- or second-order variant?
Every screen in this map has assumed the keystream is independent of the text it encrypts.
  → Empty, and empty at the right height
- **EXP-452-MIXED-FEEDBACK** — Does any block chain from both its own ciphertext and its own plaintext - the one recurrence family that
neither the ciphertext-only filters (K-INST-73) nor the plaintext autokey (K-COR-51) cover?
  → Empty except for one page
- **EXP-453-PAGE65-NULL** — K-OPEN-23: does page 65's 0.49-unit edge over its five shuffles mean anything, or is shuffling simply the
wrong null for a maximum taken over 48 778 filters on 66 runes?
  → The edge is noise
- **EXP-454-SHORT-PAGE-STRUCTURE** — Two small effects were noticed while chasing page 65 and neither was ever put on the map: page 67's ciphertext
scores above its own shuffles, and page 65 stands out under the linear-filter search until a length-matched
null is used. Are the short pages - the ones K-OPEN-07 calls silent - structurally odd at their own length?
  → Nothing stands out
- **EXP-456-POOL-REGISTER** — K-INST-58 read the swept key pools with the lexicon and found nothing readable. K-OPEN-21's other half asks
whether a decode could be low-entropy rather than English - a number list, a code list, a table - which a
lexical screen would score as noise. Is such a decode sitting in a pool?
  → Empty
- **EXP-457-TRANSPOSITION-DETECTOR** — K-INST-77 rules out a decode that is a short list, but not one that keeps the whole alphabet: a decode that is
a transposition of English, with English's frequencies in the wrong order - which is exactly what a two-layer
construction (transpose, then encipher additively) would leave behind. Is there such a decode among the keys
the sweep has tried?
  → The instrument separates and the pools are empty
- **EXP-458-TRANSPOSITION-SEARCH** — K-INST-78 could only test a decode for English frequencies, and a transposition placed outside the additive
layer leaves a uniform histogram, so no decode carries that signature. Can a search over column orders find
such a layer instead of testing for one?
  → Powered and empty
- **EXP-460-ORDER4-CORPUS** — EXP-455 built the fourth-order filter instrument and ran one block. Does the corner stay empty over all fifty-
six?
  → Empty
- **EXP-461-ROUTE-TRANSPOSITIONS** — K-INST-79 excluded columnar transpositions of one width and named what it left: route transpositions - a rail
fence, a spiral through a rectangle, a reversal of blocks - which are fixed permutations rather than a family
of column orders and which the columnar enumeration never generates.
  → Powered and empty
- **EXP-462-PERIOD20-POWER** — Lane 465's family stops at period ten because a class of twenty runes is as short as a unigram can be trusted
with. Does the shortlist-and-refine design reach further, and how far?
  → Powered at one and not at the other, and more effort does not help
- **EXP-463-SEGMENT-IOC** — K-EX-45 ends with a request: a shortlist that ranks column orders without needing a good key, so that widths
six and seven with long periods become testable. Lane 463's invariance says the per-class index of coincidence
is the same for every order - but that statistic is a function of the *natural* segments of the ciphertext, so
perhaps it can detect a two-layer construction without any order at all.
  → The idea is right and the instrument is not sharp enough
- **EXP-464-TRANSPOSITION-345** — The full scan of lane 465 chose width seven on forty-nine of fifty-six blocks and width three to five on none
- the signature of a maximum taken where the family is largest, in the region K-EX-45 says the search is not
powered. Restricted to the widths where the plants do work, does the corpus still say nothing?
  → Nothing, and now with power behind it
- **EXP-468-PATH8-CORPUS** — The corpus negatives were all read with the sweep's four-window mean, which lane 472 shows is blind past about
eleven per cent of runes dropped. Read every block instead with the eight-window phase path - the one screen
that still recovers a planted key at twenty per cent - does anything stand out?
  → Nothing
- **EXP-469-CANDIDATE-NULLS** — Lane 473 raised its five highest blocks on each screen against a single shuffle each, and this map has already
been caught once by a maximum taken over too few nulls (K-INST-75). Against a real null distribution, does any
of those ten stand out?
  → None
- **EXP-470-PATH8-LENGTHS** — Lane 437 climbed key lengths seven to thirteen with the four-window mean and found nothing, but that screen is
blind past about eleven per cent of runes dropped (K-INST-85), so its negative carries the sweep's weakness.
With the eight-window path - which recovers a planted key at twenty per cent - does any block carry a
repeating key of seven, eight or ten runes?
  → Nothing, at any of the three lengths
- **EXP-471-LENGTH-CANDIDATES** — Lane 475 raised three blocks at each of lengths seven, eight and ten, against one shuffle each. Against
twenty-four shuffles, do any of those nine stand out?
  → None clears the bar
- **EXP-474-DRIFT-GAIN** — Lane 477's decoder prices a statistic that needs no key: how much a page's best reading improves when the key
phase is allowed to step, over the best single rotation of the same key. If the unsolved pages carry a
drifting phase, a real block should gain more than a shuffle of itself, since a shuffle has the same runes and
no order for the drift to find.
  → No block distinguishes itself
- **EXP-480-ZERO-CORPUS** — With the objective settled, does any block carry a six-rune key under the zero-inclusive walk - the channel
the solved pages carry - once the eight-window screen's key is refined three sweeps on that likelihood?
  → Nothing
- **EXP-483-THIRTEEN-POWERED** — Lane 486's thirteen-rune row was underpowered - its plant fails at two hundred fifty-six restarts - and lane
486b showed a thousand twenty-four restarts recover the plant. At that setting, does any block carry a
thirteen-rune key in the deletion regime?
  → Thirteen is decided and it is empty
- **EXP-485-BLOCK-CONSENSUS** — The map now has seven instrument passes over the corpus - the eight-window path excess at key lengths six,
seven, eight and ten, the zero-inclusive model likelihood per window, the thirteen-rune score and part of the
sixteen-rune likelihood. Does any block rise on all of them, as a block with a key should, and how much do
their per-block rankings agree at all?
  → The rankings barely agree, and the blocks that rise are the short ones
- **EXP-489-FBARE-CORPUS** — K-INST-106 made the F-aware likelihood the sharpest objective on the map - both channels, a margin a fifth to
a third of a unit per window better than any partial model. Searched with it, does any block carry a six-rune
key at the mechanism's own setting?
  → Nothing
- **EXP-491-SWEEP-COMPLETE** — The campaign has been the map's lead since it started: a full 594 823 321-key sweep of every unsolved block at
key length six. What does the finished run say as a whole?
  → All fifty-six blocks are closed
- **EXP-492-FBARE-LENGTHS** — Six-rune keys have now been searched with the complete mechanism and found absent (K-INST-107), but the longer
lengths were read only with screens. Does the F-aware objective, which separates a key better than any screen,
see a seven or an eight-rune key where the screens did not?
  → Nothing, and the instrument is powered
- **EXP-496-POOL-RERANK** — The campaign kept four thousand keys a block, chosen by the four-window screen, and those pools have never
been read by the complete mechanism. Does any block's pool hold a key the exact model likes far better than
its peers - a candidate the screen kept for the wrong reason?
  → Nothing beyond what selection explains
- **EXP-497-GAPS-CORPUS** — Lengths nine, twelve, fourteen and fifteen were never read over the corpus because the power ladder at eight
restarts decides only nine (K-INST-112: plant whole, hit 1.00). Where do the fifty-six blocks sit at nine, and
does the best of them stand out from a shuffle of itself?
  → Nothing
- **EXP-498-SIXTEEN-CORPUS** — K-INST-102 says the model likelihood reaches key length sixteen at the mechanism's three and a half per cent,
where the eight-window screen never does. Is that reach enough to read the corpus at sixteen, and does any
block stand out from a shuffle of itself searched the same way?
  → Nothing
- **EXP-502-SELFKEY** — K-EX-02 excluded substitution, Vigenere of all periods, autokey and chain addition, and K-EX-19 then withdrew
the force of such exclusions under the skip mechanism: a statistic on pointwise alignment is blind there, so
K-OPEN-18 asks for a re-scan with a decoder. Can the families that need no key search be settled outright?
  → Nothing, with a margin that leaves no room
- **EXP-503-REGISTER** — K-OPEN-21's point was that a decode collapsing to ten or twelve runes - a number list, a code page, a table -
would score badly on a model built for prose and would therefore be invisible to every run in this map. Do the
candidates the map already holds contain one whose alphabet behaves like a list?
  → No candidate behaves like a list
- **EXP-505-NEARMISS** — Every candidate in this map is judged by a language score, which buries a nearly-right decode under the rest
of a wrong page. If any stored candidate had found part of a passage - wrong key, wrong offset, wrong
interrupter rule - it would carry a run of the book's own runes. Does any?
  → No candidate carries a piece of the book: the longest run over all hundred forty-two is zero runes, at every
length, and the shuffles also give zero
- **EXP-506-GAPS-READ** — K-INST-119 lifted the bound on twelve and fourteen by making the restart cheap; the corpus had never been read
at either length. Where do the fifty-six blocks sit, and does the best of each stand out from a shuffle of
itself searched the same way?
  → Nothing, and at fourteen the real blocks lose to their own shuffles
- **EXP-509-DETERMINISTIC** — On a short block the dynamic program's freedom is what lets a shuffle score above a real block (K-INST-128).
If the drop machinery is model slack rather than mechanism (EXP-507), a decode that is a plain function of the
key - no alignment freedom at all - should let the corpus separate from its own shuffles.
  → Nothing separates
- **EXP-510-GATED-SEARCH** — K-INST-132 says the mechanism is a repaired repeat, which makes a decode a plain function of the key - no
dynamic program, tens of microseconds a key. If the objective is also the right one, a search under it should
reach further per second than the slacked search that every negative in this map rests on.
  → Faster and weaker
- **EXP-511-PAYLOAD-CRIB** — The book carries a 256-byte blob in its own code pages - 253 of 256 bytes, every delta 26. AN END is the one
place inside the unsolved block where the plaintext is known, so it hands over the true key over 48 positions.
Is the blob that keystream, used cyclically?
  → No, and the one candidate died under scrutiny
- **EXP-512-GATE-FIXTURE** — Lane 510's gate fires when the naive decode c_i - key[j] equals the previous output, and K-INST-131 read its
failure as a fact about the mechanism. Does that gate actually invert a faithful repair encoder when it is
handed the true key - and can any deterministic decoder?
  → All three fail, and the reason is structural
- **EXP-516-COINCIDENCE** — Where the key turns once, a repeated plaintext rune forces a repeated ciphertext rune, so under the true key
every decoded doublet should sit on an observed ciphertext doublet. Does that make a screen with ~100 per cent
separation for the right key and ~0.7 per cent for wrong ones?
  → The screen is degenerate: the true key scores 0 of 6 and 0 of 10 decoded doublets coinciding, exactly like
twenty random keys, and the candidates give a median of 0.000 with 314 doublets over forty-seven keys
- **EXP-520-ANSI** — The generator grid lists six families but the artifact carried five. What does the missing ANSI LCG read on
the corpus, and does the grid's own refuse rule survive at the shortest blocks?
  → 108 new cells, all null: the closest ANSI cell sits 2.1384 nats below its plant, the farthest 2.8049, so ANSI
is the widest gap in the grid rather than a near miss
- **EXP-520-GRID648** — The grid claimed 623 cells over six families while drand48 carried 83 of its 108. What does the completed grid
read, and does finishing it move the closest cell to its plant?
  → 648 cells - the grid is complete at 54 blocks x 6 families x 2 variants
- **EXP-528-PAGE-SCREEN** — Does a page-level count of 12-rune windows passing the stronger recognizer separate plaintext pages from the
corpus's stored decodes - and what does every stored decode read?
  → cleartext 03.jpg 32/258 = 12.4 %, 14.jpg 20/207 = 9.7 %, a cleartext run 10/229 = 4.4 %, while shuffled
cleartext and uniform runes give 0/229
- **EXP-531-MASKED-CORPUS** — What does the corpus read at twelve through the mechanism-faithful masked repair decoder, and does a shuffle
comparison of that read mean anything?
  → masked scores run -13.17 to -13.81 per window (mean -13.6463, median -13.6962) and not one of the 56 comes
within a nat of a genuine plaintext page's -11.35, so the mechanism-faithful decoder does not change the
corpus picture
- **EXP-533-ALIGN-COST** — Does holding only the reachable states in the alignment dynamic program make the search cheaper, and does
running the restarts of a climb through one batched alignment preserve the answer?
  → exact and no faster: the sparse form returns the dense maximum to the digit on all five cases (delta 0.00e+00)
and re-scores its own path to that value, but it times at 0.5x the dense form at L=8, 0.8x at L=12 and 1.1x at
L=16 (0.0795 against 0.0369 s, 0.0796 against 0.0610, 0.0859 against 0.0903)
- **EXP-533-FCONVENTION** — Does the alignment score the text its own decode prints?
  → it does not: at an F position the decode prints the rune F but the three windows that follow score that
position as (ct - key)
- **EXP-533-PAGE-INVENTORY** — Which pages are actually present in the transcription this campaign's instruments read, and are the code pages
among them?
  → 73 pages and 15 933 runes
- **EXP-534-BEAUFORT-CORPUS** — Does the Beaufort reading, which this map never ran on the corpus, hold anything at the bar?
  → negative, and identical in shape to the additive read: 56 blocks, best -12.1543 on page 65, median -13.2391,
nothing at the -12.0 bar
- **EXP-534-CEILING** — What does the search's own noise ceiling look like at the lengths now being read, at the budget those reads
use?
  → the ceiling is above the registered bar at every one of the three lengths
- **EXP-534-INTERIOR** — Do the interior lengths 10, 11 and 13, and the fifteen-rune read, clear the bar K-INST-165 registered before
any of them finished?
  → negative at every length
- **EXP-534-LADDER** — Does the rise of the score with key length belong to the block or to the fit?
  → the rise is the fit
- **EXP-534-ONEBLOCK** — On the block that comes closest to the bar, is there any length at which the block beats its own shuffle?
  → no
- **EXP-535-LINTPRECISION** — Can a lexical lint catch this class of null error, and what is its precision on this tree?
  → the rule works and the detector does not: the self-test separates the wrong form from the right one, and on
898 files it flags four - lane_195 (the match is inside a docstring), lane_221 (a uniformity test on off-
diagonal transitions, which excludes the diagonal by construction), lane_462 (a matched null computed by the
same function on random keys) and r5_doublet_anatomy (a test that conditions on the doublet count, so the
deficit is divided out)
- **EXP-535-NULLCHOICE** — Is the retention overdispersion in K-INST-142 real, or is the chi-square taken against the wrong reference
rate?
  → the overdispersion is the reference: 301.1 on 55 degrees of freedom against pairs/29 (5.47 per dof, p ~
1e-33), and 61.2 on 55 against the pooled suppressed rate (1.11 per dof, p = 0.264), with Poisson dispersion
1.096 and 13 blocks carrying no doublet against 11.6 expected
- **EXP-535-REACH-16-LADDER** — Is 256 restarts enough to find a sixteen-rune key, or does that length need 1024?
  → hit 0.19 in 122.4 s, against hit 1.00 in 1042.9 s at 1024
- **EXP-536-GENERATOR-GRID** — Does any generator family, raw or redrawn, read an unsolved block at 1000 seeds a page?
  → 410 of 606 cells at the time of writing: glibc, MT19937 and CPython 2.7 complete over 54 pages in both raw and
redrawn variants, java complete raw and 30 pages redrawn, drand48 only started
- **EXP-536-KEYEQ** — An audit proposes scoring candidate streams by the 86 corpus doublets as 86 equations k_i = k_{i-1}. Does a
surviving doublet actually imply that the key rune equals its predecessor?
  → the key runes are equal at 0 of 5, 0 of 7, 1 of 54 and 0 of 1 surviving doublets
- **EXP-536-OFFSET** — Under continuity the page's key index is everything consumed before it - does freeing the offset find signal
that the index-0 read missed, or does it only buy what every extra search dimension buys?
  → corpus gains +0.0748, +0.0857, +0.0397, +0.0772, +0.1855, +0.0141 (mean +0.0795); the known-wrong stream gains
+0.1410, +0.0664, +0.0556 (mean +0.0877)
- **EXP-537-BANDS** — Do the corpus reads differ by key length, and does the best block anywhere survive its own searched shuffle?
  → medians span 0.114 nats across the six lengths (-13.1486 at fifteen to -13.2628 at twelve), so no length
stands out
- **EXP-538-VNULL-DONE** — What does the vendored C9 reader read on the whole corpus over the generator grid's own key set?
  → 648 of 648 read, every cell null
- **EXP-539-CONTINUOUS** — Under a continuous stream a page's key index is everything consumed before it - thousands of runes, not a
phase. Does reading the corpus at those offsets find anything the per-page read cannot?
  → 432 cells, every one null
- **EXP-540-RETENTION-POWER** — The retention homogeneity test is not significant, but could it have been? How much page-to-page scatter in
retention is it able to see at all?
  → detection 0.1 % at s = 0, 0.0 % at 0.025, 0.8 % at 0.05, 3.5 % at 0.075, 13.3 % at 0.10, 60.1 % at 0.15 and
90.4 % at 0.20, with mean chi-square 42.9 rising to 98.4
- **EXP-541-READ** — What do the corpus's own signature timestamps read under the repair decoder, across all six generator
families, where the grid had only ever walked seeds 0-5?
  → 3960 cells, zero hits, closest 19/py27/raw at 2.1892 nats below its plant
- **EXP-541-READ-89** — With both seed kinds spent - the signature timestamps and the file hash prefixes - what does the repair
decoder read over the six blocks the first pass used?
  → 6408 cells read, zero hits, closest 19/py27/raw at 2.1892 nats below its plant - the identical cell that was
closest when only the 55 timestamps were spent, so the 34 hash-prefix seeds (2448 new cells) added nothing
- **EXP-542-SIX-REPAIR** — Six-rune keys were closed by climbing a landscape the repair encoder had already distorted. What does the
exact repair decoder say about the strong end of the enumerated pool?
  → the convention is big-endian: the winner key [5, 4, 11, 0, 18, 26] maps to index 105 653 696, which is in the
pool, while the little-endian reading is not
- **EXP-543-GATE** — Before reading the body with a single cursor: does this map's exact repair decoder stay exact at body length,
where a plant carries hundreds of repairs to place?
  → the instrument is not exact at this length: 371 repairs planted, 116 found, recovery 0.3386, per-window
-11.0627 in 154 s
- **EXP-543-READ** — The body read per block at offsets implied by its own page lengths found nothing (K-INST-192), but the repair
mechanism consumes about 3 % extra stream positions, so those offsets drift by one rune every thirty. Does one
cursor carried across the concatenated 12 899-rune body - a page boundary being just another position, with no
restart allowed - find anything?
  → Gate exact: 12 899-rune plant, 371 repairs planted, 371 found, recovery 1.0000, per window -11.0627 in 126 s.
Corpus, four of the six planned cells (mt19937 seeds 0-2 and glibc seed 0, each on the 12900-rune stream): per
window -13.8413, -13.8495, -13.8470, -13.8460 with 118, 144, 157 and 119 repairs placed - gaps of 2.7786,
2.7868, 2.7843 and 2.7833 nats below the plant, i.e
- **EXP-544-R28L3-VERDICT** — The round-28 L3 sweep finished on 2026-09-08 and its pre-registration, controls, hash gate and per-item
progress were all committed, but no ledger row ever recorded a verdict. What was the verdict?
  → NULL in all 11 cells over 2 500 207 candidates in 7 828.7 s
- **EXP-549-AUTOKEY-PRIMER** — Autokey was closed at every fixed lag 1-30 (K-COR-51) and at lags 1-2 in both signs (K-INST-123), but in every
one of those reads the key stream is implied: zeros, or plaintext from a fixed earlier position. A classic
autokey is keyed by an unknown short primer followed by the plaintext, and the ledger has no record for that
dimension at all. Is the body autokeyed under a 1-, 2- or 3-rune primer?
  → Power exists in exactly one arm: primer length 3, additive, where the plant scores -11.2191 with its true
primer [5, 11, 27] recovered and a uniform-random block scores -13.6786, a separation of 2.4596 nats
- **EXP-550-SELFKEY-RUNNING** — The ledger has no record for a running key drawn from this book itself. The two neighbouring families are both
narrower: K-COR-51 fixes the key stream to the plaintext at a lag of 1-30 with a zero seed, and lane 547
(K-INST-208) searches an unknown primer of length 1-3. A primer *longer* than the text never reaches the
plaintext feedback, so it is a plain running key whose key is a whole passage. Is any block keyed by another
block?
  → Gate 8 of 8 recovered, scores -10.6863 to -11.2586, median -10.8766, bar -10.9267
- **EXP-551-PROSE-POOL-KEY** — K-INST-209 closed the class where one block keys another, and named its own gap: an unsolved block can only be
attacked with another block's ciphertext, but the book also holds 1 769 runes of known plaintext on five
solved pages, and a prose key is exactly the shape K-INST-203 says would reproduce the corpus's 0.70 % doublet
rate with no filter. Does any block read under the prose pool at any offset?
  → Gate 3 of 3 after two corrections, recovering the planted offsets exactly at the plaintext's own score.
Corpus: 54 blocks, zero hits, closest 1.3564 nats below the gate ceiling - page 72 at 85 runes, then page 67
at 92, which is where this map's weakest cells always land - median -13.6947 against the noise level of
-13.68
- **EXP-554-SOLITAIRE** — The additive classes this map has closed leave one shape standing: a keystream with a near-uniform monogram
but non-i.i.d. adjacent differences - K-EX-12 excludes language monograms, the generator grid excludes six
PRNGs, and lanes 547/548/548c exclude an unknown primer, a block key and the book's own prose. A deck-driven
stream is exactly that shape. Has the card cipher (Solitaire/Pontifex) ever been read? The ledger had zero
records for solitaire, pontifex, deck or card-cipher.
  → Gate: the map's cleartext enciphered under DIVINITY comes back with DIVINITY ranked 1 of 21 in both
conversions, at the cleartext's own score of -11.2191
- **EXP-559-SKIP-THREE-FAMILIES** — K-INST-215 showed the interrupter convention decides the object and that the six generator families survive
it. Do the prose pool, the self-key pairs and the deck survive it too, or were their nulls statements about a
cipher the book does not use?
  → All three gates pass and all three families stay null: prose pool 54 blocks, 0 hits, closest gap 1.2566; self
key 53 blocks, 0 hits, closest gap 2.6407; deck 54 blocks, 0 hits, closest gap 2.0824
- **EXP-560-AUTOKEY-SKIP** — Lane 547 closed autokey under an unknown primer of length 1-3 on the raw rune stream, in the only arm with
power (length 3, additive, 2.4596 nats of plant separation). Under the interrupter-skipped convention the
ciphertext is the F-stripped core, so does that verdict hold?
  → Gate holds under the stripped construction: plant -11.3241 with primer [5, 11, 27] recovered, random -13.6786,
separation 2.3546
- **EXP-561-CLICK** — A keystream that advances by a fixed step modulo 29 - k_i = (a*i + b) mod 29 - is a period-29 key whose period
is the alphabet itself: not a keyword (periods 1-18 are closed), not a PRNG, not a text. The map had no record
of it. Does it read?
  → Prior: no step predicts the body's 0.698 % rate - the closest are a = 4 and a = 11 at 1.584 % - so the family
was excluded by the corrected null before it was read, and the read agrees
- **EXP-564-RESIDUE-MARKER** — K-INST-222 leaves the mechanism as a retry firing near 0.82, which is odd for a hand cipher. A conditional
deterministic rule would look exactly like that from outside: the residue would sit at whatever marks the
exception. This book supplies one candidate marker - F, index 0, the interrupter the solved pages pass through
without consuming a keystream step, and the only positional marker in an unspaced stream. Do the 82 surviving
doubles sit at it, or are they spread like a coin's?
  → Doubles at the interrupter: 4 of 82, 4.9 %, against a base share of 7.1 % of pairs being F-adjacent - 5.8
expected under a coin, Fisher two-sided p = 0.6622
- **EXP-567-LIBRARY-ASIS** — The library door: does any of the 87 texts this map collected as running keys read any of the 56 unsolved
blocks under the convention every earlier lane used, with the interrupter consuming keystream? Row 3 of the
queue, and the one family where a positive is possible without a new idea.
  → Complete: 56 of 56 blocks
- **EXP-569-C9-PERBLOCK** — Row 5 of the queue. K-INST-190 recorded the C9 V-NULL read over the corpus as bounded because its plant bar
was pooled from 120- and 240-rune plants while the closest cells were the five shortest blocks. Does a plant
built at each block's own length with that block's own family make the negative unconditional, or does it show
something else?
  → 54 pages
- **EXP-571-POOLED-REUSE** — The pairwise test has no power at page length, but the hypothesis that actually matters is weaker and much
easier: not 'these two pages share a stream' but 'the book reuses one stream across many pages', which is what
a hand cipher built on a key page would do. Does that have power, and does the corpus show it?
  → Corpus: summed chi-square 35 720.5 over 1 275 pairs, null 35 710.9 +- 255.5 (theory 35 700 and 267.2), z =
+0.04; pooled histogram 27.1 against 28.6 +- 7.9, z = -0.19
- **EXP-573-C9-PERBLOCK-FINAL** — Row 5 wanted a per-block, length-matched plant column so the V-NULL negative stops depending on a pooled bar.
Lanes 567 and 571 both tried it and both were wrong for the same reason. What is the column once the plant is
built in the reader's own orientation?
  → 54 of 54 blocks have a sign-aware plant that recovers at 0.90 or better, with minimum recovery 1.0000 across
the whole column
- **EXP-575-C9-FSKIP** — Every C9 V-NULL negative in this tree was read with the interrupter consuming keystream, where the reader
recovers 1.0000 - but the book's solved pages show F consuming nothing, where the same reader recovers 0.065.
Is the class null under the convention the book actually uses?
  → 648 cells, 648 measured, bar recovery minimum 0.972, zero hits
- **EXP-577-LADDER-FSKIP** — K-INST-234 measured that the periodic ladder recovers a plant built the book's way at 0.069 against 1.0000 for
the consuming convention, so its nulls are conditional. Does the ladder stay null once it is re-read with the
interrupters stripped, and does the recipe itself recover a plant before the corpus is touched?
  → Arm A: 0.9914, 0.9957, 0.9914 at lengths 6, 8, 12 - the recipe recovers plants, so the corpus arm runs
- **EXP-578-LADDER-FSKIP-WIDE** — K-INST-235 closed lengths 6, 8 and 12 under the book's convention but its bars were single plants at one core
length, so a 117-rune block was judged against a 255-rune plant and appeared as a hit. With bars matched to
core length and certified on their own plant, what do lengths 6, 8, 10, 11 and 12 read?
  → 270 cells, 215 measured, 55 unmeasured, zero hits
- **EXP-579-LIBRARY-FSKIP** — K-INST-226 closed the library running key as null under the convention where the interrupter consumes
keystream, and K-INST-215 then showed that the same convention question can make an instrument blind to a body
built the book's way. Lane 552 measured that this leg's own screen keeps its true offset under both
conventions, so the leg can be re-read rather than rebuilt. Does it stay null skip-aware?
  → 54 blocks, zero hits
- **EXP-580-LADDER-13-18** — K-INST-236 read lengths 6 to 12 with length-bucketed, self-certifying bars. The ladder's own map claimed six
to eighteen. What do 13 to 18 return at the same recipe and the same budget?
  → 324 cells, 0 hits
- **EXP-581-LADDER-19-22** — The ladder was never read past eighteen. A keyword can be a phrase rather than a word. Do lengths 19 to 22
return anything on the blocks whose bars certify at the same budget?
  → 216 cells, 62 measured, zero hits
- **EXP-582-LAGSCREEN** — The climb cannot certify a period past about twenty (K-INST-239, lane 581). A coincidence screen at lag L
costs nothing and reaches any period: positions L apart share a key rune under a period-L key, so they are
equal exactly when the plaintext runes are. What is the screen's power in a 29-rune alphabet, and what does it
read on the body?
  → The plaintext's coincidence at lag L is 0.055 to 0.085 in both models against 0.0345 uniform, so the screen's
signal is real and large: z = +21 to +31 on the body's length
- **EXP-583-LAG365** — z = +3.919 at lag 365 is above the largest statistic any of 400 independent-key plants produced. Is it a
period, duplicated content, or the maximum of 399 correlated statistics?
  → Sharpness and halves both pass, and the excess is spread evenly over block pairs rather than concentrated in
one, so no duplicated passage
- **EXP-584-LADDER-REACH** — The periodic ladder's nulls above twelve are unmeasured rather than null, and the cause is the climb's own
budget. Where exactly does the climb stop certifying a plant - length by length, block length by block length,
budget by budget - so that a future reader knows which lengths are worth running and which are a null of the
search?
  → Length 19: 75 runes never recover (0.533 at 2048 restarts, 82 s), 175 needs 2048 (1.0000), 233 recovers at 512
(1.0000, 36 s), 275 reaches 0.9927 and never certifies
- **EXP-585-CONTINUOUS-PERIODIC** — Every periodic read in this map decodes a ~250-rune block with the key starting at its first rune. K-STAT-19
concluded the stream runs continuously across the body, and under a period-L key the phase of a page is then
not free - it is whatever the book's runes before it sum to. Does reading all 12 441 runes at once, which
searches every rotation of the key at the same time, change the answer at short periods?
  → Period 2: bar -10.9968, null -13.8271, body -13.8036, gap 2.8067 nats
- **EXP-586-CONTINUITY-PAIR** — K-STAT-19 concluded the stream runs continuously across the body, which makes every index-0 read in this map
the wrong slice for every block but the first. The whole-body version does not scale (K-INST-244 stops at
period 4). At one page boundary it does: does carrying the stream index across the boundary read the corpus
where restarting cannot?
  → Power: carried -11.6713, both halves restarted -12.6669, so carrying the index is worth 0.9956 nats when the
stream really is continuous
- **EXP-588-INTERRUPTER-POSITION** — A plant for a periodic search has to carry the same spliced interrupters a real target carries. How are they
removed, and does the removal method matter to the answer?
  → Removing by value deletes real ciphertext, because (p + k) mod 29 reaches index 0 whenever p + k does: 5 of a
240-rune plant and 65 of a 1 810-rune plant went missing, and the lane reported 0.1574 and 0.1404 recovery on
plants that decode
- **EXP-589-C20-TIER1** — C20 tier 1 is an external sealed benchmark: a periodic-keyword Vigenere through an LP2 doublet filter with F
interrupters, 1 889 printed runes, plaintext committed by hash. This map claims to read exactly that class.
Does the ladder read it?
  → The file matches its commitment (f9726509)
- **EXP-590-CLIMB-REACH** — The sealed tier is 1 810 runes and the ladder's plants are 240. Does the climb read a plant of the tier's own
shape at the tier's own size, with and without the retry filter and with spliced interrupters, at 128 and 1
024 restarts?
  → At 240 runes everything reads: 1.0000 unfiltered at length 6, 0.9861 filtered, 0.9889 filtered with
interrupters, 0.9972 unfiltered at length 12 and 0.9778 filtered at length 12 with 1 024 restarts
- **EXP-595-C20-STRICT-FILTER** — Their tier-1 filter is secret; ours treats a repair as a statistical decision, which leaves ~8% of runes
wrong. If the filter were instead the strict key-skip rule (advance the key while the candidate output would
equal the previous output), decryption would have no free choices at all. Is the strict rule the one they
used?
  → Negative
- **EXP-597-C20-FOUR-BLOCKS** — Fifteen of nineteen committed blocks match; four (2, 4, 9, 18) do not. Their content is English, so the phase
is nearly right. Which error class remains: a misplaced skip, an interrupter decision, a page-boundary key
restart, or something outside all three?
  → All six fail on all four blocks
- **EXP-598-C20-EXHAUSTIVE** — After six structural repairs failed on blocks 2, 4, 9 and 18, is anything left in the space of errors that a
decoder can reach - or is the residue a class no search of this shape can express?
  → All negative
- **EXP-600-C20-RESIDUE-CLOSED** — The three surviving blocks resist substitutions. Do they also resist every structural change a printed layer
can express - reordering, phase profiles, and a different interrupter bookkeeping?
  → Every sweep is negative
- **EXP-603-C20-TAIL** — Eighteen of nineteen blocks match. Is the last block - the eighty-two-rune tail, which the commitment file
says may be shorter than a hundred - a phase object, a value object, or a question of where the plaintext
ends?
  → All negative, 386 million hash tests in total against a 256-bit target, so this is an exclusion and not a
search that ran out of budget
- **EXP-605-C20-TAIL-BOOK** — If the plaintext is the book's sentence with word drops, the tail should be recoverable from the book without
any phase reasoning at all. Is it?
  → All three negative, and the third is the informative one: the best match still needs nineteen substitutions.
So the plaintext is not the book's sentence with two runes missing, and not a subsequence of it under the
key's own eight values either - the editing in the commitment file goes beyond the word drops and adjacent
swaps it names, or the tail's letters are further from the book than its sense suggests
- **EXP-606-C20-TIER-KEY** — Tier 1's key is period eight. Do tiers 2 and 3 reuse it, with or without a different starting phase, so that
their block hashes fall out for free?
  → Negative everywhere - no block of either tier matches at any phase
- **EXP-608-C20-CLUSTER-QUADS** — Three corrections anywhere are being swept; what about four, restricted to the two places where the tail stops
being English?
  → Negative
- **EXP-609-C20-EDIT-SCRIPT** — If the maker edited the book on a schedule - every nth word dropped - the schedule would be measurable in the
eighteen verified blocks and could be applied to the nineteen we cannot read.
  → Negative, and mildly informative: 38 deletion blocks and 66 insertion blocks over 1 800 runes, with gaps
between edits of 41, 53, 59, 47, 29, 99, 5, 40, 20, 8, 131 … - no periodicity in the histogram, and the
insertion lengths spread over 1 to 16 runes
- **EXP-610-TIER-CLIMB** — Tier 1's period-eight key was found by climbing a language score rather than guessed. Do tiers 2 and 3 fall to
the same instrument at any period a coordinate descent can move?
  → Negative
- **EXP-613-C20-TIER23-PERIODIC-KEYSKIP** — Are tiers 2 and 3 periodic-key additive ciphers through the LP2 strict doublet filter - the construction
family the maker names for tier 2 (C17's KEYSKIP) - at periods beyond the eight that tier 1 used?
  → Both tiers stay in noise at every period, and the gap to a known solution is measured rather than assumed
- **EXP-614-DRIFT-DECODER-POWER** — V-DELETE and V-SILENT move the key on without printing anything, so their decoders need a drift state: 0 to 2
hidden key advances may precede each printed rune. Does a rune-quadgram beam with that freedom still track a
key when one is present, or does the freedom absorb the constraint?
  → The decoder fails on both plants while scoring as though it had succeeded
- **EXP-615-C20-WORD-LEVEL-CLIMB** — Rune quadgrams cannot police a decoder with free phase choices (K-INST-275), and the quadgram climb misses
tier 2 by two to three nats. Does wordhood - the constraint a wrong phase destroys within a few runes - close
that gap, and does it change the answer for tiers 2 and 3?
  → The instrument has power and states the negative in its own units
- **EXP-616-C20-TRIE-DRIFT-POWER** — Wordhood is the constraint quadgrams lack (K-INST-275/276). Does a dictionary trie, walked under the hidden
advances V-DELETE and V-SILENT require, separate a true key from a wrong one on a plant whose plaintext is
known?
  → It does not
- **EXP-617-C20-CRIB-DRAG-FILTER** — Tier 1's plaintext is The Time Machine, so a crib-drag against the same book would fix tier 2's key at every
phase without any language search. Does crib-dragging survive the LP2 doublet filter?
  → The gate fails, and the measurement of the failure is the result
- **EXP-618-C20-BOOK-ANCHOR-STRICT-LIMIT** — K-INST-278 said the crib drag failed because the per-phase majority cannot survive a skip, and proposed a
skip-aware walk that treats a skip as an equation in the key. Does that walk validate on tier 1, and if not,
is the walk or the model at fault?
  → The anchor is exact: tier 1's plaintext begins at book offset 408, twenty runes identical, so the maker's
source is The Time Machine and our reading is the maker's string
- **EXP-621-C20-KEYWORD-SWEEP-TIER23** — The maker uses keyword keys - MARIGOLD for tier 1. Do tiers 2 and 3 also use a single English word, and does a
dictionary sweep over every word in the tree's corpora find it?
  → No tier matched: 94 202 readings hashed per tier, zero block hits and zero whole-text hits for both
- **EXP-622-C20-EXTRA-ADVANCE-SOURCE** — What spends the 51 extra key symbols? The extras are free of any ciphertext condition and their mean gap is 39
runes, about a sentence, so punctuation stripped from the committed plaintext is the natural candidate - and
the book is identified, so its punctuation can be consulted.
  → Inconclusive, and the alignment is the reason: only 220 of 1 881 plaintext runes (11.7 %) could be placed,
because the maker swapped and dropped words and the greedy walk lost the thread
- **EXP-624-C20-EXTRA-TRIGGER-SWEEP** — What condition spends tier 1's 51 extra key symbols? Four guesses have failed separately; does any of twenty-
two candidate conditions cover them better than chance, once chance is measured and the family of tests
accounted for?
  → No condition explains them
- **EXP-625-C20-EXTRA-TRIGGER-DEPTH2** — Single predicates do not explain tier 1's 51 extra key symbols (EXP-624). Does any conjunction of two of them
- a condition that needs two symbols of history rather than one - cover them better than chance, under an
exact null and a correction for the size of the search?
  → Nothing passes
- **EXP-628-C20-RANKING-REPAIRS** — The tier-1 decode from MARIGOLD alone reaches 13 of 19 blocks and diverges at rune 806, where the truth scores
higher locally than the decode's choice. Two levers were named: rank survivors by wordhood, and constrain the
length. Do either of them recover the tier?
  → Neither lever helps, and the numbers say why
- **EXP-629-C20-TRIE-STATE-SEARCH** — A re-ranking cannot repair tier 1's residual because it only chooses among paths the quadgram model kept. Does
carrying the dictionary trie inside the search - wordhood as a constraint rather than a score - reach 19 of 19
blocks from MARIGOLD alone?
  → Worse than the quadgram decoder, and instructively so: 1 877 plaintext runes, 0 of 19 blocks, and an opening
of 'THSSEXITHIURAEBEOWXIOPYOE...' against the known 'WASEXPOUNDING...'
- **EXP-630-C20-WITHIN-WORD-BIGRAM-BLIND** — Does a within-word letter bigram, the model K-INST-289 pointed at, actually distinguish tier 1's true phase
from a phase that has lost a duplication?
  → Blind
- **EXP-632-C20-PREFIX-BEAM-FRAGMENT-EXPLOIT** — If the reward is sharp per letter, does the beam reproduce tier 1 from MARIGOLD alone?
  → No, and for a reason worth recording: the beam produced a reading scoring -2.500 per rune, *better* than the
truth's -2.876, by declaring short fragments words wherever the letters happened to fit ('MOUNPTYPOWHEAE')
- **EXP-634-C20-COMBINED-REWARDS** — Does the word model plus the book quadgrams beat either alone?
  → No
- **EXP-637-C20-TIER2-KEYWORD-SWEEP** — Is tier 2's key a single English word of length 4-12, used as MARIGOLD is used on tier 1?
  → Empty, at the top of the impostor band rather than at a true-key score
- **EXP-638-C20-TIER3-KEYWORD-SWEEP** — Is tier 3's key a single English word of length 4-12?
  → Empty the same way
- **EXP-650-FORK-DEFAULT-BRANCH-CURRENT** — Does this fork's default branch really sit at an old snapshot, as the third audit reports?
  → Not any more
- **EXP-657-DOUBLET-CHANGE-POINT-POWER** — Can a change-point detector see a doublet-density regime at all in a 12 956-rune stream with 86 doublets, and
how much data would it take before a null result on the corpus means anything?
  → The test cannot decide
- **EXP-658-DOUBLET-F-COVARIATE-TEST** — Does the local density of the F-rune - the rune that marks word boundaries - predict the local doublet rate,
as a key-or-plaintext modulation would require, and what coupling strength can 86 doublets actually detect?
  → No coupling, with power behind the zero
- **EXP-666-BEAM-RANKING-MEASURED** — Does the beam decoder's cumulative scored ranking actually lose heads to the transliteration's variable
length, enough to justify changing a ranking that every pinned beam artifact depends on?
  → No measurable difference: recovery 0.997 / 1.000 / 0.997 for both rankings at depths 12 / 20 / 30, with
identical average scores
- **EXP-680-KEY-DELTA-FLOOR** — Can the corpus's 0.664 % doublet rate be produced by a periodic additive key's own adjacent differences, with
no suppression rule anywhere - as C20 tier 1 would suggest, since that tier carries no doublet filter?
  → No periodic additive key can produce the corpus's rate
- **EXP-682-FILTER-ARRANGEMENT** — Does the soft anti-repeat filter at the strength the deficit implies reproduce the corpus's doublets in full -
rate, arrangement and rune spread - or only the rate?
  → Rate yes, arrangement no
- **EXP-683-FILTER-MODULATED** — Is the corpus's gap clustering produced by a suppression strength that varies by section, and are doublet
positions periodic in a way a key period would explain?
  → Both excluded
- **EXP-686-GAP-ORDER-ROBUST** — Does the gap ordering survive tests that no outlier can move?
  → It does not
- **EXP-687-DOUBLET-VOID-MAP** — Do the doublet voids align with the page structure of the canon?
  → Nothing page-aligned
- **EXP-688-PLAINTEXT-DOUBLET-BASELINE** — What is the doublet rate of a rune stream known to be plaintext, and what does that make of the corpus's
deficit?
  → Ordinary writing is already depleted, and the corpus is depleted further
- **EXP-690-COINCIDENCE-PROFILE** — Is the repeat rule about the neighbour only, or about a window - and does any deeper lag carry structure?
  → Lag 1 is matched by the encoder to z +0.75 (corpus 0.00664, model 0.00612) and every deeper lag sits at the
additive flat 0.0345
- **EXP-691-ADDITIVE-FAMILY-FLOOR** — What doublet rate can the additive family produce, and is the corpus inside what any plaintext and key can
give together?
  → Additive gives 0.03441 (sd 0.00170, corpus 16.3 sigma below); additive with duplicate drift gives 0.03447
(17.9 sigma below); the feedback encoder at supp 0.827 gives 0.00620 against the corpus's 0.00664 (z +0.65).
So the additive family cannot produce this corpus for any plaintext or key, and the corpus requires a rule
that reacts to the previously emitted rune
- **EXP-693-ENGINE-CALIBRATION-SPLIT** — Where does the engine's nine-vector V1 failure live, and what is it worth at the candidate bar?
  → One register: eight of nine agree to the last digit, CY differs by 1.16e-2 in mu and 2.7e-3 in sd
- **EXP-696-RESUME-THREADS-MISMATCH** — What happens when a sweep lane is resumed with a different thread count than the one its checkpoint was
written with?
  → A silent coverage hole
- **EXP-697-SKIP-BUDGET** — Can the decoders in flight represent the encoder that the doublet deficit implies, or is their skip budget
below the true run length of that encoder's rejections?
  → The budget is sufficient, and the reasoning that doubted it was wrong
- **EXP-698-DEVICE-MATRIX** — For each stage of the stage-A screen, which device on this host runs it fastest, and what does moving that
stage buy the whole task?
  → The port everyone wants is the small part
- **EXP-699-LAUNCH-GATE** — Can the rule 'measure the devices before starting a long run, and slice what exceeds the budget' be enforced
mechanically instead of by whoever remembers?
  → The rule is now enforced, in both directions
- **EXP-700-STAGE-SPLIT** — Inside the 90.8% that 'beam plus panel' covers, how much is the nine-register gather and how much is the beam
decode?
  → The panel is free
- **EXP-701-BEAM-MEMCPY** — Is the per-step copy of the surviving beam, 2 KiB each of 119 steps or 238 KiB per seed, a bottleneck worth
removing?
  → No gain, and it was reverted
- **EXP-702-BEAM-WIDTH** — How much work does a narrower beam save, and how many candidates does it lose doing so?
  → A real dial with a real cost
- **EXP-706-HIST-COVERAGE** — Does the pmax histogram describe the lane it is filed under?
  → It did not
- **EXP-709-CLOCK-PROBE** — Is the clock-space lane a measurement or a compute purchase on this host, and what does one key-page decision
cost?
  → A purchase, by a factor of seventy
- **EXP-731-IOC-NOT-BLIND** — Does the repair hide a periodic key from the lag-p IoC, as I assumed when I called the class invisible?
  → Unrepaired: lag-4 IoC x29 1.749, doublets 3.867 per cent

Total: 241 eliminated or failed.
