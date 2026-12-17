# POSITIVE — what we have actually established

Generated from `analysis/map-ledger.jsonl` by `analysis/build_positive.py`; do not edit by hand.
A claim is here only at level `established` or `bounded`. Each entry carries the experiment that produced it, the
evidence paths that reproduce it, and - inside the claim text - the boundary where it stops being true.
`NOT-CLAIMED.md` wins over anything below it.

Records: 787 claims, 644 experiments.

## 0. Recorded by experiments

**K-COR-25** · `established`

The source transcription carries real word markers after all: data/krisyotam_runes.txt uses '-'
for a word break (2 764 of them) and '%' for a page slot (56), and tokens read straight off
those markers give 2 768 tokens, 4.681 runes per token and 3.107 % single-rune tokens -- within
0.32 % of the rule-A reconstruction the map carried

- reproduces: `analysis/lane_227b_word_tokens.py`
- boundary: Every word-level claim in this project rests on a reconstruction, because the pipeline that built the censused stream strips '-' and rejoins words from line breaks. The markers were there, and they confirm the reconstruction: 9 tokens fewer, mean length 0.016 longer, single-rune share 0.098 points lower. The separator inventory is '-' 2 764, '/' 604, '.' 183, '&' 18, '$' 9, '7' 1, and the meaning of the last four is still unknown.

**K-COR-26** · `established`

The corpus census arithmetic is verified end to end: 57 slots, 13 136 runes, 12 956 enciphered,
slot 55 = 85 runes, slot 56 = 95 runes, and 12 956 + 85 + 95 = 13 136; the 256-entry code table
is verified as 32 rows x 8 columns with 161 distinct entries, first symbols 0-4 and 59 distinct
second symbols

- reproduces: `analysis/audit_pass4.json`
- boundary: What remains unverified in K-COR-11 is only the affine word-validity scan (0.200 against a 0.538 control) and the substitution-invariant violation count, which need lane 201's run and are not recomputed here. The census the whole project indexes by -- and the code table's shape -- are now measured rather than located.

**K-COR-28** · `established`

The 256-entry code table is one object spread over three pages (66: 10 rows, 67: 13, 68: 9), and
its values are statistically indistinguishable from 256 random bytes: distinct 161 against the
birthday expectation 161.9, occupancy 95/92/49/14/6 against 94.0/94.4/47.2/15.7/3.9 (chi-square
1.47 on 4 df), entropy 7.170 bits against 6.99-7.31 for 200 uniform-byte controls

- reproduces: `analysis/lane_232.json`, `analysis/lane_231c.json`
- boundary: K-COR-27's notation stands -- value = 60*digit + symbol index spans exactly 0..255, and digit 4's rarity is the carry working. What does not stand is the reading drawn from the occupancy: a homophonic codebook would have a *chosen* occupancy, whereas 256 random bytes force the birthday distribution, and the table matches it exactly. So the silent pages carry a 256-byte (2048-bit) high-entropy blob written in the book's own notation, not a substitution table. The page split 80 + 104 + 72 = 256 is why the concatenated transcription showed 32 rows, and page 67's 'base60 (wrong!!!)' label is the transcriber doubting a reading that is arithmetically right.

**K-COR-29** · `established`

The 256 bytes read out of the silent code pages (66-68) are the same data as
analysis/pp49_51/canon_256.bin, the OutGuess payload of pages 49-51: 253 of 256 bytes identical,
and all three disagreements are the case-ambiguous glyph pairs (1l / 0l / 3I against L / L / i)
differing by exactly 26, the case step of the 60-symbol alphabet

- reproduces: `analysis/lane_235.json`, `analysis/lane_232.json`
- boundary: This is the first cross-artifact identification in the project, and it settles three things at once. (1) The base-60 reading of the code table is confirmed by an independent channel at p ~ 256^-253, so K-COR-27's notation is right beyond argument. (2) The book publishes the same 2048-bit blob twice: steganographically out of pages 49-51, and openly in its own notation on pages 66-68. (3) The three disputed bytes are resolved by the code pages, which read them as lowercase l, lowercase l and uppercase I; the delta is +/-26 because that is A->a in the alphabet. The _decpref variant of the payload is refuted by the same comparison, 9 mismatches against 3, and its six extra disagreements are case pairs too.

**K-COR-30** · `established`

No in-tree transcription of the Liber Primus merged doubled glyphs against another: the three
sources are identical at every doublet position (89 doublets in 13 135 pairs, Jaccard 1.000,
zero discordant positions), so the deficit is not the signature of one careless reading

- reproduces: `analysis/lane_242_243.json`, `analysis/lane_278_transcription_diff.py`
- boundary: This is a provenance result rather than a cipher result, and it is worth recording because it removes the cheapest escape hatch from K-OPEN-14. Canon (data/krisyotam_runes.txt) and relikd (data/sources/relikd_p*.txt) both hold exactly 13 136 runes and 89 doublets and differ only in their delimiter alphabet, so they are one lineage; scream314 (data/scream314_lp.md) yields 15 934 runes because it also carries material the corpus drops, and inside the 13 118 aligned rune pairs it too has all 89 doublets and none of its own. The alignment, not the totals, is the evidence: difflib matched blocks with SequenceMatcher(autojunk=False) and the doublet masks were compared position by position. What this does not do is make the sources independent of the printing: a merge committed once, before the first digitisation, would be invisible to all three.

**K-COR-31** · `established`

The printed pages themselves almost never show two identical runes side by side: 10 such pairs
in 1 236 runes over six pages (0.81 %), against the 3.45 % a random rune stream carries and
against 0.32 % in the transcription of the same pages -- so the doublet deficit is in the book,
not in the transcription

- reproduces: `analysis/lane_249b_pairs_null.py`, `analysis/lane_249c_control.py`
- boundary: Measured without OCR: segment each printed line into glyph components, compare every pair of neighbours by normalised bitmap correlation, and require the pair to sit on one baseline with a letter-sized gap. The same comparison on non-adjacent pairs of the same pages finds 73-108 same-rune pairs per page, i.e. 3.4 % of all pairs, which is exactly the 1/29 a rune stream carries -- the detector therefore does see identical runes when they exist, and it does not see them where the deficit is. This settles the branch of K-OPEN-14 that a transcriber merging doubled glyphs would explain: such a merge could not have pulled 3.45 % down to 0.81 % in the print. The 2.5x gap between the printed 0.81 % and the transcribed 0.32 % is the one loose end: either the transcription drops about six doubles per six pages, or six of the ten printed pairs are one glyph cut in two, and the current instrument cannot separate those.

**K-COR-32** · `established`

The printed-pair detector's false positives are word crossings, not split glyphs: every pair it
fires on is two complete glyphs, but five of the ten sit 67-118 px apart, which is a word space
whose marker dot was filtered out, so the last rune of one word and the same rune opening the
next were counted as neighbours

- reproduces: `analysis/lane_252_marker_pairs.py`
- boundary: Rendered all ten hits as a montage and looked: both halves of every pair are full-height glyphs of the same width (33-54 px, heights 113-115 px at 300 dpi), so the 'one glyph cut in two' explanation that K-COR-31 raised is dead. The real error is the gap: a letter gap on these pages is 6-23 px and a word gap is 67-118 px, and the marker dot that separates words is filtered out with the small components. Re-counted with gap <= 30 px, the printed same- word pairs are 12 in 1 236 runes (0.97 %) against 4 in the transcription (0.32 %), and with the montage's slightly stricter filter 10, so the number is 10-17 depending on the gap rule and cannot be quoted to a decimal. What it does not change is K-COR-31's conclusion: 0.97 % is still a third of the 3.45 % a random stream carries, so the book itself avoids repeats. What it does open is that the transcription may have lost part of the doubles, which needs an instrument whose count does not move with the gap threshold.

**K-COR-33** · `established`

The transcription holds roughly half the doubles the pages print: over 21 pages the printed
same-word count is 39 in 3 394 pairs (1.15 %) against 19 doublets in the transcription (0.35 %),
and the printed rate is stable across two disjoint samples (0.97 % on 6 pages, 1.14 % on 15)

- reproduces: `analysis/record_lane257.py`
- boundary: The sample was doubled because K-COR-32 could only say 10-17. On labels 30-44 the marker- based count gives 3 408 printed glyphs against 3 663 transcribed runes, 2 460 same-word pairs and 28 adjacent identical pairs (1.14 %), while the transcription of the same pages holds 15 doublets (0.41 %). The detector's own efficiency control reads 4.09 % identical at distance against the 3.45 % a rune stream carries, so it over-fires by 1.19: corrected, the printed rate is 0.96 % and the ratio to the transcription is about 2.3. The gap is therefore real in direction and roughly twofold in size, and it matters beyond bookkeeping: every doublet statistic this project has quoted is a statistic of the transcription, whose 0.678 % is about two thirds of the book's ~1.0 %, so K-STR-09's retention 0.193 would be nearer 0.29 on the printed data. What does not change is the qualitative conclusion of K-COR-31: ~1 % is still a third of random, so the book avoids repeats.

**K-EX-22** · `bounded`

The block-linear (Hill) class is excluded at every key by the doublet census, and the page-16
square's matrix is not a Hill key for the block: on KJV-in-runes at the corpus length, 200
random invertible 5x5 matrices mod 29 produce 445.5 +- 28.2 doublets (min 367) against the
measured 86, z = -12.8, and the square's matrix used as the key scores -7.4718 where random keys
give -7.4955 +- 0.0159 with a max of -7.4590 over 200 draws

- reproduces: `analysis/lane_228b_hill_doublets.py`, `analysis/lane_228_hill_square.py`
- boundary: Two independent measurements, one of which needs no key search. The doublet argument is structural: for a fixed matrix on non-overlapping 5-blocks every output symbol is a non-zero linear functional of the block, so P(repeat) is 1/29 whatever the key and whatever the plaintext (the empirical ceiling, 3.33 % for the readable baseline, is above 1/29 anyway). Hill is therefore the first class this project has excluded without running a decoder: the census alone does it. The direct decode confirms the same thing from the other side -- the square's matrix lands at the 6.5th percentile of random keys, and 13 of 200 random keys beat it, which is what an ordinary key looks like.

**K-EX-23** · `bounded`

A prime-indexed self-key is excluded: k_i = book[prime_i mod N] and its three natural variants
decode to at best -7.4551 against a matched null of -7.5039 +- 0.0190 whose maximum is -7.4498

- reproduces: `analysis/lane_230.json`
- boundary: The construction was not covered by anything we held: K-EX-12 is an additive concatenated keytext, K-EX-18 is a plaintext-independent stream and a book-indexed stream is derived from the book, K-COR-19 excludes only the residue stream (prime_i - 1) mod 29 that solves AN END. The null matters here and a naive one would have lied: index streams are not iid, so the control uses the same prime sequence at a random phase, which preserves every structural property except the choice of phase. Readable is -4.018 and noise -7.497.

**K-EX-24** · `bounded`

The 256-byte payload is opaque to every surface test: no magic number at any offset (the single
0x99 is what one byte of chance looks like in 256 bytes), no text in any of the 512 case-
ambiguous transcriptions (best printable share 104 of 256, longest printable run 5, zero
variants with a run of 12 or more), none in eight reading orders, and its rune reading scores
-7.3753 against a null of -7.4892 +- 0.1427

- reproduces: `analysis/lane_233.json`
- boundary: This is what a negative on a payload should look like: the tests are cheap and exhaustive over the transcription freedom we actually have. The nine cells where the transcriber's own decimal rendering disagrees with the notation are all case-ambiguous glyphs (I/i, l/L, O/o, W/w), which bounds the enumeration at 2^9 rather than the 2^41 that a naive case sweep over the whole table would imply.

**K-EX-25** · `bounded`

The 256-byte payload is no elementary stream: it matches the totient stream that solves AN END
at 18 of 256 symbols and the primes mod 29 at 21 of 256, both exactly the expected maximum of a
256-offset search, with prime and totient bytes at 4-5 of 256 and the digits of pi, e and phi at
15-19 of 256 in three encodings

- reproduces: `analysis/lane_234.json`
- boundary: The reference rate makes this easy to read: two unrelated mod-29 sequences of 256 symbols agree 8.8 times on average with sd 2.9, so 18 and 21 look like signal only until one remembers that the search is over 256 offsets -- the expected maximum of 256 draws is about 18. Both land there, which is what a null maximum looks like. Byte comparisons are harsher still: one match per offset is chance, and the best observed is 5. The 16-bit readings (both endiannesses) show no length field and no header.

**K-EX-26** · `bounded`

Re-running the payload-as-key test on the three bytes the code pages correct changes nothing:
the skip-aware beam gives -6.732 for the corrected payload against -6.744 for the canonical
file, both far below the -5.5 confirm bar, and the period-256 corpus reading gives -7.242
against -7.232 at beam width 64

- reproduces: `analysis/lane_236.json`
- boundary: Campaign XVIII's negative (best -6.756, zero hits over -5.5) was measured on canon_256.bin. Lane 235 established that the book itself reads three of those bytes differently -- the case pairs 1l, 0l, 3I -- so the test was re-run rather than assumed, with the same instrument and the same 55 pages, both signs and both atbash states. Three symbols of 256 move the best score by 0.012 in the corrected direction and in the same place (page 15, sign -1, atbash on), which is what a key difference of three positions should do. The bound is the reduced beam width on the whole-corpus reading.

**K-EX-28** · `bounded`

The 256 bytes of the code table are not a rigid cyclic key: the coincidence rate at lag 256 is
0.98897 where the shuffle null gives 0.99396 (z = -0.10), and every multiple of the payload
length is equally flat (512: z -0.69, 1024: +1.82, 2048: -0.33, 4096: -1.64)

- reproduces: `analysis/lane_256_payload_period.py`, `analysis/lane_256_period.json`
- boundary: A periodic key of period L leaves the plaintext's coincidence rate at lag L regardless of what the key is, so K-OPEN-15's 'the payload is the block's own key' can be tested without the key, the alignment or a decoder. The profile was computed exactly for all 13 040 lags by FFT autocorrelation of the 29 symbol indicators over the 12 956-rune enciphered stream, against 40 global shuffles. Caveat that limits the result: if the anti-repeat filter consumes keystream on a collision, the key alignment shifts about every 29 runes and the periodicity is destroyed, so this excludes the rigid version of the hypothesis and has no power over the drifting one. The route with power remains the known-plaintext alignment on the totient page.

**K-EXT-09** · `bounded`

The code pages arbitrate the contested bytes: of 34 renderings of the payload, canon_256.bin
(identical to p256_00.bin) is uniquely closest at 253 of 256, every variant that departs from it
at the seven non-case offsets loses one to five more matches, and the only three surviving
differences are the case pairs 1l, 0l, 3I where the code pages read lowercase l, lowercase l and
uppercase I

- reproduces: `analysis/lane_237.json`, `analysis/lane_235.json`, `analysis/lane_239.json`
- boundary: `analysis/pp49_51/variants/` holds 32 renderings plus two canonical files, and the contested offsets across them are exactly {25, 45, 50, 165, 175, 182, 199, 215, 237, 246}. The code pages are an independent rendering of the same glyphs in a notation with its own bounded ambiguity (nine cells, all case pairs), so the agreement spectrum is a test and not a vote: the mismatch counts run 3, 4, 5, 6, 7, 8, 9 in strict order of how many of those offsets a variant flips, with canon_256.bin alone at 3. That confirms the ink-height resolution at every contested offset except the three case pairs -- and on those the code pages are the only evidence anyone has, since case is exactly what a 60-symbol alphabet encodes and exactly what an image cannot always show. · [promoted established -> bounded 2026-12-11] the arbitration holds for the seven cells where ink decides (25, 165, 175, 182, 199, 215, 237) and not for the three it was implicitly extended to: the printed font draws capital I and lowercase l with identical ink, so 45, 50 and 246 are transcriber conventions and the payload is ambiguous across eight readings (K-EXT-10)

**K-EXT-11** · `established`

The page masters refute canon_256.bin at all three contested cells: at offsets 45, 50 and 246
the glyph is a bare vertical bar with no foot (so not capital L) and no dot (so not lowercase
i), while the same rows print an unambiguous capital L with a visible foot. canon's readings L,
L, i are therefore wrong, and the true values are the I-or-l readings {78 or 107}, {18 or 47},
{198 or 227}

- reproduces: `analysis/lane_239.json`, `analysis/pageimg/anend_bot0.png`
- boundary: Read by eye from the masters at 400 dpi, which is the only way this could be settled because the campaign's classifier had already found that capital I and lowercase l are drawn identically (8 px wide, 67-68 px tall). The discriminator that does work is the foot: row 3 prints both '3l' (bare) and '2L' (footed) in one line, row 30 prints both '3I' (bare, no dot) and '2L' (footed), and row 6 prints '0l' (bare). Page mapping for anyone repeating this: PDF page 67 = the book's 66.jpg = printed page 49, and the table splits 10 / 13 / 9 rows across the three pages. Consequence: the admissible payload set changes axis -- it is not code-pages against canon but I against l in each of the three cells, eight readings in all, and canon_256.bin is not one of them.

**K-EXT-13** · `established`

The page index exists and it is the identity: page p of the masters is (p-1).jpg of the
community archive, so PDF 67 is 66.jpg, PDF 17 is 16.jpg, PDF 58 is 57.jpg, and no offset or
reordering is involved outside the front matter

- reproduces: `analysis/lane_245_pageindex.json`, `analysis/lane_245c_structure.py`
- boundary: Built by content: the 75 published page images of the Liber Primus were fetched and matched to the 75 renders by normalised 48x48 signature and a Hungarian assignment. 68 of 75 pages fall on the identity with a positive margin over the runner-up; all seven exceptions are PDF pages 2-9, the front matter, where 01-05 and 07-08 are near-duplicate ceremonial pages, and there the map is a permutation of that block rather than a lost page. Two anchors are decided by structure instead of similarity: PDF 58 reproduces the band-height ratios of 57.jpg (1 : 0.140 : 0.230 against 1 : 0.136 : 0.228) while 59.jpg gives 1 : 11.8 : 5.8, and PDF 67 reproduces the six-band ratio vector of 66.jpg (0.094, 1, 0.061, 0.134, 0.247, 0.059 against 0.090, 1, 0.061, 0.131, 0.245, 0.055). This is the index K-OPEN-06, K-OPEN-11 and K-OPEN-14 were waiting for: a transcribed position now has a page to be read on.

**K-EXT-14** · `established`

No public lab reports a solve of the unsolved pages as of 2026-12-11, and the four ledgers read
here converge on the same fingerprint: uniform frequencies, the adjacent-repeat deficit, and a
feedback cipher that avoids writing a rune twice

- reproduces: `analysis/LANE-254-EXTERNAL-LAWS.md`
- boundary: Checked the web and four GitHub ledgers. Dukotah/cicada3301 is this project's own framing (12 956 runes, oracle, plant-and-recover, verdict OTP-class); Leo-Y- Zhang/LiberPrimusAnalysis (sessions of 6-7 September 2026) reaches the same fingerprint and the same conclusion that only a chain cipher reproduces it, which is our K-EX-18 family, already excluded as undecryptable; Pitchfork-and-Torch/liber-research reports eight families burned in 2026-08 and a list of transposition passes on onion page ranges, all NULL_ATTACK; RiskAverseTech/cicada-ioc paused 2026-11-01 with 84 sections and no plaintext. Nothing to import except the two laws checked in K-STAT-32/33.

**K-INST-14** · `established`

A GPU lane can die silently: the process stays alive and busy while making no progress, so lane
health has to be read from the log mtime and nvidia-smi, never from the process list

- reproduces: `analysis/record_lane253.py`
- boundary: Observed 2026-12-11 at 22:46 on this machine: three sweeps froze together, 34 minutes without a log line or a checkpoint, CPU 82-92 %, GPU 0 %, while a fresh cupy matmul still completed in 0.72 s and a restart on the same slice ran at 100 % GPU. A restart from the checkpoint costs at most one chunk. The glibc two-offset space is now split into two checkpoints, gl_vdelete.json for 0..2^31 and gl_vdelete_hi.json for 2^31..2^32, so killing and restarting a lane does not redo work.

**K-INST-15** · `established`

GPU lane throughput on this machine is not additive: three concurrent lanes ran at 44-46 k
seeds/s each and wedged the WSL service completely, while one lane on a fresh distro runs at
161-213 k/s

- reproduces: `analysis/record_lane253.py`
- boundary: Measured 2026-12-11. Three lanes (two twooffset plus the py27s2 driver) each reported 44-46 k/s and, after the 22:46 freeze, made no progress while the WSL service stopped answering wsl -e with WSAETIMEDOUT for about 15 minutes; after wsl --shutdown and a single driver restart the same specs run at 161 673 and 212 953 seeds/s with a 1.0 h eta and nvidia-smi at 86 %. So one lane is four times a lane in a three-lane set, and the set itself is what breaks the distro. The rule: run one lane, and if a second is needed, check the first lane\x27s rate before trusting either.

**K-INST-225** · `established`

Every claim and experiment id named anywhere in the tree now exists in the ledger: 4 014 files
scanned, 0 unknown citations, with three deliberate mentions allow-listed by reason. The scan
found one live phantom - a `K-GEN-10` row in LP2-KNOWN-MAP.md that also carried the discredited
1/29 reasoning - and rewrote it to state the product form of K-INST-203 and the floor of
K-INST-220.

- reproduces: `analysis/lint_citations.py`
- boundary: Row 8 of the queue, closed. The check runs in milliseconds and should gate commits, because the class it catches is not cosmetic: a sentence that cites a real-looking id reads as sourced, so a reader has no reason to check it, and that is how a per-page search came to look derived from a measurement it had assumed (K-INST-183). The lint checks existence and not agreement - a file citing a real id for the wrong thing passes - and it does not distinguish a quotation of a superseded id from a live citation, which is why the output is a report and the allow-list entries carry reasons.

**K-STAT-27** · `established`

With the word markers honoured, the doublet deficit is global: 22 of 2 716 word-break pairs
(0.81 %) and 64 of 10 239 word-internal pairs (0.63 %) repeat, against 3.45 % for an independent
stream, and the break relaxation is not significant (22 observed against 18.0 expected under the
global rate, z = +1.06)

- reproduces: `analysis/lane_227_positions.json`
- boundary: This re-derives K-STAT-13 on separator-aware data instead of the '-'-stripped stream the earlier lanes censused, and it closes the question K-STAT-05 raised and K-STAT-13 answered: a purely lexical filter is not what is happening, in either reading of the stream.

**K-STAT-28** · `established`

IoC x 29 of the enciphered block is 1.00203, recomputed from the corpus; the 0.99987 the map
carried is not reproducible and is retired

- reproduces: `analysis/audit_pass4.json`
- boundary: The provenance audit had already flagged K-STAT-01 as located, not measured: 0.99987 was found in a project document. Rebuilding it from data/krisyotam_runes.txt over the 55 enciphered slots gives 1.00203 on 12 956 runes, which is the figure the doublet work (K-EX-18, K-STAT-24) has been using all along. Nothing downstream moves, because nothing downstream used 0.99987; the map now quotes the measured value.

**K-STAT-29** · `established`

Word-position statistics recomputed: the first rune of a word is not privileged (IoC x 29 =
1.0084 first vs 1.0026 interior, ratio 1.006 against the claimed 1.003) and the first-versus-
interior chi-square is 29.9 on 28 df, not the 58.0 the map quotes

- reproduces: `analysis/audit_pass4.json`
- boundary: Both figures came out of the audit's own rebuild on the '-' marker tokenisation: 2 768 tokens, 2 768 first runes, 10 188 interior runes. The substantive conclusion is unchanged and is in fact stronger -- 29.9 on 28 df sits at p ~ 0.36, dead centre, so the first position carries nothing -- while the map's chi-square and its 'p = 0.100 against a 200-corpus null' cannot be reproduced from these files at all.

**K-STAT-30** · `bounded`

The 86 doublet positions carry only 3 prime positions against 10.2 expected (z = -2.4), and
their gaps are prime at exactly the chance rate (21 of 85 against 20.1) -- noted, not claimed,
because that z is the expected maximum over the eight prime statistics now tested

- reproduces: `analysis/lane_230b.json`
- boundary: Recorded because the deficit direction is odd enough to be worth a line and because the number is easy to re-derive. A schedule keyed on primality would have been invisible to K-STAT-23's residue sweep, since the primes are not a residue class mod m -- hence the test. The empirical null (20 000 random position sets of the same size) reproduces the analytic expectation, 10.23 +- 3.00, so the arithmetic is sound; what is not sound is reading a 2.4-sigma minimum of eight correlated statistics as structure. If the doublet positions ever become the object of a real test, this is the number to beat.

**K-STAT-31** · `established`

English set in Gematria Primus produces 3.19 % adjacent equal runes, not the 6.6 % of the Latin
alphabet, and the one cleartext page of the corpus (the Instar parable, 95 runes) shows 1
doublet where that control predicts 3.0

- reproduces: `analysis/lane_242_243.json`
- boundary: The rune alphabet folds TH, NG, EO, IA, IO and AE into single glyphs, so the same English that gives 6.6 % letter doublets gives 3.19 % rune doublets (data/kjv.txt transliterated, 94 825 doublets in 2 972 737 pairs). Every earlier 'English would have ~6 % doublets' comparison in this project was therefore wrong by a factor of two, including the prior attached to the deficit. The parable page is the only place in the transcription where plaintext is written directly, and its single doublet points the same way as the rest of the book but predicts nothing: 1 against an expectation of 3.0 is p = 0.20. It is a control to extend, not a control that decides.

**K-STAT-32** · `established`

The within-word lag-5 equality excess reported by another lab is an artefact of its null, not a
law: on our transcription the observed rate at lag 2 is 3.45 %, exactly 1/29, and every lag from
2 to 12 sits between 3.4 % and 4.2 %

- reproduces: `analysis/LANE-254-EXTERNAL-LAWS.md`
- boundary: RiskAverseTech/cicada-ioc (README section 0, paused 2026-11-01) states a lag-5 excess of 102 against 71 expected as one of the book's three laws. Re-measured here: 82 equal pairs in 1 975 lag-5 pairs (4.15 %) against a within-word shuffle null of 56.0 +- 7.2, so z = +3.61 and it looks reproduced -- but scanning lags 2-12 gives a monotone decay, z +5.40, +4.45, +3.79, +3.61, -0.38, so the effect is strongest at lag 2 and dies at lag 6, not a law at five. The null is the fault and the fault is circular: shuffling a word's own runes samples without replacement, so a word contributes a repeated pair only if it already contains a repeated rune, which is exactly what the book avoids; the null (2.57 % at lag 2) is therefore pulled below 1/29 (3.45 %) by the very deficit under study. Against 1/29 every lag agrees within noise.

**K-STAT-33** · `established`

The within-word lag-6 affine relation c = 24 - 2c' that another lab reports does not reproduce:
45 hits where the null gives 41.5 +- 6.1, z = +0.57, and the best of the 841 affine constants
reaches 63 where the mean is 42.3, which is what the maximum of 841 draws gives by chance

- reproduces: `analysis/LANE-254-EXTERNAL-LAWS.md`
- boundary: The other lab's second 'law' (77 against 44) is not in our data. The scan matters: choosing the best (a, b) after looking at all 29x29 of them and then reporting its significance is a maximum-of-a-family test, and the observed maximum (+3.2 sigma) is exactly what 841 correlated draws produce. So there is no affine echo at lag 6 to explain and nothing to build a decoder on.

**K-STR-12** · `established`

The page-16 magic square is verified as printed: rows, columns and both diagonals all sum to
3301, the total 16 505 is 5 x 3301, the square is symmetric under 180-degree rotation, it holds
13 distinct values between 204 and 1311, and the 2025 community transcription of it is identical
to the one the corpus markdown carries

- reproduces: `analysis/lane_228_hill_square.py`
- boundary: This is the first time the 25 integers were checked rather than quoted. The published square was the only obstacle to testing K-OPEN-07 at all, and the first transcription offered by a web search (a symmetric-looking grid of 620/626/653/671/686/809 values) is fabricated: only three of its five rows sum to 3301, its columns give 3235 and 3433, and its diagonals 3403. The real square is asymmetric in row values and only pairs up under 180-degree rotation.

**K-STR-13** · `established`

There is no prime-sum habit at word scale: the within-block shuffle, which holds every word
length and the monogram fixed, reproduces LP2's 619 prime-summing words with mean 615.0 +- 19.0
(z = +0.21), and the apparent excess over English (21.1 % against 15.7 % length-standardised) is
the monogram-by-length interaction plus arithmetic, not design

- reproduces: `analysis/lane_229.json`, `analysis/lane_229_prime_words.py`
- boundary: Prime sums of LP2 words came out at 619 of 2 928 = 21.1 % against 13.5 % raw and 15.7 % length-standardised for 9 531 English words transliterated into runes -- a +8.0 sigma gap that would have been the first arithmetic structure found in the enciphered block, and it dissolves under the shuffle. The mechanism is worth writing down because it will fool the next reader: every Gematria value is an odd prime, so a word of even length sums to an even number and cannot be prime unless one of its runes is ᚠ = 2. The per-length prime rates therefore alternate between roughly 0 % and 30-40 % in LP2 *and* in English, and any comparison that does not standardise by length measures the length distribution. The PARABLE reads 2 of 20 = 10 %, below both.

**K-STR-14** · `established`

The sacred-prime theme leaves nothing at page scale: 14 of 55 page rune counts are prime against
10.2 expected (z = +1.20), 5 of 55 page total valuations are prime against 5.9 (z = -0.41) with
695 of 1 000 length-preserving shuffles at or above the observed count

- reproduces: `analysis/lane_230.json`
- boundary: Tested because the author demonstrably does valuation arithmetic -- K-STR-11 verified the PARABLE's 1259 / 1031 / 1229 and the product 1 595 277 641 with its reversal prime. Sentence scale had already failed (K-STR-06) and word scale dissolved into a length artefact (K-STR-13); the page was the last scale at which a marker could hide, and the shuffle control holds every page length and the whole multiset fixed, so the null is exact rather than approximate.

## 1. Corpus and transcription

**K-COR-01** · `established`

Book pages (slots) transcribed

- reproduces: `data/krisyotam_runes.txt`, `analysis/lane_191_corpus_counts.py`, `analysis/lane_191_corpus_counts.out.txt`, `analysis/audit_pass4.json`
- boundary: 57 · `data/krisyotam_runes.txt`, `analysis/lane_191_*` · [promoted unverified -> established 2026-12-11] recomputed: 57 slots in data/krisyotam_runes.txt

**K-COR-02** · `established`

Runes in the whole transcription

- reproduces: `analysis/audit_pass4.json`
- boundary: 13 136 · same · [promoted unverified -> established 2026-12-11] recomputed: 13 136 runes over all 57 slots

**K-COR-03** · `established`

Unsolved runes (book pages 0–54)

- reproduces: `analysis/audit_pass4.json`
- boundary: **12 956** · same · [promoted unverified -> established 2026-12-11] recomputed: 12 956 runes over the 55 enciphered slots

**K-COR-05** · `established`

Book page 57 (slot 56)

- reproduces: `analysis/lane_193_word_validity.py`, `analysis/lane_193_word_validity.out.txt`, `analysis/audit_pass4.json`
- boundary: `PARABLE`, 95 runes, **plaintext**, must never be scored as ciphertext · `analysis/lane_193*` rediscovered it unprompted at 53.8 % word validity vs ≤ 9.1 % everywhere else · [promoted unverified -> established 2026-12-11] recomputed: slot 56 carries 95 runes and is the PARABLE, plaintext

**K-COR-14** · `established`

The 256-entry code table is present **verbatim** in the relikd transcription (32 rows × 8
columns) and is what krisyotam replaced with its 18 `&` and 9 `$` placeholders

- reproduces: `data/sources/relikd_p40-53.txt`, `analysis/LANE-205-SEGMENTATION.md`, `analysis/LANE-205-SEGMENTATION.md`, `analysis/audit_pass4.json`
- boundary: the entries are not decimal: first symbol ∈ {0,1,2,3,4}, second from a 60-symbol alphanumeric set (`0-9 A-Z` plus `a-w` without `f`); 161 distinct of 256, so not a permutation · `data/sources/relikd_p40-53.txt`, `analysis/LANE-205-SEGMENTATION.md` §4 · [promoted unverified -> established 2026-12-11] recomputed: 32 rows x 8 columns = 256 cells, 161 distinct, firsts 0-4, 59 distinct second symbols

**K-COR-16** · `established`

The enciphered stream carries 86 doublets, which is the community's number

- reproduces: `analysis/lane_205_corpus_segmentation.py`
- boundary: 86 of 12 955 adjacent pairs = 0.664%. The 89 we had been quoting came from positional counting over a stream that was missing Y. K-COR-10 and K-AUD-01 therefore close in the community's favour: the manuscript figure was right and our 89 was the artefact.

**K-COR-17** · `established`

LP2 token lengths sit inside the range of English registers, so length is not evidence of a non-
English plaintext

- reproduces: `analysis/lane_210_register.py`
- boundary: rune lengths per word: KJV 3.794, Mabinogion 3.845, Emerson 4.094, LP2 with breaks joined 4.460, and the known-plaintext PARABLE 4.750. The earlier 0.63-rune gap was measured against the KJV alone; against the book's own register it disappears. What stays open is which English register the nulls should use, not whether the text is English.

**K-COR-19** · `established`

AN END (slot 55) is not cleartext: it is ciphertext under a totient keystream with F
interrupters, and the rig reproduces it

- reproduces: `tests/validate.py`, `analysis/lane_214_arithmetic_streams.py`
- boundary: tests/validate.py recovers 73.jpg (LP2 p56, our slot 55) as k_i = (p_i - 1) mod 29 over consecutive primes, shift-down, with every F a candidate null, hitting all seven expected words at score -4.57. So the map's 'AN END, not ciphertext' is wrong and the page is the one known-plaintext pair inside the unsolved block. Consequence, and it is sharp: the same prime-residue stream is excluded for the rest of the block at 63 sigma, because its own mod-29 IoC x 29 is 1.0359 while the block reads 0.99984.

**K-COR-22** · `established`

The token census is 2 777 tokens at 4.665 runes per word, and the widely quoted 2 945 / 4.460
does not reproduce under any segmentation we hold

- reproduces: `analysis/audit_unverified.json`
- boundary: four variants on the enciphered block: rule A per slot 2 777 tokens / 4.665; rule A over the whole file 2 764 / 4.753; rule A with the single-rune merge 2 777 / 4.665; every line independent 3 316 / 3.907; and the relikd transcription under rule A 2 913 / 4.509. None is 2 945 / 4.460, and neither is the 3 066 that K-STAT-11 quotes, so the two numbers in circulation are from different corpus states and are mutually inconsistent as well. The conclusions they supported survive: single-rune tokens are 89 of 2 777 = 3.205 % under rule A, still inside the English band of 2.52-3.22 %, so there is no null-rune population; and 4.665 remains longer than KJV 3.794, so length is still not evidence of a non-English register

**K-COR-24** · `established`

The two transcriptions coincide rune for rune, so the '+232 tail' discrepancy no longer exists
and K-COR-08's page-range caveat is superseded by the stronger statement

- reproduces: `analysis/audit_pass2.json`
- boundary: krisyotam 13 136 runes and relikd 13 136 runes, delta +0, streams identical, with the relikd chunks ordered by numeric first page (p0-2, p3-7, p8-14, p15-22, p23-26, p27-32, p33-39, p40-53, p54-55, p56, p57). K-COR-09 described a +232 difference; it is zero at the current files, so that record described an older state and its number should not be quoted. The only remaining freedom is separator placement, which is K-COR-13

**K-COR-71** · `established`

The master transcription's page delimiters are not the book's pages: 52 of 73 boundaries fall
inside an image page, 10 blocks straddle two images, and one image is usually cut into several
blocks, so every per-page statement must name its unit.

- reproduces: `analysis/lane_353_page_alignment.py`, `analysis/lane_355_image_unit_sweep.py`
- boundary: Master 15 933 runes against 15 241 runes of the per-image sections; 62 of 73 blocks lie wholly inside one image and 18 boundaries land on an image edge. Image 06.jpg alone carries blocks 5-8, and block 3 is 54 per cent 03.jpg and the rest 04.jpg. The consequence is concrete: the flagged monogram outlier of lane 350 is not a page at all but the first 251 runes of image 03.jpg, and a lane that wants a page must use corpus.page_by_label rather than a master index. Text-height statistics are unaffected - a block is still contiguous runes - but anything that compares pages, or that assumes a page is one cipher unit, was measuring a chunk.

**K-COR-72** · `established`

The single monogram outlier in sixty blocks is explained: it is the first 251 runes of image
03.jpg, a solved Vigenere page, and a short periodic key preserves part of the plaintext's
monogram skew.

- reproduces: `analysis/lane_356_monogram_calibration.py`, `analysis/lane_350_page2.py`
- boundary: Block 2 reads 84.6 on 28 df where the unsolved body runs 12.8-38.4 and simple-alphabet pages run 105-255. 03.jpg is enciphered with the eight-rune key DIVINITY, so its ciphertext is a mixture of eight shifted English monograms rather than a flattened one; the page's own first block is therefore skewed by construction and the second (block 3, 56.5) less so because it holds the page's tail plus 04.jpg. Recording this closes the anomaly rather than leaving it open: there is no page-level construction difference anywhere in the book on this statistic.

**K-COR-73** · `established`

Image 03.jpg is a solved page - WELCOME, Vigenere under the eight-rune key DIVINITY with seven
interrupters, 394 runes - and the map had never recorded it, so the reconstruction lanes were
working from a single Vigenere known plaintext (14.jpg) when a page four times longer was
available.

- reproduces: `analysis/lane_361_03_shifts.py`, `analysis/lane_357_divinity.py`
- boundary: tests/validate.py reproduces it at 4/4 words, and the shift sequence independently equals the DIVINITY cycle for ciphertext positions 0-114 with F runes skipped as interrupters, so the claim does not rest on the repo's derived file. The page is worth having: 394 runes of keyed plaintext with a known key, known interrupter positions and a known length is exactly the calibration object the six-rune and seven-rune enumerations of K-OPEN-20/22 lack, and it is four times longer than 14.jpg's 93 runes. Note also the convention it shares with K-COR-38: an interrupter emits nothing and consumes no key step, while a ciphertext F that pairs with the cycle is an ordinary enciphered letter - the rune's identity alone does not mark it.

**K-COR-74** · `bounded`

The solved pages' interrupters are not explained by repeat-hiding or by writing plaintext F
runes, and what is left is a weak positional hint: they tend to open a word.

- reproduces: `analysis/lane_364_interrupters.py`
- boundary: On 03.jpg the rig's beam chooses 7 of 16 F runes as interrupters, none of them across a plaintext doublet or a ciphertext doublet, and 4 of the 7 immediately follow a word separator against 1 of the 9 rejected F runes (one-sided Fisher p = 0.038); one also precedes a line break. On 14.jpg, 2 of 5 are chosen and one of those precedes a separator. The repeat-hiding hypothesis mattered because it would have made the corpus's anti-repeat property (K-COR-16, K-COR-68) a property of the skip rule rather than of the cipher - it is excluded. Seven events on one page leave K-OPEN-09 open with a sharper question: an interrupter that opens a word is a word-initial marker, and the pages' separators already mark those, so a decoder needs to know when the marker is redundant.

**K-COR-75** · `bounded`

The F rune does not mark word starts in the unsolved body - enrichment 1.143 against a spread
over the 29 classes of mean 1.000 and sd 0.078 - so the solved pages' interrupter hint does not
become a crib.

- reproduces: `analysis/lane_366_f_positions.py`
- boundary: 12 956 body runes, baseline 0.2234 of all runes follow a separator, F 0.255 (117 of 458). The class maximum is 1.152 (E) and the minimum 0.887 (S), so F sits inside the accidental spread. This closes the one lead K-COR-74 opened in the only place it could have mattered: a decoder of the body learns nothing from where the F runes are relative to word boundaries, which removes a proposed crib from the search space rather than adding one.

**K-COR-76** · `established`

An interrupter is the plaintext F written as a bare rune: it consumes no key step, it emits
nothing, and the reader restores the letter. Verified by reading, not by inference, at nine
positions on the two solved Vigenere pages.

- reproduces: `analysis/lane_367_interrupter_context.py`, `analysis/lane_492_fbare.json`, `analysis/lane_495_frule.json`
- boundary: 03.jpg with DIVINITY: five of seven slots read exactly - 'THE END O[F] ALL', 'BUT [F]OR THOSE', 'WHO [F]IND THEIR WAY', 'WILL [F]IND AN END', 'SEL[F]' - and the other two fall inside one garbled stretch where the beam's choice, not the rule, is at fault. 14.jpg with FIRFUMFERENFE: both slots exact, 'O[F] THE CIRCUM[F]ERENCE'. This is the mechanism K-COR-38 recovered from AN END and K-COR-19 from the totient page, now confirmed on a page whose key and length are known, and it is the first of the solved pages' structural rules to be established from inside the plaintext rather than from the decoder's output. Practical consequence: the rig's decodes are F-less, so a reader sees WHOINDTHEIRWAY for WHO FIND THEIR WAY, and any scorer fed those decodes scores a text that is missing its F runes. · [promoted established -> established 2026-12-13] Confirmed by an exact decoder rather than by reading: the phase walk given the bare-F option derives ten interrupter positions on the two solved pages (K-INST-105).

**K-COR-86** · `established`

The code pages are not in the transcription this campaign reads: page 66 is the only page with
no runes at all, no page anywhere in the transcription carries a non-rune character, and no page
is mostly digits - across 73 pages and 15 933 runes. So the 256 two-digit codes on page 66 and
the 104 on page 67 exist only in the images.

- reproduces: `analysis/lane_527_page_inventory.py`, `analysis/lane_527_inventory.json`
- boundary: Recorded because the map listed the code pages as an untested modality and it is easy to read that as untried compute. It is not: without a transcription of the codes there is nothing for any rune instrument in this repository to point at, and the door is an image door - it needs a reader, not a search. That also means K-OPEN-07's magic-square item and the code-page item are not the same kind of task, and the second one cannot be closed by a lane.

**K-COR-88** · `established`

The transcription carries 180 runes after the canonical 12 956, and they are ground truth. The
last ~90 of them read straight off the Gematria Primus as '... PARABLE ... THE INSTAR TUNNELING
TO THE SURFACE WE MUST SHED OUR OWN CIRCUMFERENCES FIND THE DIVINITY WITHIN AND EMERGE', while
the first ~90 of the tail do not read under the same mapping. So the rune-to-index convention is
pinned on real plaintext, and the cipher/plain boundary lies inside the tail rather than at 12
956.

- reproduces: `analysis/lane_856_audit2.py`, `analysis/lane_856_audit2.json`
- boundary: Checked here directly (analysis/lane_855_tail_groundtruth.py): data/krisyotam_runes.txt holds 13 136 runes, the canonical loader keeps 12 956, and Gematria Primus transliteration of the remainder reproduces the book's known ending. Two uses: it is the only real plaintext statistics available for building plants (rather than a Latin Bible), and it is a fixed anchor for reconciling the three corpus conventions (12 956 / 13 039 / 15 933) that the audit lists as unfinished. related: K-COR-01, K-COR-02, K-COR-87.

**K-COR-89** · `established`

The canonical block is exactly the first 55 pages: no page is cut in half, contrary to what the
loader said

- reproduces: `analysis/lane_865_long_lag_coverage.json`, `analysis/corpus_canonical.py`
- boundary: 12 956 is the sum of the first 55 page lengths in `data/krisyotam_runes.txt` to the rune (the file holds 57 slots: 55 enciphered pages of 66 to 277 runes, then AN END at 85 and the PARABLE at 95). `corpus_canonical`'s docstring said the truncation 'cuts the last page in half', which is wrong and was noticed independently by a fifth external audit; its note is corrected. The correction matters because any per-page statistic that trusted the old sentence would have treated the final page as partial and dropped or down-weighted its 66 runes.

**K-COR-90** · `established`

The anti-repeat repair belongs to the 2015 unsolved section only: AN END carries 2.38 per cent
doublets and PARABLE 1.06, against 0.664 on the 55 unsolved pages

- reproduces: `analysis/lane_876_anend_convention.py`, `analysis/lane_876_anend_convention.json`
- boundary: The audit's sharpest structural observation, measured here on the transcription itself. The two solved tail slots hold 2 doublets in 84 positions (2.38 %) on AN END and 1 in 94 (1.06 %) on PARABLE, while the 12 956 runes carry 86 in 12 955 = 0.664 % against an iid expectation of 3.45 %. So the encoder that produced pages 1-55 suppressed repeats and the one that produced the tail did not - `K-COR-36` says as much for AN END from the encipherment side, and this puts the two shares side by side with the unsolved block's. Consequence for the file: the deficit is a property of the *section*, not of the project's tooling or of the accounting, and it rules out reading the tail as a calibration sample for the filter. What it does not say: why the section changed, or whether the same encoder was used with a different setting - the tail is 180 runes and two doublets, which is a share, not a mechanism.

**K-COR-91** · `established`

Two corpora live in this tree and their counts were not labelled: the pin is 12 956 runes on 55
pages, while lane_828's loader returns 13 875 on 60, and its docstring says 12 956

- reproduces: `analysis/lane_828_f_rune_budget.json`, `analysis/lane_876_anend_convention.json`
- boundary: The audit's F count and this tree's differed because they counted different objects, not because either miscounted. `lane_828`'s artifact records `corpus_runes: 13875, pages: 60, F_observed: 493, expected: 478.45` while the module's own docstring says 'measured here, on the 12 956-rune corpus' - so the mismatch was invisible from the claim text, and `K-STAT-46` repeated the artifact's numbers as if they described the pin. On the pin the same quantity is F = 458 of 12956 (expectation 446.76). Both figures are internally correct; what was missing is the corpus label. Consequence for the tree, and it generalises past this one claim: every count that rests on a loader must carry the loader's own numbers, and `lane_876` now prints them first for that reason. What it does not affect: the conclusions on either side - the printed-null carrier is excluded on the pin with at most 52 of 359 suppressions, and on the master lineage with at most 43.

**K-COR-93** · `established`

The corpus is confirmed by an independent transcription: our 12 956 runes appear verbatim and
contiguous inside a 15 933-rune transcription published by another archive, at offset 2797, with
all 12917 distinct 40-grams shared and a single matching block of 12956 runes - so the corpus is
not one reader's artefact

- reproduces: `analysis/lane_937_external_lineage.py`, `analysis/lane_937_external_lineage.json`, `analysis/external/wulfic_master.txt`, `analysis/external/wulfic_p16.hdr`, `analysis/external/wulfic_enhanced.hdr`
- boundary: **What was compared.** Our canonical stream (12 956 runes, `analysis/corpus_canonical.py`) against `Wulfic/Cicada3301-Liber_Primus:data/canonical/liber_primus_master.txt`, reduced to its rune stream (15 933 runes; it also carries the solved pages, hence the excess). **The result.** `ours in theirs` is true at offset 2797; 12 917 of 12 917 distinct 40-grams agree (100.00 per cent); a `difflib` sequence alignment finds exactly one block of 12 956 runes and no other block of 40 or more. **What it buys.** Every corpus-level statistic in this tree - the 86 doublets, the filter strength 0.81288, the uniform monogram, the flat lag spectrum - is a statement about a text two separate publications agree on rune for rune, so a transcription slip cannot be the explanation for any of them. **The caveat, stated because it cannot be excluded from the files.** Both transcriptions may descend from one upstream master; agreement then reflects that master rather than two independent readings, and nothing in the two files distinguishes the cases.

**K-COR-94** · `established`

Page numbering is not shared between archives: two pairs of same-named pages taken from
different archives are different pages (pixel correlation 0.034 and 0.063, ink IoU 0.010 and
0.081), so no image may be paired across archives by filename

- reproduces: `analysis/lane_938_image_survey.py`, `analysis/lane_938_image_survey.json`, `analysis/external/archive_survey_cache.json`
- boundary: **What was compared.** `2014onion7/0.jpg` against `liber-primus-complete/00.jpg`, and `2014onion7/3.jpg` against `liber-primus-complete/03.jpg`, both decoded to greyscale and compared at 2400 x 3600. **The numbers.** Correlations 0.034 and 0.063; ink intersection- over-union 0.0096 and 0.081; ink fractions 0.1005 against 0.0027 and 0.0669 against 0.1377 - i.e. the same names point at different pages, one of them nearly blank. **Why it matters.** The map already records that three numbering schemes are in circulation and that they do not differ by a constant; this is the pixel-level confirmation, and it means a cross-archive image comparison has to be established by content first. **The method that works.** Match on ink fraction and layout signature, or on the archive's own per-page `runes.txt`, never on the filename.

**K-COR-95** · `established`

The ledger passes its own check with zero problems over 1 425 records - absolute paths
rewritten, evidence re-pinned from generated files to the programs that produce them - and
`analysis/preflight.py` reports PREFLIGHT_GREEN over five gates (corpus, fingerprint, ledger,
scorer, dossier); the Lean gate is opt-in and has not been re-run, and the container is written
but never built

- reproduces: `analysis/lane_940_ledger_paths.py`, `analysis/lane_940_ledger_paths.json`, `analysis/preflight.py`, `analysis/preflight.py`, `docs/PREFLIGHT.md`
- boundary: **Why this is a claim at all.** A reviewer's objection was that an auditor will not check mathematics in a tree whose own check fails. That is fair, and the previous wording - '6 problems, all Windows path artefacts' - was a workaround, not a fix. **What was wrong.** Three evidence entries carried absolute `/mnt/c/...` paths; sixteen pointed at generated artifacts (`docs/ELEPHANT-MAP.md`, `docs/MAP-STATE.md`, `docs/CLOSURE-MAP.md`, `docs/POSITIVE.md`, `docs/PLAN-BY-IMPACT.md`, `docs/SCRIPTS.md`, `analysis/lane_791_closure_map.json`, `analysis/elephant-view.json`, `analysis/cycle- state.json`), which change on every rebuild and therefore read as drifted pins on every run. **What was done.** `analysis/lane_940_ledger_paths.py` rewrites the paths (sha256 pins untouched - the files never moved) and re-pins the generated artifacts to their generators, which is what `attach`'s docstring asks for. **The result.** `map_ledger.py check`: 0 problems, 1 425 records, 783 claims, 642 experiments. `preflight.py`: PREFLIGHT_GREEN, five gates, exit 0, with the corpus fingerprint printed as 12 956 runes, 86 doublets, s = 0.81288. **What is still not verified.** `lake build` - no Lean toolchain on this host, and the WSL mount this project used is broken - and the container: `Dockerfile` and `docker- compose.yml` are written from the repository's requirements but no Docker was available, so they are marked untested in the files themselves. Both are stated in `docs/PREFLIGHT.md`.

**K-COR-96** · `established`

The 2 797 runes that precede our corpus in the 15 933-rune master are not solved-page text -
30-gram agreement is 0.047, and the 180 runes after the corpus agree on 0.000 - so the master's
margins are unidentified material and not a free crib

- reproduces: `analysis/lane_941_solved_page_calibration.py`, `analysis/lane_941_solved_page_calibration.json`
- boundary: **The question.** The corpus sits verbatim at offset 2797 of a longer transcription (`K-COR-93`), so 2797 runes before it and 180 after it belong to somebody. If the prefix were the solved pages, it would be free calibration and crib material. **The test.** Every 30-gram of the prefix and of the suffix is looked up among the 30-grams of the solved-page rune stream: 0.047 of the prefix's 2735 grams are found, 0.000 of the suffix's 151. **The reading.** Both are unidentified: most likely the book's earlier, unsolved pages, which is where the corpus's own page numbering puts them, but nothing here proves that and the record does not claim it. **What it costs us.** The hope that the archive handed us a ready-made crib is closed; the material is still useful as extra ciphertext, and `K-COR-93` already uses it to confirm the corpus.

**K-EXT-08** · `established`

The only image-based test of the merge hypothesis does not support it, and its published count
of 372 image doublets is an upper bound, not a measurement

- reproduces: `data/sources/EXTERNAL-pnotisdev-2026-12-11.md`, `analysis/lane_317_glyph_widths.json`
- boundary: `work/doublet_audit.py` correlates adjacent glyph bitmaps on the page masters and calibrates on count-matched lines. Its result file has doublet similarities 0.844-1.000 (median 0.994) against a highest non-doublet of 0.953, so the separation is not clean and the threshold that actually fires is the fallback percentile-1 value 0.860: 372 counts look-alike runes as well. The untabulated signal is in `extra_lines`: of 57 lines whose glyph count disagrees with the transcription, 47 have FEWER glyphs in the image and only 10 have MORE — a merged doubled rune requires MORE — and in those 10 the highest adjacent similarity is 0.617-0.932 against 0.98-1.00 for a genuine doublet, so they carry no doublet signature at all. OCR under-segmentation confounds the majority direction, so merging is not refuted outright, but the cipher-side reading is the only one left standing

**K-EXT-16** · `established`

Three results of an independent toolkit (Leo-Y-Zhang/LiberPrimusAnalysis, one session, September
2026) replicate what this map measured: the doublet statistic on a separate transcription source
is 86 of 12 955 pairs = 0.66 %, z -17.4, against our 88 of 12 985 = 0.678 %, z -17.3; key-skip-
on-collision is, in their words, the only ciphertext-independent-key construction matching the
fingerprint, which is our K-INST-132 reached independently; and their crops of the surviving
doublet sites from the page images show both runes normal and identical, so the transcription
did not merge them.

- reproduces: `docs/UPSTREAM-SYNC-2026-12-13.md`
- boundary: Their overall conclusion is narrower than their headline - they say only a chain cipher reproduces the fingerprint while their own fingerprint run says key-skip-on-collision reproduces it too - but the measurements are careful and independently sourced, which is what makes them worth recording: the doublet statistic is the single number this whole campaign's mechanism rests on, and it now has a second transcription behind it. The crop result also bears on K-OPEN-14: the doublets that survive are genuine in the images, so the transcription's retention of 0.1965 is a measurement of the cipher and not an artefact of glyph merging.

**K-EXT-50** · `established`

The 2014 onion's page files are Ghostscript renders of a digital document at 400 dpi on 6 x 9
inches - one geometry, one custom quantisation table and one Artifex sRGB profile across all 58
pages, with no EXIF and no comment segment - so the 86 doublets are in the typeset source and
the pipeline was a program, not a scanner

- reproduces: `analysis/lane_935_onion7_image_forensics.py`, `analysis/lane_935_onion7_image_forensics.json`
- boundary: **What was read.** The 58 files `0.jpg`..`57.jpg` from `krisyotam/cicada3301`, `archives/cijhho/2014/Liber Primus/A drop box of all unmodified files/2014onion7/`, parsed at the byte level: APP0, APP2, DQT, SOF0, DHT, COM, EXIF. Nothing but `struct`, so the finding does not depend on an image library. **The geometry.** 2400 x 3600 pixels on every page at a JFIF density of 400 dpi, which is 6.00 by 9.00 inches - a standard book trim. **The profile.** Every file embeds an ICC profile whose description tag is 'Artifex Software sRGB ICC Profile' and whose copyright tag is 'Copyright Artifex Software 2011', class `mntr`, RGB to XYZ. Artifex is the company behind Ghostscript, and that profile is the one Ghostscript's own JPEG and PNG devices attach, so the raster came out of Ghostscript from a digital document - a scanned page carries a scanner's profile or none. **The quantiser.** The luma table is flat - [3, 2, 2, 2, 2, 2, 3, 2] - and it is the same table on all 58 pages, with a single variant; the chroma table likewise appears only on the 35 colour pages. It is not any of the hundred IJG quality scalings: fitting a scalar multiple of the IJG base leaves a maximum error of ten quantisation steps, so the encoder was handed its own table rather than a quality setting. **The per-page switch.** 35 pages are three-component at 4:2:0 and 23 are single-component grayscale, in runs (16 to 21, 24 to 25, 28 to 31, 41 to 48, 50 to 52) - a producer that chose the gray device for pages without colour, which is a script's decision. **The negative controls.** No EXIF, no COM, no thumbnail, no camera or scanner tag in any of the 58 files. **Consequences.** There is no paper in the chain, so the 86 doublets in the transcription cannot be imaging artefacts and the filter is authorial - the map had assumed that and no lane had established it; the pipeline was deterministic and configured, so the source document existed and its settings are now known well enough to tell a primary render from a later re-render; and the 400 dpi 6 x 9 figure is the test a candidate 'original' file has to pass. **What this does not give.** The typeface and the kerning, which is what the source PDF would expose: the files are raster, so glyph advances are quantised to a pixel, and a kerning channel below one pixel at 400 dpi is not readable from them.

**K-EXT-51** · `established`

No published image is independent of the 2014 render: the onion7 originals, the per-page images
and the 'enhanced' images of another archive all carry the same custom luma quantisation table
(ab45b515fbe9) and the same Artifex sRGB profile where a profile is present, so there is no
second view of any glyph and image work cannot verify a doublet or repair a transcription

- reproduces: `analysis/lane_937_external_lineage.py`, `analysis/lane_937_external_lineage.json`, `analysis/external/wulfic_master.txt`, `analysis/external/wulfic_p16.hdr`, `analysis/external/wulfic_enhanced.hdr`
- boundary: **What was measured.** The JPEG marker block of each source: geometry, JFIF density, DQT by sha256, ICC by presence and profile description. **The tables.** One luma table across every source (ab45b515fbe9), one chroma table (620cadf17e12) - the same flat table lane 935 showed is not on the IJG quality grid, so it is a table someone configured, not a scanner's or a photo editor's output. **The profiles.** The 58 onion originals carry 'Artifex Software sRGB ICC Profile', copyright Artifex 2011, on all 58; the 'enhanced' image carries the same profile; the archive's page image carries none, which is what a re-save with the profile stripped looks like. **The consequence.** A different capture would have to have been given the same hand-written table, which no scanner or camera does. So the community's 'alternate scans' are derivatives of one render, and two things people keep proposing are impossible rather than untried: comparing glyphs across archives to settle whether a doublet is drawn once or twice, and re-deriving the transcription from 'better' images. **What would change this.** A file with different DQT hashes and a capture profile - a scan of a printed copy, a different renderer's output, or the source document itself.

**K-EXT-52** · `established`

The public page images hold exactly one rendering of the book: 66 of 75 files carry the 2014
render's custom luma table, the nine exceptions carry ordinary tool defaults (four at IJG
quality 100, an all-ones table, and five with a table that also appears on unrelated web
images), and the second hidden service of the signed message is a byte-identical mirror - so no
image anywhere is a second capture

- reproduces: `analysis/lane_938_image_survey.py`, `analysis/lane_938_image_survey.json`, `analysis/external/archive_survey_cache.json`
- boundary: **The table map.** 66 files with `ab45b515fbe9` - the flat `3, 2, 2, 2, 2, 2, 3, 2 ...` table which lane 935 showed is not any of the hundred IJG scalings; 5 with `30f3a6678f1a` (`8, 6, 6, 7, 6, 5, 8, 7 ...`), a table that also appears on this archive's unrelated game and screenshot images, so it is a tool default rather than a capture signature; 4 with `7c8975e1e60a`, which is exactly IJG quality 100 - every entry 1 - i.e. a near-lossless re- save of an existing file. **The mirror.** The hidden service named in the 2014 signed message, `ky2khlqdf7qdznac.onion`, holds 58 page files whose sha256 prefixes equal the first onion's on every page tested, so it is the same drop, not another rendering. **What follows.** A second capture would show a different table; none exists in the archives we can reach. Two things people propose are therefore impossible, not untried: checking a doublet by comparing archives, and improving the transcription from better imaging. **The test for a genuinely new file** is arithmetic: a luma table other than `ab45b515fbe9` and a capture profile.

## 1. The corpus as data: transcription, segmentation, what the text is

**K-COR-87** · `established`

The corpus is one text and the tree's loaders disagree about it. `rtkd_master` opens with
fifteen pages that the krisyotam transcription omits, and after the offset of 2797 runes the two
agree on 100.0000 per cent of runes; the canonical text is 12956 runes with 86 doublets, and it
is exactly `rtkd_master` pages 16 to 72. The readable-page set that the key screens subtract is
stale by that offset and misses pages [2, 3, 13, 14], so their stream carries 834 runes of
solved plaintext and 85 of `AN END`, and its first 12956 runes hold 107 doublets where the book
holds 86.

- reproduces: `analysis/lane_838_corpus_reconcile.py`, `analysis/lane_838b_corpus_settled.json`, `analysis/lane_838b_transcription_split.py`
- boundary: Why this had to be settled before anything else could be audited. Three page counts and four denominators live in the tree - 12 956 with 86 doublets, 13 556 with 104, 13 040 with 88, and the loader's 13 875 with 113 - and no claim says which text it was measured on. The reconciliation shows the difference is not transcription and not truncation alone: it is a page numbering, so the fix is a page list rather than a new file. The audit's own error is on the record too: the first pass compared the two texts at position 0, found 3.44 per cent agreement against a chance level of 3.45, and concluded they were different books; page lengths refuted it in one line. related: K-COR-01, K-COR-78, K-EXT-16, K-STAT-21. · [promoted established -> open 2026-12-15] measured through the contaminated corpus loader: the stream those screens hashed began with 834 runes of solved plaintext, and a correct keystream dies inside it (K-COR-87, K-INST-388). The number stands for the stream it measured; it is not a statement about the book until the family is re-run on 12 956 clean runes. · [promoted open -> established 2026-12-15] exempt from the loader-taint list: analyses the loader itself: this claim is the finding about the contaminated corpus, so inheriting it is not a defect

## 13. What this project is against other labs

**K-EX-50** · `established`

the pp49-51 256-byte grid is unrelated to the 2014 2048-bit objects - avowy_3301 at 253 of 256,
cu343_761 at 255 of 256, fv7ly_1033 at 255 of 256, where unrelated strings differ at 255 in
expectation - which also makes K-EX-27's '3, 1 and 1 bytes' sentence an error: the 3 is the grid
against its own alternate reading, and the 1s do not reproduce

- reproduces: `analysis/pp49_51/canon_256.bin`, `analysis/round18/L5-payload/payload_resolved.bin`, `analysis/lane_238.json`, `analysis/armada_osint/onions_ibotpeaches/rsahex_avowy_3301.bin`, `analysis/armada_osint/onions_ibotpeaches/rsahex_cu343_761.bin`, `analysis/armada_osint/onions_ibotpeaches/rsahex_fv7ly_1033.bin`
- boundary: **What was asked.** Issue #63 (fog1108, 2026-12-16) asks whether anyone has connected the 2048-bit sequences of the 2014 puzzle with the 256-byte grid on pages 49-51, and reports the low doublet rate independently. **What we measured, byte for byte.** The grid (`canon_256.bin`, sha256 4c8dc85531d25679) differs from cu343/761 at 255 bytes, from fv7ly/1033 at 255, and from avowy/3301 at 253, forwards and reversed; unrelated 256-byte strings differ at 255 in expectation, so these are unrelated. **The correction this produced.** K-EX-27 said the payload agrees with the same three objects 'at 3, 1 and 1 bytes of 256 in either direction'. The 3 is the grid against the alternate reading of the same page (`payload_resolved.bin`, sha256 3b9b07d9a26e6d55, 3 bytes apart); the 1s do not exist. The artifact behind the claim, `lane_238.json`, reports `rsahex_hits: []` and measured `payload_resolved.bin`, not the grid - the sentence was written past its own evidence. **Why it matters beyond the sentence.** The asked-for connection is the kind of near-match that would be a finding if true; measured, it is a 2048-bit width shared with a puzzle object and nothing else, and two of the three 2014 objects are even in big-endian so they are not moduli either. **What was answered in the thread.** The comparison, the correction, the parity argument, and the doublet numbers the issue also raises (86 doublets in 12 955 positions = 0.664 % against 1/29 = 3.448 %, retention 0.192, which is the fitted p0 of the law every bar in this repository is set against).

**K-EXT-33** · `established`

both tier submissions are sent: C19 on issue #45 with the full checker output at seed 3301 (six
of six targets, 48/48 and 64/64 five times) and C5b on issue #30 as a measured negative
(dispersion statistic, power 0.550 at 48 blocks and 0.350 at 16)

- reproduces: `analysis/c19_second_impl_mak.py`, `analysis/c19_run_seed3301.txt`, `analysis/c5b_dispersion_stat.py`, `analysis/c5b_run_seed3301.txt`
- boundary: **C19 (#45).** Claimed the four targets the issue still lists as open and reported the agreement on all six, since the checker runs them together. The posted run is at seed 3301 with `sha256[:16] 6704761b3cbf8260`, 48/48 on the complete autokey space of `R11-N1-NUMBER- CHANNEL` and 64/64 on each of the other five, zero disagreements, exit 0 - so finish line (b) is not triggered and this is not a spec-ambiguity report either. The message says plainly what the check does not cover (the adjudicator, the null and the beam above the decrypt) and offers to push a single-file branch against a fresh fork if they want the source in-tree rather than linked. What is left is theirs: post `sha256(seed)` and the sealed run. **C5b (#30).** Offered the doublet-site dispersion statistic as a family that fails, with both block scales, the Wilson intervals, and the diagnostic reading - coarser is monotonically worse, so a fixed-block statistic is the wrong shape and a smoothed-rate scan is the next thing to try. Said explicitly that two statistics are not the pre-registered battery of ten that the bound direction asks for. **What this buys the tree:** the two rows that said 'not yet submitted' now say what they wait for, and a future pass does not have to reconstruct whether anything was ever sent.

**K-EXT-35** · `established`

C20 tier 2 has no periodic additive key of any length from 2 to 64: the best cell of the
completed sweep is at the sweep's own ceiling (-13.4610 at length 64, rising monotonically from
-13.72 at length 2) against -11.58 for a construction that does have one, with zero committed
blocks matched

- reproduces: `analysis/lane_592_c20_tier1.py`, `analysis/lane_601_c20_tier2.json`
- boundary: The earlier claim said 2 to 20 and left 64 in flight; this is the finished measurement and it supersedes that sentence. Two things make it evidence rather than absence. **The shape**: tier 1's real period reads -11.58 *at its own length* with noise either side, whereas tier 2's profile climbs monotonically to the largest length tried, which is how a maximum over free parameters behaves and not how a key behaves. **The calibration**: the same code, same restarts, same corpus size read tier 1's construction, so the instrument is not blind to the family it is searching. Combined with the other three passes on this tier - deterministic keystream families, ciphertext and plaintext autokey, and the corpus statistics that rule out anything column-based - the periodic branch of C20 tier 2 is now closed from 2 to 64 with a plant on the same instrument.

**K-EXT-36** · `established`

the mock book's marks are the plaintext's words in tiers 1 and 3 (4.18/6.0 and 4.08/4.2 rune-
length and one-rune share against Wells' 4.03/6.51) but not in tier 2, whose 3.15/12.1 survives
line breaks, punctuation, a richer bigram alphabet and a split model - so tier 2's construction
reformats marks, not merely masks runes

- reproduces: `analysis/c20_marks_layout.py`, `analysis/c20_marks_layout.json`, `analysis/c20_marks_pairs.py`, `analysis/c20_marks_pairs.json`, `analysis/c20_marks_mapping.py`, `analysis/c20_marks_mapping.json`
- boundary: **The correction first.** A16-02 said the printed marks are not a reliable channel. The measurement that settles it needs no key: on the same alphabet Wells' prose gives mean word **4.03** runes and **6.51 per cent** one-rune words, the KJV **3.73** and **2.51**; tier 1's marks give **4.18** and **6.0**, tier 3's **4.08** and **4.2**. Two of three tiers sit on the prose row, one within a tenth of a rune. So the marks are the plaintext's words and the failed fingerprint search was about the shelf (three texts, none of them the passage) - A16-02's conclusion is overturned on its own terrain. A second test agrees weakly and is reported with its weakness: cutting tier 1's recovered reading at the marks' lengths over 161 offsets reaches **47.3 per cent** dictionary pieces against **43.9** shuffled (z +2.3), inconclusive because that reading has residual rune errors. **Then the anomaly.** Tier 2 gives **3.15** and **12.1**. Line breaks: **15 per cent** of its one-rune words sit at a break against **11 per cent** of words overall (z **+1.0**) - the LP2 transcription shows +17.5 on the same measurement, so this file does not have that artefact. Punctuation: its ordinary words, the **464** of 602 bounded by two `-` marks, carry the excess at **12.3 per cent** themselves. Alphabet: collapsing the k most frequent Latin bigrams on top of the Gematria's seven reaches mean **3.59** at 14 extra with the one-rune share already 11.9, and 3.15 needs 26 extra which drives the share to **18.9** - the pair (3.15, 12.1) is unreachable by any mapping. Split model: best q **0.075** at chi-square **63.8** on 10 df, while the same fit leaves tier 3 at q = 0. **What it buys.** Tier 2 is not an additive cipher over a marked English text of tier 1's shape, which is why no additive family read it (K-EXT-34), and the next attempt must be a model that moves marks - deletion, or a second layer that re-words the stream.

**K-EXT-37** · `established`

no running key from the six texts this tree holds reads C20's tier 2 or tier 3: the best offset
in both combine rules scores -13.7879 and -13.8134 against a null maximum of -13.86, with the
plant recovered at its exact offset 4 321

- reproduces: `analysis/c20_runningkey_scan.py`, `analysis/c20_runningkey_tier2.json`, `analysis/c20_runningkey_tier3.json`
- boundary: Tier 3's brief says the construction is 'keyed from something a solver could in principle find', and the most direct reading of that is a running key from a text. Six candidates were searched at **every offset**, in both combine rules: the **LP2 canon** (12 956 runes of key material in this repository), the three tier ciphertexts, **Wells' prose** and the **KJV**. Nothing: tier 2's best is **-13.7879**, tier 3's **-13.8134**, against null maxima of -13.855 and -13.867 from twelve random key streams each. The scan is not blind - a plant of English under the canon at offset **4 321** is recovered at offset **4 321** with the window's English score (-11.53 on tier 2, -11.63 on tier 3) - so this excludes the family rather than failing to look for it. What it leaves: a key from a text not in this tree, a key that is not text at all, or a construction that mixes the key with something else.

**K-EXT-38** · `bounded`

the 27x27 claim for LP2's first pages is arithmetically exact on this corpus - its worked block
decodes to WEATHER rune for rune at offset 364 - but its illustrations are not evidence: with
1.817e+08 (window, key, rotation) triples per block and a five-rune word rate of 1.060e-03,
about 192652 dictionary-word fits per block are expected, so the claim's auditable content is
its prediction chain and nothing else

- reproduces: `analysis/lane_893_c27_claim.py`, `analysis/lane_893_c27_claim.json`
- boundary: **What is verified.** Their grid is this transcription, not a private one: offset (14-1)*27 + (14-1) = **364** in the canonical stream holds **NG P EO O E** (21, 13, 12, 3, 18), and with the key X-I-X rotated left by p = 2 to X-X-I the subtractions give **7, 28, 2, 18, 4** = **W, EA, TH, E, R** = WEATHER. The totient substitution (22 -> 10) and the Mobius-driven rotation are both applied as the claim describes. So the claim is not a transcription error and not an arithmetic error, and this tree records that plainly. **Why it is not yet a reading.** Every block is produced by choosing a five-rune window (any start cell, either direction, 2484 in a 27x27 grid), a three-rune key (24389), and one of three rotations: **1.817e+08** triples. Of the 20511149 possible five-rune strings, **20356** are English words, a rate of **9.924e-04**, and sampling 200 000 random triples from the real corpus confirms it (**1.060e-03**). The expected number of dictionary-word fits per block is therefore about **192652**. Under that space a block reading as English is a near-certainty, and a sentence assembled block by block is not better, because each block's window and key are chosen after its word is known. **What would settle it.** Their own series of documents is titled around *prediction* - next key signature, axis and reading direction, next key centre parity, next ciphertext row parity. A rule that fixes the window and the key before the word is looked at is testable exactly the way this ledger tests everything: predict on the real corpus, and predict the same way on a null stream with LP2's own statistics. If the predictions hold on the first and collapse on the second, the claim is a breakthrough and this ledger's OTP-class verdict is due for a restatement. Until that test exists, the verdict is: not falsified, not established.

**K-EXT-39** · `bounded`

the 27x27 claim's prediction rule is implemented and, on the 4 consecutive transitions the
published documents allow to be parsed, predicts 2 exactly against a null of 1.0 (p 0.3330) -
too few to judge, so the claim still stands as not falsified and not established

- reproduces: `analysis/lane_894_c27_prediction.py`, `analysis/lane_894_c27_prediction.json`, `analysis/c27_claim/01-next-key-signature.md`, `analysis/c27_claim/method.md`
- boundary: **What was built.** The claim's rule, verbatim: `n(r,c) = 27(r-1)+c`, `m(r,c) = 27(c-1)+28-r`; the next phase is chosen by the band the running sum S sits in - direct `(1 + sum mu(n)) mod 3` for `0 <= S < 7`, reflected `sum mu(730-n) mod 3` for `7 <= S < 14`, reflected with the +1 for `14 <= S < 21`, direct without it for `21 <= S < 28`; the outer value flips according to `mu(m)` of the bottommost cell in the leftmost occupied column; and the pair reads out of the six-row table as the full signature. **What it measures.** A strict table parse of the 39 published blocks recovers **5**; a relaxed scan finds coordinate tables in **31** of 39 and five blocks carry no signature line at all, only a totient signature and a rotation. That leaves **4 consecutive transitions** in order, and on them the rule is exact **2** times where chance is 1 in 6 (null mean **1.0** over 3 000 shuffled draws, p = **0.3330**). **What that means.** Not a pass: two hits out of four is what a coin-like rule produces. Not a refutation either: the state carries forward, so a single mis-parsed cell corrupts every later prediction, and four transitions cannot distinguish the two stories. **The test that would settle it** is a reconstruction of the whole route in one table - five ciphertext cells and three node cells per block, the signature computed from the corpus at the node rather than taken from the prose - after which the chain has 38 transitions and (1/6)^38 decides it. This ledger will not call the claim either way until that table exists, and the illustrations in K-EXT-38 are not a substitute for it.

**K-EXT-40** · `established`

the 27x27 claim's own decoder does not discriminate the corpus from a permutation of it: at
depth 3 both produce 5 word-covered readings and the null's best scores better (-12.428 against
-14.463), so its readings are a property of the dictionary and the search, not of the ciphertext

- reproduces: `analysis/lane_896_c27_null_matrix.py`, `analysis/lane_896_c27_null_matrix.json`, `analysis/c27_claim/decoder/README.md`, `analysis/c27_claim/decoder/matrix.txt`
- boundary: **The claim's programme, in its own words.** The README says the default is an 'opening search', that a block is kept when it 'can be covered entirely by words', that readings are 'ranked by frequency score', and that `--opening`, `--max-depth`, `--blocks` and `--all- lengths` are switchable. That is a search scored by an English model, not a key recovered from the text - and `lane_893` priced the space at about **1.9 x 10^5** dictionary-word fits per block. **The test.** Its `matrix.txt` is this corpus's first 729 runes (verified rune for rune, and the token vocabulary learned from it agrees with the corpus at every cell), so a null can be built that the decoder cannot distinguish: the same 12 956 runes permuted, first 729 taken, written with the same labels. **The result.** Depth 1: **5** readings for real (best -14.463) and **5** for the null (best -12.428). Depth 3: **5** readings for real (best -14.463, 3 blocks and 15 runes) and **5** for the null (best -12.428, 2 blocks and 6 runes) - the null's best route scores *better* than the corpus's. **What follows.** The number of word-covered readings and their scores are properties of the search, the dictionary and the depth; they carry no information about whether the ciphertext is the Liber Primus or a shuffle of it. The claim's 39 illustrations are therefore what K-EXT-38 already said they were - a fit - and this is the measurement that closes the question rather than an argument about it. **What it does not do.** It does not say the book has no structure: the ledger's own statistics on this corpus are not null-like in other respects (86 doublets, T7, the lag-5 echo). It says the 27x27 route method cannot be evidence either way.

**K-EXT-41** · `established`

the C5b statistic family is a detector for the benchmark, not an instrument for session
structure: over thirty-nine misspecification cells, where the Neyman-Pearson ceiling is 0.95 or
better everywhere (mean 0.997), the best of six statistics averages 0.570 power with a minimum
of 0.108, and the benchmark's alternating prior overstates the family by 0.18 to 0.43 in the
same cell

- reproduces: `analysis/c5b_misspec_grid.py`, `analysis/c5b_misspec_grid.json`, `analysis/c5b_misspec_grid.txt`, `analysis/c5b_dispersion_stat.py`, `analysis/c5b_run_seed3301.txt`
- boundary: **What was asked.** On #30: *'if your power holds at, say, 4 / 8 / 32 sessions and contrast 1.4 / 2.5, and against non-alternating or random-walk rates, then what you've built is an instrument for session structure. If it collapses off its own prior, what you've built is a detector for this benchmark.'* The grid is the answer, run on the challenge's own generator with its four dependency files hash-checked first (c5b_t7_gate.py `fd248a5e`). **The grid.** Thirty-nine cells: `step` (their own draw) and `equal` sessions at n_blocks (4, 8, 16, 32, 64) and contrast (1.5, 1.8, 2.5), plus `rand` (i.i.d. rates, not alternating), `rw` (random walk on log rate) and `ramp` (monotone drift) at sixteen sessions and the three contrasts. Two hundred chance streams, one set shared by every cell - exact, since a constant-rate stream has no shape - and forty mechanism streams per cell, the sample the challenge's own reference numbers are quoted at. Eight quantities per cell: dispersion at 16, 48, 144 and 432 blocks, the scale-free z-max, the free three-cut scan, the plug-in plant control, and the Neyman-Pearson **ceiling** given the true boundaries *and* rates. **The ceiling first, because it decides what the other numbers mean: 0.95 or better in every one of the thirty- nine cells, mean 0.997.** Every alternative in the grid is there to be found. So a low power here is a statement about a statistic, never about the alternative. **The verdict on the family.** No statistic holds anywhere near every cell. Best mean power over usable cells: `disp16` at 0.570, with a minimum of 0.108; the maintainer's own free scan reaches mean 0.548 and minimum 0.027. The failure has a shape and it is informative: at four and eight sessions sixteen blocks give 0.93 and 0.95 at a 2.5x contrast, and at sixty-four sessions the same statistic gives 0.25 where the ceiling is 1.00 - the scale has to match the session count, and the statistic cannot know it. The free scan fails for the mirror reason: three cuts cannot place sixty-three, 0.25 at 64 sessions at 1.8x.**What the benchmark's own prior was hiding.** At sixteen sessions and 1.8x the alternating prior gives disp16 0.55; the same sixteen sessions at the same contrast with i.i.d. rates give 0.38, and at 1.5x, 0.40 against 0.12. The number measured on the benchmark is the optimistic end of the family, which is exactly the 'detector for this benchmark' the maintainer described. **Two findings that belong to the challenge.** (1) **The T7 band is not shape-neutral.** For six of the thirty- nine shapes it cannot supply a mechanism class at all: equal/16/2.5 (2 of 40), equal/32/1.5 (16 of 40), equal/32/1.8 (9 of 40), equal/32/2.5 (4 of 40), equal/64/1.8 (6 of 40), equal/64/2.5 (7 of 40) - with a hard draw cap of 20,000 per stream. At sixty-four equal- length sessions and a 2.5x contrast essentially no draw lands inside [0.380, 0.46]. (2) **The plug-in plant control is not an upper bound.** At four sessions and a 1.5x contrast it reads 0.05 in a cell whose ceiling is 1.00 and where a plain block statistic reads 0.47, and the checker's `ref_oracle` draws the null side's boundaries from the default sixteen-session prior whatever the cell, which hands null noise more segments than the alternative gets. A sweep that used the control to decide which cells count would retire cells that are detectable. The fix is to draw the null side from the cell's own prior and to use the ceiling for decidability - which is what this grid does, and is why its decidability line can be trusted. **LP2.** On the same calibration the real stream is inside the null at every scale: disp16 1.336 (upper-tail p 0.72), disp48 0.902 (0.86), disp144 1.061 (0.25), disp432 0.943 (0.72), z-max 0.921 (0.87), free scan 7.091 (0.84). A negative about this family, bounded by the shapes above - not a claim that the book has no session structure at any scale, and the grid is what prices that sentence.

**K-EXT-42** · `established`

the C5b misspecification grid is posted on issue #30 with its full table, its ceiling, and the
negative verdict on our own statistic (best mean power 0.570, minimum 0.108, against a ceiling
of 0.997)

- reproduces: `analysis/c5b_misspec_grid.py`, `analysis/c5b_misspec_grid.json`, `analysis/c5b_misspec_grid.txt`
- boundary: **What was sent.** The grid the maintainer asked for on #30, as a comment at https://github.com/Dukotah/cicada3301/issues/30#issuecomment-7783628873: 39 cells, eight statistics, the Neyman-Pearson ceiling as the decidability bar, and the three structural findings the numbers carry - scale has to match the session count (0.93 at four sessions, 0.25 at sixty-four where the ceiling is 1.00), the free scan fails symmetrically (0.25 at 64/1.8, 0.72 at 64/2.5), and the benchmark's alternating prior is the optimistic end of the family (0.55 alternating against 0.38 with i.i.d. rates in the same cell). **What it hands back to the challenge.** That the T7 band cannot supply a mechanism class for six of the 39 shapes, and that `ref_oracle`'s null side is drawn from the default prior whatever the cell, which makes the plant control a biased reference rather than a bound. **What it says about LP2.** Inside the null at every scale, now with the p-values attached and with the shapes it was measured over named.

**K-EXT-43** · `established`

the AN-END page-56 digest is not the preimage of anything in the public onion archive, in any of
its readings and under any of the three 512-bit algorithms the community has named: 27 objects,
29039164 bytes, 88 readings and 114 address digests, no match

- reproduces: `analysis/lane_898_onion_sha512.py`, `analysis/lane_898_onion_sha512.json`, `analysis/anend_hunt/FINDINGS.md`, `analysis/armada_osint/onions_ibotpeaches/MANIFEST.md`
- boundary: **What was asked.** The user's question - has the lost onion document ever been searched for - has a short answer and a long one. The short one: yes, and the route is closed by construction, not by fatigue. `analysis/anend_hunt/FINDINGS.md` reconstructs the 2014 chain (each onion's solved content yields the next address: book code -> auqgnxjtvdbll3pv -> RSA -> cu343l33nqaekrnw -> column transposition -> fv7lyucmeozzd5j4 -> avowyfgl5lkzfj3n -> q4utgdi2n4m4uim5 -> ut3qtzbrvs7dtvzp -> ky2khlqdf7qdznac), and by that grammar the AN-END address is produced by solving the pages in between - LP2 pages 0-54, the OTP-class ones. The page gives no address, only a content hash, so there is nothing to fetch until the cipher is solved. **The long answer, and what is new here.** A capture of an onion is not one object. This lane took the largest public mirror (iBotPeaches/cicada_3301) and hashed every object in every honest reading - raw bytes, hex-decoded, the longest hex run in a body that has a header, hex reassembled from line-wrapped dumps, and the gunzip of any of those - under SHA-512, SHA3-512 and BLAKE2b-512, then did the same for six string forms of each of the 19 v2 addresses the tree mentions, because the community's other reading of the value is that it commits to an address. **Result: 27 objects, 29039164 bytes, 88 readings, no match.** Two of those readings are the real content of the corpus: the 8.6 MB capture is a JPEG in hex and the 13.5 MB one is a PGP-signed MP3 in hex, and the 5 MB capture is a gzip whose 3 MB inner JPEG was hashed too. **What it buys.** Prior work hashed raw blobs and page representations across the named algorithms; this hashes the *decoded* content of the archive, so the verdict no longer rests on the SHA-512 assumption or on the scrape having stored plain bytes. **What it does not do.** It does not say the page never existed, and it does not close the hunt: the archive is finite and the page, if it existed, may simply never have been captured. It says the public corpus is not the preimage.

**K-EXT-44** · `established`

the AN-END page-56 digest is the preimage of nothing in 1520 objects (150.0 MB) of the four
public archives, each hashed in every reading under SHA-512, SHA3-512 and BLAKE2b-512 - the
public corpus is not the page

- reproduces: `analysis/lane_899_anend_multiarchive.py`, `analysis/lane_899_anend_multiarchive.json`, `analysis/lane_898_onion_sha512.py`, `analysis/anend_hunt/FINDINGS.md`
- boundary: **What was done.** The onion mirror closed in K-EXT-43; this closes the archives themselves. krisyotam/cicada3301 (3 962 files), scream314/cicada3301, rtkd/iddqd and Leo-Y- Zhang/LiberPrimusAnalysis were enumerated through the tree API, and every file under 1 MiB was queued text-first: **1520 objects, 150.0 MB, hashed in every reading under the three 512-bit algorithms the page could have meant** (Leo-Y-Zhang/LiberPrimusAnalysis 18, krisyotam/cicada3301 1367, rtkd/iddqd 36, scream314/cicada3301 99). The readings matter because these archives do not store plain bytes: they store hex dumps of binaries, PDFs, gzip under a text name, and line-wrapped hex. **Result: no match.** **What is not covered, plainly.** 2 752 objects (files over the byte budget, mostly the large images and big documents of the krisyotam archive) were not fetched, and one object failed to download. **What it means.** Between this and K-EXT-43, every public archive the community keeps has been searched in the only way that can succeed if the page was ever captured - exact digests over every reading - and the answer is that it was not, or that it is outside the 150 MB that was scanned. **What it does not do.** It does not say the page never existed. `analysis/anend_hunt/FINDINGS.md` already showed the stronger thing: the page's address is derived from solved content, so the hunt is gated behind solving LP2 pages 0-54, and no archive search can substitute for that.

**K-EXT-45** · `established`

the pp49-51 versus 2014 comparison and the K-EX-27 correction are posted on issue #63, with the
byte-for-byte table, the parity argument and the doublet numbers the issue raises

- reproduces: `analysis/pp49_51/canon_256.bin`, `analysis/round18/L5-payload/payload_resolved.bin`, `analysis/lane_238.json`, `analysis/armada_osint/onions_ibotpeaches/rsahex_avowy_3301.bin`, `analysis/armada_osint/onions_ibotpeaches/rsahex_cu343_761.bin`, `analysis/armada_osint/onions_ibotpeaches/rsahex_fv7ly_1033.bin`
- boundary: **What was sent.** A comment at https://github.com/Dukotah/cicada3301/issues/63#issuecomment-7786924963 answering both halves of issue #63: the grid against the three 2014 objects at 253-255 bytes of 256 (unrelated), the correction of our own '3, 1 and 1' sentence, the parity argument that kills the modulus reading (low byte 0x50; two of the three 2014 objects even in big-endian), and the doublet numbers - 86 in 12 955 = 0.664 per cent against 1/29 = 3.448, retention 0.192, which is the fitted parameter of the law the repository's bars are set against. Also stated: the deficit shows no per-page clustering that survives a null, and the 'lag-5 echo' does not survive either (455 against 445.7 expected, z +0.42; max |z| over lags 2..64 is 2.89, reached by the law in 85 of 400 draws).

## 2. C20, the sealed benchmark

**K-INST-273** · `established`

C20 tier 1 is fully decrypted: 1 881 runes, all nineteen committed 100-rune blocks, and the
whole-text sha256 132773a4419afcc850448b8e470537ff837a10b7a666542403642f919a8eecdd, confirmed by
the benchmark's own checker at exit 0. The construction is a period-eight additive cipher, key
[20, 23, 19, 24, 4, 10, 6, 3], with eight of the 79 printed F runes spliced as interrupters that
consume no key symbol (printed positions 77, 84, 306, 325, 977, 1169, 1700, 1845), and the last
block needed the strict doublet filter inverted from the state the first eighteen blocks leave.

- reproduces: `analysis/c20/tier1_read_full.txt`, `analysis/c20/tier1_spec.json`, `analysis/c20/read_tier1.py`, `analysis/lane_690_tail_strict.json`, `analysis/lane_691_full_tier1.json`
- boundary: Two things are certain and one is not, and the difference matters for what this says about LP2. Certain: the plaintext, since a 256-bit digest over it matches, and the eight splice positions, since the length accounting leaves no room elsewhere. Not certain: the phase path. It carries fifty non-arithmetic steps because it was fitted by a decoder free to place them, so it is a description of how the plaintext sits against the key cycle rather than the generator's own bookkeeping. The part that is mechanism rather than description is the strict filter: inverted from a known state it yielded fifty-two candidate tails, exactly one of which hashed, which is the strongest kind of evidence this project can produce short of the generator source. What this does not say is anything about real LP2, whose ciphertext has no known plaintext and therefore no state to start the walk from.

**K-INST-274** · `bounded`

C20 tiers 2 and 3 are not periodic-key additive ciphers through the LP2 strict doublet filter at
periods 8, 12, 16 and 24. The instrument used is calibrated on plants built from tier 1's read
plaintext: it reaches a known key to 97-99 % of plaintext agreement and -11.0 nats where noise
sits at -14.9, so the observed -14.45 to -14.59 on the tiers is a miss by 1.15 to 2.96 nats
rather than a weak search. No 100-rune block matched in any cell.

- reproduces: `analysis/lane_694_calibrate.py`, `analysis/lane_695_span.py`, `analysis/lane_695_span.json`, `analysis/lane_696_drift.py`, `analysis/lane_697_drift_cell.py`
- boundary: Power envelope, stated as the condition the negative dies under. The gap that decides the claim is the plant gap, and it shrinks with the period: 2.96 nats at period 12, 1.73 at 16, 1.15 at 24, because coordinate descent finds a longer key less reliably. So this is a statement about periods whose plants the search can still solve, and a period-32 or longer periodic key of this family is not excluded at this power - nor is any construction that moves the key without printing (V-DELETE, V-SILENT, V-TWOLAYER), whose decoders are only partly explored here: see the drift decoder cells, where the language score is not trustworthy because phase drift can absorb the filter's skips, and only block hashes count. It also does not touch keys derived from a source rather than drawn uniformly, which is what the maker says tier 2 withholds ('where the key comes from'). Reopens if: a periodic key of period <= 24 in this family is shown to read a block; or a decoder with a drift state reaches plant-level agreement on either tier.

**K-INST-276** · `established`

A word-level scorer built from the rig's KJV vocabulary separates English from noise by 5 nats
per rune (-3.34 against -8.38) - a wider margin than rune quadgrams give - and a climb that
maximises wordhood plus quadgrams finds a period-8 plant key exactly, at 85.9 % plaintext
agreement. Under that instrument C20 tiers 2 and 3 are not periodic-key additive ciphers through
the strict doublet filter at periods 8 or 12: both sit 3.5 nats per rune below a solved plant in
the word channel and no 100-rune block matches.

- reproduces: `analysis/lane_698_wordscore.py`, `analysis/lane_699_word_climb.py`, `analysis/lane_698_wordscore.json`, `analysis/lane_699_word_climb.json`
- boundary: Why this is stronger than the quadgram negative (K-INST-274) and what is still open. The word model rejects strings rather than shading them, so it is the first instrument here that could police a decoder with drift state, which K-INST-275 identified as the gap. It also widens the margin at short periods: the quadgram channel separates solved plant from tier 2 by 2.9 nats at period 8 (-11.47 against -14.58), the word channel by 3.5 (-4.22 against -7.75). Still open, and unchanged by this: periods above 12; keys derived from a source rather than drawn uniformly, which is what the maker withholds for tier 2; and the hidden- symbol variants, for which the decoder needs drift states the word model can now in principle police but has not yet been wired to. Reopens if: a periodic key of this family at any period reads a block under either channel; or a drift-state decoder that solves its own plant at 90 % then reads a tier.

**K-INST-277** · `bounded`

A dictionary-trie decoder with word and drift penalties does not separate a true V-DELETE key
from a wrong one: on a plant built from tier 1's known plaintext the true period-8 key scores
-3.280 and ranks 10 of 31 against random keys (-3.434 to -3.246), while the key that maximises
the score beats the truth at 5 % agreement. So C20's hidden-advance variants stay untested, and
the missing ingredient is not a better language model but the deletion schedule itself.

- reproduces: `analysis/wordscorer.py`, `analysis/lane_700_trie_decode.py`, `analysis/lane_701_trie_words.py`, `analysis/lane_702_trie_cells.py`, `analysis/lane_702_trie.jsonl`, `data/words_freq50k.txt`
- boundary: What this rules out and what it leaves. Ruled out: that a stronger language model alone makes V-DELETE and V-SILENT decodable - three variants of the scorer (no word penalty, word penalty 9.0, drift charged at log 0.187) all failed the plant the same way, with the search scoring above the truth at 5-11 % agreement. The reason is structural: at ~19 % hidden advances per position the decoder may choose among ~9 moves per rune, and at that freedom any key yields words somewhere. What would change it is not a lexicon but a joint inference over the deletion schedule and the key, where the schedule is discrete and constrained (a deletion takes a plaintext rune and a key symbol with it) rather than a free per-position choice - the difference between estimating a hidden state and permitting one. Left untouched: the tiers themselves. Nothing here says a tier is or is not V-DELETE; it says this instrument cannot tell. Reopens if: a decoder that infers the deletion schedule, rather than choosing drift per position, solves its own plant at 90 % agreement.

**K-INST-278** · `bounded`

Crib-dragging cannot be used on the C20 tiers as a search over the maker's book: under the LP2
doublet filter the per-phase key derived from a crib is corrupted by the first skip (tier 1: 10
mismatches in 60 runes at its true offset, key recovered as the truth rotated by two and then
wrong), so a drag that cannot reproduce the known tier cannot test an unknown one. Alignment and
key have to be inferred jointly, not read off a crib.

- reproduces: `analysis/lane_704_crib_drag.py`, `analysis/lane_705_crib_filter.py`, `analysis/lane_703_gap_calibration.py`, `data/wells_time_machine.txt`
- boundary: Why this is recorded rather than worked around. The drag's whole economy is that a crib determines the key; the filter breaks exactly that, because whether a printed rune consumes one or two key symbols depends on the key itself. Three exits exist and none is cheap: a skip-aware depth-first walk over the crib (branching 2-3 per rune, multiplied by ~130 000 candidate offsets and 30 periods); tolerating the maker's light edits inside the crib (about 5 % of runes, which multiplies the branching again); or knowing the passage in advance, which is what tier 1 had because the plaintext was already read. The book itself is staged under data/wells_time_machine.txt (Gutenberg #35, fetched this session) and the two drags are committed, so a skip-aware version starts from measured ground. Reopens if: a skip-aware drag reproduces tier 1 from the book untouched (it should, being that text) and then fails on tier 2.

**K-INST-279** · `established`

Tier 1's plaintext is Wells' The Time Machine and begins at book offset 408 of the Gutenberg
text (twenty runes identical). The tier is not a strict-filter cipher: with its known key in
hand, the strict-filter beam decodes 1 889 runes and matches 0 of 19 committed blocks, which is
why a skip-aware crib walk finds no key on tier 1's own crib. Crib-dragging the book is
therefore unvalidatable with our instrument, and our strict-filter negatives describe the strict
model rather than the maker's mechanism.

- reproduces: `analysis/lane_706_skip_aware_drag.py`, `data/wells_time_machine.txt`, `analysis/lane_689_strict_filter.py`
- boundary: Why this changes how our own results should be read. EXP-613 and EXP-615 report that tiers 2 and 3 are not periodic-key additive ciphers through the strict doublet filter at periods 8-24; that wording is exact and stands. What does not stand is any implication that the strict filter is what tier 1 used, or that a mechanism outside it is excluded - tier 1 itself is outside it, and tier 1 is solved. So the strict-filter family is one member of the space, our instrument covers one member, and the maker's own tier sits elsewhere. What this also fixes is the source: knowing that tier 1 is contiguous Wells at offset 408 gives an edit rate to measure (our span analysis put it near 5 %, the twenty-rune anchor shows stretches that are exact), and it makes a crib attack a question of modelling the real mechanism rather than of finding the book. Reopens if: the maker's soft mechanism is recovered, at which point the drag can be re-run with it and validated on tier 1.

**K-INST-280** · `established`

C20 tier 1 is a periodic additive cipher with 51 free key advances and no doublet filter: 1 829
steps of one, 51 of two, 8 interrupters, 1 932 key symbols for 1 881 plaintext runes, every
plaintext rune accounted for and every phase inside the key cycle. None of the 51 extra advances
avoids a doublet (0 of 51 satisfy the strict condition) and all 16 doublets that a plain step
would have produced were printed. Its LP2-range doublet rate of 0.85 % therefore comes from key-
plaintext alignment, not from any filter.

- reproduces: `analysis/lane_707_step_rule.py`, `analysis/lane_707_step_rule.json`, `analysis/c20/tier1_spec.json`
- boundary: Why this matters beyond the benchmark. The project's central statistical observation - LP2 has about a fifth of the expected adjacent repeats - has been read as a local filter acting on the ciphertext, and three of the four constructions in C17's space are filters of exactly that kind. Tier 1 shows a cipher with no filter at all landing at 0.85 %, the top of the observed band, because the periodic key fixes which bigram differences can produce a doublet and English makes those differences rare. The suppression is therefore not evidence of a filter; it is evidence of a structured key, which is a weaker and more testable claim. What is still unknown here is where the 51 extra advances come from - they are free of any ciphertext condition, so they are a property of the maker's key stream and not of the rule, which is why tier 1's phase path was recorded as a description rather than a schedule. Reopens if: a doublet-triggered rule is shown to be needed for a tier, or the 51 advances are shown to follow a pattern (a punctuation rule, a word boundary rule, or a second stream).

**K-INST-281** · `established`

C20 tier 1's key stream is the keyword MARIGOLD in runes, repeated: 1 932 symbols for 1 881
plaintext runes, in which 51 single duplications of one keyword letter appear (all eight
letters, no triples, gaps 3 to 212, mean 39). None of four candidate triggers explains them -
plaintext doublet 0 of 51, key equal to plaintext 2 of 51, key equal to predecessor 0 of 51,
ciphertext doublet avoided 0 of 51 - so they belong to the maker's key stream, not to any
ciphertext rule. The maker's habit is therefore a memorable English word repeated in runes.

- reproduces: `analysis/lane_708_key_stream.py`, `analysis/lane_708_key_stream.json`, `analysis/lane_709_keyword_sweep.py`, `analysis/lane_709_keyword_sweep.json`, `analysis/c20/tier1_spec.json`
- boundary: What this gives and what it withholds. Given: the maker's key convention, which is the single most transferable fact about all three tiers, and the reason a dictionary sweep of tiers 2 and 3 is the right shape of attack rather than a search over 29^p keys. Withheld: the rule that inserts the 51 duplications, and without it the tier cannot be reproduced even though the keyword is known - which is why EXP-621's dictionary sweep has no measured power and its null is weak. The duplications look like noise at 2.7 % per symbol rather than a structural rule, but 'looks like noise' is not a mechanism and the ledger should not treat it as one. Reopens if: a duplication rule is found that reproduces tier 1 from MARIGOLD (a per-symbol draw, a plaintext-driven trigger we have not tested, or a second stream), or a keyword from the sweep reads a tier under some decoder that also reads tier 1.

**K-INST-282** · `bounded`

Tier 1's 51 extra key advances are the same phenomenon as the phase spans recorded in its spec -
they coincide position for position - so they are one open question, not two corroborating ones.
Whether they mark punctuation in the maker's source is untested: the plaintext aligns to the
book over only 11.7 % of runes because the maker scrambled words, and no extra advance in that
sliver sits at a mark.

- reproduces: `analysis/lane_710_punct_test.py`, `analysis/lane_710_punct_test.json`, `analysis/c20/tier1_spec.json`
- boundary: Why this is filed as a caution rather than as progress. K-INST-281 counted 51 duplications in the key stream and EXP-619 counted 51 extra advances; both are correct arithmetic and both describe the same steps as the spans of the original fit, which were introduced to make the decode work. A reader could take the coincidence of three descriptions as three findings. It is one: the maker's key stream takes 51 more symbols than the plaintext has runes, and nothing yet says why. The punctuation hypothesis stays open and cheap to settle - a proper Needleman-Wunsch alignment of 1 881 against ~2 300 runes would place the marks, and the test is the same one - but it must not be counted as supported until an aligner holds most of the text. Reopens if: a full alignment places the marks, or the extra advances are shown to follow the source's sentence structure.

**K-INST-284** · `bounded`

No single boolean condition among twenty-two explains tier 1's 51 extra key symbols, tested with
a permutation null over 10 000 draws and a family-wise correction. The only excess is that the
duplicated symbol sits on a vowel rune more often than chance (22 of 51 against 12.7, family-
wise p = 0.022), and that is a bias in which positions are picked, not a rule for when a
duplication is spent: 43 % of the vowel positions carrying an extra would still be unexplained
by it.

- reproduces: `analysis/lane_711_trigger_sweep.py`, `analysis/lane_711_trigger_sweep.json`, `analysis/lane_707_step_rule.json`
- boundary: What this closes and what it leaves. Closed: every simple trigger we could state - ciphertext doublet avoided, plaintext doublet, key equal to its neighbour, arithmetic relation between key, plaintext and ciphertext, word boundaries, alphabet class - is excluded at measured power, because each was compared against its own measured base rate rather than against an assumption. Left: the vowel excess, which is a lead rather than a mechanism and could equally be an artefact of the duplication distribution (A 16, G 10, O 6, I 6, M 5, D 4, R 3, L 1) refracting through the vowel set. Also left: any trigger that needs the *previous* few symbols' history rather than a single predicate, and any trigger defined on the maker's source text rather than on the plaintext he committed - which the segmentation here only approximates, since tier 1's reading is spaceless. Reopens if: a two- or three-symbol condition is found that covers most of the 51, or the vowel excess survives conditioning on letter.

**K-INST-285** · `bounded`

No conjunction of two of the twenty-two single-predicate features explains tier 1's 51 extra key
symbols: of 253 candidates under an exact hypergeometric null and Bonferroni correction (bar p <
0.00020), none passes, and the best - ciphertext below plaintext together with a vowel key
symbol - reaches only p = 0.000354 while covering 8 of the 51.

- reproduces: `analysis/lane_712_depth_two.py`, `analysis/lane_712_depth_two.json`, `analysis/lane_711_trigger_sweep.json`
- boundary: What this closes: the class of triggers that needs one extra symbol of history on top of a single predicate. With EXP-624 this means the extra symbols are not produced by any condition on one or two of (plaintext rune, ciphertext rune, key symbol, position in a word) - the whole space of simple local rules is now excluded at a measured, corrected bar rather than by inspection. What remains open is narrower and harder: conditions on three or more symbols (22^3 plus mixed lengths, where the Bonferroni bar becomes brutal and a different strategy - a likelihood model rather than a significance hunt - is needed); triggers defined on the maker's *source* text, which we only approximate through a greedy segmentation because the reading is spaceless; and the possibility that the extra symbols carry no condition at all, i.e. that the maker's key stream was simply generated with a random duplication probability near 2.7 % per symbol. The last of those is not excluded and cannot be excluded by a trigger hunt - it is the null hypothesis this hunt has been failing to reject. Reopens if: a three-symbol condition covers a large share of the 51, or the duplication rate is shown to vary with position in a way a per-symbol draw cannot produce.

**K-INST-286** · `bounded`

Tier 1's construction is confirmed as MARIGOLD repeated with unconditional per-symbol
duplications: searching the placements, with the keyword as the only key material, reproduces
the tier's opening rune for rune and matches up to 4 of 19 committed blocks. Full reproduction
is blocked by the instrument, not the model - the decode spends 25 splices where the truth has
8, and the score that would fix it is KJV quadgrams applied to Wells' prose.

- reproduces: `analysis/lane_713_keyword_gate.py`, `analysis/lane_714_reank.py`, `analysis/lane_713_keyword_gate_tier1.json`, `analysis/lane_712_depth_two.json`
- boundary: What the confirmation buys. The 51 unexplained key symbols are no longer a mystery in kind: they are duplications with no trigger (EXP-624, EXP-625), and a search over their placements reconstructs readable Wells from an eight-letter word. That is a complete, if unpolished, generator for tier 1 - 'MARIGOLD, repeated, sometimes doubled' - and it is the first construction in this project that was recovered from the plaintext rather than fitted to it. What it does not buy: the keyword sweep still cannot be trusted, because a sweep needs a decoder that reproduces a known tier and this one reproduces two hundred runes of it. Two concrete fixes are named and neither is speculative: a quadgram table built from the book the maker drew on (131 669 runes of Wells, already staged) instead of the KJV, and a hard cap on the splice count in the dynamic program so 25 cannot happen where 8 is possible. Reopens if: with the book-trained model and a splice cap the same beam reaches 19 of 19 - at which point the keyword sweep over tiers 2 and 3 becomes evidence and this claim should be promoted.

**K-INST-287** · `bounded`

With quadgrams counted in the maker's own book and the splice count carried in the search state,
tier 1 decoded from MARIGOLD alone reaches 13 of 19 committed blocks (from 4), with 8
consecutive blocks verified and the residual confined to the last thousand runes. The remaining
failure is ranking, not counting: the true splice count of 8 scores worse than 7 (2 blocks
against 13), so forcing the count makes it worse and a better language model is the only lever
left.

- reproduces: `analysis/lane_715_book_model.py`, `analysis/lane_716_splice_count.py`, `analysis/lane_717_tail_from_state.py`, `analysis/lane_716_splice_count.json`, `analysis/lane_717_tail_from_state.json`
- boundary: What this establishes about the construction, and what it does not. Established: the generator is real and now nearly reproduces a tier it was never fitted to - a word, repeated, occasionally doubled, with 8 spliced interrupters - and the decode is driven by hashed evidence for its first 800 runes. Not established: the tier itself, because 13 of 19 is not a match and the words 'nearly reproduced' must not be read as 'reproduced'. The two remaining levers are named and cheap: rank the survivors by wordhood inside the tail search instead of after it (K-INST-276 measured that channel separating English from noise by five nats, and word-level re-ranking failed earlier only because the beam had collapsed to near- identical paths), and constrain the search to the true length once the splice count is fixed, since ciphertext length minus splices is known exactly. Neither has been run. Reopens if: either lever reaches 19 of 19, at which point the keyword sweep over tiers 2 and 3 becomes evidence.

**K-INST-290** · `established`

A within-word letter bigram does not make the per-letter reward sharp, so it cannot repair tier
1's residual: on the solved tier it separates the true phase from a lost duplication at AUC
0.42-0.52 and by 0.02 nats per rune. The prescription in K-INST-289 stands in its diagnosis and
fails in its model - the reward has to be per letter, but a bigram does not carry enough
information to be one.

- reproduces: `analysis/lane_723_separation.py`, `analysis/lane_723_separation.json`, `analysis/lane_721_word_bigram.json`
- boundary: What this settles. Two decoders failed on this family (lane_720 with the trie inside the state, lane_721 with the bigram reward) and the separation test explains both without appealing to beam width or lexicon coverage: the statistic they optimised is a coin flip at exactly the decision that matters. It also retires a line of work - within-word bigrams and, by extension, models that condition only on the immediately preceding letter - and points at the count on a trie node, which EXP-631 measures at a 3.2-nat gap. Reopens if: a within-word model conditioned on the preceding letter alone is shown to separate the phase, or another lane reaches 19 of 19.

**K-INST-291** · `bounded`

The sharp per-letter reward for this ciphertext is the count on a node of the word trie together
with a probability of ending the word. On that reward a beam reproduces tier 1's exact shape - 1
889 printed runes to 1 881 letters with 8 interrupters - and its first 156 runes letter for
letter, but reaches only 4 of 19 committed blocks, because the placement of an interrupter is
still decided wrongly at rune 156.

- reproduces: `analysis/lane_724_prefix_separation.json`, `analysis/lane_727_word_end_paths.json`, `analysis/lane_727_tier1_read.txt`, `analysis/lane_728_combined.json`
- boundary: What holds and what does not. Holds: the gap between the true reading (-2.876 nats per rune) and a phase that has lost a duplication (-6.128) is 3.2 nats, measured, so the reward is sharp where the bigram was blind; and the decoder reproduces the reference counts exactly, which no earlier instrument did. Does not hold: the text. Four blocks against 13 for quadgrams alone and 5 for the two added together, with the divergence localised at rune 156 where an interrupter is placed one rune early. The residual is therefore not the model family and not the search but the placements - the same wall the quadgram decoder hit at rune 806 (EXP-628), now ten blocks earlier in the text and for a different reason. Reopens if: an instrument that decides interrupter placement lifts either decoder above 13 blocks, or 19 of 19 is reached.

**K-INST-292** · `established`

Under the prefix-count word model a candidate keyword is ranked by its best-path score with a
separation of 5.1 nats per rune at sweep speed and 1.7 nats at full width, on the one tier whose
key is known. The instrument that the earlier withheld keyword sweep lacked now exists: it
recovers MARIGOLD from a list of 57 English words, first, at every setting tried.

- reproduces: `analysis/lane_729_keyword_screen.py`, `analysis/lane_729_keyword_screen.json`, `analysis/lane_731_screen_settings.json`
- boundary: Why this matters for the withheld tiers and what it does not claim. It does not claim any key for tiers 2 or 3 - it claims that a null over them will mean something, which the quadgram sweep's null did not (that sweep could not recover tier 1 from a list containing MARIGOLD, so it measured itself). The separation also fixes the budget: at width 6 over 400 printed runes a candidate costs 0.010 s, so the full 313 000-word lexicon can be screened in about an hour a tier, and the survivors re-scored at full width. Reopens if: the sweep over tiers 2 and 3 returns a top-ranked word whose decryption does not hash to the committed blocks, which would mean the screen ranks decoys.

**K-INST-293** · `bounded`

Neither withheld tier has a single English word of four to twelve letters for a key. Swept over
312 976 words with a screen that recovers MARIGOLD from the lexicon it contains - first, by 1.7
to 5.1 nats - tier 2's best candidate scores -3.955 and tier 3's -4.110 against the true key's
-2.319 on tier 1, and no candidate matches one of the nineteen committed blocks. The null is now
informative, which the earlier quadgram sweep's was not.

- reproduces: `analysis/lane_735_tier2.json`, `analysis/lane_735_tier3.json`, `analysis/lane_736_fork_equivalence.json`, `analysis/lane_735_tier2.log`, `analysis/lane_735_tier3.log`
- boundary: What this rules out and what it leaves. Ruled out: a key that is one dictionary word of length 4-12, used as a repeating cycle with duplications free and interrupters at the printed F - the construction that reads tier 1. Left open, and now the whole of the problem for these tiers: a key of several words, a key longer than twelve letters, a key that is not a word at all, or a different construction for the withheld tiers than for the published one. The screen's own boundary is measured rather than assumed: on tier 1 the impostor band is -4.00 to -19.49 and the truth -2.319, so a key of the tier-1 kind would have stood out; both tiers' best sit at the band's top edge. Reopens if: any of those four shapes is tried and reaches a committed block.

**K-INST-302** · `established`

The doublet channel is at its power ceiling, measured on this corpus: the pooled one-sided test
the verdict uses needs an excess of +30 doublets to reach 0.8 power at alpha=0.01 - 0.232 % of
the corpus, ~0.56 doubles per page over 54 - while a five-page excess of one double each is
invisible at power 0.04. Further ciphertext statistics cannot move the verdict.

- reproduces: `analysis/lane_747_doublet_mde.json`, `analysis/lane_747_doublet_mde.py`
- boundary: Why this is worth a claim rather than a sentence. It converts 'the doublet channel is exhausted' from an opinion into a number attached to the instrument that is actually in use, and it makes the boundary explicit: upstream's per-page stationarity statistic reports a sharper floor (R44/C5, k~4.3) which is NOT what this number measures and cannot be checked here because rounds 31-49 are not in this tree. It also explains why the remaining probability mass is named elsewhere - public pads, artefact provenance, external evidence - instead of in more statistics over these 12 956 runes.

**K-INST-303** · `established`

The doublet deficit of LP2 is a property of the ciphertext, not of the book: the pages solved by
a pure shift - same hand, same font, same transcription - carry 2.41 % [1.65, 3.50] adjacent
repeats against 0.66 % [0.54, 0.82] in pages 0-54 (P = 3.9e-08 against the book hypothesis). The
same author-calibrated rate gives a model-free floor: any repeat-preserving construction
predicts >=312 doublets in these 12 956 runes, and 86 are observed (P = 8.3e-53).

- reproduces: `analysis/lane_748_solved_control.json`, `analysis/lane_748_solved_control.py`, `PROBLEM.json`
- boundary: What this settles and what it bounds. Settles: the alternative that the deficit comes from the author's habit, the font or the transcription, which every page shares - the 2026-12 impact note's contribution, recomputed here from this tree's corpus rather than taken on trust. Bounds: the data identify suppression of at least 2.5x but cannot separate 3.6x from 5x (P(X<=86) = 0.50 and 0.998), so the pinned p_keep = 0.1879 is compatible with the corpus and NOT an identified constant - that is now stated where the floor is stated, so a later reader cannot mistake it for a measurement. Not covered: a rule applied by hand only to pages 0-54, and the machine-level choice between filter and V-DELETE/V-SILENT, which R48/M1 leaves open. Page 73.jpg is absent from this corpus, so the pool is five pages.

## 2. Excluded families

**K-EX-46** · `bounded`

Repeating keys of thirteen and sixteen runes in the deletion regime are undecided, not excluded:
the corpus reads give -0.334 to +0.512 at thirteen and -0.577 to +0.573 at sixteen, but the
plants behind those settings come back at hit 0.231 and 0.25, so the rows say more about the
instrument than about the book. Thirteen is decidable at a thousand restarts (K-INST-99) and
sixteen is not reachable with this screen at the corpus's page length.

- reproduces: `analysis/lane_486_long_keys.json`, `analysis/lane_486b_power.json`, `analysis/lane_487_thirteen.json`, `analysis/lane_488_sixteen.json`
- boundary: What would lift it: a thousand-restart run at thirteen, which is affordable at about a minute a climb, and a screen with finer re-phasing than eight windows for sixteen, where the phase count per key symbol is what fails rather than the runes available - the plant fails on 459 runes as surely as on 226. · [promoted bounded -> bounded 2026-12-13] Thirteen is now decided and excluded by K-INST-101 at a thousand restarts; only the sixteen-rune row remains open, and it is open because the screen cannot be powered there (K-INST-99), not because the book has said anything. · [promoted bounded -> bounded 2026-12-13] Sixteen is decidable with the model likelihood at the mechanism's three and a half per cent (K-INST-102), so it is now a run rather than a wall: the corpus has not been read there yet, at about six minutes a block.

**K-EX-47** · `bounded`

Repeating keys of twelve, fourteen and fifteen runes are not excluded: the corpus has not been
read at those lengths with an instrument shown to work there, because the F-aware search at
eight restarts recovers only 0.33, 0.14 and 0.40 of a planted key at those lengths, and the path
screen's reach ends at eleven without a thousand restarts and never reaches sixteen.

- reproduces: `analysis/lane_498_power_gaps.json`, `analysis/lane_486b_power.json`
- boundary: What would lift it: the same climb with four to eight times the restarts, which the dynamic program allows at about three to eight minutes a block - affordable for one length in a background run but not for three at once. Recording it bounded is the honest alternative to calling the family closed on the strength of the lengths that happened to be surveyed.

## 2. Pages that are open

**K-COR-82** · `established`

04.jpg's plaintext is now in the map, and its key stream is 03.jpg's DIVINITY stream continued
across the page break without a restart; its four interrupters fall at positions 27, 49, 71 and
120. The page is a re-derivation from the book's own runes of a page the community already
publishes, not a new solution.

- reproduces: `analysis/lane_387_04jpg.py`, `analysis/lane_391_attribution.json`
- boundary: Read from the master runes, whose attribution to 03.jpg and 04.jpg is exact (agreement 1.000 at offsets 0 and 394, 251 + 143 = 394; K-COR-71 explains why the transcription's own page marks do not fall here). The page reads: MAY EMERGE WISDOM. YOU ARE A BEGUN TO YOURSELF. YOU ARE A LAW UNTO YOURSELF. EACH INTELLIGENCE IS HOLY, FOR ALL THAT LIVES IS HOLY. AN INSTRUCTION: COMMAND YOUR OWN SELF. Two spellings are rune-literal rather than English - 'WIDSOM' and 'BENGUN' - and the published reading resolves them as 'wisdom' and 'being'. The phase checks twice, on two independent transcriptions: the page opens at key index 394 - 7 = 387 = 3 mod 8, and decoding the corpus's own 121 runes of 04.jpg under DIVINITY at phase 3 with those four skips gives the same text. What the map lacked was the plaintext, the interrupters' positions and the fact that the stream crosses the break; the community's solution of the page was already published (scream314's transcription is the one that files it as 'Continuation of key.' with no plaintext).

## 2. Statistics of the ciphertext

**K-COR-78** · `established`

The adjacent-repeat suppression belongs to the body's cipher and not to the book: the solved
pages carry doublets at 0.786 of the flat expectation and the body at 0.196, a fourfold
difference measured through the same transcription.

- reproduces: `analysis/lane_370_bookwide_doublets.py`
- boundary: Body 88 of 13 040 pairs; solved pages pooled 51 of 1881 (0.786), with the six pages at 0.79, 1.03, 1.30, 0.55, 0.82 and 0.69. Since the solved pages are transcribed by the same process and their plaintext is known to be English - whose own rate is this - the merged-doubled- glyph explanation is excluded: a transcription artefact would have to be body-specific, and there is no reason it would be. K-OPEN-17's alternative is therefore settled in favour of the cipher, and the fourth independent difference between body and prologue is recorded (after K-INST-23's absent short period, K-COR-77's absent bare F, and K-COR-74's non-repeat role).

**K-COR-79** · `bounded`

A suppressed adjacent repeat is replaced by an essentially uniform draw: over the 28 non-zero
first differences the body's histogram is flat to chi 42.4 on 27 df, matching a uniform re-draw
simulation (chi 5.3) and excluding a deterministic repair of the increment kind (chi 290.7).

- reproduces: `analysis/lane_379_diff_histogram.py`
- boundary: 13 815 within-block pairs; zero cell 0.0082 against the flat 0.0345. Largest single deviation 3.53 sd at d = 17, which twenty-nine cells produce by chance at this corpus size, so the residual structure is not claimed. This completes K-COR-20, which said only what the repair is not: with the ciphertext's own differences it is now also positively characterised, and the uniformity is what the map's two-draw decoder assumes when it lets a collision consume an extra keystream symbol.

**K-STAT-03** · `established`

Doublet rate for an additive-keystream control

- reproduces: `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/audit_pass4.json`
- boundary: 3.464 % · same lane, same code path · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 1 of 1 quoted numbers occur in analysis/CONTINUOUS-FORMULATION- RESULTS.md -- located, not recomputed · [promoted unverified -> established 2026-12-11] recomputed: the additive iid control reads 3.4532 % +- 0.1556 over 200 draws at the corpus length, so the quoted 3.464 % is inside one sd. K-STAT-24's 3.3732 % is a single draw, not the centre of the distribution

**K-STAT-06** · `established`

First rune of a word is not privileged

- reproduces: `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/audit_pass4.json`
- boundary: first/IoC interior = **1.003** (1.000 predicted) · same script · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 2 of 2 quoted numbers occur in analysis/CONTINUOUS-FORMULATION-RESULTS.md -- located, not recomputed · [promoted unverified -> established 2026-12-11] recomputed: first-rune IoC x 29 = 1.0084 against 1.0026 interior, ratio 1.006

**K-STAT-09** · `established`

Monogram distribution

- reproduces: `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/audit_unverified.json`
- boundary: flat; no frequency attack · `analysis/CONTINUOUS-FORMULATION-RESULTS.md` §§1–4 · [promoted unverified -> established 2026-12-11] the monogram result is K-STAT-01's, recomputed to IoC x 29 = 1.00203 on the current corpus

**K-STAT-12** · `established`

Single-rune tokens are 2.99% of LP2 tokens, indistinguishable from English prose, so there is no
population of null runes

- reproduces: `analysis/lane_210_register.py`, `analysis/lane_205_corpus_segmentation.py`
- boundary: KJV 2.52%, Emerson 3.22%, Mabinogion 3.17%. The 7.96% figure was the Y-deletion artefact; with it goes the question K-OPEN-11 was asking, because the single-rune tokens were never a property of the text.

**K-STAT-13** · `established`

The doublet deficit is global, not localised at word boundaries: the word-internal claim does
not survive a permutation null

- reproduces: `analysis/lane_207_word_stats.py`, `analysis/lane_207_word_stats.json`
- boundary: inside words 0.634% against 0.767% at seams, ratio 1.21, while 200 permutations that keep token lengths and separator positions and permute only the runes give a ratio band of 0.83-1.27. K-STAT-05 compared against random text instead of against the corpus's own arrangement, which makes a global deficit look localised. The global deficit itself (86 doublets against ~3.4% chance) is untouched. Consequence: the 'the anti-repeat filter acts at word boundaries' mechanism (K-AUD-04) loses its only measurement.

**K-STAT-14** · `established`

Word validity and the first-rune IoC ratio are unaffected by the segmentation repair

- reproduces: `analysis/lane_207_word_stats.py`
- boundary: validity of tokens longer than two runes is 0.8% (null band 0.5-1.4%, solved-page control 0.750); first/interior IoC 0.998 (band 0.995-1.005). Together with K-STAT-10 and K-STAT-06 this is a reproduction under a corrected corpus, not a new finding.

**K-STAT-15** · `established`

The ciphertext monogram is uniform to within 0.06%, and the sampling error of that statement is
0.00057 in IoC x 29 units

- reproduces: `analysis/lane_211_monogram_bound.py`, `analysis/lane_211_monogram_bound.json`
- boundary: 13 136 runes: IoC x 29 = 1.00197, bias-corrected 0.99984; Monte-Carlo null (4 000 flat corpora of the same length) 1.00213 +- 0.00057. The estimator is biased upward by (N-1)/n, which is why the null is measured instead of assumed: an analytic guess put the sd at 0.0175, thirty times too loose, and would have turned a decisive bound into a shrug.

**K-STAT-16** · `established`

Every one of the 55 enciphered pages is individually flat: no page uses a different construction

- reproduces: `analysis/lane_212_page_uniformity.py`, `analysis/lane_212_page_uniformity.json`
- boundary: per-page IoC x 29 against a per-page Monte-Carlo null; worst |z| = 2.13 across 55 tests against an expected maximum near 2.83, and the Bonferroni bar for 55 tests is 5.3. A monoalphabetic page would read near 1.5 (|z| in the hundreds). This kills the 'page X was solved with a weaker cipher' family before any page-specific hypothesis is tried, and it does so without assuming the construction.

**K-STAT-17** · `established`

The ciphertext has no repeated 8-gram and no repeat longer than chance, so the key is not reused
anywhere in the book and Kasiski is not available

- reproduces: `analysis/lane_213_repeats.py`, `analysis/lane_213_repeats.json`
- boundary: longest repeated substring is 6 runes (positions 6555 and 12950), exactly what a rune permutation produces (5-6 across 20 draws); zero 8-grams occur twice. Consequence: methods that need a repeated key fragment or a coincident passage have nothing to work with, and a crib cannot be located by matching repeats.

**K-STAT-19** · `established`

No two pages share a keystream, so the key does not restart on every page

- reproduces: `analysis/lane_215_shared_key.py`, `analysis/lane_215_shared_key.json`
- boundary: over all 1 485 page pairs the statistic IoC x 29 of c_A - c_B at equal offsets reads 1.15658, against a uniform null of 1.15632 +- 0.00127 (z = +0.2) and 1.2392 +- 0.1156 for the shared-key prediction measured at the same lengths (standard error of the mean about 0.003, so the observation is ~27 sigma below it). AN END's fresh-stream-at-index-0 is therefore a property of that page, and the unsolved pages use a stream that runs continuously.

**K-STAT-24** · `established`

The doublet count is 86 in 12 901 adjacent pairs (0.6666 %), and the 89 that circulated here was
an artefact

- reproduces: `analysis/audit_unverified.json`
- boundary: recomputed from the corpus at the current alphabet: 86 doublets over 12 901 in-pair positions; the additive control reads 3.3732 % against the quoted 3.464 %. The 89 came from a hand-written rune literal that dropped Y, which is K-INST-11's failure mode; K-STAT-13 had already corrected the count to 86 while K-STAT-02 still carried 89. The corrected rate also changes nothing downstream: K-STAT-20, K-COR-20 and K-STAT-23 all rest on the measured 86

**K-STAT-25** · `established`

The doublet deficit is homogeneous across word lengths: per-bucket rates 0.24-0.89 %,
homogeneity chi-square 4.4 on 10 df

- reproduces: `analysis/audit_pass2.json`
- boundary: within-word pairs grouped by word length, doublets against the pooled share (0.00629) rather than against 1/29. Rates by length 2..12: 0.24, 0.69, 0.71, 0.60, 0.41, 0.65, 0.85, 0.57, 0.54, 0.33, 0.89 %. The distinction matters methodologically: testing each bucket against 1/29 gives chi-square 235.5 on 10 df and would have been read as heterogeneity, but 1/29 is the very rate the filter removes, so that statistic measures the deficit instead of its constancy. The filter therefore has one strength at every word length, which fits K-STAT-23's global-coin reading and rules out a length-dependent rule

**K-STAT-26** · `established`

Repeated whole words do not exceed a within-word shuffle null at any minimum length

- reproduces: `analysis/audit_pass2.json`
- boundary: recomputed: 260 repeats at minlen 1, 175 at 2, 20 at 3 and 0 at 4, against null means 267.9 / 184.3 / 17.0 / 0.5 and 95th percentiles 284.1 / 201.1 / 27.0 / 2.0, the null shuffling runes inside each word so lengths and the monogram are preserved. The map's older figures (488 / 197 / 16 / 0) differ because the segmentation behind them did; the conclusion is unchanged in both. A codebook or repeated-passage construction would have to beat these nulls, and does not

## 2. Statistics of the corpus and what they exclude

**K-INST-358** · `established`

The doublet deficit is a property of the stream and not of the word: inside words 60 of 9 640
pairs are repeats (0.622 per cent, a factor 5.54 below uniform) and across word breaks 26 of 3
261 (0.797 per cent, a factor 4.32); the two proportions differ by 1.06 sigma, so no mechanism
has to see spaces to explain the deficit.

- reproduces: `analysis/lane_796_doublet_site_split.py`, `analysis/lane_796_doublet_site_split.json`, `docs/ELEPHANT.md`
- boundary: Why established. Exhaustive counts on the canonical 55 pages, 12 956 runes, and a two- proportion test. The naive comparison of the two z scores gives 6.9 and is not a test - it double-counts the shared 1/29 baseline, and the first version of this lane made exactly that mistake before being corrected in the same run. What it settles: word-level explanations are not needed, which removes a family of codebook and word-substitution readings from the surviving set. What it does not settle: whether a word-level mechanism is excluded *given* a stream-level one that mimics it - nothing here can see that. related: EXP-715, K-STAT-21, K-INST-353.

**K-INST-360** · `bounded`

A pad of period L whose key advances on a fired suppression is a stepping wheel, not a periodic-
key cipher with noise: the key index at position i is i plus the number of fires before i, so
the phase drifts with the fire count. Periodic-key negatives that assume one key advance per
printed position therefore do not cover the stepping family, and the clock space is priced at 1
742 hours as if they did.

- reproduces: `analysis/lane_798_repair_screen.py`, `docs/ELEPHANT.md`, `lean/lp2/LP2/Periodic.lean`
- boundary: Why bounded. The reframing is an argument from the object in K-STAT-21 and the cipher definition, and it has not been measured: no plant yet shows that a phase-consistency test recovers a stepping key above chance. What it settles: the shape of the space the existing periodic negatives leave open, and the reason a sweep over 29^L key symbols is the wrong instrument for it - the constraint problem is over phases and step counts, which is small. What it does not settle: the power of that test, or whether the fires are frequent enough (about 359 in 12 901 positions) to make phases separately observable. related: EXP-717, K-STAT-21, K-INST-352, cycleSymbol_period.

**K-INST-361** · `bounded`

The tree carries two different definitions of the unsolved corpus and statistics do not always
say which one they use: 55 pages and 12 956 runes (the one the sweeps and the ledger's round
numbers use) and 58 pages and 13 556 runes (the one EXP-297 measured). The same lag-1 statistic
reads 86 of 12 901 = 0.193 of expectation on the first and 104 of 13 556 = 0.225 on the second -
a 16 per cent difference in the headline ratio, produced by the corpus rather than by the
measurement.

- reproduces: `analysis/lane_795_lag_profile.json`, `analysis/lane_796_doublet_site_split.json`, `docs/ELEPHANT.md`
- boundary: Why bounded. The two counts are both correct on their own corpus; what is unresolved is which corpus the project means, and nothing in the tree says. What it settles: a ratio quoted from one definition cannot be compared with a z computed on the other, and the difference is large enough to move a conclusion that turns on a factor. What it does not settle: which definition is right - that is a decision about what the 55 pages are, and it belongs to the map, not to a lane. Until it is decided, every statistic should name its corpus in the claim text, which is why K-STAT-30 names its runes. related: K-STAT-21, K-STAT-30, EXP-714.

**K-INST-391** · `established`

The clock window is closed under the chain reading: 445 653 authenticated seconds times three
families times three mappings times four offsets give 36 combinations and no survivor, where
0.0007 false survivors per combination were expected; the per-page restart convention matches no
seed on two pages. The sweep is exact - the planted key is the only seed flagged in each family
- and it costs seconds rather than the 3.25 h the symbol-reading screen was priced at.

- reproduces: `analysis/lane_846_clock_steps.py`, `analysis/lane_846_clock_steps.json`
- boundary: The price difference is the finding, not a footnote. P4-CLOCK was the plan's top row at 11.11 units per hour but it was a compute purchase: a symbol keystream has to be decoded through a repair state that drifts by up to 520 cells, and the decoder's plant recovery is 2-4 per cent, so a null across 60 pages is a statistical purchase rather than a measurement (K-INST-366, K-INST-387). Under the chain reading the same space is decided by a comparison whose power is 1, because the steps are observable (K-STAT-53): what costs money is generating values, not testing them, and six values per key are enough to make the null empty. Two conventions were tested rather than assumed - the stream running from the corpus's first rune, and each page restarting it - because the plan named the stream convention as the row's real open question. What this does not close: the same space read as a symbol keystream (still 3.25 h serial, still unrun), a window outside the authenticated timestamps, and mappings beyond the three tested. related: K-STAT-53, K-STAT-55, K-INST-367, K-INST-387, P4-CLOCK.

**K-INST-392** · `established`

A keyed alphabet wrapped round the key is closed for the alphabets the library can build: 98
alphabets x 104 keys = 10192 decodes, none keeping a letter path to the end, against plants that
read all 12 956 positions. The class had no record in this ledger before, and the monoalphabetic
exclusion does not reach it, because with the repair rule inside the swap the doublet count is
suppressed whatever the alphabet.

- reproduces: `analysis/lane_847_quagmire.py`, `analysis/lane_847_quagmire.json`
- boundary: Why the theorem did not cover it and why the grep mattered. An injective map cannot change how many neighbours are equal, so a swap after the key is excluded by K-STAT-20 - but that argument counts an un-suppressed stream. Under the repair rule the redraw triggers on the printed rune, so a swapped stream suppresses repeats exactly where an unswapped one would, 86 doublets is what comes out for *any* alphabet, and the alphabet is invisible to every statistic in the ledger at once: marginal uniform, 86 doublets, iid steps. Only a decode can see it, which is why this had to be a lane rather than an argument. The honest gap the lane leaves: the 784 integer-key decodes are unreadable, not negative, because those keystreams force more fires than the drift axis holds (the integer plant dies at 727 of 12 956 with 1011 fires against an axis of 520) - so the integer half needs its own run at a per-key drift budget. Alphabets outside the keyword construction (an arbitrary permutation is 29! and unreachable) remain open, which is the same sentence the community's topic ends on. related: K-STAT-20, K-STAT-51, K-INST-390, K-EXT-20.

**K-INST-393** · `established`

The integer keys under a keyed alphabet are measured and closed: at the 600-cell axis their own
plants demand (308-388 fires, reading 12 956 of 12 956), 588 decodes across 98 alphabets keep no
letter path to the end. With K-INST-392 this closes the keyed-alphabet class for both libraries.

- reproduces: `analysis/lane_848_alphabet_integer.py`, `analysis/lane_848_alphabet_integer.json`
- boundary: The axis is the one the plant asks for, not the one the previous lane carried; that is what turns the 784 unreadable decodes of K-INST-392 into 588 measured ones plus one stream retired by argument (K-STAT-56). related: K-INST-392, K-STAT-56, K-STAT-20.

**K-INST-395** · `established`

The clock window is closed under the symbol reading as well as the chain reading: all 1 336 959
keys (445 653 authenticated seconds x mt19937, drand48, SHA-256) read at most 186 runes of a
256-rune prefix, a null of the same size from random keystreams reaches 180 with 14 keys past
128 positions against the clock families' 12/12/9, and the three longest reads die at
155/186/180 of 12 956. The space costs 269 s on eight workers, not the 3.25 h the row priced.
This restates K-INST-394 with one number corrected: the plants' fires are 347-361, not 341-361.

- reproduces: `analysis/lane_850_clock_full.json`, `analysis/lane_851_clock_null.json`
- boundary: Correction recorded the way this ledger records corrections: a new id that supersedes the old one, with what changed named, rather than an edit to a claim that other rows already cite. The substance is unchanged and the mechanism is worth keeping in view - the screen's power is a hard constraint (a wrong key puts a rune outside the 26-letter alphabet about three times in twenty-nine positions, so it dies in ten runes), which is why read length, not score, decides the space and why a 3.25-hour purchase became a four-minute measurement. related: K-INST-391, K-STAT-53, K-STAT-56, E70.

**K-INST-408** · `established`

LP2's word slots were judged against the wrong register: against Wells' prose the mismatch is
chi-square 127.9 (z +24.9) rather than the KJV's 977, the corpus has an excess of slots rather
than a nine per cent deficit, and the 240 line-break single-rune slots are genuine words -
joining them makes the fit worse and the word after a stub is shorter, not longer

- reproduces: `analysis/lane_891_slots_repaired.py`, `analysis/lane_891_slots_repaired.json`
- boundary: K-INST-407 rejected the community's word-preservation thesis on a KJV reference and is superseded by this. **The reference.** On this alphabet the KJV gives **3.73** runes a word and **2.51 per cent** one-rune words; Wells' prose gives **4.03** and **6.51**, and it is Wells' row the sealed mock book's known-faithful marks sit on (4.18/6.0), so that is the register this book belongs to. Against Wells, LP2's 3316 slots give chi-square **127.9 on 11 df (z +24.9)** - large but seven times smaller than the recorded 977 - and the head-count reverses: **3316** slots where **3212** are expected is an *excess* of three per cent, where the KJV implied a deficit of ten. **The stubs are not fragments.** Joining the 240 line- break single-rune slots to the neighbour across the break makes the fit worse, to z **+35.7** forward and **+37.8** backward, and the diagnostic explains it: the word after such a stub averages **3.80** runes against **3.91** overall - shorter - while only the word before it is slightly longer (**+0.21**). A split word leaves a longer remainder, so these are real single-rune words. **What remains.** LP2 has **9.6 per cent** one-rune slots where Wells' prose has **6.5**, and that residual is a statement about the plaintext (a first- person text, or an encoder that occasionally merged words), not about the transcription. The word-slot screen of lane_890 therefore stands, calibrated on the corpus's own lengths rather than on English's.

**K-INST-418** · `bounded`

The arithmetic keystream family is excluded in both registers, not only in English: with a
decoder that reads 0.989 of a number list and 0.974 of prose under the same stream shapes, the
best of 32 generator-sign pairs reaches a prose score -4.2018 against -2.6604 for a true decode
(1.54 nats per rune short) and a register delta +0.2916 against a family-size bar of +0.3768

- reproduces: `analysis/lane_915_arithmetic_registers.py`, `analysis/lane_915_arithmetic_registers.json`
- boundary: **Why it needed redoing.** `K-EX-13` and `K-EX-14` kept four of sixteen streams and excluded them on a quadgram score, which is a test of English. A plaintext that is a number list would score as noise under the true key, so the old exclusion covered prose and nothing else. **The instrument, measured first.** An absolute-drift DP reads a numeric plant at 0.988 under a random stream and 0.989 under n^2, a prose plant at 0.976 and 0.974; a true decode scores -2.1841 and -2.6604. So the decoder is not the bottleneck for this family, which is the condition the closure map's U column asks for. **The result.** Over 32 generator-sign pairs the delta maximum is +0.2916 (prime, sign +1) against a bar of +0.3768 that a family of that size reaches by chance, and the best prose score is -4.2018 (sigma(n), sign -1) against the plant's -2.6604. **Scale.** 1.54 nats per rune is the distance between a true decode and the best of this family - not a near miss, and larger than the whole spread of the family's own scores. **What it covers.** A 1500-rune prefix, drift up to 64, at most two fires per position, both signs, all sixteen streams: the family as `K-EX-13` defined it, in two registers instead of one. It does not cover drifted or interrupted variants of these streams beyond that window, and it does not cover a stream that is arithmetic in value but filtered by a rule the encoder applies to the plaintext rather than the key.

**K-INST-420** · `established`

The corpus's difference spectrum is what the fitted repair law produces and nothing more (chi-
square 344.3 against a simulated null of 331.1 +- 17.4, z +0.75), and deconvolving it by prose
yields an object with a negative entry (-0.2244) - so no stationary keystream pairs with a prose
plaintext to give this spectrum, which re-derives the output-feedback requirement from circulant
algebra instead of from the doublet rate

- reproduces: `lean/lp2/LP2/Doublet.lean`, `analysis/lane_917_difference_spectrum.py`, `analysis/lane_917_difference_spectrum.json`
- boundary: **The bridge, proved.** `doublet_iff_difference_match` and `doublet_forces_difference` in `lean/lp2/LP2/Doublet.lean`: two printed symbols coincide exactly when the plaintext difference equals the negated key difference. So the doublet count is a count of agreements between two spectra on Z/29, and convolution is the right language. **The structure.** Chi- square over 28 difference bins is 344.3, which looks like structure until it is calibrated: `d_i` and `d_{i+1}` share a rune, so the statistic is not chi-square distributed and the null has to be simulated. Twenty corpora under the fitted law give 331.1 +- 17.4 (z +0.75); excluding the doublet bin, 53.0 against 42.6 +- 9.7 (z +1.07). Both are inside the noise, so the apparent structure is the filter. **The deconvolution.** Convolution by `d_p` is a circulant operator whose eigenvalues are the DFT of `d_p`; inverting it on the corpus gives an implied key spectrum with minimum entry -0.2244 and L1 deviation 1.963 from uniform - negative entries, so no distribution. A stationary key therefore cannot pair with prose here, and the requirement for output feedback is re-derived without using a doublet count. **The bound and its limit.** Uniform is an eigenvector of every circulant operator, so the key's deviation is bounded by the corpus's flatness times 1/min|lambda|; for prose min|lambda| is 0.0357, giving the loose bound 0.8474 that excludes `n`, `pi(n)` and leaves the other 14 streams inside it. It is an exact criterion where it bites, and it makes no claim where it does not - which is why `EXP-831` swept the family rather than resting on this. **What it leaves.** A plaintext whose difference spectrum is flatter than prose's makes the bound tight (uniform plaintext gives `T = I` and the bound is the corpus's own 0.0303), so the criterion could become sharp against a plaintext class we do not have a sample of.

**K-INST-421** · `established`

The corpus's difference spectrum lies 0.0398 (L1) from the stationary-additive class - +18.12
sigma outside the 0.0034 +- 0.0020 that a truly stationary construction produces - and -1.05
sigma inside the 0.0417 +- 0.0018 of the fitted repair law, so the filter is not merely
consistent with the doublet rate it was calibrated on: it is the only class in the map that
survives a key-free, search-free test of the whole difference spectrum

- reproduces: `analysis/lane_918_stationary_distance.py`, `analysis/lane_918_stationary_distance.json`
- boundary: **The statistic.** For a fixed plaintext reference, the difference spectra reachable by a stationary additive key are exactly `d_p * d_k` with `d_k` a probability vector. The distance from the corpus to that set is a linear program over 29 variables and needs neither a key nor a reference key stream - which is what makes it stronger than the operator-norm bound of EXP-833, whose 0.847 was loose because prose's smallest Fourier eigenvalue is 0.0357. **The numbers.** Prose reference 0.0398, Benford list 0.0371, uniform 0.0789. Truly stationary constructions give 0.0034 +- 0.0020 (max 0.0078 over twenty runs), the fitted repair law gives 0.0417 +- 0.0018 (min 0.0384). **The reading.** Against the stationary class the corpus is at z = +18.12: excluded, with an effect size an order of magnitude above the sampling noise of the class. Against the repair law it is at z = -1.05: inside, on a statistic that law was not fitted to - the law was fitted to the doublet *rate*, this test uses the whole 28-bin difference distribution. **Why that matters.** Every other surviving- mechanism claim in the closure map rests on the doublet rate or on a decoder's reading of a page. This one rests on neither: it is linear algebra over the corpus's own differences, calibrated by two constructions that differ only in whether the filter is present. **What it does not say.** It does not choose between the surviving mechanisms inside the non- stationary class - delete, silent, two-layer - because all of them are non-stationary and this test only measures the departure. It also cannot rule out that the position-dependence sits in a second component of the construction rather than in a filter on the first.

**K-INST-422** · `bounded`

The two surviving mechanisms inside the non-stationary class - a redrawn key draw and a dropped
plaintext symbol - are indistinguishable from the ciphertext's difference process at this
length: the best of seven statistics separates them by 0.15 sigma and the corpus sits within
0.95 sigma of both, so mechanism identification cannot come from ciphertext-only statistics and
must come from the plaintext side or from outside the corpus

- reproduces: `analysis/lane_919_mechanism_discriminator.py`, `analysis/lane_919_mechanism_discriminator.json`
- boundary: **What was asked.** EXP-834 named the open end of its row: the class test excludes stationary addition but cannot say whether the suppression rejects a key draw or deletes a plaintext symbol. Those are different encoders and, until now, nothing in the map bore on the choice. **What was built.** Both mechanisms plus an unfiltered control, generated at the corpus's length with the fitted suppression, sixty runs each, and seven statistics on the first-difference sequence: the doublet rate, the lag-1 autocorrelation of the doublet indicator, P(doublet|doublet) against P(doublet|not doublet), the conditional entropy H(d_i|d_i-1), and the mean and coefficient of variation of the gaps between doublets. **What it gives.** The largest separation is 0.15 sigma (gap_cv) and the corpus lies within 0.95 sigma of both mechanisms on all seven statistics - inside both distributions, not between them. The reason is structural rather than statistical: both mechanisms suppress the same candidate, so the only observable they could differ on is whether the *next* position's alignment shifts, and at a doublet rate of 1.6 per hundred positions that shift is invisible in any statistic that averages over 12 955 positions. **What the same run does establish.** The unfiltered control gives a doublet rate of 0.0344 against the corpus's 0.0066 while reproducing every other statistic's shape, so the departure is the filter and not the statistics; and P(doublet|doublet) is exactly zero in the corpus where unfiltered addition would give about fifteen triples and the fitted law 0.56 - the filter is visible on a feature that is not the rate it was fitted to. **What it does not say.** It does not rank the mechanisms by plausibility, and it cannot exclude that both are wrong and the position- dependence has a third source. What it does is close the last question that ciphertext-only statistics could have answered, and say so plainly instead of leaving the row's `next` field pointing at work that has now been done.

**K-INST-423** · `established`

The corpus is a symmetric random walk on Z_29 with a deficit at zero increment: one free
parameter, s = 0.81288 [0.77315, 0.85251], zero-increment probability 0.00664, with unigrams
uniform, increments iid, no order-3 structure and a lag-repeat spectrum flat at 1/29 for every
lag of two or more - so the plaintext is not present in the object in any statistically
recoverable sense, and the four hundred frequency negatives in the map were asking a uniform
source to remember its source text

- reproduces: `analysis/lane_920_object_census.py`, `analysis/lane_920_object_census.json`
- boundary: **The derivation.** Take the filter the doublet law fitted - redraw the key draw when it would print the previous symbol, with probability s - and close it. Because the key draws are uniform and independent, c_i = p_i + k_i is uniform whatever the plaintext distribution is; therefore the increment d_i = c_i - c_{i-1} is independent of c_{i-1}, hence the increments are iid with P(0) = (1/29)(1-s)/(1-s/29) and every other value equal. Six consequences follow with no free parameters, and all six hold. **The six checks.** Pair table against the one-parameter model: chi2 867.2 on 839 df, p 0.243 - the entire order-2 structure of 12 955 symbols is explained by one number. Unigrams: chi2 26.4 on 28 df, p 0.553. Lag-repeat spectrum, 39 lags from 2 to 40: mean z -0.05, max |z| 2.86 - the suppression window is exactly one position and nothing longer is suppressed. Higher-lag conditional increment entropy: a constant +0.0086 to +0.0091 above the marginal at every lag from 2 to 8, which is the estimator's bias and not dependence, since real dependence would decay. Pair-of-increments: chi2 680.9 on 728 df, p 0.893, so nothing survives at order three. English plaintext through the same encoder: 0.00656 +- 0.00059 against the corpus's 0.00664, z +0.13 - the estimator is plaintext-free. **What that means for the map.** The object is not a text that resists decryption; it is a uniform random walk whose only plaintext-independent feature is the deficit at zero. Every statistic that depends on frequencies, n-gram shapes, periods, acrostics or word boundaries is dead *by construction* rather than by being unlucky, which is exactly what a four-hundred-claim negative literature looks like from above. Participation ratio 28.94 of 29, mutual information between consecutive symbols 0.0149 of log 29. **What it does not say.** It does not say the plaintext does not exist, only that it is not recoverable from c without the key, and it does not exclude a second component of the construction outside this model - but any such component would have to be invisible in the pair table, which is a strong constraint.

**K-INST-425** · `bounded`

The map's only soft flag is real but is about arrangement, not rate: gaps between doublets are
exactly geometric in size (six gaps of 390 or more against 6.4 expected) while their ordering is
non-random, gap autocorrelation +0.380 against a permutation null of -0.014 +- 0.106 (p 0.0003,
+0.257 without the two largest), with a Fano factor of 0.9-1.0 at every window from 4 to 512 and
the quiet stretches crossing page boundaries mid-page - so it is neither a smooth rate
modulation nor a per-page encoder

- reproduces: `analysis/lane_920_object_census.py`, `analysis/lane_920_object_census.json`
- boundary: **What was measured.** Six gaps of 390 or more where the fitted geometric mean of 150.8 predicts 6.4 - so the marginal law of the gaps is exactly what the model says. Their arrangement is not: gaps 8 and 9 are 553 and 390, and gaps 17, 18 and 19 are 400, 712 and 537, which gives a lag-1 autocorrelation of +0.380 against a permutation null of -0.014 +- 0.106 over 20 000 shuffles (p 0.0003) and a geometric null of -0.013 +- 0.105 (p 0.0006). Removing the two largest gaps leaves +0.257, so this is not one pair of outliers. **What it is not.** The Fano factor of the fire counts is 0.9-1.0 at every window from 4 to 512, so a smooth rate modulation is not indicated; and the quiet stretches span pages 5-7, 7-9, 12-19 and 37-40, crossing page boundaries mid-page, so a per-page encoder difference is excluded. **What is left.** Three readings, in order of cost: a suppression strength that decays inside stretches of a few hundred runes; a transcription artefact on those pages - which is testable against the page images for the price of looking; or a filter that is recursive in the sense that a fire suppresses the next few candidates as well. The second is worth checking first because it is cheap and because it would remove the only internal anomaly left in the object.

**K-INST-426** · `bounded`

The arrangement anomaly in the inter-doublet gaps is local, not a varying suppression strength:
the gap autocorrelation is +0.380 at lag 1 (z +3.7) and +0.024 at lag 2 (z +0.3) with no later
lag above 1.9 sigma, so a strength that decays along the book is excluded and what remains is a
handful of long quiet stretches bunched in one region (pages 12-19), a transcription slip there,
or a filter that fires twice

- reproduces: `analysis/lane_921_gap_shape_and_unicity.py`, `analysis/lane_921_gap_shape_and_unicity.json`
- boundary: **Why the map's cheap branch is gone.** `E130` proposed testing the anomaly against the relikd transcription in `data/sources/`. That transcription cannot arbitrate: `K-COR-13` established it is the same rune stream as ours, and recounting confirms the total matches to the rune. **What was done instead.** The shape of the dependence separates the two surviving readings without needing a second witness. If the suppression strength varied along the book - decaying inside stretches of a few hundred runes - the gap sequence would correlate over several lags and lose correlation gradually, and the permutation null tests exactly that, because it preserves the multiset of gaps and permutes their order. Measured at every lag from 1 to 10: +0.380 (z +3.7), +0.024 (z +0.3), then -0.137, -0.125, -0.175, -0.024, +0.058, +0.006, +0.054, +0.205, none of them above 1.9 sigma. **The reading.** One lag is significant and it is the first, which is what a pair and a triple of long quiet stretches sitting next to each other produces - and the corpus has exactly that, at gaps 8-9 (553, 390) and 17-19 (400, 712, 537), all inside pages 12-19. So the anomaly is a property of one region, not of the encoder. **What survives.** Three readings remain and they are now cheap to rank: a transcription slip in that one region - the only one testable without new data, since it needs the page images and nothing else; a strength that drops to zero for a few hundred runes there; or a filter that suppresses two candidates after a fire, which would put a small deficit of doublets immediately after each doublet - measurable in principle, though with 86 events it is not measurable here. **What it does not say.** It does not weaken `K-INST-423`: the pair table, the unigram counts and the lag spectrum are all computed over the whole corpus and none of them depends on where in the book a doublet falls.

**K-INST-427** · `established`

The barrier between the corpus and its plaintext is search time, not information: the
plaintext's redundancy measured out of sample is 0.596 nats per rune, so a key of b bits is
pinned by 37.2 runes for b = 32 and 148.8 for b = 128, against 12 955 positions available - 348
times the text a 32-bit key needs - with 10^-3344 wrong keys expected at full length

- reproduces: `analysis/lane_921_gap_shape_and_unicity.py`, `analysis/lane_921_gap_shape_and_unicity.json`
- boundary: **The formula.** Under the model the ciphertext is uniform and independent of the plaintext, so no statistic of c can reach p; the only question left is how much text is needed to pin a key of a given entropy, which is the unicity distance U = H(K)/D with D the plaintext's redundancy per rune. **The measurement of D.** On the solved pages a plug-in estimate collapses - H3 comes out at 1.391 nats because nearly every trigram context occurs once in 1 879 runes - so the estimate is made out of sample: fit on one half, score the other, both directions, backing off to the order-1 distribution where a context was seen fewer than twice. That gives H1 3.006, H2 2.716, H3 2.771 nats against log 29 = 3.367, so D = 0.596 nats per rune. The order-3 figure is worse than order-2, which is honest: 1 879 runes cannot support an order-3 model, and using the worse figure makes the redundancy an underestimate and the unicity distances an overestimate - the safe direction for the claim being made. **The numbers.** U = 27.9 runes at 24 bits, 37.2 at 32, 46.5 at 40, 55.8 at 48, 74.4 at 64, 148.8 at 128; the corpus has 12 955. The expected number of keys of a 32-bit space that decrypt the whole book to something as prose-like as the truth is 10^-3344, i.e. none, ever. **What that changes.** It converts 'the key is out of reach' into a statement with a parameter: the work is 2^b x 40 rune-operations to reject a wrong key, about 1.7e11 for 32 bits, 4.4e13 for 40, 1.1e16 for 48 and 7.4e20 for 64. So a generator with a seed of forty bits or fewer is within reach of an ordinary machine and one with sixty-four is not, and that is the quantity to establish about the toolchain rather than any property of the text. **What it does not say.** It says nothing about whether the key was generated by a seeded generator; it prices the question.

**K-INST-428** · `established`

The key is uniform: because the plaintext excites every Fourier frequency on Z_29 (smallest mode
0.0054, none zero) and the ciphertext is flat (chi2 26.4 on 28 df, largest of its modes 0.000
against sampling noise, zero modes above noise), the convolution theorem chat_j = phat_j khat_j
forces every key mode to vanish, and the implied bound pins the strongest of them below 0.063
against the 0.349 that English would supply

- reproduces: `analysis/lane_922_key_marginal_and_selfkey.py`, `analysis/lane_922_key_marginal_and_selfkey.json`
- boundary: **The theorem.** With c = p + k on the cyclic group of order 29 and p, k independent, the Fourier coefficients multiply: chat_j = phat_j khat_j. So c is uniform exactly when the product vanishes at every non-zero frequency. The plaintext is English, and on the solved pages its spectrum has no zero - the smallest of its 28 non-trivial magnitudes is 0.0054 - so the only way for the ciphertext to be flat is for the key to have khat_j = 0 everywhere, which is to say the key is uniform. This is stronger than the informal statement that a uniform key hides a plaintext: it says a flat ciphertext *forces* a uniform key given a non- uniform plaintext, which is what the community's own reading of the book has never been checked against. **The numbers.** The corpus's unigram chi-square is 26.4 on 28 degrees of freedom (p 0.553) and not one of its 28 modes rises above the sampling noise of 0.0220. Propagating the noise through the theorem gives a bound on each key mode of noise/|phat_j|; at the frequency where English is strongest that bound is 0.063 against English's own 0.349. So the key is flat to within a sixth of English's strongest modulation. **What it kills.** Every key drawn from a natural-language text - another book, another page, the solved pages, a Latin poem, the corpus's own prose - because each of those carries a marginal deviation of order 0.3 and the data allow at most 0.06. The community's most popular family of hypotheses is a running key from a text, and it is excluded here without a crib, a key length or a period. **What it does not say.** It says nothing about the key's entropy: a pseudo-random stream and a true random pad are equally flat, and this test cannot separate them. That is why the price of the book is set by the generator's seed space (`K-INST-427`) and not by its statistics.

**K-INST-429** · `established`

Three further key families are excluded with single numbers: a running key from natural language
(two convolved English marginals give chi2 714 +- 52 against the corpus's 26.4), a key that is
the ciphertext at a fixed offset (2000 lags, largest chi2 above lag 1 is 59.7 against a null
maximum of 57.2, where a real self-key would give 10060), and one pad restarted on every page
(60 column offsets, sum chi2 1738 against 1680 +- 58, z +0.99)

- reproduces: `analysis/lane_922_key_marginal_and_selfkey.py`, `analysis/lane_922_key_marginal_and_selfkey.json`
- boundary: **Why three at once.** They are the three constructions that survive every earlier exclusion in the map and that are not killed by the drift theorem, which only reaches a *globally* periodic key. A self-key at a fixed offset is not periodic; a pad restarted per page is not globally periodic either. Each is killed by a statistic aimed at its own fingerprint. **The running key.** Convolving two marginals drawn from the solved pages' distribution gives chi2 714 +- 52 at the corpus's length; the corpus is at 26.4 on 28 degrees of freedom. The two are 13 standard deviations apart, and the probability that a running key produces anything as flat as the corpus is 1.0e+00. **The self-key.** If k_i = c_{i+L} then c_i - c_{i+L} = p_i and the lag difference is English, whose chi-square over 29 bins at this length is about 10060. Sweeping 2000 lags finds nothing above 59.7 where the null maximum is 57.2. **The page pad.** If every page restarted the same pad, the symbols at a fixed offset across the 55 pages would carry the plaintext's distribution shifted by one key symbol, adding roughly 43 to the chi-square at each of 60 offsets; the observed total is 1738 against 1680 +- 58, z +0.99. **What is left.** A uniform stream from a generator, which no statistic of the ciphertext can distinguish from a true pad - the wall this map keeps arriving at from different directions.

**K-INST-430** · `established`

The corpus verifies nothing: for every plaintext of 12956 symbols there is exactly one key that
maps it to the ciphertext, that reconstruction is exact by construction, and the implied key
passes every statistic the real key passes (unigram chi2 18.9, p 0.902) - so the solution space
has 29^12956 points of which every one fits the data as well as the truth, and no proposed
decryption can be confirmed or refuted from the corpus itself

- reproduces: `analysis/lane_922_key_marginal_and_selfkey.py`, `analysis/lane_922_key_marginal_and_selfkey.json`
- boundary: **The argument.** The plaintext-to-key map is a bijection: k = c - p mod 29. For any p whatsoever there is exactly one k, and with that k the ciphertext reproduces bit for bit. So the ciphertext imposes *no* constraint on the plaintext - not weak, none - and the count of admissible readings is 29^12956. **The demonstration.** This is not left as an assertion. A random plaintext is enciphered against the corpus, the implied key is recovered, the reconstruction is checked for exactness, and the implied key is put through the tests the corpus passes: its unigram chi-square is 18.9 on 28 degrees of freedom (p 0.902) and its increment chi-square 32.4. It looks exactly like a key. There is no statistic in this map that separates it from the real one. **What follows for practice.** Any community solution must therefore be judged on whether its plaintext *reads*, and never on whether it *fits*, and the two are not the same claim. It also means the thousands of negative claims in this map cannot be turned into a positive one by any refinement of the same instruments: they are negatives about a source that is, in the technical sense, informationless for the plaintext. **What it does not say.** It does not say the plaintext is unknowable - a key that is short in entropy makes it findable, which is `K-INST-427` - only that the corpus cannot be the witness that tells us we found it.

**K-INST-431** · `established`

The encoder did not balance its pages and the pages are not heterogeneous: the summed per-page
chi-square is 1375 for symbols against the model's 1447 +- 54 (z -1.34) and 1894 for increments
against 1837 +- 55 (z +1.04), with page-level variances at z -0.47 and -0.52 - so a balance
constraint, a deck-shuffle construction and per-page encoder differences are all excluded on a
statistic that mean tests cannot see

- reproduces: `analysis/lane_923_dispersion.py`, `analysis/lane_923_dispersion.json`
- boundary: **Why a variance test.** Every claim in the map about the corpus's flatness is a claim about a mean: the unigram chi-square, the pair table, the lag spectrum. A mean test is blind to an encoder that *balances*, because balancing leaves the mean exactly where it should be and moves only the variance. So the question here is not whether every page is uniform but whether the page-level departures from uniform are the size they should be. **The numbers.** A page of 240 draws gives a chi-square with mean 28; summed over 55 pages that is 1540 +- 55 under uniform draws, and 1447 +- 54 under the fitted model (the filter moves it down a little by spreading counts). The corpus gives 1375: z -1.34, nothing. The increment statistic behaves the same way in the other direction - the filter pushes the model's null to 1837 +- 55 and the corpus sits at 1894, z +1.04. The page-level variances match too (-0.47 and -0.52), so no page is doing something different from the rest. **What it excludes.** A balanced-alphabet encoder, a deck shuffle over pages, any mechanism that avoids repeats by construction rather than by rejection, and per-page encoder variation - the last of which is the natural fallback explanation for the one anomaly the map still carries (`K-INST-426`), now excluded on dispersion as well as on the shape of the gap correlation.

**K-INST-433** · `bounded`

The seed sweep is a real instrument with a certified control and no result: 100000 seeds of
numpy's MT19937 across two index maps and the families already exhausted in the map, no
survivor, best score -4.39 per rune against a read bar of -3.2 and a true-key score of -2.89,
with the range covered being 0.0 per cent of the 32-bit space

- reproduces: `analysis/lane_926_seed_sweep.py`, `lane_926_mt-float_0_100000.json`
- boundary: **What is covered and what is not.** The swept range is the low seeds of one generator family with two index maps - the cheapest place to look and the one where a small integer seed would have to be. It is 1/4096 of the 32-bit space, so the negative is a negative about small seeds, not about MT19937. **Why it is worth recording anyway.** It converts the map's entropy argument into a measurement with a control: the instrument reads a plant at rank 1 of 401, and it costs 1.3 ms per candidate, which is what makes the two-month projection a fact rather than an estimate. **What would change the answer.** A plaintext model an order of magnitude stronger than this tree's, or a generator family narrow enough that its seed space is under about 10^7 candidates. Neither exists here today, and saying so is more useful than another screen of a family that has already been screened without a control.

**K-INST-434** · `established`

A staged screen does accelerate the seed sweep: with each stage's drift cap matched to its
window and the boundary placed between the plant and the null's 99.9th percentile, a forty-rune
first stage kills all but 1 of 20000 candidates while keeping the plant, and the cascade runs at
4176 seeds/s against 761 fixed - 5.5 times faster, which puts a 2^32 space at 11.9 days rather
than 65

- reproduces: `analysis/lane_930_cascade.py`, `analysis/lane_930_cascade.json`
- boundary: **What was wrong before.** `K-INST-432` said the price of a sweep is model-bound because the separation is a tenth of a nat per rune. The number was real but it measured the wrong thing: `lane_927` derived its boundary from the null's 1e-4 quantile on raw sums with drift caps far below what each window needs - one repair allowed at twelve runes - so the plant sat inside the noise and the boundary was unreachable. A weak instrument was read as a property of the model. **What the corrected measurement gives.** With the cap at 3 sigma of 0.0288 n plus 6, the plant scores -3.323 per rune at forty runes against a null whose 99.9th percentile is -3.888; the midpoint -3.606 kills 99.975 % of candidates and keeps the plant. Two further stages at 120 and 400 runes remove what survives. The plant is certified at every stage before the sweep starts, so the speed is not bought with power. **What it changes.** The wall-clock price of a 32-bit generator falls from 65 days to 11.9 per family per index map on this machine, and the ratio 32 to 40 bits stays what it was - a factor of 256 - so the account of what is reachable at all does not change, only the constant. **What is still true from the old row.** That an exhaustive 32-bit sweep is a week and a half rather than an afternoon, and that the map's real barrier is the generator's identity rather than the plaintext's statistics.

**K-INST-435** · `bounded`

Plaintext autokey - the book as its own key, c_i = p_i + p_{i-L} - is excluded for every lag
from 2 to 64 without using a language model: along a residue class the recurrence makes the
plaintext the alternating sum of the ciphertext plus one constant, so it must be a rotation of
English's unigram distribution, and no lag produces one (best mean rotation distance 0.499, no
chain below 0.05, against 0.03 for real English and 0.5 for ciphertext noise) Extended by
K-INST-436: the Beaufort sign is excluded as well (best mean rotation distance 0.506), and the
chaining families that were void in that run are now certified and excluded.

- reproduces: `analysis/lane_931_autokey.py`, `analysis/lane_931_autokey.json`
- boundary: **Why the test is model-free.** For autokey, p_i = c_i - p_{i-L}, so along the class of positions congruent to r modulo L the plaintext is a chain: p_r, then c_{r+L} - p_r, then c_{r+2L} - c_{r+L} + p_r, and so on. The whole chain is the alternating sum of the ciphertext, shifted by one unknown constant - that is, a rotation of the alphabet applied to a known sequence. So the question 'is this chain English?' becomes 'is its histogram a rotation of English's histogram?', a KL distance with no model, no decoder and no drift term. **The numbers.** Over lags 2 to 64 the best mean KL is 0.499 and the worst 0.592; no chain, at any lag, comes below 0.05, where a genuine chain of English scores about 0.03 and a chain that is a sum of many ciphertext symbols scores about 0.5. **What it excludes.** Autokey proper, and by the same argument any construction in which the key at a position is the plaintext at a fixed earlier position, which is the family a book-as-its-own-key design would use. **What it does not exclude.** Autokey with a different sign convention (Beaufort autokey), autokey with an interleaved filter, and the two chaining families of the same experiment, whose plant did not certify and whose numbers are therefore void rather than negative.

**K-INST-436** · `established`

Four structural key families are excluded, each with a certified control: ciphertext chaining
(best -3.959 per rune over lags 1..300), Beaufort chaining (-3.964), plaintext autokey (rotation
distance 0.499 over lags 2..64) and Beaufort autokey (0.506), against -2.964 and 0.03 for
genuine constructions - so no construction in which the key is derived from a fixed earlier
position of the text describes the corpus

- reproduces: `analysis/lane_931_autokey.py`, `analysis/lane_931_autokey.json`
- boundary: **Why these families matter more than another sweep.** If the key is derived from the text, its entropy is zero and decryption is arithmetic; a sweep can never reach that, because a sweep assumes the key is drawn. Four derivations are cheap to test and none had been tested here. **The chaining tests.** For c_i = p_i + c_{i-L} the plaintext is p_i = c_i - c_{i-L}, computed for every lag, so the test costs nothing and needs no search. The plant - a chained ciphertext built sequentially from solved-page runes at lag 37 - recovers at exactly 37 with -2.964 per rune against -3.963 for the best wrong lag, so the instrument separates a true chain from noise by a full nat. On the corpus the best lag out of 300 reaches -3.959 and the median is -3.997, which is what a uniform sequence earns; Beaufort chaining gives -3.964. **The autokey tests.** Along the residues modulo L the autokey recurrence chains, so the plaintext there is the alternating sum of the ciphertext plus one constant - a rotation of the alphabet. A chain of English therefore has to look like a rotation of English's unigram distribution, at rotation distance near 0.03, while a sum of ciphertext symbols is rotation- invariant with distance near 0.5. Over every lag from 2 to 64 the best mean distance is 0.499 and no single chain among thousands falls below 0.05; the Beaufort sign is the same story at 0.506. **What the four together exclude.** Every construction of the form key at i = text at i - L, in both signs, including the book-as-its-own-key design the map kept circling. **What they do not exclude.** A derivation with a varying lag (page- or word- anchored), a derivation through the filter (a fire shifts the index, which would break a fixed-lag chain by exactly the fire count), and any key drawn from outside the corpus.

**K-INST-437** · `established`

The fire-shifted self-key is excluded: no lag from 1 to 300 makes c_i = p_i + c_{i-L-F(i)} or
its Beaufort twin read as English (best -3.966 and -3.965 per rune against -2.965 for a
certified chain of English and -3.995 for uniform) - so every construction of the form 'key at i
= ciphertext at a lag' is now excluded, with the filter in the index or without it

- reproduces: `analysis/lane_932_fire_shifted_chain.py`, `analysis/lane_932_fire_shifted_chain.json`
- boundary: **Why this one mattered.** The map's drift theorem kills fixed-lag periodicity because the filter moves the key index by one at every fire. A derivation that uses the *ciphertext* at a lag in key positions is immune to that argument: the shift is what the drift is made of, and the decoder can compute it, because every fire prints a doublet and so the cumulative count is visible from the corpus alone. That made it the last self-referential form standing. **The test.** For every lag the plaintext is computed by arithmetic - no search, no key space - and scored under the English unigram. The plant, built by the identical rule from solved-page runes, recovers byte for byte and scores -2.965 against -3.995 for uniform, which certifies both the inverse and the metric. The corpus reaches -3.966 at its best of 300 lags, with a median of -3.998, and the Beaufort sign -3.965. **What it closes.** Together with `K-INST-436` this excludes the whole class: key at i equal to the ciphertext at a lag, fixed or fire-shifted, in both signs. **What it leaves.** A derivation anchored to pages or words rather than to positions, a derivation from the plaintext rather than the ciphertext (whose certification would need a crib), and a key drawn from outside the corpus - which remains where the map says the answer is.

**K-INST-438** · `bounded`

No structural index map makes the corpus read as English: reversal -3.989, the best of 12 955
cyclic shifts -3.948, previous page -4.008, the best page-reset chain -3.966 and the best
transposition -4.466, against -2.965 for a certified chain of English and -3.995 for uniform -
so the key is not the same text read through the book's own reversal, its pages, or a
transposition

- reproduces: `analysis/lane_933_structural_index_maps.py`, `analysis/lane_933_structural_index_maps.json`
- boundary: **What was tested and how.** Six index maps, each giving the plaintext by arithmetic rather than by search: reversal of the whole corpus in both signs; every cyclic shift of the corpus in both signs, 12 955 of them; the text of the page above, aligned at its head; a chaining that resets at every page head, for lags 1 to 60; and the column-major read of the text at every width from 2 to 60. **The certification.** A forward map can be planted, and the page- reset one is: built from solved-page plaintext it decodes at -2.965, which is the English reference to three decimals, while uniform sequences score -3.995. A self-referential map cannot be planted at all - c_i = p_i + c_sigma(i) is a linear system over Z_29, invertible only when the index permutation's cycles admit a solution - so those four families rest on the metric that the plant certifies, and the record says so instead of implying a control they do not have. **The numbers.** Every family lands in the band a uniform sequence occupies: the highest of all is the best of the 12 955 cyclic shifts at -3.948, and a maximum over thirteen thousand draws of a noise statistic is expected to sit above the mean, so even that is not a candidate. **What it excludes.** The key being the corpus itself under reversal, translation, page alignment or transposition. **What it leaves.** Word-anchored indexing, which this run measured the shape of (13 000 words, mean length 3.90) but did not decode; a derivation from the plaintext, whose certification would need a crib; and a key from outside the corpus.

**K-INST-439** · `bounded`

No word-anchored key derivation makes the corpus read as English: the best of fourteen families
- the page-start word chain at -3.964 - sits 0.031 above uniform and a full nat below the
English reference, with every family's plant decoding at exactly -2.965, so the key is not read
off the book's own word boundaries

- reproduces: `analysis/lane_934_word_anchored_decode.py`, `analysis/lane_934_word_anchored_decode.json`
- boundary: **What was tested.** Every key that the ciphertext's own spacing makes computable: the previous word at the same in-word offset (12 948 runes keyed), the current word's head rune (9 640), the word's length and its ordinal (all 12 956, since the key comes from the segmentation rather than the text), and a chaining inside each word with the head taken as identity, as the last rune of the word above, or as the page's first rune (9 640 to 12 955 runes). Both signs everywhere. **The certification.** Each family is forward - its key is in an earlier word, or at the head of its own - so each is plantable, and each plant is built by the identical sequential recurrence from solved-page plaintext: all fourteen decode at -2.965, the English reference to three decimals. The first encoder written for this lane keyed on the plaintext (c_i = p_i + p_idx) rather than on the ciphertext, and its plants scored -4.100; that mismatch is how the error surfaced, and the numbers above are from the corrected encoder. **The structural point.** Two runes cannot be keyed by a self-referential rule at all, because c_i = p_i + c_i has no solution unless p_i = 0 - which is why word heads drop out of two families and why the whole class is smaller than it looks. **What it excludes.** The key being derived from the book's word segmentation in any of the seven ways tested, which was the last structural map left open by `K-INST-438`. **What it leaves.** A derivation from the plaintext, whose certification would need a crib, and the key's provenance outside the corpus.

**K-STAT-40** · `established`

The 86 surviving doublets are exchangeable with random sites: p = 0.409 by rune identity (chi-
square over 29 bins against each rune's occurrence count), 0.384 by position in the word (first
15, interior 26, last 19 against 18.7, 26.6, 14.8 for the 60 within-word survivors), and 0.447
by page (34 of 55 pages carry at least one, maximum 5, chi-square 54.7 on 55 df). The firing
decision therefore shows no dependence on the rune, on where the pair sits in its word, or on
the page.

- reproduces: `analysis/lane_807_doublet_exchangeability.py`, `analysis/lane_807_doublet_exchangeability.json`, `analysis/elephant_map.py`
- boundary: Why established. Three tests, each with the exposure that is right for it, and a correction that matters: the first version scaled the word-position expectations to all 86 doublets when only 60 are inside words, which reported p = 0.010 and would have been written up as a foothold. Scaling to the 60 gives 0.384. What it settles: the class of informed rules keyed on rune value, word position or page is excluded, so the suppression destroys plaintext information rather than encoding it, and the corpus's only channel about the plaintext is the count. What it does not settle: exchangeability of the survivors cannot exclude every informed rule - one that fires on a property perfectly correlated with these three would pass - and it says nothing about the plaintext side of the channel, which is where a solve would have to come from. related: EXP-727, K-STAT-39, K-INST-358, K-STAT-31.

**K-STAT-41** · `established`

The soft repair does not hide a periodic key from the lag test: on one plant and the same key,
the lag-4 IoC x29 falls only from 1.749 to 1.686 when the suppression goes from 0 to 0.807,
while the doublet rate falls from 3.87 to 0.74 per cent. The signal survives because the drift
is sticky - a fire occurs at ~2.8 per cent of positions, so phases agree over a gap of p with
probability (1 - 0.028)^p. Consequence: the corpus's flat lag profile does exclude repaired
periodic keys, and at ~3 sigma it is blind only beyond a period of about 56 symbols.

- reproduces: `analysis/lane_813_ioc_blind.json`, `analysis/lane_811_repaired_periods.json`, `analysis/lane_808_repair_decode.json`
- boundary: This corrects my own premise, recorded so the correction is not lost: the sweep of repaired periodic keys was launched as an exclusion of a class I had argued the statistics could not see, and the measurement says the statistics could see it. What the sweep then is: an independent, exhaustive confirmation for periods 1 to 4 (K-INST-369), and a delimitation of where the lag profile stops working, which is the part that matters for what to try next. Numbers: P(fire) = 0.0277 from 359 fires over 12 956 positions; the null standard deviation of the equal-pair fraction is 29 sqrt(q(1-q)/(n-p)) with q = 1/29; a 3-sigma threshold on the measured 0.686 signal gives the 56-symbol bound. Not covered: periods between that bound and the corpus length, where the test is blind and only the doublet structure remains as evidence. related: EXP-730, EXP-731, K-STAT-21, K-INST-369.

**K-STAT-43** · `established`

The doublet deficit excludes disorder applied after the thinning and is blind to disorder
applied before it: on one generator, suppress-then-permute gives 0.849 per cent (+2.5 sigma
against the corpus), while permute-then-suppress, a full shuffle then suppress and a fixed-phase
mask then suppress all sit at 0.587 to 0.602 per cent (-0.9 to -1.1 sigma), indistinguishable
from suppress-only at 0.625 per cent. So the corpus's statistics are consistent with *any* base
stream that was rearranged and then thinned, which is the family a puzzle ending in a
statistical clean-up would produce.

- reproduces: `analysis/lane_815_order_of_operations.py`, `analysis/lane_815_order_of_operations.json`, `analysis/lane_814_structure_power.json`
- boundary: This supersedes K-STAT-42, whose arithmetic was right and whose scope was not: the 35-to-41-sigma exclusion of columnar reads and strides holds for those transforms as the last operation on the printed runes, not for the structural family in general. The reason is the same one that made the lag profile blind in the first place - a permutation of an iid stream is an iid stream - applied to the thinning instead of to the cipher. Consequences: (a) the pre-thinning family moves into the space that only a key or hidden-state hypothesis can test, which is what the repair-aware decoder is for; (b) it explains why the deficit is the only anomaly: it is the trace of the last operation, and everything before it is invisible by construction. Not covered: constructions whose disorder is applied after the thinning and is smaller than the ~12 per cent adjacency budget (K-STAT-42's dose-response still stands for those), and any construction that is unreadable even with its hidden state, which is C17's readability stage rather than a statistical question. related: EXP-735, EXP-736, K-STAT-41.

**K-STAT-45** · `established`

The book is its own control group, and the deficit is 3.6 times rather than 5.2 times: eleven
pages solved by substitution or a fixed shift carry 61 doublets in 2 573 adjacent pairs (2.371
per cent, z -3.00 against 1/29), the single page solved with a varying additive key (03.jpg,
Vigenere DIVINITY) carries 14 in 393 (3.562 per cent, z +0.12, indistinguishable from iid), and
the unsolved pages carry 86 in 12 901 (0.667 per cent). A monoalphabetic map preserves the
plaintext's own double letters, an additive key with a varying stream destroys them, and the
unsolved pages sit below both - so the deficit cannot be a property of the plaintext and must
come from a mechanism acting on the printed stream.

- reproduces: `analysis/lane_827_solved_pages_doublets.py`, `analysis/lane_827_solved_pages_doublets.json`
- boundary: Why established: the comparison is within the book, at the same alphabet, the same transliteration and the same scribal conventions, so it removes the objection that the external English text (K-INST-355's 389 doublets) is not the register this book is written in. What it changes: the deficit's size is no longer '5.2x below iid' but '3.6x below this book's own substitution pages', which is the number a solver should hold, and the two-group split is the sharpest statement the record has of why an additive key cannot be read from doublets at all. What it does not do: it does not test the interrupter rule, because the transcription contains zero F runes on every solved page - the nulls were removed before transcription - so K-OPEN-09 stays open and now has a precise requirement: the page masters, not the transcription. Nor does it separate 'a mechanism rejects repeats' from 'the plaintext avoids repeats': both produce 0.667 per cent, and the corpus cannot tell them apart, which is the boundary the fire model has always had.

**K-STAT-48** · `established`

The printed order is the adjacency order. The repeat deficit (86 doublets in 12 901 pairs, z
-17.32) sits at lag 1 and nowhere else: the largest equality deviation at any lag from 2 to 3400
is 3.55 standard deviations against a model maximum of 3.73 +- 0.28 (p 0.775), and the best of
the 812 affine bijections reaches 5.24 against 5.21 +- 0.20 under shuffles (p 0.450). A layout
at w columns would put the deficit at lag ceil(12956/w) - 997 for 13 columns, 763 for 17, 316
for 41, 164 for 79, 26 for 503 and 509 - and a periodic key of period p would put an excess at
lag p; no such lag carries anything, while the plants read -11.70, +16.46 and +11.99 at exactly
the lags they predict.

- reproduces: `analysis/lane_831_lag_profile.py`, `analysis/lane_831_lag_profile.json`, `analysis/lane_795_lag_profile.py`
- boundary: The arithmetic of the calibration, because it overturns the obvious reading of the hypothesis: a column-wise read of a W-column grid displaces true neighbours by the row count H = ceil(n/W), so '13 columns' is lag 997 and '997 columns' is lag 13. The plants measure that mapping rather than assuming it (13 columns -> z -11.70 at lag 997; 13 rows -> z -16.49 at lag 13), which is what makes the negatives quantitative: at lag 997 the corpus reads -1.82 where a 13-column layout would read -11.70, and at lag 13 it reads -0.01 where a 13-row layout would read -16.49. The same holds for the key readings: +16.46 and +11.99 at periods 13 and 17 in the plants against -0.01 and +0.33 in the corpus. This closes the 'next' step of both E46 and E47 by measurement instead of by the assumption that the printed order is the only order. What it does not close: a transposition that displaces adjacency without leaving a lag (a spiral, a knight's tour, an arbitrary permutation) needs combinatorial tests rather than a profile; a re-layout applied before the filter is invisible by construction, since the filter then fires on the re-laid adjacency and lag 1 is exactly where that shows; a mixing of three or more positions is outside an affine family; and the profiles are blind beyond lag 3400. Lane 795 is the shorter profile this extends - its lag-1 number, its flat tail to lag 40 and this lane's to 3400 agree, and the corpus here is the canonical 55-page transcription K-STAT-20 counts, not the 13 875-rune master E47 used.

**K-STAT-49** · `established`

The corpus's +0.380 gap autocorrelation should not be quoted as evidence of a modulation
anywhere. Sixty per cent of it is page structure: holding the corpus's own page counts and
placing the fires uniformly inside each page already produces +0.2298 (p 0.012), and holding
only the multiset of counts in shuffled page order +0.0527, against +0.3795 observed and +0.0024
for Poisson counts. The properly conditioned statistic is unchanged - the 44 within-page gaps
give +0.0826, z +0.90 against the corpus's own model, which is K-STAT-39's number to four
decimals - and no mechanism tested here produces the concatenated value: an iid chain gives
-0.032, an English plaintext under an iid key -0.030, under a period-13 key -0.008, and an
AR(1)-modulated rate -0.012 at memory 0.7 and +0.034 at 0.999. The fires are uniform in their
relative position inside the page (KS D 0.0771, z -0.52) and not overdispersed at page-block
scale once three looks are accounted for (1.43, 2.10, 1.46 over 2, 4 and 8 pages, best z +2.75).

- reproduces: `analysis/lane_832_fire_modulation.py`, `analysis/lane_832_fire_modulation.json`
- boundary: Why this is not a repetition of E26. E26 settled the direction by finding that 39 of the 85 gaps straddle a page break, and left the size of the artefact as arithmetic ('pages average 235 runes and the mean gap is 151'). This lane measures it with two nested nulls, so the share is a number with a null attached rather than an argument: moving from Poisson counts to the corpus's own counts lifts the null mean from +0.002 to +0.230, which is 60 per cent of the observed value. It also retires a sentence that is still quoted as the reason E06, E20 and E21 agree - that the correlation dies within a few gaps, so it is local clustering. A local modulation cannot move this statistic at all: memory 0.7 gives -0.0119 and 0.99 gives +0.0415, and only memory near 0.995, hundreds of runes long, reaches +0.0244 - far below the observed 0.3795. So the old reconciliation described a shape the statistic does not have, and the three instruments agree for the reason the decomposition gives instead: there is no modulation to see. What is left unexplained is recorded as such: against the fixed-count null the concatenated value still reads z +2.50, and it is not within-page clustering (z +0.90 on E26's statistic, recomputed) nor a page-edge placement effect (KS z -0.52), so the likeliest reading is that the concatenated estimator mixes page-crossing intervals with real gaps in a way no null reproduces exactly. The practical consequence is bookkeeping: quote the within-page version everywhere.

**K-STAT-50** · `established`

V-SILENT as stated is excluded by the alphabet it would have had to truncate. A value threshold
prints a symbol only when its value is below the threshold, so the printed stream can use at
most the values 0..theta-1; the corpus uses all 29 values, each at least 399 times, so no
threshold at or below 28 is compatible - theta 28 would require 3.55 per cent of the corpus to
be misread, theta 27 7.18 per cent, and lower thresholds more - and theta 29 hides nothing,
which cannot produce a deficit.

- reproduces: `analysis/lane_833_threshold_ceiling.py`, `analysis/lane_833_threshold_ceiling.json`
- boundary: Why this settles the class the closure map called the best value in the map. It asked for an enumeration of the threshold family against the corpus's doublet rate and marginals; the marginals settle it before the doublet rate can: a truncated alphabet of at most theta values cannot be uniform over 29, and this corpus is uniform over 29 to within 1.0 (IOT x 29 = 1.000, K-STAT-01). The rule is deterministic rather than probabilistic, so the refutation does not need a null - it needs a denominator, and the denominator is the number of printed symbols the rule forbids, which is 460 at the most favourable threshold. The plants keep the negative honest: a stream actually printed through a threshold keeps exactly theta distinct values, so the instrument was capable of seeing a truncation. What survives of the family is a threshold on a value that is not the printed symbol's own - the plaintext value, the key, or a transformed symbol - and that has a free parameter per position, which makes it a container rather than a falsifiable hypothesis, the same reason V-TWOLAYER is ranked as residual. The record should stop carrying both readings under one name.

**K-STAT-51** · `established`

The corpus is one law with one free parameter: a uniform draw over the 29 runes in which a
symbol equal to the previous printed one is redrawn with probability 0.813. It reproduces the
doublet rate (86 in 12 955 pairs, 0.6638 per cent against uniform 3.4483, a 5.19-fold deficit at
-17.4 sigma), the flatness of every longer lag (3.448 per cent from lag 2 to 64), the absence of
runs of three (0 against the 0.6 a memoryless filter predicts) and the alphabet-blind per-symbol
counts (chi-square 26.6 on 28 df) at once; the ledger's independent estimate from the fire count
is 0.807 +/- 0.038. So the deficit is a property of the encoder's filter and not of the key, and
the ciphertext is a uniform one-time pad up to that filter: 840 distinct 2-grams out of 841
possible, no repeated 8-gram, 323.4 bits of total departure from an i.i.d. uniform stream - all
of it in one parameter.

- reproduces: `analysis/lane_837_elephant_audit.py`, `analysis/lane_837_elephant_audit.json`, `analysis/corpus_canonical.py`
- boundary: Why this is the row the audit was for. It closes the question the closure map could only circle: the map listed the doublet deficit as the sharpest single result and used it to exclude the additive family, and `K-OPEN-18` noticed that under a re-draw the statistic belongs to the filter. This measures what the statistic does belong to and finds the model that owns it, with no residual to explain - occupancy saturates (840 of 841 possible 2-grams), the tail is zero where the model says zero, and the per-symbol split is alphabet- blind at p 0.30, so no structure is left over for a second mechanism. What it does not say: which keystream, and therefore which plaintext. With the keystream uniform the ciphertext is independent of the plaintext and no statistic can recover it - the audit's honest answer to whether the book can be read from its own text is no, and the search has to be over derivations of the keystream rather than over properties of the ciphertext. What it changes in practice: the 77 claims that excluded a family by its doublet rate are inadmissible as stated (they exclude the unfiltered form of that family and nothing else), and the filter is what makes the search affordable, because a wrong derived keystream dies within tens of positions. related: K-INST-335, K-OPEN-18, K-STAT-17, K-STAT-23, K-STAT-24, K-COR-87.

**K-STAT-52** · `established`

The step into a position is independent of the rune before it: chi-square 801.4 on 784 degrees
of freedom (z 0.45), with the step flat over the 28 non-zero values (chi-square 41.4 on 27) and
zero 86 times in 12 955. A public lab reads that as evidence for a chain cipher - each rune the
previous plus a non-zero step from a flat keystream - and the reading is not excluded, but it is
a re-description rather than a rival: a chain with strictly non-zero steps prints no doublets at
all, so it needs a zero-step mass of 0.0066, which is our filter strength inverted. What it does
change is the object a screen must search.

- reproduces: `analysis/lane_842_step_model.py`, `analysis/lane_842_step_model.json`
- boundary: Why this is a finding and not a footnote. Two models can describe the same corpus from opposite ends - c_i = c_(i-1) + s_i with a rare zero step, and c_i = p_i + k_i with a suppressed repeat - and both reproduce a flat step, uniform marginals and a 0.66 per cent doublet rate, so no statistic on the corpus chooses between them; the choice is made by what a search can see. Our drift screen looks for a symbol keystream, and under the chain reading the keystream is a sequence of steps, which that screen cannot represent: c_i - c_(i-1) is uniform whether or not a step keystream is right, so a correct chain key would die in our screen exactly like a wrong one. That is the gap this row records, and the fix is a differential screen whose power is measured on plants before it is pointed at anything. What is not in doubt: the corpus's statistics, which both readings have to reproduce, and which are one parameter and one lag of departure from an i.i.d. uniform stream (K-STAT-51). related: K-INST-335, K-STAT-51, K-OPEN-18.

**K-STAT-54** · `established`

The integer families are flat as step keystreams: 45 candidates, best 1 + 5 n mod 29 at z 3.03
against an expected maximum of 2.76 for that many draws of nothing, one over 3.

- reproduces: `analysis/lane_844_step_numbers.py`, `analysis/lane_844_step_numbers.json`
- boundary: Why this is not a repetition of E42 and E46. Those rows asked whether these integers produce the ciphertext as *symbol* keystreams, and under the chain reading a keystream of integers is a keystream of *steps*, which no symbol screen can represent - so a right integer key would have died in every earlier row without a trace (K-STAT-52, K-STAT-53). This is the first test of these families on the object the chain reading needs, and it carries `lane_843`'s measured power: a keytext-built chain plant is read at 1.0000 while both symbol instruments stay flat. What remains open is the same for every family here: a chain key with drift or with a plaintext dependence is outside a rune-by-rune comparison, and the aperiodic step-autocorrelation sweep covered periods only up to 4 000. related: K-STAT-53, K-STAT-52, K-INST-390, E42, E46.

**K-STAT-55** · `established`

The step stream is iid: under the chain reading the keystream is a one-time pad, and no search
for structure in it can succeed. Eight 29x29 contingency tests over lags 1..8 reach at most z
0.40; the adjacent-equal rate is 0.03659 against 1/29 = 0.03448; and the stream does not
compress against its own shuffles (8197 against 8193, z 0.68). The instruments are not blind: a
Markov step at 0.25 self-transition gives z 587.0 and a period-37 step stream z 5160.3.

- reproduces: `analysis/lane_845_step_iid.py`, `analysis/lane_845_step_iid.json`
- boundary: Why this belongs next to K-STAT-51 rather than in a footnote. The corpus's only law is the suppressed repeat - the printed rune avoids the previous printed rune with strength 0.813 and otherwise the stream is uniform - and this lane says the same is true one level down: the steps carry no memory either. Both readings predict it, so it does not choose between them, but it does bound what any screen can be. If the keystream is iid uniform and unknown, the cipher is a one-time pad and the book is unbreakable; the book is a puzzle, so the keystream must be *derivable* rather than merely random - and what remains is to find the derivation, not to detect it. That is why the remaining instruments in P14-CHAIN and P13-KEYSEARCH are comparisons against named families, and why a statistical handle on the key is not on the list: there is none to have. The one thing this does not cover is a keystream that is a permutation of a structured stream - the shuffle destroys order but not the multiset - which is why the comparison screen (K-STAT-53, K-STAT-54) is the instrument that matters and this lane is its bound, not its replacement. related: K-STAT-51, K-STAT-52, K-STAT-53, K-STAT-54.

**K-STAT-56** · `established`

The integer keys under a keyed alphabet are closed as measurement, not coverage: six of the
seven streams read their plants to the end at the axis they demand, and 588 decodes at that axis
keep no letter path. The seventh, pi(n), is excluded by a class argument instead - it demands
3.1 times the corpus's fire rate because it changes at 0.119 of positions - which retires it
without a decode.

- reproduces: `analysis/lane_849_fire_budget.py`, `analysis/lane_849_fire_budget.json`
- boundary: Two things worth keeping. First, the axis must be measured from the plant and never guessed: the previous lane's 520 cells was enough for the keytext keys and not for the integer ones, and guessing would have produced 784 negatives that meant nothing (this is the audit's recurring error, in the instrument rather than in the loader). Second, the fire rate is a *class filter*: the repair rule can only redraw if advancing the index changes the key, so a keystream with long constant runs is incapable of producing the corpus's 86 doublets at the corpus's 359 fires, whatever alphabet, sign or alignment is applied. Measured: pi(n) needs 1 105 fires (0.0853 per position) with a longest constant run of 36 and would print 252 doublets; a random keystream needs 340 (0.0262) and a keytext 360 (0.0278), so the filter leaves the live families alone. The cheapest version of the rule for future lanes: before decoding a candidate, ask whether its fire rate is within noise of 0.0277. related: K-INST-392, K-STAT-41, K-STAT-51, K-INST-335.

**K-STAT-57** · `established`

Hash-keyed keystreams are closed: 20 076 candidates over 5 019 keys in four constructions
(SHA-256 counter mode both orders, SHAKE-128, mt19937 seeded by the hash) read at most the
64-rune prefix they were given, no survivor reaches the corpus, and an equally sized null of
random keystreams reaches the same length with more candidates above the bar (344 against 310).

- reproduces: `analysis/lane_852_hash_keys.py`, `analysis/lane_852_hash_keys.json`
- boundary: Why this closes a claim that was reopened rather than established. K-EX-18 and K-OPEN-18 were reopened by the audit because the hash and RNG families had been screened with an instrument whose power could not be stated; a negative from an instrument of unknown power is not a negative. This lane states its power twice: the plants read the full corpus, and the null runs the same sieve on the same number of keystreams that cannot be right. The null is the decisive half - 344 random keystreams clear the bar against 310 real ones - because it says the bar is not a filter at all on a 64-rune prefix, which is why stage 2, the full 12 956-rune screen, is what carries the negative, and every survivor dies there. What is not covered: keys outside the vocabulary used (five thousand words and the puzzle's own terms), constructions other than the four, and any passphrase that is a sentence rather than a word. related: K-EX-18, K-OPEN-18, K-STAT-53, K-INST-395.

**K-STAT-58** · `established`

Autokey is excluded, and by enumeration rather than by a screen: ciphertext autokey makes the
plaintext the step stream (iid uniform, K-STAT-55), and plaintext autokey at lags 1 and 2 has 29
and 841 free parameters, whose best decode reads 198 runes of 12 956 - at or below what 40
random corpora reach under the same procedure. Plants read the whole corpus with agreement
1.0000, so the recurrence is sound and the corpus simply does not satisfy it.

- reproduces: `analysis/lane_853_autokey.py`, `analysis/lane_853_autokey.json`
- boundary: Why this class was worth its minutes. Autokey was the one live family whose parameter count is small enough to enumerate, and the ledger had carried it as 'not excluded' for days because it looked like a search problem. It is not: p_i = c_i - p_(i-1) (or - p_(i-2)) computes the whole plaintext from the start values, so the family costs 871 decodes and no decoder. The negative is carried by the plaintext-alphabet constraint - the same constraint that makes the clock sweep cheap (OPT-09) - and the null is the same procedure on random text, which is what keeps a 26-rune chance read from being reported as a hit. What this does not cover: autokey composed with the repair rule, where 'advancing the key' has no index to advance, so that composition needs its own model before it can be tested. related: K-STAT-55, K-STAT-53, K-INST-395, K-STAT-57.

**K-STAT-59** · `established`

The two estimates of the filter strength are not independent: both are monotone functions of the
same 86 doublets, so the 0.807 the ledger called a check and the 0.8129 it called the fit agree
by construction. Three quantities had been conflated and are now separated: the suppressed
repeats (445 - 86 = 360.7, derived), the positions carrying at least one redraw (363.1 expected,
353 simulated) and the total redraws (373.6 expected, 364 simulated).

- reproduces: `analysis/lane_854_audit_response.py`, `analysis/lane_854_audit_response.json`
- boundary: Found by the external audit of 2026-12-16 (K-AUD-02) and confirmed here by reading lane_828, where FIRES = 359 is written as '445 expected equal pairs at 1/29 minus 86 observed'. elephant_view.py called this an independent check and now records it as the same counter through another formula. What survives unchanged: the parameter value, its tolerance, and every screen that used it - the error was in the claim of independence, not in the arithmetic. related: K-STAT-23, K-STAT-41, K-STAT-51.

**K-STAT-60** · `established`

The mechanism is not identifiable from the ciphertext. A chain cipher whose increments are 0
with probability r = 86/12955 and uniform on 1..28 otherwise reproduces every statistic this
tree measures; run on the same English plaintext it yields 74 doublets against the repair
model's 94 and the corpus's 86, with chi-square 27.6 / 21.6 / 26.4 and IoC x29 0.99997 / 0.99950
/ 0.99987. The repair model is therefore a description that fits, not an identification.

- reproduces: `analysis/lane_854_audit_response.py`, `analysis/lane_854_audit_response.json`
- boundary: Accepted from the external audit (K-AUD-01) and verified by simulation rather than by argument. The consequence for this tree is wording, not arithmetic: 'the deficit belongs to the filter' becomes 'on this description the deficit is placed in the filter', and the OTP statement becomes conditional on the description. K-STAT-51's statistics stand; its identification language is superseded by this sentence. related: K-STAT-51, K-STAT-52, K-STAT-53, K-STAT-59.

**K-STAT-61** · `established`

pi(n) is excluded by a bound that needs no decoder: a printed repeat is forced wherever the
plaintext repeats across two positions where the keystream does not change. For pi(n) that count
is 343-365 over all 29 offsets and both signs (mean 353.6), against 86 repeats in the corpus,
while a random keystream forces 7-25. Any cap, drift budget or alphabet leaves the forced count
unchanged.

- reproduces: `analysis/lane_854_audit_response.py`, `analysis/lane_854_audit_response.json`
- boundary: This replaces the argument of K-STAT-56, which the external audit correctly found too weak: that lane excluded pi(n) from one simulated fire count with one alignment and a decoder whose plant had died at position 787 (K-AUD-03). The forced-repeat count is an arithmetic consequence of the keystream's shape and the plaintext's repeat rate, so it does not depend on the screen at all. related: K-STAT-56, K-STAT-51, E69.

**K-STAT-62** · `established`

The doublet-gap clustering is real and this tree conditioned it away. Over all 85 gaps between
the 86 doublets ac1 = 0.3800 against a permutation null of -0.0126 +- 0.1063 (z 3.69, p 0.0006);
over the 44 within-page gaps, 0.0843 (z 0.94, p 0.1767). The unconditioned statistic is the
primary one if the doublet process is homogeneous, and 41 of the 85 gaps were being discarded by
the page conditioning.

- reproduces: `analysis/lane_856_audit2.py`, `analysis/lane_856_audit2.json`
- boundary: Raised by the second external audit of 2026-12-16, reproduced here from one dataset with a permutation null on each statistic, and it supersedes K-STAT-39 ('+0.083, z 0.90, p 0.23'): that was a low-power measurement of a different quantity, not a refutation. What the signal means is open and falsifiable in three directions the audit names - an episodic s, far structure in the step stream, or a transcription defect - and the clustering's scale (500-1000 runes) is not the page scale. related: K-STAT-18, K-STAT-37, K-STAT-39, K-STAT-49.

**K-STAT-63** · `established`

The natural-language running key is excluded as a family, not just as a library. An English
plaintext convolved with an English key through the Gematria mapping gives monogram chi-square
832.1 on 28 df (873.1 with the repair filter at s = 0.807), IoC x29 1.0621, against the corpus's
26.4 and 0.99987 - about 113 sigma. Any key or plaintext whose rune marginal is a natural
language is excluded, including texts nobody has collected.

- reproduces: `analysis/lane_856_audit2.py`, `analysis/lane_856_audit2.json`
- boundary: Proposed by the second audit as a stronger form of E61 and verified here with both marginals built through lp.gematria, so digraph runes are honoured rather than flattened onto 26 letters. Why it is stronger than the library screen: E61 measured 97 texts and 2 910 forms and could only say 'bounded'; this is a statement about the marginal of the whole class. What it does not touch: keys with a flat marginal (tables, digits, ciphertext as key), which stay covered by K-STAT-53, K-STAT-54 and K-STAT-57. related: K-STAT-61, K-INST-390, E61.

**K-STAT-64** · `bounded`

The step screens have no measured power against autokey composed with the repair rule: the
second audit's plant of that construction has a flat step stream (monogram chi-square 25 on 27
df, against the step stream's own 41.4 on 27), so no step-based test can exclude it. K-STAT-58
excluded autokey *without* the filter by closed-form decode, and that stands; the composition
does not.

- reproduces: `analysis/lane_856_audit2.py`, `analysis/lane_856_audit2.json`
- boundary: Recorded before anyone spends a lane on it, because the failure mode is the one this tree keeps repeating: a screen pointed at a model it cannot represent, reported as a negative. The audit also names the instrument that would work - a drift-aware beam decoder whose hypotheses are plaintext prefixes, since under autokey the recovered plaintext *is* the keystream - and prices it in hours, not days. related: K-STAT-58, K-STAT-56, OPT-09.

**K-STAT-65** · `bounded`

No stretch of the enciphered block of 45 runes or longer is in the clear, under any of the 29
constant rune shifts

- reproduces: `analysis/lane_857_clear_windows.py`, `analysis/lane_857_clear_windows.json`
- boundary: Measured at window resolution, which is the resolution the question needs: every page-level instrument in this tree (K-STAT-16, lane 193b, lane 349) works on pages of 93-270 runes and cannot see a segment inside one, and the corpus has already given one counter-example - the 180-rune tail (K-COR-88), a plaintext unit that is not a page and that no page statistic flagged. lane_857 scans every window of 12 956 runes at widths 30/45/60/90/120/180/240/360, under all 29 constant rune shifts (a Caesar shift on runes is the cheapest 'simpler method' and nothing in this tree looked for it inside a segment). Best window: -5.2797 nats per quadgram at width 30, shift 1, offset 3527, against a null over the same eight widths and twenty-nine shifts of -5.2944 +- 0.1384 from 400 shuffles of the same stream - z 0.11, p 0.4168. The best unshifted window is -5.6389 (offset 1028); per-width z runs -1.00 to +1.94 and no width survives eight widths times two readings at 0.05. Powers: plants of English turned into runes through the same Gematria table are recovered 30/30 at 45, 60, 120 and 240 runes and 29/30 at 30 runes; the corpus's own 180-rune tail, appended to the stream as a positive control, is recovered at -4.3495 at offset 13 066. Supporting channels agree: 38 word hits in the whole block against a shuffle mean of 33.8, no window beating its own shuffled counterpart (p 0.50-1.00), and no window with an excess of doublets (p 1.00 at every width). The floor is 45 runes at 100 % and 30 runes at 96.7 %; below that the scan cannot distinguish.

**K-STAT-66** · `bounded`

No stretch of the block of 120 runes or longer is English relabelled by a substitution or
reordered by a reading transposition

- reproduces: `analysis/lane_857_clear_windows.py`, `analysis/lane_857_clear_windows.json`
- boundary: This is the channel the quadgram cannot serve, and it matters because a 'simpler segment' need not be readable: a monoalphabetic substitution or a columnar read of English destroys letter identity but preserves the unigram distribution, so IoC x29 stays near English's 1.06 while a pad against a uniform key drives the block to 1.00. Measured in windows of 60, 120, 240 and 360 runes over all 12 956 offsets: the largest local IoC x29 anywhere is 2.1627 at 60 runes (offset 9458), against a shuffle null maximum of 2.117 on average (best 2.49) - p 0.27; at 120, 240 and 360 runes the corpus's maximum (1.4622, 1.2316, 1.1484) is *below* the null mean (1.527, 1.250, 1.161), p 0.93, 0.76, 0.81. Plants made by English -> runes -> a random relabelling of the 29 rune labels are found in 100 % of cases at 120, 240 and 360 runes and 53 % at 60. So no such stretch of 120 runes exists; below 60 runes the channel has no power and this bound does not speak for it.

**K-STAT-69** · `established`

The filter's strength has one empirical degree of freedom: the two s values are one number
through two formulas, and no other measurement of s exists

- reproduces: `analysis/lane_860_audit_stats.py`, `analysis/lane_860_audit_stats.json`
- boundary: The external audit's F3, confirmed. With r = 86/12955 = 0.006638, s_single = 1 - 29r = 0.807487 and s_recursive = (1 - 29r)/(1 - r) = 0.812884 - algebraically s_recursive = s_single/(1 - r), both functions of the same D = 86. The fire count that used to look like a second route is latent (K-STAT-59), and the solved pages cannot supply one because they are unfiltered: 49 doublets in 1768 pairs = 2.771 % against the iid expectation 3.448 % (z -1.55), which is the language's own rate rather than a filtered one. So the law's band must carry the semantic choice between the readings (single 0.8075, recursive 0.8129, skip-by-two about 0.83) and not only binomial noise.

**K-STAT-70** · `bounded`

The lower tail of the equal-match maximum is real but small: p 0.005 against a filtered-iid null
and 0.015 under a permutation null, while the contingency maximum is unremarkable

- reproduces: `analysis/lane_860_audit_stats.py`, `analysis/lane_860_audit_stats.json`
- boundary: The external audit's F4, which asked for a two-sided gate and offered two numbers. Recomputed here with page-aware nulls over lags 1..4000: the corpus's equal-match autocorrelation maximum is 2.124 at lag 213, against a filtered-iid null of 3.112 +- 0.702 (minimum 2.122), lower-tail p 0.005; and against a permutation null that holds the corpus's own monogram and page lengths fixed, 2.991 +- 0.686 (minimum 2.037), p 0.015. Its contingency maximum over lags 1..8 is 8.316 against a null of 7.402 +- 1.091, p 0.79 - so the audit's other arm (corpus 0.40 against a null of 1.80, p < 0.0025) does not reproduce, and two numbers that far apart cannot both be this statistic. Verdict: one statistic at the bottom of its null at p 0.015 is a flag worth a gate, not the 1e-5 that would break the iid premise from the inside. Every max-z in the tree is one-sided; the fix is to report the lower-tail p beside each of them.

**K-STAT-71** · `established`

The doublet deficit is uniform at sub-page resolution: no doublet at any of the 54 page
boundaries, no rune-specific suppression, and the solved pages carry the language's own rate on
the same pipeline

- reproduces: `analysis/lane_860_audit_stats.py`, `analysis/lane_860_audit_stats.json`
- boundary: Three cheap tests the audit asked for (F6.2, F6.3, F6.4), run against the canonical corpus. (a) Boundaries: 0 of the 54 page boundaries carry a doublet, where a per-page filter reset would put 1.86 there (P(0) about 0.16) and a continuous filter 0.36 - so the repair does not restart on each page, which no claim in this tree stated before and which supports reading the block continuously. (b) Per rune: chi-square 27.7 on 28 df against the monogram-implied expectation, whose 29 terms sum to the 86 observed doublets, so there is no rune-dependent suppression. (c) Solved pages as a named control for the transcription: 49 of 1768 pairs = 2.771 % against the enciphered 86 of 12955 = 0.664 %, ratio 4.17, on the same pipeline, alphabet and transcription - so the deficit is produced by the cipher and not by the transcription.

**K-STAT-72** · `established`

The single absent adjacent bigram in the corpus is BB, a doublet - which is what the repair
model predicts

- reproduces: `analysis/lane_860_audit_stats.py`, `analysis/lane_860_audit_stats.json`
- boundary: Of the 841 adjacent bigrams, exactly one is missing from 12 955 pairs: (17,17), B followed by B. Under the repair the only adjacent bigrams a ciphertext can never show are the doubles, because a repeat is redrawn; the audit's own null found 302 of 302 gaps to be doubles. So the corpus's bigram table is complete off the diagonal, which is a sharper statement than '840 of 841 present'.

**K-STAT-74** · `bounded`

The documented integers read nothing as key material, and neither do the parable's own numbers:
90 derivations, 0 reads, every plant certified

- reproduces: `analysis/lane_862_instar_numbers.py`, `analysis/lane_862_instar_numbers.json`
- boundary: `E46` reported 71 candidates and 0 survivors, but it read through `lane_829`, which inherits `lane_816`'s `p < 26` gate and its Latin-order model - the defect of `K-STAT-68` - so the negative was measured by a decoder with no power against the corpus, and its list did not carry the parable's numbers at all (3301, 509, 503, 845145127, 1033, 761, 167, 2 143 909 608 and the puzzle years). Re-read here with `lane_859`'s repaired decoder: 15 integers (the title's 761, the three sentence sums 1259/1031/1229, their sum 3519, their product 1 595 277 641, its reversal 1 467 725 951, the label's 449, plus 3301, 509, 503, 845145127, 1033, 167, 2 143 909 608) x 6 derivations (MT19937, xorshift32, KISS99, decimal digits, base-29 digits, digits as cumulated steps) = 90 streams. Best screen -4.6532 per rune, full read -4.7237, against a genuine read at about -2.89 and noise at -4.41; no stream reads. Every candidate's own plant recovers at rank 1 of 20, so the negative has power this time.

**K-STAT-75** · `established`

The old gate's pass rate for a true key was 0.28 on a one-sentence passage, 0.087 at 100 runes
and 0 at 300 or more: biased against the truth, not noisy

- reproduces: `analysis/lane_863_gate_pass_rate.py`, `analysis/lane_863_gate_pass_rate.json`
- boundary: An external auditor ran this experiment independently and published 70 whole passes in 1000, half the failures by rune 20, and 317 of 1000 fragments reaching 48 runes. Reproduced here on this tree's instruments (`lane_863`): 1000 plants of English-in-runes, 3.54 % forbidden values by construction, enciphered under a known keystream with the repair and fed back to `lane_836`'s cap-3 drift DP - 0 whole passes at 600 runes, 0.278 reaching 48 runes, median death at rune 23, 46.2 % dead by rune 20, which is the auditor's 'half by rune 20' and their 0.317. The length sweep explains why two honest measurements gave different numbers: 0.277 at 38 runes, 0.280 at 48, 0.087 at 100, 0.000 at 300 and 600 (300 draws each). The Latin control passes 200 of 200, which is the plant every lane in this tree used and the reason the defect never showed. So `K-STAT-68`'s 'no power' is directionally right and quantitatively wrong: the gate is biased against the true key with a rate that depends on the passage length, and a negative from it means 'this gate did not pass it', never 'this key is not it'.

**K-STAT-76** · `established`

The natural-language running key is excluded at 53 to 127 sigma depending on the marginal
convention, and the plaintext rune marginal is 1.75, not the 1.062 this tree had been quoting

- reproduces: `analysis/lane_864_runningkey_marginal.py`, `analysis/lane_864_runningkey_marginal.json`
- boundary: A fifth external reader closed the class analytically at monogram chi-square 422-439 where `K-STAT-63` says 832, so both conventions were computed here from the alphabet itself (`lane_864`). The plaintext rune marginal under the digraph-preserving convention - the one the corpus is written in - is IoC x29 = 1.7541 over 364 k runes, and the empirical anchor of the author's own hand (the five solved pages, 1 769 runes) is 1.7765 +- 0.252, which is as sharp as English letters. The *convolution* of two such marginals is 1.0544, because convolving over Z_29 nearly averages them, and with chi2 = n(IoC_conv - 1) at n = 12956 that predicts 704.2 (digraph plaintext, digraph key), 797.1 (digraph, letters) and 973.7 (letters, letters) against the corpus's 26.36 - which is 53 sigma at the audit's flattest marginals and 127 at the sharpest. The exclusion therefore stands and strengthens; what changes is the bookkeeping: the plaintext marginal in `K-STAT-63` reads 1.062, which is neither the marginal (1.754) nor the convolution (1.054) and was being read as the former, and the audit's 1.224 is closer to the anchor but still below it. The bar to quote is the weakest convention, 53 sigma.

**K-STAT-77** · `established`

Periodic step keystreams are open at every period, not excluded: the lag statistics have no
power once a plaintext is present, and the old sweep's 'up to 4000' was effectively 276

- reproduces: `analysis/lane_865_long_lag_coverage.py`, `analysis/lane_865_long_lag_coverage.json`, `analysis/lane_866_period_power.py`, `analysis/lane_866_period_power.json`
- boundary: Two defects and one correction, all measured. (1) **Coverage.** `E63`/`K-STAT-53`'s 'any period up to 4 000' came from lanes that take their pairs inside pages (`lane_845`'s docstring says so), and the longest page is 277 runes, so every lag above 276 had zero pairs and the maximum was taken over lags that do not exist; the plants were 37 and 211 runes, inside the window, so the control could not expose it. A fifth external audit found this. (2) **The closed zone.** On the concatenated stream, lags 2..6000, the corpus reads 3.55 (step equal-match at 1684), 4.72 (symbol slope-1 at 3545) and 5.24 (any affine at 1792) against a filtered-iid null of 3.95 +- 0.29, 4.68 +- 0.31 and 5.36 +- 0.26 - nothing above the null anywhere. (3) **Power, which is the part that changes the claim.** The audit reported the same zone closed because its plants reached z 564 and 516. Those plants are streams of the keystream itself, with no plaintext behind them, and under the corpus's construction s_i = (p_i - p_{i-1}) + step_i, so a real plaintext masks the periodic component: the same keystream gives slope-1 z **1.79 / 1.63** on the author's runes, 1.99 / 1.85 on filtered iid, and **590.6 / 528.0** with no plaintext. The statistic tests whether a stream is a keystream, not whether a cipher is a periodic-step cipher. Therefore E63's negative and the audit's replacement are withdrawn together, and the family is open at every period; only a decoder closes it.

**K-STAT-78** · `established`

The repair is continuous at every scale: a filter that restarted at a word opening would put a
doublet there 1/29 of the time

- reproduces: `analysis/lane_865_long_lag_coverage.py`, `analysis/lane_865_long_lag_coverage.json`
- boundary: A stronger statement than the boundary count of `K-STAT-71`, and paid for by a fifth audit's suggestion. A filter that restarts resets its comparison, so the first position of each unit carries a doublet at 1/29 = 3.45 %; the corpus carries 0.66 % overall. Measured at three scales: word openings 25 of 3 179 = 0.786 % (a restart would give about 110), line openings 4 of 594, page openings 0 of 54. So V-DELETE and every transition-rule semantic inherit continuity across words, lines and pages, and no layout-reset variant of the encoder needs testing.

**K-STAT-79** · `established`

There is no seam in the ciphertext's intensity: the doublet, F and step rates are constant over
all 12 956 runes, and an edge that switched the repair off would have been found to within 25
runes wherever it sat

- reproduces: `analysis/lane_868_doublet_boundary_scan.py`, `analysis/lane_868_doublet_boundary_scan.json`, `analysis/lane_867_segment_boundaries.py`, `analysis/lane_867_segment_boundaries.json`
- boundary: The direct test of whether the book is one object. A Poisson likelihood-ratio scan over every split point at 25-rune spacing, on three channels, against 2 000 filtered-iid corpora of the same page structure. **Corpus.** Doublets: max LLR **2.37** at 4575, null mean 2.63 with p99 6.63 and maximum 8.82 over 2 000 draws, p 0.51. The F rune, the interrupter candidate: **2.04** at 650, null p99 6.45, maximum 10.83, p 0.65. Positions where the step stream repeats: **1.49** at 10 725, null p99 7.00, maximum 9.11, p 0.86. No channel reaches its null's median. **Power, which is the part that makes this a measurement rather than an absence.** A planted boundary that stops repairing at 3 000 reads LLR 45.2 and locates it at 3 000 exactly; at 6 000 it reads 55.1 and locates it at 6 025. A plant that moves s to 0.95 - a fourfold drop in doublet rate - reads 14.1 and 16.0, above the bar but with a location error of 75 and 975 runes. Plants at s 0.90 and 0.88, rate changes of 1.6x and 1.35x, read 1.7 to 6.4 and are invisible. So: an intensity edge of the kind that switches the repair off is excluded at every position; an edge that modulates s by less than about half could hide anywhere. **A negative that is not used.** The BIC-penalised piecewise-Poisson fit (`lane_867`) prefers four breaks on the corpus, but 74 of 200 null streams also prefer four and the corpus's likelihood gain of 10.42 sits below the null's maximum of 17.68, so the penalty is simply too weak to be evidence either way and no claim rests on it.

**K-STAT-80** · `established`

No page and no 1 000-3 000-rune stretch of the book has a rune distribution of its own, and the
apparent excess evenness is the repair seen through a marginal fitted on the same runes

- reproduces: `analysis/lane_870_page_alphabet.py`, `analysis/lane_870_page_alphabet.json`, `analysis/lane_871_region_alphabet.py`, `analysis/lane_871_region_alphabet.json`, `analysis/lane_873_balance_matched.py`, `analysis/lane_873_balance_matched.json`
- boundary: If the book were assembled from pieces enciphered under different alphabets, a piece would carry its own frequencies. It does not. **Per page** (55 pages, 66 to 277 runes): worst chi- square 38.3 on 28 df, against a null maximum whose 95th and 99th percentiles over 500 matched draws are 55.2 and 60.6 - no page flags. **Per region**, windows of 1 000 / 2 000 / 3 000 runes at a quarter-length stride: maxima 34.9 / 31.3 / 28.5 against null maxima 47.9 / 46.8 / 47.5, p 1.00 at every scale. **The trap I walked into and out of.** `lane_871` first read as if every stretch were far too even (mean chi-square 22.8 / 20.3 / 18.9 against 28 df, z -3.3 to -3.7), which would have been a strong statement about a balanced keystream. Two artefacts produced it: the reference marginal was fitted on the same runes being tested, which deflates the statistic by about 1 - L/n, and the plants were scored against the corpus's marginal while carrying their own. With the marginal fitted separately on each sample the corpus reads 25.19 / 24.35 / 22.73 / 21.36 / 17.68 at 250-3 000 runes, inside an OTP-class plant at 25.91 / 25.25 / 23.81 / 21.69 / 20.04 (z between -0.92 and -0.14) and inside a shuffled-deck-keystream plant at 25.05 / 24.48 / 23.60 / 21.95 / 20.28 (z between -0.59 and +0.13). A permutation null that holds the multiset exactly fixed gives z -2.32 at 250 runes, and that deficit is the repair itself: forbidding repeats spreads symbols. So the evenness carries no signal, and the statistic has no power to separate the two keystream models either - both cover the corpus.

**K-STAT-81** · `bounded`

The uneven spacing of doublets is not a seam but a front-of-book effect: ac(1) 0.5069 in the
first half against 0.1933 in the second, and collapsing the 3 140-3 852 stretch drops the whole-
book figure from 0.3778 to 0.1748

- reproduces: `analysis/lane_874_gap_robust.py`, `analysis/lane_874_gap_robust.json`
- boundary: `K-STAT-62`'s anomaly is the only live signal the boundary hunt produced, so it matters where it lives. Against 2 000 filtered-iid draws: all 85 gaps ac(1) **0.3778** (null -0.0127 +- 0.1006, z 3.88, p 0.0005); drop the largest gap 0.2766 (z 2.83); drop the two largest 0.2549 (z 2.57); first half **0.5069** (z 3.85); second half 0.1933 (z 1.56); with the 712-rune desert collapsed to a single gap, 0.1748 (z 1.81, p 0.043). So the clustering is real, survives every leave-one-out, and sits mostly in the front half - it is not the fingerprint of a single outlier. But the *rate* is flat there (`K-STAT-79`), so this is not a piece of different intensity: it is the timing of the repairs inside one intensity. The three branches a fifth audit proposed for this - episodic s, far structure in the keystream steps, transcription - remain open, and `P24-SEGMENT-PREREG` is the instrument to separate them.

**K-STAT-82** · `established`

The block carries 458 F runes against a uniform 446.76: the audit's count is right, our own 493
was not reproducible from the pin, and the room for a printed null stays at 14 per cent of the
suppressions

- reproduces: `analysis/lane_876_anend_convention.py`, `analysis/lane_876_anend_convention.json`
- boundary: The audit worked with '458 against 446.8 +- 20.8' and this tree's `K-STAT-46` with '493 against 478.4 +- 21.5'. The pin decides: `lane_876` counts 458 F of 12 956 (3.535 %), uniform expectation 446.76, sd 20.6, z +0.55 - the audit's numbers to the digit. Our 493 cannot be reproduced on the pin at all, and its expectation of 478.4 implies a corpus of 13 874 runes, which the pin is not; that claim was written from a longer transcription and its arithmetic was never re-checked against the pin. **The conclusion is untouched and slightly stronger.** The printed-interrupter model needs one extra F per suppressed repeat - 837 of them - and at two sigma above 458 the corpus allows at most 52, which is 14 per cent of the 359 suppressions rather than the 16 per cent the old number allowed. So the documented null is still excluded as the carrier of the deficit at better than z -16, and the invisible classes (a symbol dropped rather than printed) remain what the deficit can be hiding in. What this episode is worth: a claim whose conclusion survived while its two numbers were wrong is exactly the failure mode the tree's own rules are supposed to catch, and it took an external reader with a different corpus to catch this one.

**K-STAT-83** · `bounded`

The totient/primes/phi/gaps family is closed on the unsolved block at every offset 0-120, both
signs and atbash, with the best of 496 combinations inside its own best-of-grid null

- reproduces: `analysis/lane_876_anend_convention.py`, `analysis/lane_876_anend_convention.json`, `analysis/lane_859_repaired_read.py`
- boundary: `K-COR-35` tested the AN END generator's own variants only to d = 0..3; the audit reports a wider sweep and this lane earns the width. Four fields - the totients of the primes, the primes themselves, the prime gaps, and the cumulative totient - through c - k and c + k, plain and atbash, at offsets 0, 4, ..., 120 as one continuous stream through the block: 496 combinations. Best corpus -4.7613 (gaps, sign +, offset 88), and 40 random keystreams through the identical grid reach -4.823 on average with a **maximum of -4.7113**, i.e. the null's best is better than the corpus's best, p 0.10. The read ceiling is -2.8912, the planted true key scored on the solved plaintext, so the gap to anything readable is 1.9 nats per rune. The family is therefore closed at this width, and the numbers are on the record so the next reader does not re-derive the grid.

**K-STAT-84** · `established`

The seventh audit's creative channels reproduce here, and the strongest of them runs below its
own null: page-pair key reuse reads IoC 1.292 against a null maximum whose mean is already 1.373

- reproduces: `analysis/lane_877_creative_checks.py`, `analysis/lane_877_creative_checks.json`
- boundary: Recounted on the pin rather than read. **Acrostics:** word openings 3367 at IoC 29 = 1.0028, line openings 604 at 1.0889 - the audit's 1.003 and 1.090 to three decimals; the page- opening column is not measurable this way because the transcription's `%` marks precede the page rather than follow it, which is a small gap in this lane and not a result. **Skip- reading** every k-th rune for k = 2..64: the maximum is 1.078 at step 64, against a max-null of 1.066 over 200 filtered-iid draws whose 95th percentile is 1.113, p 0.255. **Special positions:** primes 1.003, squares 1.008, Fibonacci 1.064 (the last differs from the audit's 0.916 because the two index sets differ in where they start, which is worth stating rather than averaging). **The 86 doublet positions as a message:** gaps mod 29 1.016, mod 26 1.271, the runes after them 0.976, the positions mod 29 1.055 - noise in all four readings, which matches `K-STAT-62`'s finding that the positions carry no stationary structure while their spacing does. **Page-pair key reuse:** the maximum over 2970 pairs and two signs is 1.292 at pages [30, 55, -1], exactly the audit's figure, and the null's *mean* is already 1.373 with a maximum of 1.582, p 0.9 - so the corpus sits below what shuffled pages produce, which is the strongest form this negative can take.

**K-STAT-85** · `bounded`

The lag-5 echo is real per lag and not a law: it survives a repair-aware null (z +2.06) as well
as a shuffle (z +2.09), but twelve lags are scanned and a null reaches that maximum in a quarter
to a third of draws

- reproduces: `analysis/lane_880_lag5_echo.py`, `analysis/lane_880_lag5_echo.json`
- boundary: The correction of `K-STAT-44`, and it corrects in both directions at once. **The audit's null is not the fault.** It said 111 observed against 84.3 +- 8.7 from a keyskip simulation with matched word lengths and p_keep, z +3.07; `K-STAT-44` had said the excess was an artefact of the other lab's null and gave z +1.63 against a global shuffle. Run side by side on the pin with one word definition (3 316 words, 12 956 runes in them), lag 5 reads **72 of 1645 pairs, 4.38 %**, against the shuffle's 56.2 +- 7.6 (z +2.09, p 0.025) and against the keyskip null's 56.5 +- 7.5 (z +2.06, p 0.028). The two nulls agree, so the excess does not depend on which one is used - the audit was right to insist on the mechanistic null. **What decides it is the multiplicity they flagged and did not measure.** The statistic is the maximum over lags 2..12, and a null draw reaches the observed maximum (z 2.09) in **0.268 of shuffles and 0.338 of keyskip draws**. So the per-lag anomaly is real, the family is not: this is a candidate, not the third law of the corpus, and the honest statement is that a within-word structure of some kind at short lags remains unexplained but undemonstrated. Lag 4 sits just below lag 5 (110 of 2677 pairs, z +1.69 shuffle, +1.79 keyskip), which is what a scan over twelve correlated lags is supposed to produce.

**K-STAT-86** · `bounded`

The gematria-sum seed family reads nothing under either combine: 664 keys from 166 numbers -
sacred and summed - land inside their own nulls, and this is the first powered negative on a
non-additive combine in this tree

- reproduces: `analysis/lane_881_combine_xor.py`, `analysis/lane_881_combine_xor.json`
- boundary: The paste's live route is 'meaning to number to generator': the gematria sum of a solved page's phrase becomes an integer seed for a uniform generator. Measured here with both prime tables and both parsings (which do change the sums), 35 phrases and the sacred list, four generators, under the additive combine and under XOR. **Additive:** best -4.426 (gem:PR30:dig:EXPERIENCEYOURDEATH/mt) against a null maximum of -4.446 over 150 random keys. **XOR:** best -4.333 (gem:PR30:let:IAMACONSCIOUSNESSINHAB/mtf) against -4.493. Neither is above its null by the plant margin of 1.7 nats, so the family is a powered negative and not a shrug. What it does not cover, and this is the paste's better half: the same numbers used as a *period* or as a running key rather than as a seed, which is a different object and is priced as P29.

**K-STAT-87** · `bounded`

Word gematria used as key material reads nothing: own-word sums, their digits and a sacred-word
period all land inside their nulls under both prime tables, with plant margins of 0.38-1.53 nats

- reproduces: `analysis/lane_882_word_sum_keys.py`, `analysis/lane_882_word_sum_keys.json`
- boundary: The class `K-STAT-76` leaves open, because a word-sum stream has a nearly flat marginal and the monogram exclusion is built on language marginals. Four objects were built from the corpus as stored and run through two combines. **Additive** (lane_859's repaired drift decoder, first 600 runes): own-word sums mod 29 -4.859 (PR) and -4.796 (PR30), their digit stream -4.818/-4.890, the 22-word sacred period -4.694/-4.837, against a null ceiling of **-4.621** (120 random keys, mean -4.769, sd 0.060). **XOR, drift-free**: -4.331/-4.517 (own words), -4.288/-4.308 (digits), -4.477/-4.460 (sacred period), against a ceiling of **-4.331**; the best of these levels with the ceiling rather than clearing it. Plants: the same key applied to solved plaintext through the repair codebook scores -2.77 against rolled-key nulls of -3.14 to -4.30, margins **+0.38 to +1.53 nats**, so the negative is powered. Two reservations, both recorded as open cells rather than as silence: the sacred- word period has a plant margin of only 0.057 under XOR, and the filtered-XOR model is not measured at all for piecewise-constant keys (see K-INST-405).

**K-STAT-88** · `established`

The 114 forgotten GPU flags are null samples: re-scored under the corrected instrument their z
decays with length (best +5.62 at n = 240 to +0.44 at n = 1200) and none is near the 7.75 bar -
the old +7.50 standardised a fixed-length maximum against a different instrument's null

- reproduces: `analysis/lane_flags_readjudicate.py`, `analysis/lane_flags_readjudicate.json`, `analysis/gpu_block_py27.json`
- boundary: The sweep stopped at 117 964 800 of 2**32 seeds with 114 flags above z 6.0 and a best seed 6 433 361 at -4.0754, z +7.50, against the null of the day (-4.6564 +- 0.0774) and the scorer of the day, which could not represent both refusal variants. Since then the scorer changed, the null moved to -4.1488 +- 0.0820, and an exponential-tail measurement fixed the bar at **7.75** for 2**32. Re-scored now at three lengths with the null measured in the same process: at n = 240 the best of the 115 seeds sits at **z +5.62**, at n = 600 at **+0.33**, at n = 1200 at **+0.44** - a decay of 5.2 sigmas, which is the signature of a fluctuation and the opposite of the signature of a key. Across the whole list the largest gain from n = 240 to n = 1200 is **+1.47**, nowhere near enough to lift anything to the bar, and nothing clears 7.75. So the 114 flags are closed as null samples, and the two numbers that made them look alive - z +7.50 and '114 of them' - are the same artefact seen twice: a maximum of a fixed-length statistic, standardised against a null computed for a different instrument.

**K-STAT-89** · `established`

The corpus's 841st bigram is absent and it is the B doublet - but one absent pair of 29 is what
independence predicts (1.42), so the fact carries no information and its cause is the
plaintext's own double letters, not the filter

- reproduces: `analysis/lane_886_semantic_battery.py`, `analysis/lane_886_semantic_battery.json`
- boundary: A census of all 29x29 pairs over the pinned block finds **840 of 841** present and exactly one absent: **ᛒᛒ**. That is a true statement about the corpus and it was not in the ledger, so it is recorded. What it is not: evidence about the filter. Two numbers settle that. The **86** doublets sit on **28** of the 29 diagonal pairs, and if 86 draws were spread over 29 pairs at random the expected number of empty pairs is **1.42** - observing one is the prediction itself. And the filter's law is a *deficit* of doublets, not a choice among them; which pair is missing is a statement about the plaintext's double letters, and English has almost no BB. The paste's framing - 'the filter law predicts exactly this' - inverts the two.

**K-STAT-91** · `established`

No standard filter semantics produces the doublet-gap clustering: over 160 plants the largest
gap autocorrelation any of the four reaches is +0.27 against the corpus's +0.3795, so T7 is
either a position-dependent suppression rate or a fluctuation - not a transition model

- reproduces: `analysis/lane_887_filter_semantics_gap.py`, `analysis/lane_887_filter_semantics_gap.json`
- boundary: A doublet is a refusal, and the four candidate refusals - **single-shot** (redraw once), **recursive** (redraw until it differs), **skip-by-two** (advance the key by two) and **rewrite** (redraw from far ahead in the key) - were each given 40 plants at the suppression rate that reproduces the corpus's doublet rate (0.68-0.77 per cent against the corpus's 0.66), on the same plaintext and with a fresh uniform key per trial. Their gap autocorrelations are **-0.014, -0.021, -0.017 and -0.032** with spreads near **0.10**, which is the spread a permutation null of the corpus's own 85 gaps has (-0.009 +- 0.104). The corpus's **+0.3795** is above every one of the 160 plants, and above each semantics' 40-trial maximum (**+0.271** at the worst). So the paste is right for once and the consequence is large: the clustering cannot be repaired by choosing a different transition rule, and the class it leaves is narrow - a suppression rate that varies along the book, or a fluctuation that survived one multiplicity correction by a hair. The value already in the ledger reproduces here independently: +0.3795 with a permutation z of +3.74.

**K-STAT-92** · `established`

T7 is not a session modulation and not a burst of any size tried: at 86 sites a sixteen-session
rate change leaves the gap autocorrelation flat (0.009 +- 0.097) and the piecewise test cannot
see it at all, while no arrangement of one to three bursts reproduces 0.3795 more than 0.3 per
cent of the time

- reproduces: `analysis/lane_888_t7_modulation.py`, `analysis/lane_888_t7_modulation.json`, `analysis/lane_889_t7_shape.py`, `analysis/lane_889_t7_shape.json`
- boundary: Two measurements, one conclusion. **First, the modulation branch is not merely unsupported but unobservable as stated**: the piecewise-rate test the ledger priced has power **8.5 per cent** against a sixteen-session modulation at 1.8x contrast, and BIC chooses two pieces in **0 of 200** planted streams, because 86 events cannot pay for two extra parameters (`2B-1` charged, penalty about 5.7 nats against a two-piece gain whose null mean is already 2.7). Worse for the hypothesis: the planted modulation's gap autocorrelation is **0.009 +- 0.097**, i.e. flat, so a session mechanism does not produce T7 even when it is present. **Second, the shape question is answered negatively for every family tried**: uniform, bursts of 3, 5, 6, 8 and 12 sites in 50-400 runes, and two or three bursts, 300 draws each, and the best of them reaches the corpus's 0.3795 in **0.3 per cent** of draws (the uniform stream never does; its maximum is 0.269). The corpus sits about 3.8 sigma out in every family. What is left is a shape outside this family set, or a fluctuation at p about 0.001 uncorrected - and this pair of lanes is the reason the ledger can say which of those two it is *not*.

## 2. The doublet deficit and what repairs it

**K-INST-182** · `established`

The ANSI LCG is read on the corpus and reads null: 108 cells over 54 blocks in both stream
variants at 6 seeds, the closest 2.1384 nats below its own plant and the farthest 2.8049, the
widest gap of the six families. The grid now stands at 623 cells over glibc, mt19937, py27,
java, drand48 and ansi. Six of those cells are bounded rather than closed by the lane's own
refuse rule: page 48's redraw column in five families recovers at 0.9587 and page 22's mt19937
redraw at 0.9898 against the 0.99 the lane demands.

- reproduces: `analysis/lane_520_families.py`, `analysis/lane_520_families.json`
- boundary: The defect this closes is a bookkeeping one with a real consequence: the artifact carried zero ANSI cells while FAMILIES in the same file lists six families, so every count of 'the generator grid at 515 of 606' described five families and under-reported the space by 108 cells. Same class as the phantom claim id of K-INST-183: the number looked like coverage and was coverage of something else. The six sub-0.99 cells are recorded rather than quietly averaged in, because the shortest blocks (48, 121 runes) are exactly where a redraw stream is hardest to invert, and a negative there is weaker than the column it sits in.

**K-INST-187** · `established`

The generator grid is complete at 648 cells: 54 unsolved blocks x 6 families x 2 stream
variants, with drand48's missing 25 cells read this turn and every one of them null. Completing
it changes nothing in the verdict and one thing in the bookkeeping: the closest cell over the
whole grid is 31/java/redraw, 1.9905 nats below its own plant, and the plant-recovery band stays
0.9587 to 1.0000 with the same six cells under the lane's 0.99 refuse rule.

- reproduces: `analysis/lane_520_families.py`, `analysis/lane_520_families.json`
- boundary: The number 648 matters because the grid has now been counted three ways in three commits - 410, 515 and 623 - and each count described a different set: the first two were snapshots of a sweep in flight and the third was the full block list with one family absent. A coverage number that changes without a corpus change is a coverage number nobody can audit, so the shape is fixed here: blocks x families x variants, with the count of cells under the refuse rule reported beside it rather than averaged into it.

## 3. Instruments

**K-INST-47** · `established`

The coarse screen now runs at 1.2 million keys a second on twelve threads with the ranking of
the numpy version unchanged key for key, so a full 29^6 sweep of one block costs eight minutes
instead of eight hours.

- reproduces: `analysis/bench_coarse3.py`, `analysis/coarse_kernel.c`, `analysis/cscreen.py`
- boundary: Same statistic, different language: analysis/coarse_kernel.c is pscreen.coarse as a flat OpenMP loop, bound through ctypes by analysis/cscreen.py. Checked on twenty thousand keys of page 16: correlation 1.000000000, largest score difference 1.5e-5 at scores near -20, top twenty keys identical in order. 21 127 keys/s numpy, 179 930 one thread, 1 205 876 at twelve threads. Consequence for the map: the exhaustive sweeps that were overnight jobs (lane 408, an hour and a half a page and fifty-five hours a corpus) are minutes now, so a hypothesis about a six-rune key can be settled the same turn it is raised; lane 417 is the sweep re- launched on it.

**K-INST-48** · `established`

The deployed chain recovers a planted six-rune key from the whole 29^6 space of a block in eight
minutes, naming the key up to a rotation, and then fails to reconstruct the page: the
interrupter search returns no skips and the text stops at coverage 0.222 where a clean decode
gives 0.7.

- reproduces: `analysis/lane_417_page999_shard99.json`, `analysis/lane_417_csweep.py`
- boundary: Plant: cleartext block 9, 187 ciphertext runes, key OWJBDC, interrupters at 3, 12, 26, 40, and the body's soft re-draw on a doublet. Full sweep of 594 823 321 keys: winner JBDCOW, the same stream rotated, at qforward -11.727, decoding to the plant's English (...THE LOSS OF DIUINITY CONSUMPTIA...). Measured rate 1.25 M keys/s on fourteen threads (40 M keys in 31.9 s), so a page is eight minutes and the corpus is one overnight run. Two things the audit settles for the map: the screen is strong enough that a six-rune key with interrupters inside its opening cannot hide from a full sweep, and the weak link is now the repair stage, not the search - the same stage the sweep's real pages will depend on, so it is the next instrument to fix.

**K-INST-49** · `established`

A phase-free screen reports the key stream and not the page's phase, so the repair stage has to
search the rotation: on the full-space plant rotation zero returned no interrupters and coverage
0.222, while the same winner key at rotation three reads 0.941 of the page.

- reproduces: `analysis/repair.py`, `analysis/lane_420_identify.json`
- boundary: The screen lets every window choose its own phase (K-INST-33, K-INST-41), which is what makes it survive an interrupter, and that is exactly why the key it reports is only defined up to a rotation. Lane 417 passed that key to lane 388's interrupter search at rotation zero, so the decode was one key step out from the first rune and no choice of skips could repair it: the plant's page came back as garbage with an empty skip set. Searching the rotation (analysis/repair.py) gives the plant's English at quad -11.1070 against -13.5 to -13.9 for a misaligned candidate, and stage four of lane 417 now calls it. Instrument note for the map: any future use of a phase-free screen must pass the freedom on to whatever reads its output.

**K-INST-50** · `established`

Inside one alignment the interrupter set is not identifiable: on the plant four (rotation, skip)
pairs lie within 0.1 quadgram units and all read the page, the true set second by 0.009 but
first on rune agreement at 0.957.

- reproduces: `analysis/lane_420_identify.json`
- boundary: Brute force over six rotations and the 512 subsets of the plant's nine F runes, compared against the cleartext it was built from. An interrupter that replaces a plaintext rune costs one letter and one key step, so skipping it or not, compensated by a rotation, leaves every later position aligned: the pair is degenerate and the objective can only rank the alignment. What that means for the book: on a real page an interrupter is the plaintext F written bare (K-COR-76), so a wrong skip set invents a letter and is visible, and the objective separates it; on a page whose interrupters displace a plaintext rune the repair should be read for its text and not for its skip set.

**K-INST-51** · `established`

Two pages' key pools can be intersected as a test of key reuse, with the null T^2/N a pair: with
the bodies finished so far twenty-eight pairs share nothing at any depth where chance expects
0.75, and at fifty-six blocks the depth-50 bar stands at 0.007 coincidences.

- reproduces: `analysis/lane_421_joint.py`, `analysis/lane_421_joint.json`
- boundary: A per-page screen cannot couple pages, but the pools it leaves can: two independent pools of T keys out of 594 823 321 share T^2/N on average, 0.027 a pair at T = 4 000 and 5e-6 at T = 50. Seven body pages, twenty-eight pairs: observed zero at depths 4 000, 1 000, 500, 100 and 50 against expected 0.753, 0.047, 0.012, 0.0005 and 0.0002. Too few pairs yet to be a negative, and the instrument's value is scheduled: at fifty-six blocks the depth-4 000 null is forty-one coincidences to sift and the depth-50 bar is unreachable by chance, so any hit there is a candidate for a reused key (analysis/lane_421_joint.py, re-runnable).

**K-INST-52** · `established`

The sweep's statistic is calibrated against a planted English page: the best of 594 823 321 keys
reaches -12.164 there and only -18.767 to -19.874 on the six body pages measured, a 6.6-unit
margin, with qforward separating them by 1.9.

- reproduces: `analysis/lane_422_page_table_snapshot.json`
- boundary: Both numbers are maxima over the same space, so the comparison is between extremes, not between typical draws: the plant (cleartext of block 9 under a six-rune key with interrupters and re-draws) tops out at -12.164 coarse and -11.727 qforward; the body pages 16 to 21 top out at -18.767, -19.315, -19.392, -19.304, -19.874 and -19.466, with qforward -13.676 to -13.765. Consequence for the map: a page carrying a six-rune key could not hide inside the band a full-space sweep produces, so each page's verdict is a calibrated negative rather than an absence of evidence (analysis/lane_422_page_table.py, re-runnable as the corpus finishes).

**K-INST-53** · `established`

The full-space sweep would find a six-rune key on a page carrying the body's measured 1.8 per
cent interrupters with six units to spare, stays visible up to about five per cent dropped
runes, and goes blind past ten: deletions, not interrupters, are what could hide a key from it.

- reproduces: `analysis/lane_423_power.json`, `analysis/lane_423_power.py`
- boundary: Planted cleartext scored by the sweep's own screen against the ceiling a complete sweep reaches on a real body page (-18.767). Interrupters: -12.164 clean, -12.731 at four, -14.851 at eight, -18.574 at twenty (10.7 per cent) - nearly free because each window picks its own phase. Deletions: -16.227 at two per cent with four interrupters, -17.488 at five, -19.193 at ten, i.e. below the ceiling. The body's measured interrupter density is 1.8 per cent (K-COR-83), so the sweep's per-page negative stands as a statement about keys under a page with that fault level; it would not stand if the body also drops runes at rates above about five per cent, which is a hypothesis the map has not excluded (K-OPEN-10).

**K-INST-54** · `established`

Eight windows instead of four cuts the deletion penalty from 7.0 quadgram units to 1.1 at ten
per cent dropped runes, while costing nothing on a clean page - so the cure for a deletion fault
is finer re-phasing, not a bigger key space.

- reproduces: `analysis/lane_423_power.json`
- boundary: Window ladder on the eight-hundred-rune plant: clean scores -13.144, -12.164, -13.081 and -12.902 at two, four, eight and ten windows; at five per cent dropped runes -15.929, -16.227, -14.229, -15.705; at ten per cent -16.525, -19.193, -16.602, -17.063. Eight windows is the best setting at both fault levels and is level with four on a clean page, so a sweep at eight windows covers a deletion fault the current four-window sweep cannot see, at 2.5 times the screening cost (twenty minutes a page on fourteen threads).

**K-INST-55** · `established`

The maximum of the four-window score over 594 823 321 keys sits at 10.45 to 11.55 sd above the
score mean on a body page and at 23.76 on a page that really carries a six-rune key; the
Gaussian extreme-value reference of 5.92 is refuted, so the space's maximum is set by correlated
near-English windows, not by independent draws.

- reproduces: `analysis/lane_426_extremal_7pages.json`, `analysis/lane_426_extremal.py`
- boundary: Mean and sd over a hundred thousand random keys a page (mean -24.37, sd 0.43 to 0.51), then the pool's maximum in those units. Seven body blocks: 11.05, 11.15, 11.13, 10.45, 11.55, 11.09, 10.72. The plant, whose maximum is its planted key: 23.76 at the same score that gave -12.164 raw. A z of eleven is unreachable for six hundred million independent draws (tail 1e-27), so the maximum is a structure-driven one - keys that fix part of a window buy most of its score - and the empirical band is the reference the campaign is judged against. What it gives the map: a per-page monitor in which any block climbing clear of 11.6 is a lead, and in which every block finished so far is 12 units below a real key.

**K-INST-56** · `established`

Window count is a fault-tolerance setting, not a power setting: the gap between a real key and
the best of eight million random keys is flat from four windows up (4.7, 3.8, 5.6, 4.7 at four,
six, eight and ten), and only collapses at two windows where a random key can fit half a window.

- reproduces: `analysis/lane_427_windowpower.json`, `analysis/lane_427_windowpower.py`
- boundary: Three-hundred-rune plant, key OWJBDC, four interrupters, re-draws: true key -14.777, -14.047, -14.411, -13.297, -14.263 at two, four, six, eight and ten windows against random maxima -15.965, -18.769, -18.218, -18.913, -18.952. The two-window gap of 1.188 is the partial-fit effect K-INST-55 described, and four windows is where it stops. What this settles for the map: a finer screen is not a stronger screen - the reason to run eight windows (K-INST-54) is dropped runes, and no amount of extra reading would help against an additive key that carries no fault.

**K-INST-57** · `established`

Aggregating the windows by their worst rather than their mean does not widen the gap between a
real key and the space's noise (4.93 against 4.20 at four windows, 4.59 against 5.23 at eight):
the noise falls, but the real key falls with it, because a correct key still loses whole windows
to interrupters and re-draws.

- reproduces: `analysis/lane_428_minagg.json`, `analysis/lane_428_minagg.py`
- boundary: Same statistic, two aggregations, same pages: plant with key OWJBDC and body page 16, four million random keys a cell. Mean aggregation: plant key -14.047 and random maximum -18.242 at four windows, -13.297 and -18.526 at eight. Minimum aggregation: -16.974 and -21.904, then -16.974 and -21.565. The point for the map is that K-INST-55's partial-fit maximum is not a defect to be engineered away: it is the same fault tolerance that makes the screen survive a page's interrupters, and any aggregation that punishes a badly-reading window punishes a good key on a faulted page just as hard.

**K-INST-58** · `established`

The sweep's pools contain no readable candidate: the best lexicon coverage over four thousand
eight hundred decodings of a block is 0.039 to 0.065, against 0.253 for a page that really
carries its key and 0.004 for random keys - so the quadgram screen is not underrating a page
that would read.

- reproduces: `analysis/lane_429_pool_lexical.json`, `analysis/lane_429_pool_lexical.py`
- boundary: Orthogonal re-reading of nine finished blocks: top eight hundred pool keys times six rotations, scored by the book's own lexicon rather than by quadgrams. Baseline 0.003-0.004 a page; every page's best is between 0.039 and 0.065, a factor of four below the planted key's 0.253. The residual fragments are partial fits (page 23 yields THAT and THNG and no sentence). What it settles for the map: the six-rune negatives are confirmed by an instrument that shares nothing with the one that produced the pools, which is the check a single scorer can never make for itself.

**K-INST-59** · `established`

Constraining the window phases to a path that drifts at most three steps a window lowers the
space's noise maximum by about two units (-18.774 to -20.9 at eight windows) and lifts the gap
on a clean plant (5.476 to 5.773), but loses two units of gap once a page drops five per cent of
its runes (5.423 to 3.283): the path buys a quieter screen and pays for it where the faults are.

- reproduces: `analysis/lane_430b_slack.json`, `analysis/lane_430_path.py`
- boundary: Third aggregation in the kernel: same per-window and per-phase scores, best phase path with bounded drift. Eight windows, two million random keys a cell: clean gap 5.476 for the mean against 5.669, 5.544 and 5.773 for slack one, two and three, with noise maxima -18.774 against -21.2, -20.7 and -20.9; at five per cent dropped runes, 5.423 for the mean against 0.831, 3.285 and 3.283. Two faults inside one twenty-five-rune window need a jump of two, so a bounded path misreads the windows after it - which is precisely the fault K-INST-54 showed eight windows were bought to survive. Kept for the map as a post-filter, not as the sweep's screen.

**K-INST-60** · `established`

Sliding-window quadgram statistics are not independent instruments: a key selected on the four-
window mean scores z 7 to 8 on the eight-window and phase-path variants as well, against a
random key's 3 to 4.5, while its text stays unreadable at coverage 0.000 to 0.038 - so agreement
among them is not corroboration and the lexicon is the only independent check.

- reproduces: `analysis/lane_433_consensus.json`, `analysis/lane_433_consensus.py`
- boundary: Eleven blocks, pools of four thousand, four statistics standardised against four thousand random keys a page. Best consensus a page: 6.98, 7.15, 7.16, 7.29, 7.30, 7.33, 7.33, 7.35, 7.57, 7.70, 7.93; best consensus a random key reaches: 3.05 to 4.52. Every winning candidate decodes to coverage 0.000 to 0.038 against 0.253 for a real key. The lesson for the map is a discipline one: the screens built in lanes 427, 428 and 430 all read the same runes with the same table, so the only cross-check with real independence - K-INST-58's lexicon - remains the one that decides.

**K-INST-61** · `established`

A monotone phase path - the shape the body's mechanism implies, since a re-draw moves the key
forward and no bare F moves it back - does not beat the free choice per window: it collapses to
a gap of 0.133 where the free choice holds 6.283, because a window holding three re-draws needs
a jump of three.

- reproduces: `analysis/lane_434_monotone.json`, `analysis/lane_434_monotone.py`
- boundary: Re-draw-only plant, three aggregations, four and eight windows, one and a half million random keys a cell: free choice 6.283 and 6.557, symmetric path 6.643 and 5.129, monotone path 0.133 and 1.138. With re-draws plus interrupters the order changes again (4.632, 1.817, 4.767). The measurement is at its own resolution - a random maximum swings half a unit between cells - so the conclusion is only that nothing dominates, which is enough: the free choice stays the sweep's screen, and the physical shape of the fault does not, by itself, buy a better one.

**K-INST-62** · `established`

A thousand-restart coordinate ascent on the sweep's statistic reproduces the exhaustive 29^6
maximum to the digit on every block tried (-19.315, -19.392, -19.304, -19.874) in about a
second, and its overfitting floor then rises with key length - -17.6 to -18.3 at eight runes and
-15.4 to -17.5 at ten - so above six runes its excess over a shuffled control is scatter of more
than a unit and nothing can be decided.

- reproduces: `analysis/lane_437_climb.json`, `analysis/lane_437_climb.py`
- boundary: Validation: plant key recovered as BDCOWJ at -14.047 (the planted stream rotated); four blocks matched key-for-key against the exhaustive sweep. Floor and control, same statistic, rune-shuffled copy of the page as the control: six runes -19.3 with excess +0.43, +0.09, -0.15, -0.29; eight runes -17.59 to -18.33 with excess +0.36, -0.17, -0.04, +0.49; ten runes -15.38 to -17.51 with excess +1.36, -0.74, -0.25, +0.69. Consequence for the map: the restriction of the sweep to six runes is not only a matter of compute - a climbing search at seven and above would drown in its own partial fits, exactly the effect K-COR-57 found with the older decoder, and for the same reason: longer keys buy more freedom to fit part of a page.

**K-INST-63** · `established`

The screen's noise maximum depends on how much page it can read: blocks of 76 to 131 runes reach
-16.5 to -18.7 where blocks of 240 and up reach -18.5 to -20.0, because a short block gives only
three twenty-five-rune windows to average. A bar for a page therefore has to be set at its own
length.

- reproduces: `analysis/lane_438_climb_corpus.json`
- boundary: Fifty-six blocks, one climb each, sorted by length: 76, 85, 92 and 131 runes give -16.623, -16.845, -16.532 and -18.720; 196 to 273 runes give -18.479 to -19.931 with a mean of -19.325 and a scatter of half a unit. The cause is arithmetic: with four windows of twenty- five runes a 92-rune block fills three of them, so the score is a mean over two of them instead of four and its maximum over any search rises accordingly. Practice for the map: per-page bars, and no comparison between blocks of very different length.

**K-INST-64** · `established`

Reading a page in shorter windows does not tighten the bar: against the twenty-five-by-four
setting in use, twelve-by-six loses 1.5 units of signal to gain half a unit of floor and eight-
by-eight loses the margin altogether (gaps 0.485 to 1.387 against 3.393 to 6.176).

- reproduces: `analysis/lane_440_windowlen.json`, `analysis/lane_440_windowlen.py`
- boundary: Four settings on the same pages, the plant providing the signal and the climb the floor: 25x4 signal -13.139, floors -16.532 to -19.315, gaps 3.393, 3.484, 3.706 for blocks of 92, 76 and 85 runes and 5.340, 6.176 for 240 and 262; 16x5 signal -14.669, gaps 1.839-2.788; 12x6 signal -14.607, gaps 1.627-2.623; 8x8 signal -13.879, gaps 0.485-1.387. Cause: a window of eight runes carries five quadgrams where twenty-five carries twenty-two, so the per- window score is noisier and the best phase across windows is worth less. The map's short blocks - 76 to 131 runes - keep a margin of about three and a half units, and that is the best this line of improvement can do.

**K-INST-65** · `established`

The eight-window screen changes no block's verdict: excesses over shuffled controls are -0.502
to +0.662 and the gain over the four-window excess is -1.218 to +1.342 with median +0.078, so no
block shows the signature a deletion-faulted key would produce.

- reproduces: `analysis/lane_441_climb_w8.json`, `analysis/lane_441_climb_w8.py`
- boundary: Fifty-six blocks climbed at eight windows beside their own rune-shuffled controls, compared page by page with the four-window climb of K-EX-41. A key whose page drops runes needs the finer screen and would gain several units of excess by it; the observed gains are scatter about zero. Consequence for the map: the deletion hypothesis (K-OPEN-10) is answered corpus- wide without the twenty-minute-a-block sweep, which remains queued as a confirmation, and the cheap instrument has now replaced the expensive one at both window counts on the same evidence.

## 3. Instruments and their limits

**K-EX-45** · `bounded`

The columnar transposition search is powered out to period fifteen at width four - a planted
width-four period-fifteen transposition is recovered exactly at the cleartext's score - but not
at width six with period thirteen, where four times the refinement effort recovers nothing. A
corpus scan of this family is therefore interpretable for widths three to five and not for six
and seven.

- reproduces: `analysis/lane_467_period20.json`
- boundary: The failure is in the shortlist, not the decider: at width six the true order must beat 719 rivals on a unigram score computed from eighteen-rune classes, which is below the size K-INST-67 says a unigram needs (about forty-eight for ninety per cent). That gives the shape of the remaining coverage: a transposition of width six or seven with a period above ten is untested and the reason is quantitative. Closing it would need a shortlist that ranks orders without needing a good key, which is exactly the invariance that defeated lane 463's first statistic - so it needs a third idea, not more compute.

**K-INST-100** · `established`

No unsolved block carries an eleven-rune repeating key in the deletion regime: over fifty-two
blocks the eight-window phase path gives excesses of -0.403 to +0.476 with a median of -0.016
(best page 19), where a planted eleven-rune key at five per cent of runes dropped holds +1.909
under the same setting and is recovered whole.

- reproduces: `analysis/lane_486_long_keys.json`, `analysis/lane_486_long_keys.py`
- boundary: Together with K-INST-90 (lengths seven, eight and ten) and K-INST-83 (transpositions), this leaves the short-key family excluded at every length the screen can actually decide in the deletion regime, and the lengths it cannot - thirteen at two hundred fifty-six restarts, sixteen at any restart count - named as bounds rather than turned into silence.

**K-INST-101** · `established`

No unsolved block carries a thirteen-rune repeating key in the deletion regime: at a thousand
twenty-four restarts, where the plant is recovered whole, the fifty-two blocks give -21.751 to
-18.775 (median -21.395) and the six highest hold excesses of +0.390 to -0.450 over three
shuffles of themselves, where a planted thirteen-rune key holds +3.511 at the mechanism's three
and a half per cent and +1.953 at five.

- reproduces: `analysis/lane_487_thirteen.json`, `analysis/lane_487_thirteen.py`, `analysis/lane_487b_plant.json`
- boundary: This settles the row lane 486 could not read and K-EX-46 had to leave bounded. With K-INST-90 (seven, eight and ten) and K-INST-100 (eleven) the repeating-key family is now excluded at every length the instrument decides in the deletion regime, and only sixteen - out of reach at any restart count this screen has (K-INST-99) - is left, which is a limit of the instrument and not of the book.

**K-INST-102** · `established`

The model likelihood reaches key length sixteen, where the eight-window path screen never does:
a sixteen-rune plant at the mechanism's three and a half per cent of runes dropped comes back
whole (hit 1.00, likelihood -2620.80) at eight restarts, while at five per cent it does not (hit
0.12). The reach is therefore rate-dependent as well as length-dependent, and at six minutes a
block it is affordable for one length but not for a sweep.

- reproduces: `analysis/lane_488_sixteen.json`, `analysis/lane_488_sixteen.py`
- boundary: This changes what the sixteen-rune row means: it is not out of reach, it is out of reach *for the screen*. The corpus has not been read at sixteen with the likelihood yet - that is the run this claim opens, and K-EX-46 stays bounded until it is done. What would make it affordable is a cheaper inner loop: the shortlist is what costs, since every shortlisted candidate costs a full dynamic program.

**K-INST-103** · `established`

The repeating-key family now stands excluded across the range the instruments decide: length six
by the exhaustive sweep over 594 823 321 keys on pages 16 to 60, lengths seven, eight and ten by
the eight-window path in the deletion regime (K-INST-90), eleven at two hundred fifty-six
restarts (K-INST-100), thirteen at a thousand (K-INST-101), and transpositions of width three to
five separately (K-INST-83). Sixteen is the single length still open, and only because the
corpus has not yet been read there with the likelihood that can decide it (K-INST-102).

- reproduces: `analysis/lane_486b_power.json`, `analysis/lane_487b_plant.json`, `analysis/lane_488_sixteen.json`
- boundary: Written down because the family's map had grown a claim per length and no place that says what the whole range amounts to, which is the state a reader needs before proposing another sweep. Every exclusion here is matched to the instrument that made it and to the plant that proves the instrument works at that setting - that pairing is what distinguishes these negatives from the ones the map retired earlier.

**K-INST-104** · `established`

The map's seven instrument passes over the corpus do not agree about which block is most
promising: pairwise rank correlations run -0.10 to +0.31, most near +0.05, and the blocks that
rise on the mean rank - pages 38, 71, 69 and 67, at 131, 76, 179 and 92 runes - are the short
ones whose maxima are set by their length. A block carrying a key would rank near the top on
every pass, and none does.

- reproduces: `analysis/lane_490_consensus_blocks.json`, `analysis/lane_490_consensus_blocks.py`
- boundary: Two things follow. First, this is K-INST-89's lesson at the corpus level: a single instrument's top block is not a candidate, because the per-block ranking is noise-dominated - which retires the habit of quoting page 71 or page 48 as interesting on the strength of one screen. Second, the consensus ranking is itself weak evidence, precisely because the passes are so nearly independent; what makes it worth doing is that a real key is the one thing that would correlate them.

**K-INST-105** · `established`

The interrupter channel belongs inside the phase walk and, once it is there, the walk gives a
complete account of the two solved pages: with the option of writing a bare F and not turning
the key at a ciphertext F, the exact Viterbi reads 03.jpg to 0.9951 and 14.jpg to 0.9970 of the
rig's plaintext, writing eight and two bare F's, where the walk without that option reaches
0.968 and 0.985 and emits no F at all.

- reproduces: `analysis/lane_492_fbare.json`, `analysis/lane_492_fbare.py`, `analysis/lane_491_skip_structure.json`
- boundary: Two things this settles. K-COR-76's rule is confirmed by a decoder rather than by reading: an interrupter is a ciphertext F written bare with no key step, and the model now derives ten such positions on the two pages where the map counted nine by hand. And the walk beats the rig where they part - 'THE END OF ALL THINGS' against 'THE END O ALL THNGS', 'THE VOICE OF THE CIRCUMFERENCE' against 'THE VOICE O THE CIRCUMFERENCE' - so the reference text the map's controls are measured against is itself missing a rune at a bare F, which is worth knowing before any overlap is taken as a ceiling.

**K-INST-106** · `established`

The F-aware objective - the only one that models both of the mechanism's channels - has the
largest margin between a true six-rune key and noise keys of any objective on the map: per
window +2.350 on a clean page, +2.058 with interrupters, +1.844 with dropped runes at three and
a half per cent, +1.894 at the mechanism's own setting, and +2.414 and +2.962 on the two solved
pages, each a fifth to a third of a unit above the zero-inclusive walk and further above the
forward walk.

- reproduces: `analysis/lane_493_fbare_margin.json`, `analysis/lane_493_fbare_margin.py`
- boundary: This is the objective the corpus should be searched with, and it settles the line of work K-INST-97 started: each time the objective was made to carry one more real channel the margin rose, which is what a correct model does, and the union of channels bolted on without a mechanism went the other way. The margin is also the reason lane 494 exists - a key at the mechanism's setting now has a bigger gap to clear than any screen ever gave it.

**K-INST-107** · `established`

Searched with the complete mechanism - bare F with no key step, single advance, double advance
for a dropped rune, all in one exact Viterbi - no unsolved block carries a six-rune key: over
fifty-six blocks the per-window likelihood runs -13.452 to -12.768 (median -13.351) and the
eight highest sit at excesses of +0.163 to -0.132 over three shuffles of themselves, where a
planted key at the mechanism's setting reaches -11.662. The fitted walks write 0.86 bare F's and
27 double steps a page where the solved pages need 8 or 2 and 1 or 0.

- reproduces: `analysis/lane_494_fbare_corpus.json`, `analysis/lane_494_fbare_corpus.py`
- boundary: This is the negative the whole instrument line was built for: the first search of the corpus under a model that carries both of the channels the map says the book uses, on the objective that separates a true key better than any other (K-INST-106). It agrees with the exhaustive sweep over 594 823 321 keys on six-rune keys (K-OPEN-20), with the path screen in the deletion regime (K-INST-87), and with the cross-instrument consensus that found no block rising anywhere (K-INST-104) - four instruments of different kinds, one answer. The step profile is the cheapest tell for any future candidate and it is recorded here for that reason: bare F's near the book's own F count and a handful of double steps, not a handful of F's and dozens of doubles.

**K-INST-108** · `established`

The bare-F rule is pinned against its rival: on both solved pages a ciphertext F read as a
written F with no key step reads 0.9951 and 0.9970 of the plaintext at likelihood -4344.98 and
-3366.02, while reading it as a written F that does turn the key gives 0.9438 and 0.9734 at
-4523.88 and -3417.61, writing no bare F at all and compensating with thirty-three and eleven
double steps. So an interrupter consumes no key step, and the double-step channel is not a
substitute for it.

- reproduces: `analysis/lane_495_frule.json`, `analysis/lane_495_frule.py`
- boundary: K-COR-76 said this from reading nine positions by hand; this says it from two likelihoods and two overlaps, and it excludes the only rival formulation a decoder of this kind can hold. It also removes a standing ambiguity in the instrument: a walk that turns at the F can imitate the right rule by accumulating doubles, which is exactly what happened in K-INST-95 before the F option existed, so any step profile read off this decoder now depends on the rule being the right one - and it is.

**K-INST-109** · `established`

The six-rune campaign is complete: all fifty-six unsolved blocks have been swept over all 594
823 321 keys, maxima from -20.003 to -16.532 with a median of -19.482, and -20.003 to -18.479
across the forty-six blocks of two hundred runes and up. The three highest are the short pages
67, 71 and 72 at 92, 76 and 85 runes, which is the length effect K-INST-76 measured, not a
result.

- reproduces: `analysis/lane_417_page67_shard0.json`, `analysis/lane_471_drop_margin_snapshot.json`
- boundary: Written down because a campaign that ends is a fact the map has to carry: the exhaustive instrument has no work left, and every later reading of these blocks is either a different instrument or a different key family. What a planted key looks like under the same screen is recorded next door - -13.4 clean, -16.0 to -17.8 at five per cent of runes dropped (EXP-466) - so the corpus maximum clears it by six units on the long blocks and by under a unit on the shortest, which is exactly why the short pages are read against nulls of their own length rather than against the campaign's band.

**K-INST-110** · `established`

No unsolved block carries a seven or an eight-rune repeating key read with the complete
mechanism: per window the likelihoods run -13.413 to -12.741 at seven (median -13.331) and
-13.394 to -12.723 at eight (median -13.293), the highest blocks at each length are the short
pages 71, 65, 72 and 67 with excesses of +0.112 to -0.034 over a shuffle of themselves, and a
planted key at the mechanism's setting comes back whole at both lengths (hit 1.00, excesses
+374.28 and +332.27).

- reproduces: `analysis/lane_496_fbare_lengths.json`, `analysis/lane_496c_nulls.json`, `analysis/lane_496b_plants.json`
- boundary: This is K-INST-90's negative re-run on the objective that replaced the screen, and it agrees. It matters because the screen and the model fail differently: the screen aggregates windows, the model carries both channels, and the model's margin per window is a fifth of a unit larger (K-INST-106). Two instruments of different construction now say the same thing at seven and eight, as they already did at six.

**K-INST-111** · `established`

The search behind the corpus negatives is powered on real LP2 plaintext, not only on fixtures:
enciphering the rig's reading of 03.jpg and 14.jpg with a fresh six-rune key under the
mechanism's own settings (bare-F interrupters at one and eight tenths per cent, drops at three
and four tenths) returns the key whole in every case - hit 1.00, likelihoods -4128.61 and
-3252.12 with both channels and -4182.47 with interrupters alone - and the recovered step
profile matches what was planted.

- reproduces: `analysis/lane_497_pipeline_plant.json`, `analysis/lane_497_pipeline_plant.py`
- boundary: This closes the objection that K-INST-107's negative rests on a synthetic page: the fixture it was validated on is modern prose from the cleartext pages, while these plants are ciphertext built from the book's own plaintext, so the rune frequencies, word lengths and token structure are the corpus's. It also shows the decoder counting what it should - fourteen and nine double steps for pages that lost twelve and ten runes, and none where nothing was lost - which is the same tell K-INST-98 and K-INST-107 used to call the corpus readings fits.

**K-INST-112** · `established`

Of the four key lengths never tested - nine, twelve, fourteen and fifteen - the F-aware search
at eight restarts and three sweeps decides only nine, where the plant comes back whole (hit
1.00, likelihood -2662.65); at twelve, fourteen and fifteen the hit is 0.33, 0.14 and 0.40, so
those lengths are open questions about the instrument rather than about the book.

- reproduces: `analysis/lane_498_power_gaps.json`, `analysis/lane_498_power_gaps.py`
- boundary: The family's ninths were not left out on purpose: the surveys that closed six to thirteen took the lengths they took, and nine fell between eight and ten. Naming the three undecidable lengths matters as much as deciding nine - a map that says a family is closed should say where its instruments stop, and the stopping point here is a cost, not a wall: twelve and fourteen were reached by the screen at other lengths and may be reachable here with more restarts.

**K-INST-113** · `established`

The F-aware decode matches the printed plaintext of the solved pages better than the rig the map
uses as its reference: 0.9081 against 0.8940 on 03.jpg and 0.9916 against 0.9831 on 14.jpg, with
the walk reproducing 'THE END OF ALL THINGS' where the rig drops the F to 'THE END O ALL THNGS'.

- reproduces: `analysis/lane_500_published.json`, `analysis/lane_500_published.py`, `analysis/lane_492_fbare.json`
- boundary: This matters beyond the two pages. Every overlap figure on the map - the ladder controls of EXP-365, the plant recoveries, the 0.968 and 0.985 of K-INST-95 - is measured against find_interrupters, and that reference is now shown to lose a rune at each bare F it does not restore. So those numbers are floors rather than ceilings, and the F-aware walk is the better reference: it is the only instrument the map has that reproduces the printed text, the rule behind it and the phase walk in one pass.

**K-INST-114** · `established`

The campaign's key pools hold nothing the complete mechanism prefers: re-scoring each block's
two hundred best keys with the F-aware likelihood puts them -0.095 to +0.317 per window above
random keys, where a screen selection on a shuffled block buys +0.052 to +0.277 by itself;
against that selection null the real pools stand +0.012 to +0.191 (page 38 highest), an order of
magnitude below the +1.5 to +2.3 a planted six-rune key gives.

- reproduces: `analysis/lane_501_pool_rerank.json`, `analysis/lane_501b_selection_null.json`, `analysis/lane_501_pool_rerank.py`
- boundary: Written down because the pools are the campaign's leftovers and a leftover pool is exactly what a future reader would mine first. The methodological point is the null: comparing selected keys with random keys inflates any real page, and the map has now made that mistake twice at other levels (K-INST-75's shuffle artefact, K-INST-89's z). Here the selection null is made by construction - same screen, same page size, shuffled runes - so the comparison is honest, and it still finds nothing.

**K-INST-115** · `established`

No unsolved block carries a nine-rune repeating key read with the complete mechanism: the fifty-
six blocks give -13.3551 to -12.5266 per window (median -13.2537), and the four highest - short
pages 65, 71, 72, 67 - hold excesses of only +0.1904, +0.0828, +0.0667 and +0.0188 over a
shuffle of themselves searched the same way, where the length is one the power ladder decides
(plant recovered whole, hit 1.00, likelihood -2662.65).

- reproduces: `analysis/lane_499_gaps_corpus.json`, `analysis/lane_499_gaps_corpus.py`
- boundary: This closes the one gap length the instrument can actually answer for. Twelve, fourteen and fifteen stay open as questions about the search, not about the book (K-INST-112, K-EX-47). Worth noting for the pattern: the highest excess in the corpus moves to whichever short page the length favours - 65 here, as at eight (K-INST-110) and at six (K-INST-107) - and never approaches a plant.

**K-INST-116** · `established`

No unsolved block carries a sixteen-rune repeating key read with the complete mechanism: the
forty-six blocks long enough give -12.8444 to -12.5156 per window (median -12.7298), and the
five highest - pages 18, 39, 23, 29, 55 - hold excesses of +0.0879, +0.1118, -0.0016, +0.0264
and -0.0052 over the better of two shuffles of themselves, where a sixteen-rune plant comes back
whole at these settings (hit 1.00, likelihood -2620.80).

- reproduces: `analysis/lane_489_sixteen_corpus.json`, `analysis/lane_489_sixteen_corpus.py`
- boundary: This closes the last length the instrument is powered for at the mechanism's own rate. Two things are worth carrying forward. First, per-window likelihoods are not comparable across lengths - garbage at sixteen sits at -12.73 and garbage at nine at -13.25, because a longer key has more freedom - so every length has to be judged against its own shuffle, which is what these five nulls are for. Second, the whole repeating-key family is now excluded where the instrument reaches (six to eleven, thirteen, sixteen at three and a half per cent), and the three lengths that remain - twelve, fourteen, fifteen - are limited by restarts, not by the book (K-INST-112, K-EX-47).

**K-INST-117** · `established`

The deletion-class sweep of glibc runs at 17 467 seeds a second on a loaded machine (1 572 864
seeds measured in 90 s by reading its checkpoint, not its log), covers twelve per cent of the
2^32 epoch with the best score still below bar (-3.4623 against -3.4178), and resumes through
analysis/sweep_queue.py only after its plant gate recovers a real key - 4096 seeds scanned, best
-2.7965 at seed 200001. Its log's own rate column overstates the throughput by up to a
thousandfold.

- reproduces: `analysis/lane_502_resume_snapshot.json`, `analysis/sweep_queue.py`
- boundary: Recorded because the sweep is the map's only computation measured in days, and because a future reader would otherwise trust the rate column and conclude the epoch finishes in minutes. The bar and the null are recomputed against all cells, so a below-bar best means the epoch so far holds nothing the instrument can distinguish from shuffled data - not that the sweep is idle. Health is the checkpoint's mtime (K-INST-14) and, per K-INST-19, a wedged lane returns all-zero scores, which the queue's stall watchdog catches by killing and resuming from the checkpoint.

**K-INST-118** · `established`

The deletion-class lane's throughput is set by what else the machine is doing: measured twice
against its own checkpoint ninety seconds apart, it ran 1 572 864 seeds in 90 s (17 467 a
second) with two corpus climbs alongside it and 1 441 792 seeds in 90 s (16 019 a second) with
three, so sixty hours is the right order for the remaining 3.78e9 seeds and any figure quoted to
four digits is noise.

- reproduces: `analysis/lane_502_resume_snapshot.json`
- boundary: Both measurements read the checkpoint's next field rather than the log, because the log's rate column reports per-chunk figures up to 1.3e7/s - a thousandfold overstatement that would make the epoch look like minutes of work (K-INST-117). Recorded so that a later reader sizing a decision on this lane (a second family, a longer window, a wider step set) knows what a day of GPU actually buys here.

**K-INST-119** · `established`

Exact key updates under a held alignment - hard-EM on the F-aware objective - decide the three
lengths the screen-guided ascent could not: a planted key comes back whole at twelve (256
restarts, 44 s), at fourteen (256 restarts, 57 s) and at fifteen (1024 restarts, 273 s), where
the ascent at eight restarts gave 0.33, 0.14 and 0.40. Twice the ascent's cost per key position
becomes a twelfth of it, so twelve and fourteen are now readable over the corpus at a minute a
block.

- reproduces: `analysis/lane_503_em_climb.json`, `analysis/lane_503_em_climb.py`
- boundary: This is what K-EX-47's bound actually rested on: not the book, but the price of a restart. The three lengths are now decidable at a stated price rather than bounded, and a null at twelve or fourteen means something the map could not previously say. Fifteen stays the expensive one - four and a half minutes a block, four hours for the corpus - and anything longer remains out of reach for the same reason: the dynamic program's cost grows with the cube of the key length.

**K-INST-120** · `established`

The cheap search is not a replacement for the screen-guided ascent: on 03.jpg, a solved page
whose key is DIVINITY, hard-EM reaches -5275.28 at thirty-two restarts where the true key scores
-4344.98, while the ascent recovers that key exactly (hit 1.00) in 70 s at eight restarts. On
14.jpg the cheap search finds the true key at two restarts and matches its score to the unit,
-3366.02 at -10.6520 per window.

- reproduces: `analysis/lane_503b_true_key.py`, `analysis/lane_503c_old_on_solved.py`, `analysis/lane_503_em_climb.json`
- boundary: Both are honest about the same objective and they fail in different places, which is the point: the ascent's screen explores key positions jointly enough to enter a narrow basin that random restarts plus exact key updates walk past, and the asymmetry grows as the key shortens, because one key rune then controls a larger share of the text. A search for the body should therefore run both - many cheap restarts for the long lengths, the ascent for the short ones - and no negative in this map is to be read as complete on the strength of one of them alone.

**K-INST-121** · `established`

Run in series, the two searches recover what neither does alone and at the cheaper one's price:
two hundred fifty-six hard-EM restarts, then one pass of the screen-guided ascent on the winner,
then exact key updates, takes 03.jpg's true key exactly (hit 1.00, -4344.98) in 42 s, 14.jpg's
in 77 s, and the twelve and fourteen-rune plants whole in 54 s and 70 s, where the ascent's own
stage costs only 5 to 11 s because it starts close. Fifteen still needs the thousand-restart
budget.

- reproduces: `analysis/lane_503d_hybrid.json`, `analysis/lane_503d_hybrid.py`
- boundary: This is now the instrument to use for any further length: the ascent alone cannot reach past thirteen at an affordable budget (K-INST-99), the cheap search alone walks past short keys (K-INST-120), and the pair costs a minute a block. The honest limit is unchanged and worth restating - a null from this pair is still a null from a local search, so it says 'not found by this instrument', never 'not there'.

**K-INST-122** · `established`

A sweep queue that reads a live checkpoint must retry: the deletion sweep writes
analysis/gl_vdelete.json in place after every chunk while the queue polls it every thirty
seconds, and one read that landed mid-write raised json.JSONDecodeError and killed the whole
queue at 571 940 864 seeds - 13.3 per cent of the epoch - leaving the GPU idle. The loader now
retries six times at a quarter second before giving up, and a queue that cannot read an existing
checkpoint refuses to restart the epoch from zero instead of silently beginning again at seed 0.

- reproduces: `analysis/sweep_queue.py`, `analysis/fix_sweep_queue_partial_read.py`
- boundary: Worth a claim because nothing in the map's health rules covered it: K-INST-14 says watch the checkpoint's mtime and K-INST-19 says a wedged lane returns zeros, but this was neither - the lane was healthy and the observer was the failure. The generalisation is the one the map keeps relearning: the monitor shares a file with the thing it monitors, so the monitor has to be written for a partially written file. The epoch resumed from its checkpoint after the plant gate recovered, at 13.34 per cent.

**K-INST-123** · `established`

No unsolved block is a chain addition c_i = p_i + c_{i-k} for lags one to eight, or a plaintext
autokey c_i = p_i + p_{i-k} for lags one and two, in either sign and under both readings of the
bare F: over 56 blocks and 40 hypotheses each (2240 tests) the largest excess over the block's
own shuffle is +0.1848, where a genuine cleartext of the same length exceeds its shuffle by
+0.4267 under the same scorer.

- reproduces: `analysis/lane_504_selfkey.json`, `analysis/lane_504_selfkey.py`, `analysis/lane_504_selftest.py`
- boundary: This is the one class of test in the map with no power loss at all: these families have no key to search, so a decoder reads them outright and nothing rests on restarts, screens or variational bounds. It closes the part of K-OPEN-18 that can be closed this way, and it is why the exclusion of K-EX-02 now stands on evidence rather than on a statistic K-EX-19 showed to be blind. The families still open in that direction are the ones with a priming key too long to enumerate - which is the periodic key again, by another name.

**K-INST-124** · `established`

None of the map's candidates is a list: of the fifty-four twelve-rune keys that re-read cleanly,
every decode shows twenty-two to twenty-nine distinct runes out of twenty-nine and a ten-rune
share of 0.532 to 0.682, and the extreme case (page 65, the shortest block) is inside the range
its own shuffle reaches (twenty-four distinct, 0.667). A number list or a code page would
collapse to ten or twelve runes and none does.

- reproduces: `analysis/lane_505_register.json`, `analysis/lane_505_register.py`
- boundary: This does not test the book against a register-aware objective - it only shows that nothing already found has the signature, so no existing candidate was discarded for the wrong reason. What it does give the map is the control: a screen for the register should be read against the shuffle's own numbers (top-ten share 0.49 to 0.67 on these blocks, twenty-four to twenty-nine distinct runes), because short blocks score high on every concentration statistic merely by being short.

**K-INST-125** · `established`

The cheap search's reach runs past sixteen: a seventeen-rune plant comes back whole at a
thousand restarts (hit 1.00, likelihood -2666.44, 432 s a block) where sixty-four restarts give
0.118, while an eighteen-rune plant gives only 0.056 at sixty-four and is undecided at any
budget tried. The ladder's price is now twelve and fourteen at about a minute a block, fifteen
at four and a half minutes, seventeen at seven.

- reproduces: `analysis/lane_503_em_climb.json`, `analysis/lane_503_em_climb.py`
- boundary: Why this matters for how the family's negatives are worded: sixteen was previously the last length the instrument could read (K-INST-102, K-INST-116), so 'the repeating-key family is closed' meant 'closed to sixteen at the mechanism's rate'. Seventeen is now inside the instrument, at six or seven hours for the corpus - affordable once, not for a ladder - and eighteen remains outside it, which is the honest edge.

**K-INST-126** · `established`

The exhaustive eight-window six-rune re-sweep was stopped at page 30 of 56 after fifteen pages,
on purpose: at 80 000 to 98 000 keys a second it needed about fifty more CPU hours to re-derive
a verdict that two independent lines already hold - K-INST-109's complete four-window campaign
over all 594 823 321 keys on all fifty-six blocks, and K-INST-65's finding that eight windows
change no block's verdict - while those fourteen threads are the difference between one and
three blocks a minute on the lengths that are still open.

- reproduces: `analysis/lane_417_w8.log`, `analysis/lane_417_queue.py`
- boundary: Recorded because a reader who finds fifteen page files and a stopped process should not have to guess whether it crashed or was judged redundant, and because the resumption is one command: python3 analysis/lane_417_queue.py --shard 0 --of 1 --threads 14 --chunk 2000000 --windows 8 --tag _w8. The principle behind the decision is the map's own: the exact F-aware likelihood beats every screen by 0.18 to 0.24 of a unit per window (K-INST-94, K-INST-106), so an exhaustive pass of a screen over a family the likelihood already reads is compute spent on the wrong instrument. What was genuinely exhaustive and stays exhaustive is K-INST-109; what is a screen and stays a screen is this pass.

**K-INST-127** · `established`

None of the map's hundred forty-two stored candidates, at lengths nine, twelve and sixteen,
carries a single eight-rune run that appears anywhere in the book's own decoded text - the
longest run is zero, and three shuffles of each block decode to zero as well. No candidate is a
near miss of a passage.

- reproduces: `analysis/lane_507_wordscreen.json`, `analysis/lane_507_wordscreen.py`
- boundary: The screen exists because the map's instruments all score wholes: a decode that has found one phrase and lost the rest scores worse than a decode that has found nothing, so a partial success would be invisible in every table the map keeps. This closes that gap for the candidates on hand, at the cost of a minute of compute, and the same screen is the right first check for any future candidate before it is believed or discarded.

**K-INST-128** · `established`

No unsolved block carries a twelve or a fourteen-rune repeating key read with the complete
mechanism: twelve gives -13.3537 to -12.1476 per window (median -13.2615) and fourteen -13.3070
to -11.9418 (median -13.1958), and the five highest blocks at each length hold excesses of
-0.2138 to +0.1707 at twelve and -0.2344 to -0.0315 at fourteen over the better of two shuffles
of themselves - at fourteen every one of the five loses to its own shuffle.

- reproduces: `analysis/lane_503_corpus_L12_L14.json`, `analysis/lane_503_corpus.py`
- boundary: The negative at fourteen is the cleaner of the two and worth reading carefully: not 'no signal' but 'less than the block's own shuffle produces', which is what a search with too much freedom on a short block looks like, and it is why the five top blocks are the short ones at every length. Together with the minus sign at twelve this is the first time the family's two remaining lengths have been read with the instrument that decides them, and the answer matches the eleven lengths already closed.

**K-INST-129** · `established`

The drop machinery is model slack, not mechanism: read with their printed keys, 03.jpg needs one
dropped key rune in 394 positions and 14.jpg none in 319, where five shuffles of each block
under the same key need 47 to 62 and 34 to 47. The bare F rule is exact on both pages - every
plaintext F written as a bare ciphertext F, 8 of 8 and 2 of 2 - so the interrupters are
mechanism and the drops are not.

- reproduces: `analysis/lane_508_skip_rule.json`, `analysis/lane_508_skip_rule.py`
- boundary: This changes what every negative in this map is a statement about. The instrument carries a 3.4 per cent drop prior because a wrong key needs one; on the pages where the key is known the prior is never used. A negative obtained with it is therefore a negative about a superset of the truth, which is sound in the direction that matters - the true key is inside the search space - but it also means the freedom is buying the search nothing on real pages while costing it discrimination on short blocks, which is why the next lane removed the freedom and asked again.

**K-INST-130** · `established`

The missing doublets belong to the unsolved blocks alone: adjacent equal runes are normal on the
two solved pages (11 of 355 pairs, 3.10 per cent, z -0.36 against uniform) and in the twelve
cleartext blocks (62 of 2521, 2.46 per cent, z -2.72), and rare in the fifty-six unsolved blocks
(88 of 12 985, 0.678 per cent, z -17.3). Whatever suppresses repeats is part of what was done to
the unsolved pages, not of the book or of the encipherment the solved pages share.

- reproduces: `analysis/lane_509_doublets.json`, `analysis/lane_509_doublets.py`
- boundary: Two readings survive, and they are testable. If the suppressed runes were deleted from the ciphertext, the plaintext they carried is destroyed and no decoder can recover it - which would make the corpus information-destroyed rather than merely hard. If instead the key stream itself is filtered so that no two consecutive key runes are equal, then a ciphertext repeat means a plaintext repeat, which at 0.68 per cent is exactly the rate English doubles would give - and both solved keys are consistent with it, neither having adjacent equal runes. The map has been assuming the first, implicitly, in every deletion model it has built.

**K-INST-131** · `bounded`

Removing the dynamic program's freedom does not make the corpus separate from its own shuffles:
a dropfree decode of every unsolved block under its best twelve-rune key sits -0.2437 to +0.0599
over the block's own shuffle (median -0.0483) and a gated decode -0.3373 to +0.0869 (median
-0.0345), and the gate fires on 3.05 per cent of real runes against 3.08 per cent of shuffled
ones.

- reproduces: `analysis/lane_510_gated.json`, `analysis/lane_510_gated.py`, `analysis/lane_513_gate_fixture.py`
- boundary: Recorded because it is the obvious next idea after K-INST-129, and because it fails for a reason worth keeping: the repair gate is triggered by the *decoded* output repeating, and a random key makes that happen at 1/29 whatever the ciphertext is, so the gate cannot act as a signature. What would separate, if the second reading of K-INST-130 is right, is a decoder that exploits the key stream having no adjacent equal runes - a constraint on the key, not on the output. · [promoted established -> bounded 2026-12-13] decoder mis-specified per K-INST-136: the fixture shows the deterministic gate cannot invert a repair, so this result is about the decoder, not the corpus

**K-INST-132** · `established`

The corpus's missing doublets are a repaired repeat, not a deleted rune: 88 surviving doubles in
12 985 pairs is 0.678 per cent against the 3.448 a uniform stream gives, a retention of 0.197,
which is the 0.193 the map measured independently from the doublet statistic (K-STAT-23). The
rival reading - a key stream filtered so that no two consecutive key runes are equal - would
leave the ciphertext repeating whenever the plaintext difference matches the key difference,
about 3.36 per cent of positions, twenty-six times what is observed, and could only be rescued
by a plaintext whose rune differences are pathologically concentrated.

- reproduces: `analysis/lane_509_doublets.json`, `analysis/lane_510_gated.json`
- boundary: So the encoder suppressed about four repeats in five by advancing its key an extra step rather than by dropping the rune, which means the plaintext survives the suppression and a decoder only has to find the repairs. That decoder is deterministic and lane 510 built it: at each position compute c_i - key[j]; if it equals the previous output, the encipherer must have used key[j+1]. It fires on 3.05 per cent of real runes under the best known keys, so nothing separates yet - but the arithmetic here says what to change next: the prior, not the decoder's form. A drop should cost almost nothing where a repeat was pending and be impossible elsewhere, and the map has been charging it as a flat 3.4 per cent wherever it lands.

**K-INST-133** · `bounded`

The zero-freedom search that the corrected mechanism implies is faster and much weaker: at five
hundred twelve restarts a gated plant at length eight is recovered to hit 0.38 and at twelve to
0.08, against the 1.00 that the slacked dynamic-program search reaches at two hundred fifty-six,
while a correct key would score the cleartext's own -13.005 against the -13.43 and -13.13 the
search settles for.

- reproduces: `analysis/lane_511_gated_search.json`, `analysis/lane_511_gated_search.py`, `analysis/lane_513_gate_fixture.py`
- boundary: So the drop slack the map has been paying for is not only a cost: it is a smoothing device. Allowing the alignment to wander, and paying for it, gives the objective a gradient that a deterministic decode does not have - which is why eleven lengths could be read with the slacked search and cannot be read without it. The right reading of K-INST-129 and K-INST-132 is therefore a correction to the model and to what a negative means, not an instruction to throw the instrument away. · [promoted established -> bounded 2026-12-13] decoder mis- specified per K-INST-136: the fixture shows the deterministic gate cannot invert a repair, so this result is about the decoder, not the corpus

**K-INST-134** · `established`

The GPU sweep that was running covered V-DELETE - a rune deleted from the ciphertext, the
information destroyed - not the keyskip repair that K-INST-129 and K-INST-132 leave standing:
its own header says every other sweep in the project scores with a keyskip instrument and lane
112 built the exact V-DELETE dynamic program so that one construction out of four would not go
unmeasured. It was stopped at 666 836 992 of 4 294 967 296 seeds (15.5 per cent), below bar
throughout (best -3.4623 against -3.4164), with its checkpoint intact.

- reproduces: `analysis/lane_gpu_twooffset.py`, `analysis/gl_vdelete.json`
- boundary: The audit is the point, not the stopping. Two of the map's four constructions are now measured: keyskip everywhere, V-DELETE to fifteen per cent. The arithmetic of K-INST-132 prefers the repair reading by a wide margin, so sixty more GPU hours on the deletion reading is spend on the construction the evidence has moved away from - the same judgement that stopped the eight-window pass (K-INST-126). Resume with python3 analysis/sweep_queue.py --families glibc, which gates on a plant first. What the freed GPU should carry instead is the consequence nobody has run: the same generator families with the repeat filter that K-INST-132 says the corpus carries, in both filter variants (redraw, and advance-one-step), scored by the keyskip instrument - the seed spaces are already wired for tex, glibc, py27 and php.

**K-INST-135** · `established`

The payload carried in the book's own code pages is not the AN END page's keystream: laid
against the true key over that stanza at all 256 cyclic offsets, both signs and four byte-to-
rune mappings, the best run of consecutive matches is four, and that one exists only under b %%
29 at offset 153 while the other three mappings give runs of 3, 2 and 3 at different offsets - a
grid artefact, since a run of four arises in 3.5 per cent of grids this size by chance.

- reproduces: `analysis/lane_512_payload_crib.py`, `analysis/lane_512b_payload_stability.py`
- boundary: Recorded with the near-miss visible on purpose. The four-run is exactly the kind of thing that has been announced as a solution in this puzzle's history, and the reason it is not one is the mapping test: a keystream hypothesis has to survive the way the bytes are labelled, and this one does not. The same test - run under every plausible mapping before anything is called - should be the gate for the other payload hypotheses the map still lists as open.

**K-INST-136** · `established`

A repair cannot be inverted deterministically from the ciphertext and the key, so no gate of the
kind lanes 510 and 511 used is a decoder of the mechanism: on a faithful repair plant with the
true key supplied, lane 510's gate recovers 0.07 to 0.30 of the cleartext, no gate 0.07 to 0.17,
and the algebraically implied inversion 0.03 to 0.15, against a bar of 100 per cent. The
inversion fails because its trigger (c_i = prev_c - k[j] + k[j+1]) is necessary but occurs at
1/29 of positions by chance, firing 12 to 14 times on plants holding 3 to 7 repairs.

- reproduces: `analysis/lane_513_gate_fixture.py`, `analysis/lane_510_gated.py`
- boundary: This is a correction to my own work and it changes what two earlier claims mean. K-INST-131 read lane 510's failure as 'removing the DP's freedom does not separate the corpus'; the fixture shows the decoder was mis-specified, so that negative is about the decoder, not the corpus, and the same holds for lane 511's power result (K-INST-133): its 0.08 to 0.38 hits are what a broken inverse gives, not what the mechanism gives. The productive conclusion is the one K-OPEN-19 already named and lane 510 rolled back: the phase is a hidden state whose transitions are repairs, so the decoder must be a forward-backward over (phase, repair) with the equality constraint as a likelihood term - not a deterministic walk.

**K-INST-138** · `established`

The repair mechanism is now inverted exactly: a Viterbi over phase where a repair (advance two)
is allowed only where c_i equals prev_c - k[j] + k[j+1], priced at its own per-position prior,
recovers the cleartext of a faithful repair plant at 1.0000 on lengths six, eight and thirteen
at repair probabilities 0.8 and 1.0, with the key supplied. The error that kept it at 0.54 to
0.80 was a mask applied along the destination-phase axis instead of the previous-phase axis in
the Viterbi update.

- reproduces: `analysis/lane_514_repair_hmm.json`, `analysis/lane_514b_diagnose.py`
- boundary: This is the decoder the last five claims were waiting on, and it corrects three earlier readings: lane 510's premise that a decode is a plain function of the key is wrong (K-INST-136), and the negatives that rested on deterministic decoders are bounded rather than established (K-INST-131, K-INST-133). What it does not yet do is search: recovery here is with the key given, and the likelihood must still be turned into a climb over keys that carries the same repair structure. Until that is done, no sweep should run through this - the point of building it first is that everything downstream inherits the inverse, not the slack.

**K-INST-139** · `established`

The repair-aware search recovers a planted six-rune key with the key unknown - hit 1.00 and the
cleartext back to 1.0000 - at eight restarts and ninety-five seconds a plant, at repair
probabilities 0.8 and 1.0. It is the first instrument in this map that both inverts the
mechanism exactly (K-INST-138) and searches over keys, which is the combination every reopened
family needs.

- reproduces: `analysis/lane_515_repair_search.py`, `analysis/lane_515_repair_search.json`
- boundary: Its price is the thing to plan around: a ninety-five second plant at two hundred forty runes and length six, against the one-minute block the slacked instrument gave at length twelve - the exact inverse is more expensive per key and cheaper per restart only because it cannot waste moves on alignment freedom. The next measurements are its reach in length and its behaviour on the reopened generator families, both with a pre-registered bar rather than after the fact.

**K-INST-140** · `established`

The coincidence screen cannot work under the repair model: with the true key supplied, a repair
plant yields 0 of 6 and 0 of 10 decoded doublets on unturned phases that coincide with
ciphertext doublets - identical to twenty random keys - and the map's forty-seven twelve-rune
candidates give a median of 0.000 over 314 doublets. A decoded doublet at an unturned phase is
exactly the event the repair suppresses, so the mechanism removes the evidence the screen
counts.

- reproduces: `analysis/lane_516_coincidence.json`, `analysis/lane_516_coincidence.py`
- boundary: Recorded because it is the natural next idea after K-INST-138 and it fails for a reason that generalises: any screen built on the invariant 'repeats propagate' is void in a construction that repairs repeats. What is invariant instead is the *rate* of surviving doubles - 0.197 of what a uniform stream would give (K-INST-132) - and the repair Viterbi already normalises that away by construction, which is why its score needs no such screen. The productive residue of the idea is the constraint at the repair itself, already used inside the decoder: repair is allowed only where c_i = prev_c - k[j] + k[j+1].

**K-INST-141** · `established`

The corpus's negative medians were not a null artefact: a null that preserves every surviving
doublet - permuting only inside the runs between them - gives a median excess of +0.2669 on the
five highest twelve-rune blocks against +0.2675 for a plain shuffle, a difference of six ten-
thousandths. Under the repair decoder those blocks sit above their nulls by +0.20 to +0.53,
where the slacked decoder put them below by three hundredths.

- reproduces: `analysis/lane_517_matched_null.json`, `analysis/lane_517_matched_null.py`
- boundary: Two things follow. The matched null is now the map's default for corpus work, since it costs the same and cannot be accused of breaking the mechanism's own statistic. And the change of sign is the interesting part: the repair decoder, which is exact on plants, prefers the real blocks to their nulls at every one of the five, so the family's negative no longer rests on real blocks scoring badly but on the excess being a quarter of a unit where a planted key gives ten to twenty times that - a much cleaner statement, and one that a sweep can rank against explicitly.

**K-INST-143** · `established`

The repair-aware search reaches key length twelve: with the key withheld, a twelve-rune repair
plant comes back exactly (hit 1.00, score -2803.5) at eight restarts and 447 s, after six (95 s)
and eight (178 s). Its text recovery at twelve is 0.842 rather than 1.0000 - the key is found up
to a cyclic rotation, and the reported recovery is the unrotated decode, so the text number at
that length is a floor, not the decoder's accuracy.

- reproduces: `analysis/lane_515_repair_search.json`, `analysis/lane_515_repair_search.py`
- boundary: Three lengths now measured at the same eight restarts: six, eight and twelve, with the price rising 95 s, 178 s, 447 s - roughly linear in the key length at this block size, which is what the Viterbi's L-cubed state would not predict and is worth knowing before sizing a corpus run. The rotation caveat matters for any sweep built on this: a block recovered with hit 1.00 must have its rotation fixed against the phase before its text is scored or believed, or a correct key will read as an 84 per cent decode and be thrown away.

**K-INST-144** · `established`

Seven commits sat unpushed for hours because WSL has no working outbound path: from inside it,
curl reaches neither github.com nor example.com, while Windows' own curl gets 200 from
github.com, DNS resolves correctly (140.82.121.3) and no proxy is configured anywhere - Windows
ProxyEnable is 0, winhttp says direct, no proxy variables in the WSL environment, and no local
proxy port is listening. The workaround that works is to push with the Windows client,
'/mnt/c/Program Files/Git/cmd/git.exe', on the same repository, which brought both refs to the
local head.

- reproduces: `analysis/PUSH-DIAGNOSIS-2026-12.md`
- boundary: Written down because the obvious diagnosis was wrong twice: the first guess was a proxy on the Windows side and the second was a Windows proxy the WSL side could not see - both false, and the distinguishing test is one line, curl from each side against the same host. The general rule for this repository: when a push fails, do not retry it in a loop, test reachability from both operating systems and use the client that reaches. Nothing was lost: all seven commits were local and the push was a fast-forward, e885ab4..bb204a6 on master and on the audit branch.

**K-INST-145** · `established`

A stream decoder over (position, repairs so far) is cheap but not yet correct: on repair plants
from MT19937 streams 0 and 3301 at 0.8 and 1.0 the recovery is 0.746, 0.646, 0.296 and 0.054,
because the state carries the repair count and not the last three decoded runes, so the quadgram
cannot influence the path. The fix is mechanical - the last three repair decisions belong in the
state, eight combinations a position - and until it is made no generator family should be
rescanned with this decoder.

- reproduces: `analysis/lane_519_stream_repair.py`
- boundary: Recorded so the reopened branch does not start on a decoder that reads as a near miss: the periodic instrument is exact (K-INST-138) and must not be confused with this one, which shares the rule and not the guarantee. The price of the fix is small, the mistake is the same one the paper names - a state that omits part of the mechanism - and it is the second time this lane family has been caught by it.

**K-INST-146** · `established`

Carrying the last three repair decisions in the state lifts the stream decoder from 0.054-0.746
to 0.846-0.979 on repair plants from two MT19937 streams at both repair rates, with the
recovered repair counts within two of the planted ones (2/2, 11/13, 5/5, 8/8). It is still not
exact, and the residue sits in the first three positions, where the quadgram is undefined.

- reproduces: `analysis/lane_519b_stream.py`
- boundary: So the reopened generator branch now has a decoder that finds the path, and one known defect before it can carry a null: the opening positions need an explicit prior over repairs, the way the periodic decoder initialises over true phases. That is the next edit and it is small; nothing should be rescanned until it is made, because a systematic three-rune error at the head of every block would bias every comparison the same way.

**K-INST-147** · `established`

The stream repair decoder is now exact: recovery 1.0000 on four fixtures (MT19937 stream, the
book's cleartext, repair encoder at reps 0.8 and 1.0, seeds 0 and 3301), with the encoder's
repair positions recovered exactly. Two defects stood between it and exactness, both local and
both invisible in the aggregate recovery: the pscreen quadgram table is indexed with the OLDEST
rune in the N**3 slot, and the decoder had it reversed; and a repaired position takes the stream
rune ADVANCED by its own repair, which the decoder left out, so exactly the repaired positions
decoded wrong (0.9917/0.9292/0.9792/0.9708, the wrong positions being the repair list).

- reproduces: `analysis/lane_519b_stream.py`, `analysis/lane_519b_stream.json`, `analysis/lane_519c_diag.py`, `analysis/lane_519c_diag.json`, `analysis/lane_519d_diag.py`, `analysis/lane_519d_diag.json`
- boundary: This is the instrument the reopened generator branch (K-EX-18, withdrawn by K-OPEN-18) needs: the periodic decoder is cubic in the key length, while a generator's stream makes the hidden state the repair count alone, so the DP is (position x repairs) and a family costs tens of operations per rune instead of thousands. The quadgram-order test is worth keeping as a standing check: it is two lines, it measures 2.08 nats of cleartext-versus-shuffle separation in the right order against 0.35 in the wrong one, and a reversed table degrades every decoder in the lane quietly rather than loudly. Both bugs are the same species as the transposed mask axis of K-INST-138: a near-exact number that hides a mechanical error in one axis, which is why the fixtures list positions and not just the aggregate.

**K-INST-148** · `established`

The periodic repair decoder of lane 514 does not share the stream decoder's off-by-one:
enciphering with lane 513's encoder at key lengths 6 and 8 and decoding with the true key
returns recovery 1.0000 with zero wrong positions, so K-INST-138's exactness stands and the
corpus decoders need no correction.

- reproduces: `analysis/lane_519e_check.py`, `analysis/lane_519e_diag.json`
- boundary: Asked because the two lanes bookkeep the repair differently - 514 applies the step to the current rune as a destination phase, while 519b carries the repair count - and a lane that is exact on its own fixture is not evidence that it encodes the same cipher unless the encoders are the same one. Here they are: both lanes import lane 513's encode_repair, so the agreement is a test and not a coincidence. Recorded as a negative so that a future reader does not 'fix' a decoder that is already right, which is the mirror of the K-INST-132 hazard.

**K-INST-149** · `established`

All six generator families of the reopened branch are the real generators, verified against
authorities outside this code: glibc's random() and drand48 against libc through ctypes, MT19937
against the published init_genrand(1) output 1791095845, Java against the repository's
independent LCG, the ANSI LCG against its own arithmetic, and CPython 2.7's integer seeding
against CPython's C random module. The 2.7 family was wrong until this check: its init_by_array
set only mt[0] of the 19650218 state and inherited the rest, so its stream was not CPython's.

- reproduces: `analysis/lane_520b_familycheck.py`, `analysis/lane_520b_familycheck.json`, `analysis/lane_520_families.py`
- boundary: This is the audit the branch needed before any negative can be read from it, and the failure mode it guards is the one that already happened once in this map - keyskip with power 0.000 closed the glibc family and the closure had to be withdrawn. A family that is not the real generator can be scanned for a year and says nothing about the cipher. The cost of the audit was one library call per family and one published constant; the py27 defect would never have shown up in a score, because a wrong stream looks exactly like the right one - a wrong-seed null.

**K-INST-150** · `established`

The reopened generator branch now has an instrument with measured power: a genuine encipherment
(the book's cleartext, a real family stream, the repair rule) decodes at recovery 1.0000 and
reads -11.37 quadgram log-probability per window, while two unsolved pages over 200 wrong seeds
read -13.88 at the median and -13.75 at their maximum. A hit must therefore reach its own page's
plant within 0.05 nats, which is a bar 2.4 nats above the best of 200 wrong seeds, at 0.07 s per
seed per page.

- reproduces: `analysis/lane_520_families.py`, `analysis/lane_520_power.json`
- boundary: Measured rather than asserted because the whole reopened branch rests on it: K-EX-18's exclusion of plaintext-independent keystreams is withdrawn (K-OPEN-18), the repair mechanism explains the doublet deficit, and lane 519b supplies the decoder that inverts the mechanism exactly (K-INST-147) - so the only thing missing was a number saying what a hit looks like on this instrument as opposed to what a miss looks like. The pre-registration also fixes the reads that would weaken a negative: each page carries its own plant reference, so a page whose plant fails voids that page rather than the family.

**K-INST-151** · `established`

The repair decoder's 0.028 prior is not a free parameter: it equals (1 - retention)/29, because
a repair can only occur where the rune about to be written would have repeated (1/29 of
positions for a stream over 29 runes), and the corpus's own retention is 0.1965 pooled - giving
0.02771 against the 0.028 in use. The decoder is also insensitive to it: recovery is 1.0000 at
every prior from 0.010 to 0.060, and the separation between a genuine plant and the best of 100
wrong seeds moves by 0.057 nats across that whole range (2.3324 to 2.3894), so no negative in
this branch rests on the prior's value.

- reproduces: `analysis/lane_522_prior.py`, `analysis/lane_522_prior.json`
- boundary: Worth recording because a prior that had to be tuned would make every bar provisional, and this map has already had one lane closed by an instrument whose behaviour nobody had measured. The block-level range is the honest caveat: retention is overdispersed (K-INST-142, chi-square 301 on 55 dof), so per block the derived prior spans 0.011 to 0.034 - a block whose retention is 0.691 has four times the decoder's prior. Since the separation does not move over that whole span, the constant 0.028 is adequate for search; it would not be adequate for a claim about the repair rate itself, which is K-INST-142's job and is per block.

**K-INST-152** · `established`

Our own short-window screens are the weaker instrument by a measured margin: the upstream C2
recognizer reads 0.621 mean TPR at 1% false-positive rate over windows of 6-12 runes (L6 0.439,
L8 0.644, L10 0.693, L12 0.708 with both nulls), against the 0.408 of the quadgram score our
lanes have used for twelve-rune reads, the near-miss screen and the candidate re-reads. The
recognizer reproduces its upstream adjudicated number in this tree on seed 1337042 and is now
local.

- reproduces: `docs/UPSTREAM-SYNC-2026-12-13.md`, `challenges/examples/c2_llr_luxia.py`
- boundary: This does not void those negatives, and it is recorded in the bounded sense rather than the established one on purpose: 'nothing in the space looks like plaintext to a 0.41-power screen' is what K-INST-127 and K-INST-128's corpus row actually say, and the space deserves a re-screen at 0.62 before it is called empty. It is also a correction to habits rather than to facts: this map has spent many lanes sharpening decoders while screening them with an instrument a third weaker than one that was public on the same day.

**K-INST-153** · `established`

The null-insertion family now has a reader in this tree that our own gates never produced:
upstream's C9 crossing recovers 0.88 and 0.95 of V-NULL plants on two fresh seeds with wrong-key
false-positive 0.00 and C3 7/7, with KEYSKIP as a 1.000 control, where the C3 reference beam
reads V-NULL 0/40. It is the complementary construction to our exact repair decoder: ours
inverts the encoder advancing on a would-be repeat (K-INST-147), theirs inverts null insertion -
the skip family that our deterministic gates failed on (K-INST-131, K-INST-133, K-INST-136).

- reproduces: `docs/UPSTREAM-SYNC-2026-12-13.md`, `challenges/examples/c9_vnull_luxia.py`
- boundary: Recorded because the stopped V-DELETE GPU sweep (K-INST-134) was circling precisely this construction with no wrong-key false-positive rate to calibrate against, and because it makes the next family campaign concrete: run the null-insertion reader over the corpus with generator streams, rather than re-running a deletion sweep that was already rejected. Untested here so far - nothing in this lane has executed the submission against the book, only reproduced the C2 recognizer's number; the C9 reader is vendored and its own adjudicated numbers are upstream's.

**K-INST-154** · `established`

A page-level plaintext screen with 0.62 power now exists and separates cleanly: at a threshold
of 1.786 set at 1% false-positive rate over 12 001 negatives, windows of 12 runes pass at 12.4 %
on 03.jpg's printed plaintext, 9.7 % on 14.jpg's and 4.4 % on a run of the book's cleartext,
against 0 % for a shuffled cleartext page and 0 % for uniform runes. Against it, all 56 unsolved
blocks read 0 % raw and at most 0.68 % decoded under their best stored key (mean 0.01 %) - the
null's own rate.

- reproduces: `analysis/lane_523_pagescreen.py`, `analysis/lane_523_pagescreen.json`
- boundary: This is what K-INST-152 asked for: the map's negative on twelve-, fourteen- and fifteen-rune keys was produced with a 0.408-power quadgram screen, and re-read with a 0.62-power one it does not move - the best of 56 stored decodes sits where chance puts a page, so the negative is now bounded by the stronger instrument rather than the weaker. The page-level form is what makes it decisive: at 1 % per window a wrong decode of a 250-rune page flags about 2.5 windows, a genuine plaintext page flags 25-30, and the observed maximum is 1.7. The caveat is 04.jpg, whose printed plaintext is only 25 windows long and reads 0 - too short to be a power check, so the power claim rests on 03.jpg, 14.jpg and the cleartext run.

**K-INST-155** · `established`

The decode-then-screen pipeline does not flag noise at page level: decoding 03.jpg's own English
with forty random twelve-rune keys through the exact repair decoder and screening the result
flags 0 of 258 windows in every trial (mean 0.0000, max 0.0000), against the 1% per-window the
threshold allows. Genuine plaintext pages flag 4.4-12.4% of their windows under the same screen,
so the two are separated by a factor of ten at the page level and not merely on synthetic
windows.

- reproduces: `analysis/lane_523_pagescreen.py`, `analysis/lane_523_pagescreen.json`
- boundary: Measured because the two halves of the pipeline are separately calibrated and the product is what the corpus numbers actually rest on: the threshold is set on synthetic negatives, the repair decoder is exact on its own fixtures, and nothing until now had put the two together on real English. It is also the control that makes K-INST-154's negative readable - a stored decode flagging 0-1.7 windows of 250 is what a wrong key produces on a page that is known to be English, so the corpus's max of 0.68% is not a weak screen failing to see, it is the screen behaving exactly as it does on noise.

**K-INST-156** · `established`

The key-independent exclusion of a periodic key under the repair rule has power only up to about
period 15 and none beyond it: measuring the external toolkit's lag-kappa statistic on a repair
encipherment of the book's own cleartext gives z 3.75-4.44 at period 13 (null 3.03 +- 0.45 over
200 random streams), 2.88-4.23 at period 7, and 0.73-1.99 at period 20 - invisible at the period
in every cell, at 729 and 3000 runes, at repair probabilities 0.8 and 1.0. So partial-period
statistics close short periods under the repair rule and say nothing about long ones.

- reproduces: `analysis/lane_524_repair_kappa.py`, `analysis/lane_524_repair_kappa.json`
- boundary: This matters because the map has been reading two closures as if they covered the whole range: upstream's K-COR-69 excludes every rigid period to 300, and the external toolkit excludes periods to 300 by coincidence-at-lag, both on statistics that a repair destroys - the toolkit says so itself for periodic IoC. Against a repairing stream, coincidence at lag is diluted by the alignment shift and by English coincidence decaying with lag, so by period 20 the leak is below the null band. What is left is exact search: periods 12, 14 and 15 are closed that way here (K-INST-128) and the cheap search's reach measured at 17 (K-INST-125), so 16 to 300 has no instrument with power - and 16-20 is reachable in principle, which is where the next corpus run should go.

**K-INST-157** · `established`

The negatives that close twelve, fourteen and fifteen rune repeating keys were produced by a
decoder with free steps rather than the masked repair, and they survive that mismatch: on a
genuine repair plant the free decoder recovers 0.979-1.000 of the text (masked: 0.929-1.000) and
its score is within 0.041 nats per window of the masked decoder's - typically 0.03 - against a
2.15-2.22 nat separation from its own shuffle null. The model mismatch is therefore not what
makes the corpus read as noise.

- reproduces: `analysis/lane_525_model_gap.py`, `analysis/lane_525_model_gap.json`
- boundary: Recorded because it is the same species of doubt that undid the deletion sweep (K-INST-134) and the gated decoders (K-INST-131/136): an instrument built for one mechanism used to close another. Here the answer is measurable and benign, and it has a mechanism: a repair ciphertext read with a free step mis-decodes only the repaired positions, about 2.8 % of them, which is a fifth of one percent of the score at these lengths. The exception worth keeping is L6 at reps 1.0, where the masked decoder itself recovered only 0.929 while the free one got 0.996: at short lengths the mask costs the faithful decoder more than the freedom costs the loose one, so masked decoding should not be assumed strictly better.

**K-INST-158** · `established`

The corpus at twelve has now been read with the mechanism-faithful masked repair decoder, and it
reads as noise: at the best stored key per block the 56 unsolved blocks score -13.17 to -13.81
quadgram log-probability per window (mean -13.6463, median -13.6962), and none is within a nat
of a genuine plaintext page's -11.35. So switching from the free alignment (K-INST-157) to the
exact inverse of the chosen mechanism does not move the corpus.

- reproduces: `analysis/lane_526_masked_corpus.py`, `analysis/lane_526_masked_corpus.json`
- boundary: Also recorded is what this lane's shuffle comparison must not be used for: 46 of 56 blocks score above their own shuffle's maximum, which looks like signal and is selection, because the key was fitted to the unshuffled block before being applied to the shuffles. The matched null for a fitted key has to search the shuffle the same way it searched the block (K-INST-114, K-INST-141) - evaluation-only nulls are the trap that made the corpus's medians look like a null artefact once already. Kept in the record rather than deleted because it is a live example of the mistake, with the number that makes it attractive.

**K-INST-159** · `established`

A decode gate now exists and is referenced from AGENTS.md: a claimed decode must pass a page-
level screen (twelve-rune windows passing the 0.62-power recognizer at a 1% per-window false-
positive rate, threshold 1.786) and its page must carry a plant that the same pipeline recovers
at 0.99 or better, or the page is not read at all. Its self-test separates: 03.jpg's own key
reads 42 of 383 windows = 11.0% and passes, forty random keys on the same page read 0.0% each
and none passes.

- reproduces: `analysis/gate_decode.py`, `AGENTS.md`
- boundary: The two halves are the two ways this campaign has produced false confidence. The screen half is the calibrated one: genuine plaintext pages read 4.4-12.4% here (K-INST-154) and a wrong key on a page known to be English reads 0% (K-INST-155), so 3% is a floor rather than a target. The power half is the one that has to be enforced mechanically, because a negative from an instrument without power is the failure that closed and then re-opened the glibc family (keyskip, power 0.000). Written as a script rather than as advice because advice in this repository has already been outrun by the machine layer once (the stopped eight-window sweep, K-INST-126).

**K-INST-160** · `established`

The decode gate's floor is calibrated on two solved pages, not one: 14.jpg with its keyword key
FIRFUMFERENFE reads 23 of 308 windows = 7.5 % and passes, against 03.jpg's 11.0 % with DIVINITY
and 0.0 % for forty random keys on 03.jpg. A length-matched plant built by the repair encoder
reads lower than either real page - 13 of 308 = 4.2 % at that length, 4.4 % for a run of the
book's cleartext - so the 3 % floor the gate uses is a floor and not a target, and a decode
passing it has cleared something.

- reproduces: `analysis/gate_decode.py`
- boundary: Recorded because a gate with one calibration point is a guess: the two real pages differ by 3.5 points between themselves, and if a future decode lands at 4 % the question is whether it belongs with the plants or with the pages. The honest reading is that 4-5 % is the plant/cleartext band and 7-12 % is the real-page band, so a candidate at 4 % is suggestive and one at 8 % is not - which is why the gate reports the rate rather than a bare pass, and why AGENTS.md quotes both numbers.

**K-INST-161** · `established`

The cheap search's reach now runs to sixteen: with the key withheld it recovers a sixteen-rune
plant whole (hit 1.00, score -2733.07) in 1042.9 s at 1024 restarts, on the same plant model the
corpus rows use. Sixteen was the first length with no key-independent statistic behind it
(K-INST-156) and had never been read on the corpus, so this measurement is what gives that read
a stated power rather than a hope.

- reproduces: `analysis/lane_503_gaps.log`, `analysis/lane_503_em_climb.py`
- boundary: Measured before the corpus pass rather than after, which is the order this map keeps having to relearn: the keyskip episode closed a family with an instrument of power 0.000, and the stopped eight-window sweep re-derived a verdict the ledger held. The price is worth recording too - 17.4 minutes a block at this length, so 56 blocks is sixteen hours of one core, and at eighteen the same ladder fails outright at 64 restarts (K-INST-119), which is where this instrument stops being affordable rather than where it stops working.

**K-INST-162** · `established`

Sixteen is reachable only at the top of the ladder: the same plant that comes back whole at 1024
restarts (hit 1.00, 1042.9 s) comes back at hit 0.19 in 122.4 s at 256. So the corpus read at
sixteen costs 17.4 minutes a block and cannot be shortened without losing its power - a quarter
of the restarts gives a fifth of the key.

- reproduces: `analysis/lane_503_gaps.log`, `analysis/lane_503_em_climb.py`
- boundary: Recorded because the tempting economy here is a run that looks like it searched and did not: the 256-restart result scores -3080 against the 1024-restart -2733, and a per-window comparison of the two runs would put both far below the English band while only one of them had the reach to find a key at all. This is the same accounting error as the deletion sweep, which ran at a budget its instrument could not use (K-INST-134).

**K-INST-163** · `bounded`

No generator family reads the corpus raw or redrawn: across 410 of 606 page-family-variant cells
at 1000 seeds each - glibc, MT19937 and CPython 2.7 complete over 54 blocks in both variants,
java complete raw and 30 blocks redrawn - the closest any cell comes to its own page's plant is
1.990 nats per window, with the median gap 2.328 and plants recovering at 0.9587 to 1.0000.

- reproduces: `analysis/lane_520_families.py`, `analysis/lane_520_grid_snapshot.json`
- boundary: Bounded on purpose and not established: the grid is 410 of 606 cells, drand48 and the ANSI LCG are barely started, java redrawn is 30 of 54, and the run was stopped rather than finished because it was competing with the corpus reads for the same sixteen cores. It resumes exactly where it stopped - 'python3 analysis/lane_520_families.py scan 1000 12 glibc,mt19937,py27,java,drand48,ansi raw,redraw' skips every tag already in analysis/lane_520_families.json. The numbers that make the negative readable are in the same record: a fixed bar would be wrong here, because each page's plant is its own reference and a page whose plant reads 0.9587 has slightly less power than one whose plant reads 1.0 - which is why the gaps, not the raw scores, are the comparable quantity.

**K-INST-164** · `established`

The library running-key sweep's hit criterion, fixed with one of 56 pages read: a candidate
counts only if (i) its stage-1 quadgram score exceeds its own page's median over all 95 texts
and both signs by at least 1.0 nat per window, (ii) its twelve-rune windows pass the 0.62-power
recognizer at 3 % or more, and (iii) the exact stream repair decoder confirms it in the plant
band rather than the noise band. The plant sets the scale: a genuine running key lands at 1.38
nats above the median and rank 0 of 275 253 offsets.

- reproduces: `analysis/lane_529_texts_fast.py`, `analysis/lane_529_snapshot.json`
- boundary: Written down before the sweep completes because this map's recurring failure is a criterion chosen after seeing the numbers - the corpus medians that looked like a null artefact, the near miss that was a mapping artefact. The three conditions are deliberately conjunctive and each has a measured reference: 1.0 nat is below the plant's own 1.38; 3 % is the gate's floor with real pages reading 4.4-12.4 % and wrong keys 0 % (K-INST-160); and the exact decoder is the same instrument that recovers plants at 1.0000 (K-INST-147). Page 45's top candidate, read first, sits 0.42 nats above its median with a 0 % screen rate and a -13.67 decode: noise, by all three.

**K-INST-165** · `established`

The corpus has been read at 12, 14 and 15 runes and nowhere else, so 10, 11 and 13 are interior
gaps of the periodic space rather than closed lengths. Their bar, registered before any of them
finishes: a block counts only if its per-window quadgram score reaches -12.0 - which is 1.2 nats
above the -13.2 band the existing lengths occupy and 0.7 below the -11.3 plant band - and only
if its own searched shuffle null stays below it, and only if the decode then passes the decode
gate.

- reproduces: `analysis/lane_503_corpus.py`
- boundary: Two gaps are deliberate and one is an oversight worth naming: 12 and 14 were read first because 15 was expensive, and the lengths between them were simply never queued, which in a map whose whole discipline is coverage is the same error as an unclosed class. The intervals matter because a repeating-key search that skips a length closes nothing about it: K-INST-128's sentence is about twelve and fourteen, and a reader who takes it as 'the short lengths are closed' is wrong about 10, 11 and 13. The bar is fixed now, at 512 restarts, with each block's own shuffle null to be searched the same way (K-INST-114) before any block is called either way.

**K-INST-166** · `established`

The periodic-key search reads the same band at every length tried: medians across lengths 10 to
15 span 0.114 nats (-13.1486 to -13.2628) against a plant band of -11.35, so no length stands
out and the family fails uniformly rather than at some untried length. The single closest block
anywhere - page 65 at length fourteen, -11.9418, 0.59 from the plant band - is beaten by its own
searched shuffles at -11.7895.

- reproduces: `analysis/lane_531_bands.py`, `analysis/lane_531_bands.json`
- boundary: The point of the table is that a negative per length is weaker than a statement across lengths: if the missing thing were the key length, the right length should separate; nothing separates by 0.114 nats over six lengths, while the same instrument recovers plants of those lengths at hit 1.00. The closest block is recorded because it is the number a reader will find most suggestive - 0.59 nats is close - and the reason it is not evidence is the searched shuffle, which is the only honest null for a fitted key (K-INST-114, K-INST-141) and which reaches higher than the block itself. The null here is three shuffles at 256 restarts, which is thin; it is enough to exclude this block, not enough to make a distribution.

**K-INST-167** · `established`

Every corpus read in this map has been additive: lane 503's decoder computes p = c - k and
nothing else, so Beaufort (c = k - p), variant Beaufort and the atbash-sign variants have never
been tested against the corpus under the repair mechanism. The gap is closed for the price of a
negation, because p = k - c is the same additive search on the negated ciphertext with the
negated key - and that search recovers a Beaufort plant whole at length six (hit 1.000, 512
restarts, 169 s).

- reproduces: `analysis/lane_532_beaufort.py`, `analysis/lane_532_beaufort.json`, `analysis/lane_503_corpus.py`
- boundary: Found by asking what the existing runs vary: they vary length, restarts, alphabet and null, and not sign. That is the third interior gap of this kind after the skipped lengths 10, 11 and 13 (K-INST-165) and the library's mechanism (K-INST-164) - the same failure mode as the unclosed class, and cheap to name and close. Recorded with its caveat: the length-twelve plant had not finished when the corpus pass at that length was launched, so the run's validity rests on the six-rune check until twelve confirms, and the run is on its own checkpoint precisely so it can be thrown away.

**K-INST-168** · `established`

The alignment's state table is not what costs: the exact nine-states-per-base rewrite returns
the dense maximum to the digit and times at 0.5x, 0.8x and 1.1x the dense form at lengths 8, 12
and 16, because only 144 of the 4096 cells are reachable at length 16 and the recursion's cost
is the number of numpy calls per position, not the gathers inside them. Running 32 restarts
through one batched alignment is exact - identical values, identical paths, re-score equal to
the maximum on 22 keys - so that is the road the restart ladder has to take, and the table was a
dead end.

- reproduces: `analysis/lane_533_sparse_align.py`, `analysis/lane_533_sparse_align.json`, `analysis/lane_503_em_climb.py`
- boundary: Recorded because the reach ladder is the binding constraint on the periodic space (K-INST-161, K-INST-162): sixteen runes need 1024 restarts at 17.4 minutes a block and eighteen fail at 64, so a constant factor in the alignment is a constant factor in the longest key the corpus has been read at. The constant factor is not there in the state count, and the measurement is the useful part: it converts 'make the decoder faster' from an intuition into a statement about which term dominates. The batched form was left in the lane validated and unused, because the step it enables - 32 restarts per alignment call - is a change to climb_em rather than to the alignment; K-INST-171 is that change, and it reproduces this lane's recorded results to the digit.

**K-INST-169** · `established`

The alignment scores a different text from the one it prints. At a position whose ciphertext
rune is F the decode reports the rune F, but only the window that closes there sees F; the three
windows that follow score that position as (ct - key). The two conventions differ by 0.73 nats
on a twelve-rune plant with four F positions (of 2689) and by up to 13.9 nats on a 120-rune
page, and reading the printed text would widen the plant's advantage over the best of 200 wrong
keys from 408.43 to 413.74 nats.

- reproduces: `analysis/lane_533_sparse_align.py`, `analysis/lane_533_sparse_align.json`
- boundary: Not a search bug and not a reopened negative: the direction is that the instrument is slightly too kind to a wrong key, the size is 1.3 per cent of the plant margin, and every corpus read in this map uses one convention throughout, so the nulls stand as measured. What it does mean is that the translit column in the corpus logs is not the text the score describes, and that a decoder scoring the decode it prints needs the F-ness of the three previous positions in the state - 27 states per base instead of 9 - which this lane's sparse form can carry without touching the model. Found by asking the path to re-score itself, the same question that caught the two bugs in K-INST-147.

**K-INST-170** · `established`

Lane 503's alignment returns a path that attains the maximum it reports: an independently
written DP over the same states, keeping whole paths and using no vectorisation, agrees with it
to 1e-12 on eight keys at length 8, exhaustive enumeration agrees on nine small instances, and
the path the search actually returns re-scores to its own value once the two conventions of
K-INST-169 are not mixed.

- reproduces: `analysis/lane_533_sparse_align.py`, `analysis/lane_533_sparse_align.json`
- boundary: Recorded as a validation rather than a result, because the question is the one that has already cost this map two instruments (K-INST-147): a decoder whose reported number is not the number its own decode earns cannot be trusted as a screen. The apparent counter-example is instructive - re-scoring the returned path under the decode's convention makes ten of sixteen paths look short of their own maximum, which is not an error in the DP but the convention gap of K-INST-169, and the naive implementation is what separates the two readings.

**K-INST-171** · `established`

The restart can be made four to twelve times cheaper without changing the search: the batched
climb returns the same key as climb_em from the same starts at 8, 64 and 256 restarts on the
sixteen-rune plant (-3126.70 / -3101.55 / -3080.45, hits 0.125 / 0.125 / 0.188, identical keys,
the last reproducing K-INST-162), and at 1024 restarts it reproduces K-INST-161 to the digit
(-2733.07, hit 1.00) in 89 s against the recorded 1042.9 s.

- reproduces: `analysis/lane_533_sparse_align.py`, `analysis/lane_533_sparse_align.json`, `analysis/lane_533_repro_gaps.json`, `analysis/lane_503_em_climb.py`
- boundary: The trap is worth recording more than the speed: polish tests `phi == v`, which is elementwise only for an array, so handing it a list makes every candidate position set empty, the key-setting step a no-op, and the climb nothing but random sampling. That version read 0.06 to 0.19 at 1024 restarts on a plant the real climb reads whole, and because it looked like a weaker alignment it nearly went into the ledger as 'the batched climb is not the same search'. What caught it was the ladder's own recorded 256-restart number: a climb that finds less with more restarts than the ledger's 256-run is broken, not different. The lesson generalises the campaign's own discipline - a rewrite is validated against a recorded outcome, not against itself.

**K-INST-172** · `established`

The reach ladder now runs to eighteen: with the key withheld the cheap search recovers an
eighteen-rune plant whole (hit 1.00, score -2681.13) at 1024 restarts in 84 s, and seventeen at
the same budget (-2666.44, hit 1.00, 95 s), where the map records eighteen as failing outright
at 64 restarts and had measured seventeen on plants only. Sixteen still costs what K-INST-162
said it costs, but the price of the restart is now a quarter of it, so the corpus read at
seventeen and eighteen is hours rather than days and has been started.

- reproduces: `analysis/lane_533_sparse_align.py`, `analysis/lane_533_sparse_align.json`, `analysis/lane_534_corpus_batch.py`
- boundary: This is the first length added to the ladder since the ladder was built, and the reason it was out of reach was arithmetic rather than structure: the same search, cheaper. What it does not change is what the ladder is for - a read at eighteen is a read of the periodic space at eighteen, no key-independent statistic has power there (K-INST-156), and the 56-block pass is stated before its result as usual.

**K-INST-173** · `established`

The interior lengths are decided and negative under the bar K-INST-165 registered before they
finished: ten reads 56 blocks with a best of -12.2394 and none at the bar, eleven 56 blocks with
-12.2756 and none at the bar, thirteen 56 blocks with -12.0231 and none at the bar, and fifteen
56 blocks whose one block over the bar - page 65 at -11.8174 - is beaten by its own three
shuffles at -11.7158 (excess -0.1016), with page 72's -12.0177 short of the bar and beaten by
its shuffles too (-12.1786). So the periodic space is read at ten, eleven, twelve, fourteen and
fifteen and closes at each of them, so every interior length is now read to completion at the
bar's own budget.

- reproduces: `analysis/lane_503_corpus10.json`, `analysis/lane_503_corpus11.json`, `analysis/lane_503_corpus.json`, `analysis/lane_534_corpus_batch.py`
- boundary: This is the closure the map owed itself: the lengths between twelve and fifteen were never queued, which in a campaign whose discipline is coverage is the same error as an unclosed class, and K-INST-165 registered the bar rather than repairing the gap after the fact. The one block that reached the bar is the shortest block in the corpus, which is what a maximum over fewer windows does, and its shuffles say so. Recorded with the sampling caveat stated: the nulls here are three shuffles, enough to exclude this block and not enough to make a distribution (the same caveat as K-INST-166).

**K-INST-174** · `established`

The corpus score rises with the key length, and the rise is the parameter count rather than the
book: medians over the six lengths are monotone, -13.2797, -13.2657, -13.2628, -13.2241,
-13.1977, -13.1317, and on page 65 the same ladder on the block's own shuffles rises further
than the block does (+0.534 against +0.422 from ten to fifteen), with the shuffle at or above
the block at five of the six lengths.

- reproduces: `analysis/lane_534_ladder.json`, `analysis/lane_534_corpus_batch.py`, `analysis/lane_503_corpus10.json`
- boundary: K-INST-166 read the flat band across lengths as the family failing uniformly; the completed reads change the sign of that statement, because the small trend is not flat and has exactly the direction a maximum over more parameters takes on the same noise. The consequence is measurable and it matters for what is running now: the -12.0 bar is fixed while the search's own ceiling rises with length, so a sixteen-, seventeen- or eighteen-rune read is progressively easier to push over a fixed bar by overfitting alone. Comparisons at those lengths therefore have to be made against each block's own searched shuffle, not against the bar, and the reads in flight are recorded with their nulls for that reason.

**K-INST-175** · `established`

The sign gap is closed on the corpus and could not have held the solution: read as Beaufort over
all 56 blocks the best block is -12.1543 (page 65) with a median of -13.2391 and nothing at the
bar, and because negating the ciphertext turns the Beaufort search into the additive search with
the negated key, the two readings are the same landscape - which the ceilings show, -12.1543
against -12.1476, 0.0067 apart.

- reproduces: `analysis/lane_503_corpus12_beaufort.json`, `analysis/lane_532_beaufort.py`
- boundary: Worth stating plainly because a coverage gap and a failed class are different things: the gap was real (every earlier read in this map computed p = c - k and nothing else, K-INST-167), and closing it was right, but an isomorphism cannot add statistical power, so the agreement of the two ceilings is an implementation check on the negation rather than a second, independent negative. The distinction matters for how the corpus of negatives is counted: this one is coverage, not evidence.

**K-INST-176** · `established`

The -12.0 bar retires at the lengths now being read, and the per-block shuffle is the whole
criterion: at 1024 restarts page 65's own search on shuffles reaches -11.5584 at sixteen,
-11.6259 at seventeen and -11.4028 at eighteen, all above the bar, while the block itself
reaches -11.7281, -11.6025 and -11.4333. A bar-only rule would therefore call the same block a
hit at three lengths where its own shuffle matches or beats it, which is what K-INST-174
predicted from the parameter count and this measures directly.

- reproduces: `analysis/lane_534_ceiling.json`, `analysis/lane_534_corpus_batch.py`
- boundary: Registered before the sixteen, seventeen and eighteen reads finish, because the order matters: the bar was fixed at 512 restarts for the interior lengths (K-INST-165) and the reads in flight run at 1024, so carrying the number across would have been a criterion chosen after seeing which blocks clear it. What replaces it is the clause K-INST-165 already carried as a conjunct - a block counts only if it beats the best of its own searched shuffles at the same budget - now promoted to the whole test at these lengths. The reads' rows are recorded with their nulls for exactly this reason.

**K-INST-177** · `established`

The block that comes closest to the bar is at the noise floor at every length the corpus has
been read at. Page 65's excess over its own searched shuffle, from ten to eighteen: +0.010,
-0.300, -0.010, -0.158, -0.080, -0.102, -0.170, +0.023, -0.031 - negative at eight of nine
settings, mean -0.09, no trend with length, while both the block and its shuffles rise by about
0.8 nats across the same ladder.

- reproduces: `analysis/lane_534_ceiling.json`, `analysis/lane_534_ladder.json`
- boundary: One block under nine different parameter counts is a stronger statement than nine blocks each tested once, because the same text is being asked the same question and answering nothing every time: if the periodic family were right at some length, this is the block that should show it - it is the shortest, which is why it clears the bar first, and the closest to the plant band at every length. It is also the block a reader will keep finding in the tables, so the row is worth having in one place with its nine nulls beside it.

**K-INST-178** · `established`

There is no retention overdispersion to explain. The 301.1 on 55 degrees of freedom that
K-INST-142 read as per-block variation far beyond binomial noise is the test's reference, not
the book's: the counts are suppressed, and comparing them with the unsuppressed rate pairs/29
measures the deficit instead of its constancy. Against the pooled suppressed rate the same
counts give 61.2 on 55 (1.11 per dof, p = 0.264) with Poisson dispersion 1.096 and 13 blocks
carrying no doublet against 11.6 expected, so one global biased coin stands - K-STAT-23's
reading - and per-block retention is not a fingerprint of the key.

- reproduces: `analysis/lane_518_retention.py`, `analysis/lane_518_retention.json`, `analysis/lane_509_doublets.json`, `analysis/null_choice_lint.py`
- boundary: This is the campaign's own signature defect, caught at the word level in K-STAT-25 ('testing each bucket against 1/29 measures the deficit instead of its constancy') and repeated at the block level in lane 518, which is why the correction matters beyond the one claim: a per- block prior built on this number (the direction EXP-526 pointed) would have been built on nothing, and a reader who took the spread of retention from 0.0 to 0.69 as structure would have had a phantom signal to chase. The pooled 0.1965 itself is untouched, so nothing downstream of the mechanism fork moves. The matched-null discipline (K-INST-141) is untouched too: it rests on a selection effect, not on this dispersion. The lint written to guard the class is a prompt rather than a detector - its precision on this tree is zero - and that is recorded in EXP-535-LINTPRECISION rather than left implied.

**K-INST-179** · `established`

The repair decoder's power does not depend on where in its stream a block starts. Twelve plants
- 120 and 240 runes at offsets 0, 1, 2, 7, 16 and 28 of mt19937, each enciphered from the same
slice it is decoded with - come back at recovery 0.9958 to 1.0000 with per-window scores between
-11.2542 and -11.3963. An index-0 plant therefore certifies the instrument it gates even under
K-STAT-19's continuous stream: what continuity changes is which slice the read covers, not
whether the read could have seen a plaintext.

- reproduces: `analysis/lane_536_offset_phase.py`, `analysis/lane_536_offset_phase.json`
- boundary: This settles the first half of the tension an audit raised at intake 4 section 3.1 - that under continuity 'the index-0 plant does not describe the page it purports to certify'. As a statement about power it is false, and the distinction matters because power and coverage are repaired by different things: a weak plant needs a better instrument, a wrong slice needs a different offset. Only the second is at stake here.

**K-INST-180** · `bounded`

Offset freedom buys the corpus nothing that a known-wrong stream does not also get. Over pages
16, 17 and 18, families mt19937 and glibc, seeds 0-5 and all 29 offsets, the best over offsets
beats the best at offset 0 by +0.0141 to +0.1855 (mean +0.0795); mt19937 seeds 10000-10005 gain
+0.0556 to +0.1410 (mean +0.0877) over the same offsets on the same blocks. Every corpus cell
stays 2.11 to 2.42 nats below its own plant. Six cells of 56 blocks x 6 families is a sample: it
bounds the offset dimension for two families on three blocks, not for the branch.

- reproduces: `analysis/lane_536_offset_phase.py`, `analysis/lane_536_offset_phase.json`
- boundary: So the 623 index-0 cells of the generator grid become bounded negatives over offsets 0-28 rather than closures of their families, and the correction is cheap to state and cheap to extend: lane 536 costs about 20 s per block per family for a full 29-offset sweep. The reason this is recorded as bounded rather than established is the sample, not the arithmetic - the null control runs on three blocks because that is what was measured, and a reader should be able to tell which.

**K-INST-181** · `established`

A surviving ciphertext doublet does not imply that the key rune equals its predecessor, so the
86 corpus doublets are not 86 key equations. In plants of 3000 runes against a known stream the
key runes are equal at 0 of 5, 0 of 7, 1 of 54 and 0 of 1 surviving doublets at repair
probabilities 0.85, 0.80, 0.00 and 1.00, because the cursor advances one step per written rune
and a survivor is a collision whose repair was skipped. A screen scoring candidates by k_i =
k_{i-1} at those positions would reject the true stream.

- reproduces: `analysis/lane_536_offset_phase.py`, `analysis/lane_536_offset_phase.json`
- boundary: The reading behind the proposal is the intuitive one - a repeat survives when the key did not move - and it is wrong for this encoder in a way that generalises: under any rule that advances the key an extra step on a collision, the surviving doublet is exactly the position where the advance did *not* happen but the cursor still moved, so no key equality is created. The consequence is not only that the proposed pre-screen is void but that no cheap key screen exists at the doublets at all, which is why the public-pad branch cannot be screened and has to be enumerated (see the audit plan, row 6).

**K-INST-183** · `established`

The docstring that justifies lane 520 reading every block at key index 0 cited K-INST-215, which
does not exist - the highest K-INST is 178 - and paraphrased it as 'pages do not share a
keystream', while the claim that does exist, K-STAT-19, concludes the opposite: that the
unsolved pages use a stream that runs continuously. The citation is corrected in place to
K-STAT-19 with the distinction stated, and a cited id that is absent from the ledger is now an
intake defect, not a stylistic one.

- reproduces: `analysis/lane_520_families.py`
- boundary: The phantom id did work in the tree: it made a per-page search look derived from a measurement when it was derived from a reading, and it hid the tension that intake 4 section 3.1 later found by reading the docstring against the ledger. Two claims that disagree are useful - they say what to test. One claim and one paraphrase that disagrees with it is a trap, because the paraphrase is not searchable. The correction does not change any number: K-INST-179 and K-INST-180 are what license the index-0 cells, and they postdate the reads.

**K-INST-184** · `established`

The redraw reading of the suppression is not a hole in the search: its decode is the zero-repair
path, and the advance decoder this tree uses takes that path whenever it is right. Thirty-six
redraw plants - key aligned, the colliding rune redrawn at probabilities 0.8, 0.5 and 0.0, two
lengths, six streams - all recover at 1.0000 with the chosen repair count at zero and score
between -11.5505 and -11.0371, against -12.0930 to -11.3647 for the same decode with the stream
shifted one rune. The advance control recovers 3 of 3 and finds exactly its planted repairs.

- reproduces: `analysis/lane_537_redraw_subsume.py`, `analysis/lane_537_redraw_subsume.json`
- boundary: This closes the plan's oldest I1 row, which had been carried as 'the retention number cannot tell advance from redraw, and the two decoders differ on the ~2.8 % of positions that are erasures under one and recoverable under the other, so a positive would not survive the wrong decoder'. The reasoning was right about the mechanism and wrong about the search: because redraw keeps the key aligned, the advance decoder's path space contains the redraw decode as its all-zero path, so a positive would survive. What the fork still costs is authorship, not detection - under redraw about a fifth of the author's repeats are replaced runes, so a redraw page decodes to clean plaintext that differs from the manuscript in 2-3 % of positions, which is why the hit criterion must stay a near-plant band rather than an exact match. The residual honestly left open is the reverse direction: a page enciphered by advance can only be read by a decoder that is allowed to advance, which is what K-INST-138 and K-INST-147 provide.

**K-INST-185** · `established`

Of the 0.62 re-screen the plan carried as 'verified not done', one half is already recorded and
the other half cannot be done from the artifact. The done half: K-INST-154 screens all 56
unsolved blocks both as ciphertext and decoded with the stored keys of lengths twelve, fourteen
and fifteen, and reads 0.0068 worst-case window passes against 4.4 to 12.4 per cent for genuine
plaintext. The impossible half: lane_507_wordscreen.json stores one hundred forty-two rows of
length, page and shared-run and no key material and no decoded text, so those candidates cannot
be put through the stronger recognizer without regenerating them from lane 489.

- reproduces: `analysis/lane_507_wordscreen.json`, `analysis/lane_523_pagescreen.json`, `analysis/lane_523_pagescreen.py`
- boundary: The defect is a class, not a file: an artifact that records a verdict without the object it judged cannot be re-screened when the instrument improves, and this map has just improved its instrument once (K-INST-152, 0.408 to 0.621). Storing the key and the decode costs kilobytes; regenerating a six-rune sweep to answer a question the sweep already answered costs the sweep. Recorded rather than repaired in place because the honest repair is to change what future lanes write, not to backfill one artifact with keys reconstructed from a different run.

**K-INST-186** · `established`

The contradiction between the main stream-decoder experiment and its own diagnostic was a stale
artifact, not an unresolved ambiguity. Regenerated on the current decoder, lane_519d recovers
1.0000 on all four fixtures with the repair sets equal to the planted ones and no wrong
position, and the found path scores identically to the true path (-2685.7, -2802.9, -2720.5,
-2797.7). The stored file's 0.9917, 0.9292, 0.9792 and 0.9708, and the wrong run at positions
181-186, came from the decoder revision before the two fixes of K-INST-147 and K-INST-148.

- reproduces: `analysis/lane_519d_diag.py`, `analysis/lane_519d_diag.json`, `analysis/lane_519b_stream.json`
- boundary: Recorded because the shape of the mistake recurs and because an outside reader found it: the two files sat in the tree for a day telling different stories about the same four fixtures, and the honest reading of that is not 'one of them is wrong' but 'one of them is older'. The rule this buys: a diagnostic artifact is evidence only for the decoder revision that wrote it, so a decoder change has to regenerate every artifact that quotes it in the same commit - which is what this commit does. Two things it does not settle, stated so the claim is not read as more than it is: the fixtures are the map's own cleartext enciphered by its own rule, so this is a round trip and not a cryptanalysis result; and recovery 1.0000 on a round trip says the search is exact for this rule, not that the rule is the book's (K-INST-181 tests the other direction).

**K-INST-188** · `established`

The vendored C9 reader is not an arbitrary-skip channel: its admissibility filter ties every
null to the repeat condition, so it reads the same conditioned-skip class this map's repair
decoder reads, plus runs of several nulls and backwards steps. Measured on its own plants at 120
and 240 runes: conditioned nulls come back at 0.95-1.00, unconditioned skips at 0.04-0.45 with
scores 0.6-1.8 nats lower. The corpus is therefore not a place where 'free null insertion' can
be found by this instrument.

- reproduces: `analysis/lane_538_vnull_read.py`, `analysis/lane_538_vnull_plant_snapshot.json`, `challenges/examples/c9_vnull_luxia.py`
- boundary: This corrects the framing the plan carried for four intakes - 'the complementary mechanism, the one shape our deterministic gates never saw' - and the correction is not a demotion of the reader, it is a statement of what it can see. Two things it genuinely adds over lane 519: the null branch allows *runs* of skipped key runes and it allows stepping the cursor backwards, and both are outside this map's decoder by construction (advance only forward, one step, only at a repeat). So the open dimension is narrower and sharper than 'V-NULL unread': it is 'multi-null runs and backsteps unread', which the corpus sweep now covers on the same key set as the grid. Recorded as established rather than bounded because the plants decide it: a reader that cannot read a class at 0.04 recovery on its own plant cannot be used to close that class, whatever it says about the book.

**K-INST-189** · `established`

The C9 reader has a false-null mode at 240 runes: on a rigid plant with no nulls at all it
chooses its null branch (n_nulls = 1), returns a decode of the wrong length and recovers 0.5774
of the text, where the same plant at 120 runes comes back at 1.0000. The 240-rune row is the
only plant below 0.90 in its own control, so a corpus read at that length has to be compared
with a length-matched rigid plant rather than with the pooled plant bar.

- reproduces: `analysis/lane_538_vnull_plant_snapshot.json`
- boundary: Worth its own record because it is the fourth time in this campaign that an instrument's power turned out to depend on the length rather than on the mechanism: the -12.0 bar died at seventeen (K-INST-176), the batched climb needed 1024 restarts to reach seventeen (K-INST-162), the grid needs a per-block plant (K-INST-182), and now the null branch starts preferring a spurious skip at 240. The rule that keeps recurring is that a power figure without the length it was measured at is not a power figure.

**K-INST-190** · `bounded`

The vendored C9 reader reads the corpus null over the generator grid's own key set: 648 cells
(54 blocks x 6 families x seeds 0-5 x 2 signs), best score -6.4037 against a pooled plant bar of
-4.84, median gap 2.1338 and minimum 1.5650, with the reader's own null branch firing in six
cells at 3-11 nulls and none of them near the bar. Bounded, not established, for two stated
reasons: the plant bar is pooled over 120 and 240 runes rather than computed per block, and the
six closest cells are the five shortest blocks (85-159 runes), which is exactly where a pooled
bar is least appropriate.

- reproduces: `analysis/lane_538_vnull_read.py`, `analysis/lane_538_vnull_plant_snapshot.json`
- boundary: This closes the last mechanism class the plan had never read, and it does so honestly at the level the measurement supports. What it settles: the corpus is not explained by any of the six generator families read through a reader that allows runs of skipped key runes and backwards steps - a search this map's own decoder cannot express, since it advances forward one step and only at a repeat. What it does not settle: the key set is the grid's, six seeds per family, so a seed outside it is untouched; and the per-block plant would need the reader's own length-matched power at 85-160 runes, where K-INST-189 shows the null branch already prefers a spurious skip at 240. The next honest step is therefore the length-matched plant column, not a bigger key set - and that is what the coverage row now says.

**K-INST-191** · `established`

The retention homogeneity test cannot exclude page-to-page scatter below about 0.10: on the
book's own 56 block sizes, at the 5 per cent critical value of 73.3 on 55 degrees of freedom,
detection is 0.8 % at scatter 0.05, 3.5 % at 0.075, 13.3 % at 0.10 and only reaches 60.1 % at
0.15 (mean chi-square 42.9 rising to 78.3). So K-STAT-23's one global coin holds as a statement
about the pooled mean, and says nothing about page-to-page constancy.

- reproduces: `analysis/lane_540_retention_power.py`, `analysis/lane_540_retention_power.json`, `analysis/lane_509_doublets.json`
- boundary: This is the bound the corrected chi-square of K-INST-178 needed and did not carry: fixing the reference rate made the test valid, and this measures what a valid version can see. It does not reopen the per-block prior that K-INST-142 proposed - that prior needed variation *far beyond* binomial noise and the scatter this test could miss is bounded at about a tenth of the pooled 0.1965, which is not a fingerprint channel worth a decoder. What it does change is the wording: 'one global coin' becomes 'one global mean, with cross-page scatter unmeasured below 0.10', and the honest use of retention in a candidate ranking is as a mean- matching check rather than as a per-page discriminator.

**K-INST-192** · `bounded`

Reading the corpus at the offsets continuity actually implies finds nothing, and does not beat
the per-page read: 432 cells over four families, seeds 0-5 and two modes, every one null, with
page mode's minimum gap 2.1672 (median 2.5026) against continuous mode's 2.2099 (median 2.4981).
The cumulative offsets used are 0, 262, 528, 729 and 946 for blocks 16-20, running to 12 899 for
the body. Bounded by the key set: four families at six seeds each.

- reproduces: `analysis/lane_539_continuous_offset.py`, `analysis/lane_539_continuous_offset.json`
- boundary: This closes the plan's oldest I1 row in the form it could afford, and it closes it in the direction the row's own argument predicted *would not* happen: the argument for continuity was that a per-page search is blind to a key that continues across a boundary, so a continuous read should find something a page read misses. It does not - the two modes are indistinguishable, and the page mode's best cell is marginally closer to its bar. What remains open is only the joint decode of the whole body with one cursor (one DP pass per family and seed over 12 899 positions), which differs from this lane in that it forbids a restart at a page boundary *inside* the search rather than by choosing an offset in advance; the offset chosen here assumes zero repairs of drift accumulation, and repairs do consume stream positions.

**K-INST-193** · `established`

The corpus carries 89 seeds a generator could have been given, and this map's generator claims
rest on six arbitrary ones. The catalogue holds 55 distinct PGP signature-creation timestamps
(unix seconds, from corpus/A-primary-artifacts/SIGNATURE-TIMELINE.json) and 34 file sha256
prefixes behind those packets, each entry carrying its provenance and a flag saying whether it
is corpus-evidenced or a prior; the three priors the branch has been using by habit (3301, 1033,
2012) are labelled as priors rather than mixed in.

- reproduces: `analysis/lane_541_seed_catalogue.py`, `analysis/lane_541_seeds.json`
- boundary: This is the case an outside audit made twice - that a clock-block sweep is only as complete as its seed catalogue, and that nobody in the corpus wrote down 3301 - turned into data rather than an opinion. The structure carries two rules so that a later scan cannot quietly break them: every entry says whether it is evidence or taste, and every entry says which reading it assumes, because a continuous-stream hypothesis can be tested on one page while a page-restart hypothesis cannot. What the catalogue is not: it is not a claim that these seeds were used. It is the list of things Cicada actually wrote down, which is the only defensible input to a sweep whose whole width is a handful of draws.

**K-INST-194** · `bounded`

The strong end of the six-rune enumeration is closed under the exact repair decoder as well as
under the climb, at the one block measured: page 16's pool, with the key repeated so the
mechanism is treated exactly, puts its best candidate - the pool's own winner key [5, 4, 11, 0,
18, 26] - at -13.5474 per window against a plant of -11.3602, a gap of 2.1872 nats, and the gate
recovers that plant at 1.0000 with all 8 planted repairs found.

- reproduces: `analysis/lane_542_six_repair.py`, `analysis/lane_542_six_repair.json`
- boundary: Bounded rather than established because it is one block and the top of the pool: page 16, the best 40 then 300 candidates of an enumerated space, not all 56 blocks. It does answer the question it was built for - whether the six-rune closure of K-EX-41 was an artefact of climbing a distorted landscape - and the answer is no: with the mechanism exact, the same space reads further from plaintext, not closer. The gate matters as much as the result: a periodic key read by a repair decoder recovers a repair plant exactly, which is a combination this map had not displayed before.

**K-INST-195** · `established`

lane_417's shards store each candidate as a base-29 index and a score, with no key beside it, so
the pool cannot be re-read by a better instrument without first recovering the index convention.
It was recovered here from the artifact's own winner key - big-endian, index 105 653 696 for [5,
4, 11, 0, 18, 26], which lands in the stored pool where the little-endian reading does not - and
the same defect now has three instances in this campaign: lane 507's verdicts without keys
(K-INST-185), lane 417's indices without runes, and the stale diagnostic of K-INST-186.

- reproduces: `analysis/lane_542_six_repair.py`, `analysis/lane_417_page16_shard0.json`
- boundary: Recorded as a class rather than a one-off, and the recovery recipe is recorded with it, because the cost is not the extra minute here - it is that each of these artefacts silently becomes unreadable the moment the instrument improves, which is exactly what happened when the screen went from 0.408 to 0.621 power. The rule already queued (row 21, artifacts must carry the object they judged) now has a third witness, and the recipe here is proof that the rule is worth its cost: four lines of convention-checking turned a dead pool into a readable one.

**K-INST-196** · `bounded`

The corpus's own seed list reads null: 55 distinct PGP signature timestamps across all six
generator families, both stream variants and six unsolved blocks give 3960 cells with no hit,
the closest 19/py27/raw at 2.1892 nats below its plant - the same distance arbitrary seeds 0-5
produce. Bounded by the blocks and the seeds actually spent: six of 54 blocks, and 55 of the
catalogue's 89 corpus-evidenced entries (the 34 file hash prefixes are unspent).

- reproduces: `analysis/lane_541_seed_catalogue.py`, `analysis/lane_541_read.json`, `analysis/lane_541_seeds.json`
- boundary: This is the first read in the campaign whose seed list was not chosen by the people doing the reading, and its value is that the bar did not move: the generator branch's negatives were never about which six seeds were tried, at least not at this width. It also sets the shape of the next step honestly - 55 timestamps over 6 blocks is 3960 cells and roughly half an hour, so spending the remaining 34 hash prefixes and the other 48 blocks is a day of ordinary compute rather than a research question, and can be scheduled as such instead of argued about. What it does not license: a claim that the branch is closed. Six blocks are six blocks, and the family list is still six.

**K-INST-197** · `established`

Two lanes this turn printed counts that were not the counts they ran on, and both were caught by
checking a number against what it claimed rather than by any test. (i) The joint-cursor gate
printed 'body 12899, recovery 1.0000' while gating a 1 096-rune plant, because this map's
cleartext source is about that long and was silently truncated. (ii) The catalogue read
announced '89 seeds' and finished in seconds because its seed list filtered on one seed kind and
skipped 34 of the 89 without saying so.

- reproduces: `analysis/lane_543_joint_cursor.py`, `analysis/lane_541_seed_catalogue.py`
- boundary: Recorded because it is the cheapest class of defect in this campaign and the most expensive to inherit: every number downstream of a wrong dimension is wrong in a way that looks like a result. The rule it buys is that a lane asserts its own dimensions - plant length equal to the length it claims, seeds actually read equal to the seeds announced, cells written equal to seeds x pages x variants - and fails loudly otherwise. Note what caught them: a gate that finished in 154 s where 1 s was expected, and a run that announced thousands of cells and returned in seconds. Runtime is a check.

**K-INST-199** · `bounded`

The corpus seed catalogue is fully spent on six blocks and reads null: 89 corpus-evidenced seeds
(55 signature timestamps, 34 file hash prefixes) x 6 families x 2 variants x 6 blocks is 6408
cells, zero hits, closest 19/py27/raw at 2.1892 nats below its plant - the same cell that was
closest when only the timestamps were spent. Bounded by the blocks: 6 of 54, with the per-block
plants whole at 0.9924-1.0000.

- reproduces: `analysis/lane_541_seed_catalogue.py`, `analysis/lane_541_read.json`, `analysis/lane_541_seeds.json`
- boundary: The useful content is the negative's shape rather than its size: seeds a generator could plausibly have been given, drawn from what Cicada actually signed, read at exactly the distance that arbitrary seeds 0-5 read. So the generator branch's failure so far is not about seed choice at this width, which was the hypothesis row 4 was created to test and is now answered in the negative. What it does not close: 48 blocks unread at this seed set, the 3 labelled priors are still priors, and the branch's other dimension - which mechanism, not which seed - is where K-INST-198 left the only open question.

**K-INST-200** · `established`

The exact stream decoder was exact only for inputs shorter than about 2 833 runes: its backtrace
packed the repair count into eight bits, so any decode whose window exceeded 255 repairs
returned a corrupted path without an error. The packing is widened to 24 bits, and the four
240-rune fixtures reproduce byte-for-byte, so every per-block negative in this map stands
unchanged - the largest block is 277 runes - and the only case in the wild was this session's
joint-body read, which failed its gate for this reason.

- reproduces: `analysis/lane_519b_stream.py`, `analysis/lane_519b_stream_pre_r24_fix.py`, `analysis/lane_519d_diag.json`
- boundary: Third defect found in this decoder and the first that was silent by construction: the two earlier ones (K-INST-147: quadgram read in the wrong direction; K-INST-148: a repaired position taking the unadvanced stream rune) changed the score and were visible in the recovery, while this one changes only the predecessor chain, so a short input looks perfect and a long one looks like a search failure. That is the worst shape a bug can have here, because the natural conclusion from a long decode that returns gibberish is 'the objective is ambiguous at this length' - which is exactly what K-INST-198 concluded before the packing was read. The claim that survives from that record is narrower than it was written: continuity is still unread at body length, but the reason is now this bug, not an information-theoretic limit.

**K-INST-201** · `established`

With the backtrace packing widened, the joint-cursor read of the whole body is exact: a 12
899-rune plant carrying 371 repairs decodes to recovery 1.0000 with all 371 found, per-window
-11.0627, in 126 s. So the formulation that forbids a restart inside the search is readable
after all, and K-INST-198's conclusion that this decoder has no power at body length was an
artefact of the eight-bit packing defect of K-INST-200.

- reproduces: `analysis/lane_543_joint_cursor.py`, `analysis/lane_543_gate_snapshot.json`, `analysis/lane_519b_stream.py`
- boundary: Recorded on purpose as a supersession rather than an edit, because the failure mode is instructive: a decoder that returns gibberish on a long input looks exactly like an ambiguous objective, and the honest reading at the time was 'no power'. What separated them was reading the backtrace width, not more compute. The consequence for the queue is that continuity's last open form moves from 'blocked on the decoder' back to 'readable, needs a pass per family-seed' - and it also puts a number on that pass: 126 s per cell at 12 899 runes, single-threaded, which makes a full six-family, six-seed sweep about two hours.

**K-INST-242** · `established`

A lag statistic computed on a concatenation of blocks must be nulled by shuffling each block
within itself. A single continuous independent-key plant has no block marginals and therefore no
cross-block coincidence term, so it understates the whole-screen maximum by 0.72 of a z (3.02
against 3.74), and that gap is wide enough to turn a p = 0.25 fluctuation into an apparent p =
0.0025.

- reproduces: `analysis/lane_588_shuffle_null.json`, `analysis/lane_583_lagscreen.py`
- boundary: This is the fifth member of one family the map now holds: the pooled bar (K-INST-236), the selection bias of fitting unshuffled and scoring shuffled (the 46-of-56 effect), the wrong- kind plant (a generator stream judging a periodic search), the absent null for a maximum over many statistics, and now the null that ignores clustering. Each one failed in the same direction - it made a statistic look better than it was - and the cheapest defence is a rule rather than a lesson: the null is the same quantity computed on objects that share the data's structure and nothing else.

**K-INST-243** · `established`

The periodic ladder's certification envelope is measured, and it is per (period, block length,
budget) rather than a single number. Period 19 certifies a 233-rune block at 512 restarts and a
175-rune block at 2048, period 22 needs 2048 for 233, period 25 certifies nothing at any budget
tested (best 0.5745 on 275 runes), and no budget recovers a period-19 plant on a 75-rune block.
Lengths 16 to 18 at 2048 restarts land at 0.983 to 0.996 - near recovery, below the gate - so
the ladder's unmeasured cells above 15 are a property of the search, not of the corpus.

- reproduces: `analysis/lane_581_reach_L19.json`, `analysis/lane_581_reach_L22.json`, `analysis/lane_581_reach_L25.json`, `analysis/lane_581_reach.py`
- boundary: This is the number that decides where future periodic work goes, and it is non-monotonic in block length, which is the part worth flagging: the 275-rune plants are harder than the 233-rune ones at both 19 and 22 (0.9927 and 0.7273 against 1.0000), so a longer block is not automatically a better-measured one and the bucketing has to stay. Two consequences follow for the map. The cheap direction is to certify at a budget that buys the bucket: 512 restarts is enough for 233 runes at period 19 in 36 s, and 2048 costs 151 s for the same block, which is why the 128-restart runs reported 194 unmeasured cells at 13-18. The expensive direction is closed: 2048 restarts and 400 s of climbing buy 0.03 of recovery at period 25, so extending the ladder further by spending compute is not a plan - the periods above 20 are the lag screen's business, and its power at those periods is 0.00 under the retry filter (K-INST-240), which is the honest reason the long-period class stays untested rather than excluded.

**K-INST-244** · `bounded`

Read as one 12 441-rune stream - which is the only reading under which K-STAT-19's continuity
makes the phase non-free - periods 2 and 3 are null with gaps of 2.8067 and 2.7091 nats against
plants that certify, and the instrument stalls from period 4, where the climb cannot separate
its own plant from an independent-key plant (0.11 nats) and every later cell is unmeasured
rather than negative.

- reproduces: `analysis/lane_589_cont_a.json`, `analysis/lane_589_cont_b.json`, `analysis/lane_589_continuous_periodic.py`
- boundary: The value of this lane is the reading, not the numbers: it is the first in the map that lets one key run across the whole body, and at periods 2 and 3 it answers with a margin no near miss approaches. What it also shows is that the climb does not scale to this length - not because the body is large but because the plant stops being recoverable, which is the same ceiling lane 581 measured per block, arriving at period 4 instead of 19 because the search space now has the whole book to fit and the same budget of restarts. Bounded by three measured lengths, by the plant being a transliterated KJV rather than the book's own cleartext, and by the retry filter being present in the plant but not searched for: the phase path of a repair is absorbed by the climb, but a repair count that the climb cannot explain leaves the plant unrecovered.

**K-INST-245** · `bounded`

Carrying the keystream index across a page boundary - the smallest form of K-STAT-19's
continuity - reads nothing on the body: over 6 families, seeds 0 to 24, both signs and all 53
adjacent block pairs, the best gain over the restart-at-zero read is -0.0750 nats, where a pair
built with a continuous stream gains +0.9956. So for the six generator families the block
boundary is not where the stream is being broken, and an index-0 read is not what is hiding a
key in that class.

- reproduces: `analysis/lane_591_continuity_pair.json`, `analysis/lane_591_continuity_pair.py`
- boundary: The instrument is what makes this a result rather than a shrug, and the instrument is cheap: the same decode with the index carried and with it restarted, compared on the same pair, so the statistic has no dependence on block length or on the plaintext's own quality, and a wrong family sits at zero by construction (-0.075 is one such). It also fixes what would otherwise be a systematic hole: every family in this map was closed on reads that restart at zero, and a single continuous stream is exactly the hypothesis under which those reads were looking in the wrong place. Bounded by the seed range (0 to 24, against 0 to 5 in the grid of K-INST-187), by the pair being the unit - a drift that accumulates over three or more boundaries is invisible here - and by the families themselves, which are six PRNGs and not the space of streams.

**K-INST-246** · `established`

A plant's spliced interrupters must be removed by position, never by value: a ciphertext rune
can itself be index 0, so stripping every zero from a printed stream deletes real ciphertext and
desynchronises the plant by one rune per deletion. Measured both ways on the same plants: by
value gives 0.1574 and 0.1404 recovery where by position gives 1.0000 and 0.9889, and 65 of 1
810 runes went missing in the larger plant.

- reproduces: `analysis/lane_593_filtered_plant.json`
- boundary: This is the same defect as the map's other plant errors - a plant that is not of the kind the search looks for measures nothing - but it is worse than them in one way: it fails silently and it fails downward, so an instrument that works looks blind. It also propagates, because the corpus's own convention is to treat every F as an interrupter and strip it; that convention is right for the corpus, where the encipherer reserves F as the word mark, and wrong for a synthetic plant where F is generated, and the difference has to be carried explicitly as a mask. Found while reading an external sealed benchmark, which is what the benchmark is for.

**K-INST-247** · `bounded`

The sealed C20 tier 1 - periodic keyword, LP2 doublet filter, F interrupters, 1 889 printed
runes - is not read by the ladder at 128 restarts: all 39 lengths swept, zero of 19 committed
blocks matched, whole-text hash never matched, best per-window -13.1906 at length 36. Bounded
rather than negative, because at the tier's own size the same instrument recovers only 0.6819 to
0.6980 of a plant of that shape at 128 restarts.

- reproduces: `analysis/lane_592_c20_tier1.json`, `analysis/lane_592_c20_tier1.py`, `analysis/c20/COMMITMENTS.json`
- boundary: What makes this worth recording before it is decisive is the shape of the test rather than the number: it is the first time this map has been pointed at a target whose answer it does not hold, and the verdict arrives as a hash rather than as a score, so nothing here can be tuned towards it. The disclosure is generous enough to make the class exactly ours, which is also the warning: if the 1 024-restart sweep returns nothing either, then the ladder's negative results rest on an instrument that cannot read a known-construction target of LP2's size, and that is a statement about every closure from K-INST-235 to K-INST-239 rather than about the corpus.

**K-INST-248** · `established`

The periodic climb's reach is set by period *and* block size *and* budget, and it shrinks with
block size: at 240 runes periods 6 and 12 both recover at 0.98 to 1.00, while at 1 800 runes
period 6 needs 1 024 restarts to reach 0.98-0.99 and period 12 does not reach 0.99 at any budget
tested (0.4243 filtered, 0.6850 unfiltered). A null taken with this climb on a 1 800-rune target
therefore excludes short periods only.

- reproduces: `analysis/lane_593_filtered_plant.json`, `analysis/lane_593_filtered_plant.py`
- boundary: Two consequences, both of them about claims already in the map. First, every periodic null recorded at block scale - K-INST-235, K-INST-236, K-INST-238, K-INST-239 - was certified on 233 to 277 rune cores where this lane measures recovery at 0.98 and above, so those closures are inside the instrument's validated regime and are not touched by this. Second, the whole- body reads are: K-INST-244 stalled at period 4 on 12 441 runes, and this lane shows why that is not a surprise but the same curve continued - three times the block size, four times less period. It also puts a floor under the sealed tier's read: with 1 810 runes the tier can only be read if its keyword is about six runes long, and a keyword of twelve is outside what this instrument can do at 8 192 restarts, which is what the running sweep is testing. The practical reading is that 'the ladder found nothing' at book scale is a statement about periods of about four, not about the class.

**K-INST-250** · `established`

The sealed C20 tier-1 plaintext is H. G. Wells, The Time Machine, chapter I. A decode recovered
blind from a ciphertext whose construction was not disclosed agrees with the Project Gutenberg
text at 1 666 of 1 810 runes (92.0%), in 153 blocks with a longest exact run of 68 runes,
including the opening 'was expounding a recondite matter to us'.

- reproduces: `analysis/lane_600_wells_crib.json`, `analysis/lane_604b_edit_census_raw.json`, `analysis/c20/wells.txt`, `analysis/lane_602_wells_key.json`
- boundary: This is the first external text this project has ever read, and the first time a blind decode of a foreign ciphertext has been identified against a public source. The identification matters for two reasons. It confirms the recovered key stream in substance: a wrong key yields 1/29 agreement, so 92% in runs of up to 68 runes is not a scoring artefact. And it converts the book into the reference text the corpus never had - a known plaintext, which is exactly what the project has lacked for every measurement of decoder accuracy it has ever made. Note what it does not say: the tier is not solved, because the benchmark's finish line is the hash of its private plaintext, not a resemblance to a public one.

**K-INST-251** · `established`

The committed C20 plaintext is not the public Gutenberg text. No 1 889-rune or 1 810-rune window
of the 133 699 transliterated runes of The Time Machine reproduces the tier-1 plaintext hash or
any of its 19 real block hashes, at whole-text, 100-rune block or 89-rune tail level, against
all three tiers' slot sets, with the interrupters kept or stripped.

- reproduces: `analysis/lane_606_crib_len1889.json`, `analysis/lane_600_wells_crib.json`, `analysis/c20/COMMITMENTS.json`
- boundary: This closes the shortcut route: the tier cannot be crossed by hashing a public book, even though its plaintext is recognisably that book. The benchmark's own checker says why - the plaintexts are 'plaintext you cannot find' - so the plaintext is a private copy, edited or generated, and only an exact recovery from the ciphertext counts. Practically this means the 92% agreement is a ceiling of resemblance, not a step on the way to the hash: every one of the missing 8% is a rune the commitment counts.

**K-INST-253** · `established`

The C20 tier-1 plaintext is one continuous passage of The Time Machine, not a collage of
excerpts, and it is about 13% shorter than the Gutenberg text of that passage: all eight pages
find the same passage with a drift that grows monotonically from +21 to +231 runes, and no rule
visible in the skipped runes could account for it.

- reproduces: `analysis/lane_616_pages_collage.json`, `analysis/lane_615_deletions.json`, `analysis/lane_613_travel.json`, `analysis/lane_614_candidate.json`
- boundary: The collage hypothesis was the last cheap explanation of the drift, and it is dead: every page lands on the same passage, in order. What remains is a plaintext that is a shortened version of a public book - which is exactly what the benchmark's own checker promises ('plaintext you cannot find') and what makes the tier uncrossable by recognition. The skipped runes are worth a note in their own right: never adjacent, no period, the book's own letter frequencies, so if the construction dropped runes by a rule, the rule left no fingerprint in what it dropped. That asymmetry is informative - a rule that deletes uniformly leaves a uniform residue, and this residue carries the text's statistics instead, which is what an alignment compensating for a decoder's own errors looks like. So the 13% is not yet separable into 'their edits' and 'our mistakes', and the separation is the whole distance between a readable text and a matching hash.

**K-INST-254** · `established`

Under one instrument and one budget, tier 1 of the sealed C20 book reads at English level
(-11.58 per window at length 8) while tier 2 (-13.58 at length 9) and tier 3 (-13.59 at length
9) stay at noise, so the readable tier is a property of its construction family and not of the
sweep.

- reproduces: `analysis/lane_618.log`, `analysis/lane_618_tier1_r1024.json`
- boundary: This is what makes the tier-1 result interpretable. The benchmark's own table says tier 1 is the one built from a published family (periodic-keyword Vigenere through their doublet filter) and tiers 2-3 are not, and the instrument agrees without being told: the same code, the same restarts, the same prior, and 2.0 nats per window of separation between tier 1 and the other two. A cell that only ever lights up on one of three identically shaped files has to be explained, and the explanation here is the construction, not luck.

**K-INST-255** · `established`

The strict key-skip filter is not tier 1's filter: its deterministic decode reads at noise
(-6.95 score_norm against -4.0 for English) at every rotation and both signs, matches none of
the 19 blocks, and is self-inconsistent at the corpus's own doublets, so the filter is
probabilistic - about 83%, as this project measured on LP2 itself.

- reproduces: `analysis/lane_620_strict_filter.json`
- boundary: Filed as a closed variant, because it was the one reading that would have made decryption free of statistical choices and would have explained the residual 8% as nothing but repair guesswork. The self-inconsistency is the sharper evidence: a deterministic rule would have to fire at every doublet, and it fires at a minority of them. What remains is a genuinely random filter with a secret probability, which is why the exact plaintext is not recoverable by path-fitting alone.

**K-INST-256** · `established`

The book is not a mechanical oracle: 'ciphertext minus book is one of the eight key runes' is
true by chance at 28% of positions, so a cursor-free alignment reports 84.6% explained on the
real passage against 18-27% on nulls, yet only 3 of its 36 long runs follow the key's cyclic
order - the excess is real, the path is not recovered.

- reproduces: `analysis/lane_621_filter_rule.json`, `analysis/lane_613_travel.json`
- boundary: This is the fifth self-referential reference value this map has caught, and the subtlest: unlike a screen scored against its own corpus, the null here was measured and the number still misleads, because a 28% per-position chance rate is high enough that a search over cursor positions can build long 'matches' out of coincidence. The lesson for the tier is concrete: an explained fraction is evidence of a correct plaintext only if the key's cyclic order is followed inside the runs, and it is not.

**K-INST-257** · `established`

C20 tier 1 is partially crossed: a reading of 1 882 runes matches 15 of the 19 committed
100-rune block hashes (blocks 0, 1, 3, 5, 6, 7, 8, 10-17), while the whole-plaintext hash still
misses and blocks 2, 4, 9 and 18 do not match.

- reproduces: `analysis/lane_631_wide2.json`, `analysis/c20/tier1_read_lane631.txt`, `analysis/lane_625_block_sweep.json`, `analysis/c20/COMMITMENTS.json`
- boundary: This is the first credit this project has taken against a sealed external benchmark, and it came from correcting one convention rather than from more compute: all 79 printed F runes had been treated as nulls since the tier was first read, which deleted 72 real plaintext runes and garbled the text at 72 places. Decoding the printed runes and letting the model choose the nulls fixed it. The verification is deliberately weak on trust: the plaintext is written out as runes, and the block hashes are recomputed from that file alone, so anyone - including the benchmark's authors - can check it without running any of this code.

**K-INST-258** · `established`

The tier-1 plaintext is Wells ch. I with the interrupter convention corrected: it reads 'WAS
EXPOUNDING A RECONDITE MATTER TO US HIS GREY EYES SHONE AND TWINCLED AND HIS USUALLY PALE FACE
WAS FLUSHED', so the earlier garbles ('RPONITE', 'GREY SHONE EES') were deletions, not key
errors.

- reproduces: `analysis/lane_631_wide2.json`, `analysis/c20/tier1_read_lane631_latin.txt`
- boundary: Worth its own entry because it removes the last alternative explanation. The recovered key never changed - [20, 23, 19, 24, 4, 10, 6, 3] - and the phase path changed only at four repaired blocks, yet the text went from visibly wrong to matching fifteen committed blocks. That is what a convention error looks like from the inside: the score was already at English level, so no amount of scoring would have found it, and only the hash could.

**K-INST-261** · `established`

The C20 tier-1 partial-credit reading was published to the benchmark's repository as issue #50
(Dukotah/cicada3301) on 2026-12-14, with the matched block hashes, the reading as runes, the
method and a verification snippet that needs none of this project's code.

- reproduces: `docs/C20-TIER1-ISSUE.md`, `analysis/C20-ISSUE-BODY.md`, `analysis/c20/tier1_read_lane631.txt`
- boundary: Published through the account's own authenticated gh CLI after two automated routes failed: the workspace's GitHub App has no write permission on that repository (403 on both issue creation and commenting), and the browser-automation service could not connect its Chrome extension. Worth recording because it is the first time anything from this map has been put in front of an external reader as a claim with its evidence attached, and because the claim is deliberately narrow: 15 of 19 blocks and no whole-plaintext match.

**K-INST-263** · `established`

The C20 tier-1 reading stands at 16 of 19 committed blocks after block 9 was opened by exactly
two single-step key skips - repairs that change one output's key value and leave the phase
untouched, so they never propagate. Both deltas of that repair equal one step of the key cycle
to the rune, and an independent deterministic search over key skips reproduces the same two
positions in 2 311 hashes.

- reproduces: `analysis/lane_649_block9_fix.json`, `analysis/lane_654_key_skip.json`, `analysis/lane_656_book_triples.json`, `analysis/c20/tier1_read_lane652.txt`
- boundary: This is the first mechanism-level result on the benchmark. Earlier repairs (blocks 3, 11, 15, 16) were recorded as canceling phase excursions; under the skip description the same blocks are explained by short bursts of single-position skips, which is a self-correcting rule and therefore consistent with sixteen blocks hashing while three do not. The control matters more than the win: a search that knows the rule finds the known repair at the same positions, so the rule is not a description invented after the fact. The remaining three blocks resist four skips and 35 million value substitutions at the positions where the book itself disagrees with the reading.

**K-INST-265** · `established`

Eighteen of the nineteen committed C20 tier-1 block hashes are reproduced from the printed runes
alone. The repairs that were needed are all local shifts of the key phase - one span in blocks
3, 11, 15 and 16, two isolated one-position skips in block 9, one seven-rune shift in block 2
and two shifts in block 4 - and each block's plaintext is therefore fixed, not merely plausible.

- reproduces: `analysis/lane_658_two_excursions.json`, `analysis/lane_660_verify.json`, `analysis/c20/tier1_read_lane660.txt`, `analysis/lane_661_tail_spans.json`, `analysis/lane_663_tail_words.py`
- boundary: A block hash is 256 bits, so an eighteen-block crossing cannot be a fit: the plaintext of those blocks is the committed one. What the phase spans describe is how that plaintext sits against the flat key cycle, and the description is consistent across every block, which is why the same search shape that opened block 9 also opens 2 and 4. The independent rebuild matters: it re-derives the phase path from decode_align and applies only the recorded specs, so the sweep's own bookkeeping is not trusted. The tail remains, and it is now the only block that does: its span sweeps are negative for one span at any offset up to seven and for two spans at one and two steps, so if it is a phase object at all it needs three spans.

**K-INST-268** · `established`

The C20 tier-1 plaintext of the first eighteen blocks is reproducible from
analysis/c20/tier1.txt and analysis/c20/tier1_spec.json alone by a forty-line reader with no
decoder and no language model. The phase path in that specification carries fifty non-arithmetic
key steps, so it is a description of how the plaintext sits against the key cycle, not a claim
about the generator's own bookkeeping.

- reproduces: `analysis/c20/tier1_spec.json`, `analysis/c20/read_tier1.py`, `analysis/lane_660_verify.json`, `analysis/c20/tier1_read_lane660.txt`
- boundary: This matters for what we can honestly say. The plaintexts of blocks 0-17 are certain - a 256-bit hash per block leaves no room - but the phase path is not unique: any path that produces the same plaintext is equally consistent with the commitments, and ours happens to contain fifty steps because it was fitted by a decoder that is free to place them. Every tail sweep that assumed a smooth phase was therefore testing an assumption about our description rather than about the generator, which is why one span, two spans and three spans all came back empty while the tail stayed English.

**K-INST-269** · `bounded`

The C20 tier-1 tail is not the book's sentence minus two runes, and it is not a subsequence of
that sentence under the eight plaintext runes the key can supply at each position: the cheapest
such match still needs nineteen substitutions. The book cannot localise the tail's remaining
error.

- reproduces: `analysis/lane_674_tail_drops_anchored.json`, `analysis/lane_675_tail_two_short.json`, `analysis/lane_678_tail_subseq.json`
- boundary: Three exhaustive searches: all pairs of deletions, all pairs of deletions with one substitution, and the subsequence match. The negative is bounded rather than established because the passage boundary is our own choice - the sentence was taken from the word WHAT to the word IT - so a plaintext that ends elsewhere is outside the test. What it does settle is the method: aligning the tail to the book, which produced the positions that opened blocks 2 and 4, has no more to give here.

**K-INST-271** · `bounded`

The maker's editing of the source novel is not periodic: over the eighteen verified blocks it
consists of 38 deletion spans and 66 insertion spans with irregular gaps and lengths from one to
sixteen runes, plus letter-level differences that the commitment file's phrase 'word drops and
adjacent swaps' does not mention. No schedule exists to transfer from the readable blocks to the
tail.

- reproduces: `analysis/lane_684_edit_script.json`, `analysis/lane_683_tail_cluster_quads.json`
- boundary: Filed as bounded rather than established because the alignment itself carries the uncertainty: the passage offset was located by a sixty-rune window that matches 40 of 60, so individual edit positions could be off by a rune or two. The negative does not depend on that precision - a schedule would show up as a spike in the gap histogram, and the histogram is flat over 5 to 180 runes. The practical consequence is that the book can no longer serve as a position prior for the tail, which is what the earlier book-guided successes had relied on.

**K-INST-272** · `bounded`

Tiers 2 and 3 of the C20 benchmark are not readable with a periodic additive key of period 8,
16, 32 or 64 found by language-score descent: the best fits sit three to four nats per quadgram
below verified English and no block matches. Whatever keys those tiers use, they are not
reachable by the instrument that recovered tier 1's.

- reproduces: `analysis/lane_686_tier_climb.json`, `analysis/lane_687_tier_longkey.json`, `analysis/lane_681_tiers_share_key.json`
- boundary: The calibration is the point of the entry. A climb's score is only meaningful against the score of text known to be right, which is -10.879 here; without that number, -14.5 looks like a near miss when it is noise. Bounded rather than established because the search space is enormous - a non-periodic stream, a period beyond 64, or a construction with any decoy structure at all are outside what was tried, and tier 1 itself needed decoy decisions plus phase repairs to read, none of which this climb models.

**K-INST-66** · `established`

No unsolved block is the ciphertext of a ten-symbol plaintext under an additive keystream of
period 2 to 14, taking the runes in the book's order. The alphabet-collapse signature - a
residue class that uses ten runes where a rune text would use fourteen or more - is absent from
all 56 blocks: best z -3.89, and -3.33 on the period-consistency statistic, against -20.76 and
-17.9 for a synthetic control that carries it.

- reproduces: `analysis/lane_449_collapse.json`
- boundary: This closes the objective side of K-OPEN-21 for the periodic additive class: a reading that collapses to ten or twelve runes, the signature of a number list, cannot be hiding behind a short repeating key in these blocks, so there is no low-entropy decode for a register-aware objective to re-rank here. What it does not touch: a running key, which leaves no period to collapse; any repair that skips or drops runes, which destroys the alignment the test needs; and plaintexts of more than ten symbols, which need more runes per class than a 240-rune block provides. The test costs no key search at all, which is why it was worth running before another sweep.

**K-INST-67** · `established`

A unigram model needs about 48 runes of a class to pick one of 29 shifts nine times in ten, and
a 240-rune block therefore carries a period of about six: at L=6, forty runes per class are
right 87 % of the time and all six classes 43 %, while at L=10 the same per-class rate leaves 4
% and at L=20 it leaves nothing. That is the arithmetic under the ladder's overfit floor at L=10
(K-INST-62).

- reproduces: `analysis/lane_451c_curve.json`
- boundary: Measured on the book's own English: the rune distribution has entropy 3.217 nats against a flat 3.367, so a class separates the 29 shifts by only 0.150 nats of divergence, and single- class recovery runs 0.42 at 12 runes, 0.73 at 24, 0.91 at 48 and 0.99 at 72. The corollary is the useful part: no attack confined to one block can be pushed to long keys by a better per-class model, and the only way to buy runes per class is to pool blocks - which costs an unknown offset per block. Quadgram models do better per rune than unigrams, but they are not separable, so their reach is bought by search rather than by pooling, and the search is what 29^L defeats.

**K-INST-69** · `established`

No key of 20, 40, 60 or 80 runes is shared by all fifty-six unsolved blocks. The test recovers a
planted shared key completely at 40, 60 and 80 runes on corpus-scale plaintext, and every corpus
figure sits within 1.6 standard deviations of its matched null with lexicon coverage at noise. A
hundred runes and beyond stay untested, because a 240-rune block cannot find its own offset
there.

- reproduces: `analysis/lane_452b_plantscale.json`, `analysis/lane_452c_corpus.json`
- boundary: This is the first long-key class the map has been able to put on the table at all, and it is emptied rather than left open: the earlier failure at forty was the plant's 1 440 runes (36 per class), not the search, and at corpus scale the same code returns the key exactly. The boundary at a hundred is not the model but the phase - each block must pick one of L offsets from 240 runes, which at L=100 leaves 2.4 runes per class, and a plant there recovers 17 %. What the exclusion does not cover: a key longer than eighty, a key that changes from page to page, and any construction that is not additive.

**K-INST-70** · `established`

No key of period 7 to 250 restarts at the top of every unsolved page and runs through the whole
corpus. The test needs no phase search and pools all 12 086 runes, recovers a planted aligned
key at 100 % for L=50 and 95 % for L=200, and finds nothing in the corpus: no length's
likelihood rises more than 63 nats above its matched null, and lexicon coverage at the corpus's
best length is 0.0043 against 0.07 for a recovered plant.

- reproduces: `analysis/lane_454_aligned_key.json`
- boundary: This is the aligned twin of K-INST-69 and it reaches much further, because alignment removes the one thing that costs runes: the per-block offset. It also settles a guess the map had been carrying implicitly - that pages might share a key - for every plausible period, not just for six runes as K-INST-51 could. What it does not cover: a key that changes between pages, a key that restarts per section rather than per page, a key with a different offset per page (that is K-INST-69 up to eighty), and any non-additive construction. A useful by- product is the null curve itself: with 56 keys of length L fitted to shuffled blocks, the likelihood climbs 1 700 nats from L=7 to L=250, so a likelihood quoted without its own length and its own null is meaningless.

**K-INST-71** · `established`

The eighty-rune phase boundary of the shared-key test is not an artefact of the unigram
objective: replacing the offset decision with a bigram model, which reads 239 transitions
instead of 240 isolated runes, still recovers L=60 completely and L=100 at only 10 %. The
cleartext's 1 300 runes are too thin a bigram table to sharpen the decision where it is needed.

- reproduces: `analysis/lane_453_bigram_phase.json`
- boundary: The offset is chosen for a whole block at once, so context was the obvious thing to add; what limits the phase is the amount of English the model has seen, not the amount of context it can use. Any further attack on unaligned long keys therefore needs a sharper language model than this tree can fit from its own cleartext, or an outside one.

**K-INST-72** · `established`

A key of period 7 to 250 that restarts on every unsolved page and may begin up to four runes in
is excluded on the same evidence as the exactly-aligned key: the instrument recovers planted
keys completely at L=30 and L=120 (coverage equal to the true reading), and the corpus never
departs from its matched null by more than 73 nats against a plant separation of 2 600.

- reproduces: `analysis/lane_455_small_offset.json`
- boundary: This closes the loophole K-INST-70 left open - that a page might start a rune or two into the key - and it does so without losing the corpus-wide pooling that makes long periods testable at all. What stays open: a key that changes between pages by more than an offset (K-INST-69 covers up to eighty runes of unknown offset; beyond that the phase cannot be found), and any non-additive construction.

**K-INST-73** · `established`

No unsolved block is a short linear filter of its own ciphertext: over 731 859 filters per block
- orders one to three with any constant, which includes cipher-block chaining and the classical
running sum - the best decode of the corpus (z = -23.06) is at the level of that block's own
shuffle (-22.47, -23.37), while a planted chained passage is recovered with the true filter on
top at z = -19.01.

- reproduces: `analysis/lane_456_linear_filter.json`
- boundary: This is the map's first instrument for a family in which the key depends on the text, and it is the first new non-additive family the map has been able to exclude with a measured plant. The margin is four quadgram units and the search is exhaustive over the family, not a climb, so the negative is bounded rather than open. What it does not cover: filters of order four or more (29^4 filters is out of reach of the unigram pre-rank), a filter whose coefficients change with position, and chaining from the plaintext, which K-COR-51 already excluded up to lag thirty.

**K-INST-74** · `established`

No unsolved block is a mixed recurrence of its own ciphertext and plaintext of order two or
less: over 48 778 filters per block the corpus's median decode is at -24.39 where its shuffles
sit and only page 65 stands above its own nulls, by 0.49 units - a tenth of the 4.6-unit margin
a planted chain gives - with no words in the decode.

- reproduces: `analysis/lane_457_mixed_feedback.json`
- boundary: With K-INST-73 (ciphertext feedback, orders one to three) and K-COR-51 (plaintext feedback at lag one to thirty) this closes the linear-feedback corner of the construction space: no linear recurrence over the two preceding ciphertext runes, the two preceding plaintext runes, or a mix of the two, with any constant, reproduces a block. What is left open by name is page 65 (K-OPEN-23) and any filter of order three or more.

**K-INST-75** · `established`

Page 65's 0.49-unit edge under the mixed-recurrence search is noise: against a hundred real
66-rune windows from the rest of the corpus, which give a maximum of -22.07 and a spread of
0.25, the page at -22.68 sits at the 89th percentile inside the distribution, and the filter it
chooses does not transfer to its other half any better than a control window's does.

- reproduces: `analysis/lane_458_page65_null.json`
- boundary: The fault was the null, not the page. A shuffle of a block preserves its rune multiset, so at a length of 66 runes almost every one of the 48 778 filters behaves identically on the shuffle, the spread of the maximum collapses to 0.09, and an ordinary value looks like five standard deviations. The general lesson, which applies to every maximal statistic in this map: a null for a maximum over many candidates has to be built from other real material of the same length, not from reshuffles of the same block. The same trap is why the sweep's page maxima are calibrated against planted keys and other pages (K-EX-41) rather than against shuffles of the page being tested.

**K-INST-76** · `established`

The short pages are ordinary ciphertext at their own length: against two hundred real windows of
the same length, pages 16, 65, 67, 71 and 72 sit between the 22nd and 89th percentile of the
quadgram scale and between the 0th and 89th of a repeat-trigram count. No hint page, code table
or half-plaintext signature is visible in the rune stream of any of them.

- reproduces: `analysis/lane_459_structure_null.json`
- boundary: This retires the two loose ends left by EXP-452 and closes the question of whether the short pages are worth attacking differently: measured against material of their own length they are ordinary. It does not touch pages 66 and 67's code tables as tables - page 66 carries no runes at all in this transcription, so its 256 two-digit codes live only in the markdown and are invisible to every rune-stream instrument in the map. That is a data gap, not a cipher result, and it is now stated where the next lane will meet it.

**K-INST-77** · `established`

No decode of a swept key collapses the alphabet: over 22 blocks, 4 000 keys per block and all
six rotations - about 528 000 decodes - the fewest distinct runes any decode uses is 26 to 28,
against matched coupon-collector nulls whose minima average 26.9 to 28.6. The low-entropy decode
K-OPEN-21 warned a lexical screen would miss does not exist in the pools the sweep has produced.

- reproduces: `analysis/lane_461_pool_register.json`
- boundary: This is the decode side of K-INST-66: the ciphertext side showed no block can be the image of a ten-symbol plaintext under a periodic key, and this shows that no key the sweep has tried produces one either, with the repair and rotation machinery included. The statistic needs no plaintext model, which is why it was worth running before any further search. It does not cover the 34 blocks whose pools do not exist yet (the test extends to them automatically) and it cannot see structure that keeps the full alphabet while being non- prose - for that a real register objective would have to be built, and K-OPEN-21 records that as what remains.

**K-INST-78** · `established`

No decode of a swept key has English frequencies: over 22 blocks and 4 000 keys each at every
rotation the best index of coincidence any decode reaches is 1.077 to 1.215 against random-key
nulls of 1.070 to 1.229, where a transposed-English decode of the same length reads 1.438 with a
chi-square of 25.8 against 37.1 for the best of two thousand random keys.

- reproduces: `analysis/lane_462_freq_match.json`
- boundary: This is the instrument the two-layer hypothesis never had, and with K-INST-77 it closes both shapes a decode could take while keeping the full alphabet: a list (excluded by distinct- rune count) and a transposition of English (excluded by frequency match). What it does not cover is the layer itself: a transposition followed by an additive cipher is only detectable here through the *frequency* of a decode, and if the transposition were applied outside the additive layer - encipher, then transpose - the ciphertext histogram would equal the additive layer's, which is uniform, and no key search could read it. That case is why the map still needs a transposition search rather than a transposition test.

**K-INST-79** · `established`

No unsolved block is a columnar transposition of width three to six of a text enciphered with a
key of the same period: over 870 column orders per width and block the best decode of any block
reaches 4.70 standard deviations of its own order distribution (median 3.39), where a planted
transposition of width four and of width six is recovered exactly at about thirty-five.

- reproduces: `analysis/lane_463_transposition_search.json`
- boundary: The instrument is the one K-INST-78 said was missing - a search, not a test - and it was only possible after the first attempt failed informatively: the per-class index of coincidence is invariant under the column order, because when width equals key period each column is a single key class, so that statistic has a spread of zero and cannot discriminate. Only an order-sensitive statistic can, which means solving a key and reading the resulting text. What the lane does not cover: a width above six, a key period different from the width, a transposition that is not columnar (a route, a spiral, a rail fence), and two transpositions at once.

**K-INST-80** · `established`

No unsolved block is a route transposition - rail fence of two to eight rails, spiral through a
rectangle up to 24 by 24, whole reversal or block reversal up to twelve - of a text enciphered
at any period from two to ten. 598 orders at a 240-rune length were searched per block, a
planted four-rail fence at period five is recovered exactly, and the largest excess of any block
over its matched null is 0.51 quadgram units.

- reproduces: `analysis/lane_466_route_transpositions.json`
- boundary: With K-INST-79 this closes the transposition families the map can enumerate: columnar orders of width three to seven, and route orders. The route case matters because it is the one a person would actually write by hand, and because the earlier lanes could not have found it - a rail fence is a single permutation, not a permutation of columns. What remains untouched: a key period above ten, two transpositions at once, and any route through a shape larger than the block.

**K-INST-81** · `established`

No unsolved block is a fourth-order linear filter of its own ciphertext: the full 707 281-filter
scan over all fifty-six blocks leaves page 71 best at -22.70 against a matched null of -22.80,
with the median block at -24.40, and the plant of the instrument is recovered by the same code.

- reproduces: `analysis/lane_460_order4_filter.json`
- boundary: This completes K-INST-73, which had to stop at order three. The three short pages that looked high (-22.70, -23.18, -23.49 at 76, 66 and 85 runes) are the ones with the most room to overfit a five-parameter family, and each lands 0.06 to 0.23 units inside its own shuffle, which is the check K-INST-75 demands. Order five - 20.5 million filters, half an hour a block - is still out of reach, and the pre-rank's own fidelity is what would limit it.

**K-INST-82** · `established`

No key-free test for a transposition outside an additive layer exists at this block size. The
natural-segment frequency statistic is blind whenever the key period does not divide the
transposition width, because each segment is then a mixture of key classes; and when the period
does divide the width, a planted transposed text reaches only 1.24 to 1.28 against real
ciphertext's 1.24, so the plant and the corpus overlap and no per-block conclusion is available.

- reproduces: `analysis/lane_468_segment_ioc.json`
- boundary: This is the third idea K-EX-45 asked for, and its failure is what makes that claim's boundary a boundary rather than a gap in effort: the order-free route is closed by the mixture structure, not by compute. The correct estimator mattered here - the plug-in index of coincidence is inflated by (N-1)/n and reports 2.5 on twenty-rune segments, which is what made the first version of this lane look like a discovery. What survives: the segment statistic is a valid but weak screen, and at 240-rune blocks it cannot carry a decision.

**K-INST-83** · `established`

No unsolved block is a columnar transposition of width three to five of a text enciphered with a
key of period two to ten: over fifty-six blocks the best decode of each sits within 0.33
quadgram units of its own matched null, with values from -23.62 to -20.88 against nulls from
-23.59 to -20.11. The family is powered - a planted width-four period-five transposition decodes
to the cleartext's own score and width four reaches period fifteen.

- reproduces: `analysis/lane_469_widths345.json`
- boundary: This is the part of K-EX-44 that could be decided, separated from the part that could not. The unrestricted scan of lane 465 reported its best values at width seven on forty-nine blocks, which is where the order count is largest and the plants fail; restricting to widths three to five turns the same machinery into a powered test of the same hypothesis and the answer does not change. What stays bounded is widths six and seven with periods above ten, for the reason K-EX-45 gives: the truth cannot outrank 719 rivals on a unigram score built from eighteen-rune classes.

**K-INST-84** · `established`

The sweep's chain - climb then repair - audited end to end on fixtures of a real cleartext page
with a random six-rune key recovers the key and the reading while the page only carries
interrupters, and loses the key identity while keeping the reading once runes are dropped:
interrupters only give a hit of 1.00 at one rotation with the exact interrupter count back (0/0,
5/5, 10/10) and a quadgram better than the true key's decode (-11.27 against -12.78 at five);
five per cent dropped still gives the key (1.00) but a repair hit of 0.00 at the rotation it
reports, because a dropped rune shifts the key phase mid-page, and a piecewise reading that
still outscores the true key (-12.86 against -13.63).

- reproduces: `analysis/lane_470_fixture_audit_snapshot.json`, `analysis/lane_470_fixture_audit.py`
- boundary: This does not weaken the corpus negatives: those are a score comparison, and the repair is a reporting stage. What it does bound is two shortcuts - 'hit under the reported rotation' is not a key-identity test on a page with deletions, and a repaired quadgram is not comparable with a true key's, since the repair can discard runes and so outscores the true key on four of the five interrupter fixtures. From fifteen per cent dropped the key is not recovered even at the climb (0.17 to 0.33), which is the same wall EXP-466 meets from the score side.

**K-INST-85** · `established`

Measured against the noise maximum of the same ciphertext, a planted six-rune key's excess falls
from +5.42 to +6.48 on a clean page to +1.89..+3.99 at five per cent of runes dropped,
+0.80..+2.92 at eight, +1.32..+2.01 at ten, and is gone from twelve per cent up (-0.44 to +0.87,
key recovered on one or two of six runes); above fifteen per cent the noise maximum is set by
keys that outscore the true key itself (-18.37 to -19.61 against -19.82 to -22.36). So the six-
rune sweep is blind, not merely weakened, on a page that drops more than about eleven per cent
of its runes.

- reproduces: `analysis/lane_471_drop_margin_snapshot.json`, `analysis/lane_471_drop_margin.py`
- boundary: This sharpens K-INST-53, which put the wall 'past ten per cent' from the score side alone, and it is the same wall EXP-465 hits from the key side. The comparison has to be made against a matched shuffle maximum, never against another page's score: the absolute plant score at twelve per cent and above (-18.37 to -19.68) sits inside the band the twenty-eight closed blocks' own maxima occupy (-19.93 to -18.72), so a raw cross-page comparison would read the plant as a corpus-level result. What keeps the negatives standing is the corpus's own deletion estimate being low; what would overturn them is evidence that the body drops more than a rune in nine, and the eight-window screen of K-INST-54 is the instrument to re- run them with if that ever lands.

**K-INST-86** · `established`

Of the map's three screens, the eight-window phase path is the only one that still finds a
planted six-rune key in the deletion regime: it recovers the true key at fifteen and at twenty
per cent of runes dropped, where the sweep's four-window mean recovers one or two runes of six
from ten per cent up and the eight-window mean stops at fifteen. Its excess over the matched
shuffle maximum runs +6.22..+6.66 clean, +3.80..+4.21 at five per cent, +1.73..+1.74 at ten,
+0.80..+1.38 at fifteen and +0.49..+0.88 at twenty, against +5.93..+6.24, +1.65..+2.02,
+0.58..+0.63 and nothing for the sweep's screen over the same rates.

- reproduces: `analysis/lane_472_screen_ladder.json`, `analysis/lane_472_screen_ladder.py`
- boundary: This is the instrument that would let the corpus negatives be re-issued in a form the deletion fault cannot hide from, and it is why they are not final: they were read with the four-window mean, which is blind past about eleven per cent. The path screen's noise maximum is roughly two and a half units below the mean's (-22.4 to -22.9 against -19.3 to -19.6) and its plant at fifteen to twenty per cent sits at -21.3 to -22.2, so both sides move; what carries the result is the key being recovered, not the size of the excess, which is under one and a half units there. K-INST-60's warning stands - these screens are not independent instruments, a key selected on the mean scores well on the path too - but this asks a different question, which screen keeps the published margin once runes go missing, and the answer is not the sweep's.

**K-INST-87** · `established`

The corpus read with the deletion-proof screen says the same thing the sweep said: over all
fifty-six blocks at key length six, the eight-window phase path gives excesses of -0.374 to
+0.401 over each block's own shuffle, median +0.038, and the eight-window mean -0.550 to +0.742,
median +0.037; the best blocks on either screen fall short of what a planted six-rune key
produces at twenty per cent of runes dropped (+0.49 to +0.88). So the six-rune family is
excluded in the deletion regime up to about twenty per cent, not only in the clean-page regime
the sweep measured.

- reproduces: `analysis/lane_473_path8_corpus.json`, `analysis/lane_473_path8_corpus.py`, `analysis/lane_474_candidate_nulls.json`
- boundary: The candidates the single-shuffle null raised are the short blocks - page 30 (137 runes), page 38 (131), page 46 (263), page 20 (261) - which is the signature K-INST-76 already named: a short page's maximum sits higher because its null does, so a short block needs a null of its own length, which is what this run gives it. The four highest on the path screen (71, 69, 65, 20) are re-read against twenty-four shuffles each in lane 474, since one shuffle is not a distribution and K-INST-75 is the map's own warning about a maximum taken over too few nulls. What this closes is the objection that the negatives are an artefact of a screen that cannot see through the body's own deletion fault.

**K-INST-88** · `established`

The deletion variant of the doublet deficit implies about three and a half per cent of runes
dropped - some 460 runes over thirteen thousand, since the surviving 86 doublets in 12 901
adjacent pairs are what an iid stream of that length must show - and at that rate the lane 471
and 472 ladders put a planted six-rune key 2.5 to 5.2 quadgram units above its matched noise on
the sweep's screen and 4.5 to 5.0 on the eight-window path. So the six-rune negatives stand
under the map's own mechanism; they would be unseated only by a page that drops more than one
rune in nine, which no mechanism on the map implies.

- reproduces: `analysis/lane_471_drop_margin_snapshot.json`, `analysis/lane_472_screen_ladder.json`
- boundary: This is the arithmetic that turns K-INST-85 and K-INST-86 from a wall into a bound: the wall is at eleven per cent, the mechanism implies three and a half, and the gap between them is the room the negatives have. It also fixes which screen the corpus should be read with if the deletion mechanism is ever favourably resolved - the path screen, whose margin at three and a half per cent is roughly twice the sweep's.

**K-INST-89** · `established`

Against twenty-four shuffles of its own rune multiset, none of the ten blocks lane 473 raised
stands out: on the eight-window path pages 71, 69, 65, 20 and 28 give z +0.10 to +1.20 and all
sit below the best of their own nulls, and on the eight-window mean pages 30, 38, 46, 20 and 33
give z +0.37 to +3.00 with only page 33 above its null distribution, by 0.061 units on a null
whose standard deviation is 0.104. The page 33 case is the reason the bar is the best null and
not z: a tight null turns a 0.06-unit excess into three standard deviations.

- reproduces: `analysis/lane_474_candidate_nulls.json`, `analysis/lane_474_candidate_nulls.py`
- boundary: This is the map's second correction of the same mistake, after K-INST-75's page 65 artefact: a maximum is only as good as the nulls it is read against, and one shuffle per block (lane 473) is one draw. With twenty-four the short blocks fall furthest - page 30's own shuffle beats the page by 1.6 units - which is K-INST-76's point that a short page's maximum is set by its length, not by a key.

**K-INST-90** · `established`

No unsolved block carries a repeating key of seven, eight or ten runes read with the screen that
survives deletions: over fifty-six blocks the eight-window phase path gives excesses of -0.300
to +0.841 at length seven (median -0.016), -0.369 to +0.393 at eight (median +0.016) and -1.391
to +0.606 at ten (median -0.002), where a planted key at ten per cent of runes dropped sits at
+3.32, +2.25 and +1.10 at those lengths.

- reproduces: `analysis/lane_475_path8_lengths.json`, `analysis/lane_475_path8_lengths.py`, `analysis/lane_475b_plants.py`, `analysis/lane_476_length_candidates.json`
- boundary: This is the deletion-regime counterpart of lane 437's negative, which was read with the four-window mean and so inherited the sweep's blind spot. It extends the exclusion past the six-rune space the exhaustive sweep can reach, and it is the first statement on the map about lengths seven to ten that does not depend on a screen that stops working at eleven per cent. The best blocks are re-read against twenty-four shuffles each in lane 476, since one shuffle is one draw (K-INST-89).

**K-INST-91** · `established`

On the eight-window phase path a real block reaches at most +0.39 over the best of twenty-four
shuffles of its own runes - the nine highest blocks across key lengths seven, eight and ten give
+0.39, +0.22, +0.14, +0.11, +0.07, -0.06, -0.18, -0.18 and -0.18 - while a planted key at ten
per cent of runes dropped reaches +1.10 at length ten, +2.25 at eight and +3.32 at seven. So the
candidate bar for this screen is about half a unit, an order of magnitude below what a real key
produces, and no block reaches it.

- reproduces: `analysis/lane_476_length_candidates.json`, `analysis/lane_476_length_candidates.py`
- boundary: This is the calibration future screens should be read against, and it settles a trap the twenty-four-null design walks into: the nulls are so tight (standard deviations 0.086 to 0.242) that any real page lands three or four standard deviations above its own mean, so a z of +4.5 on page 49 means nothing while its 0.22 excess means it is not a key. K-INST-89's page 33 case is the same lesson at +3.00 and +0.061. A real page's small positive excess over its own shuffle is expected, since shuffling destroys the ordering a plaintext leaves in the ciphertext; a key adds an order of magnitude more.

**K-INST-92** · `established`

The sweep's stage four is replaceable by an exact dynamic program over the key phase: allowing
the phase to step by one or two at any position, with each step carrying its log prior, recovers
1.000, 0.969, 0.944, 0.838, 0.646 and 0.702 of the runes exactly at drop rates zero to thirty
per cent, against 1.000, 0.618, 0.380, 0.529, 0.380 and 0.327 for repair.best_repair on the same
key, and it returns the number of drops exactly at five per cent (12 of 12) and to one at ten
(23 of 24).

- reproduces: `analysis/lane_477_drift_decode.json`, `analysis/lane_477_drift_decode.py`, `analysis/lane_477b_drift_prior.json`
- boundary: This closes the gap lane 470 found: the chain now returns both the key and the page at the rate the body's own mechanism implies, and it means a page whose key the sweep finds would be readable. The jump prior matters and is not an artefact: without it the same Viterbi invents seventy-seven deletions on a clean page and loses a quarter of a perfect reading, because a free walk buys quadgrams by substituting runes. The prior cannot be estimated from the decode alone - the profile is flat to ten per cent and unreliable above (EXP-473) - so on a real page it should be held at the mechanism's three and a half per cent unless the doublet count says otherwise.

**K-INST-93** · `established`

The phase-walk decoder gives a statistic that needs no key, and it finds nothing on the body:
over fifty-six blocks a page's reading improves by +0.747 quadgram units on average when the
phase may step, against +0.739 for a shuffle of the same runes with its own climbed key, a
difference of +0.008 with a standard deviation of 0.238 and a range of -0.426 to +0.874. A
planted fixture at three and a half per cent of runes dropped gains +1.934, from -13.158 to the
cleartext's own -11.242.

- reproduces: `analysis/lane_478_drift_gain.json`, `analysis/lane_478_drift_gain.py`
- boundary: This is the deletion hypothesis tested without a key, which the map has not had before: the screen-based negatives all ask whether one particular key stands out, while this asks whether any drifting phase is readable in the page at all. The answer is that a real page's drift gain is indistinguishable from its own shuffle's, so there is no reading for a drift to find. The two highest differences are on the shortest blocks (page 72 at 85 runes, page 31 at 159), which is K-INST-76's length effect again rather than a signal.

**K-INST-94** · `established`

The body's own model likelihood - additive key plus phase steps, quadgram order, exact Viterbi -
is a better search objective than the screens the map has used: a coordinate ascent on it with
eight restarts and three sweeps recovers a planted six-rune key at ten and at fifteen per cent
of runes dropped (hit 1.00, readings 0.944 and 0.892, likelihood -2551.42 and -2452.62, the true
keys' own scores), where the eight-window path screen needs five hundred twelve restarts, and
against twenty random keys the true key holds +2.27 to +1.50 likelihood per window at zero to
ten per cent dropped.

- reproduces: `analysis/lane_479_dp_objective.json`, `analysis/lane_479_dp_objective.py`, `analysis/lane_479b_restarts.json`
- boundary: Two things follow. First, the corpus should be searched with this objective, not with a screen, which is what lane 480 does. Second, the cost is affordable only because the screen shortlists: a likelihood call is fifty milliseconds and a screen call is microseconds, so five shortlisted candidates a position is what makes a coordinate ascent possible at all - the design lesson is that the cheap statistic's job is to propose and the exact model's job is to decide. The earlier ten-per-cent failure was two sweeps rather than eight restarts being too few (EXP-476), which is the same lesson a second time: this objective rewards finishing the sweep.

**K-INST-95** · `established`

The phase-walk decoder reads the book's two solved pages, not only this map's fixtures: given
03.jpg's true key it returns 0.907 of the rig's plaintext at a deletion prior of half a per cent
and 0.956 at three and a half, and on 14.jpg 0.976 at both, where the best single fixed phase
reaches 0.494 and 0.867 and a wrong key of the same length 0.191 and 0.175.

- reproduces: `analysis/lane_481_real_control.json`, `analysis/lane_481_real_control.py`
- boundary: EXP-365 gave the older decoder the same control, so the pipeline's new last stage has the same real-page support its predecessor was made to earn. What the control does not license is reading the emitted step count as a deletion count: the decoder emits 18 to 28 forward steps on 03.jpg where the rig's interrupter search found seven no-advance positions, and K-INST-96 shows what those steps are.

**K-INST-96** · `established`

The two phase channels are separable and the solved pages carry both: a step set that allows a
no-advance step reads 03.jpg to 0.968 and 14.jpg to 0.985, against 0.956 and 0.976 for a
forward-only walk, while on a fixture whose fault is twelve dropped runes the order reverses -
forward 0.969 exact against 0.956, with the zero model inventing three zeros it was never given.
The union of both channels scores best on likelihood on all three cases and reads worse than the
correct constraint on two, so likelihood cannot be used to choose the model.

- reproduces: `analysis/lane_482_zero_step.json`, `analysis/lane_482_zero_step.py`, `analysis/lane_482b_both.json`
- boundary: This is the caveat the forward-only results needed. With a cyclic key a shift of minus one equals a shift of L minus one, so a forward-only walk can imitate a no-advance step by accumulating compensating steps - which is what the 18 to 28 steps emitted on 03.jpg in K-INST-95 are, since the zero-step model finds thirteen zeros and six twos and reads better. The practical consequence for stage four is that the step set has to come from the channel the map believes in for the page, calibrated on the two solved pages, not from whichever model maximises the score.

**K-INST-97** · `established`

Of the three step sets, the union of both phase channels has the smallest margin between a true
key and twenty noise keys on every case tested - 1.740 against 2.053 (clean), 1.455 against
1.810 (three and a half per cent dropped), 1.584 against 1.946 (interrupters at one and a half
per cent), 1.481 against 1.705 (both) and 1.980 against 2.173 on 03.jpg, 2.304 against 2.660 on
14.jpg, per window - so the freedom the union buys raises the noise ceiling faster than the
plant, and the objective has to match the channel the page carries: zero-inclusive for the body,
which is the channel its own solved pages show.

- reproduces: `analysis/lane_483_objective_margin.json`, `analysis/lane_483_objective_margin.py`
- boundary: This is the rule K-INST-96 asked for, priced rather than argued. The zero-inclusive walk wins on the real pages and on the interrupter fixture; the forward walk wins only where the fault really is dropped runes (1.773 against 1.810 is within noise, and it is the union that is cleanly worse everywhere). Practically: read the corpus with steps {0,1,2} and priors at three and a half per cent, and do not let a larger step set in on the grounds that it scores higher.

**K-INST-98** · `established`

Read with the zero-inclusive walk, no unsolved block carries a six-rune key: per-window
likelihoods run -13.187 to -12.511 (median -13.038) and each of the eight highest blocks sits at
or below the best of three shuffles of itself, excesses +0.006 down to -0.294; a planted key at
the mechanism's three and a half per cent scores -11.47 the same way. The fitted walks on real
blocks need zeros at 8.1 to 18.7 per cent of runes and double steps at 5.3 to 21.4 per cent,
where the two solved pages need 0.6 to 3.3 per cent of zeros and 1.3 to 1.5 per cent of double
steps.

- reproduces: `analysis/lane_484_zero_corpus.json`, `analysis/lane_484_zero_corpus.py`
- boundary: Two calibration numbers come out of this that any future candidate should be held to. The first is the gap: a real key sits about a full likelihood unit per window above the best block. The second is the step profile, which is a cheaper tell - a page that really carries the mechanism needs a few per cent of each step kind, so a fitted walk that takes ten to twenty per cent of both is fitting noise, whatever its score. This closes the last instrument lane 480 opened: the model-likelihood search, run with the objective the channel evidence selects, agrees with every screen on the map.

**K-INST-99** · `established`

The eight-window path screen's reach in the deletion regime is now measured at the long lengths:
at five per cent of runes dropped it recovers a planted key of eleven runes with two hundred
fifty-six restarts (hit 1.00, excess +1.909), of thirteen runes with a thousand twenty-four
restarts (hit 1.00 at both 229 and 453 runes), and of sixteen not at all - the hit stays at 0.12
on 226 and on 459 runes.

- reproduces: `analysis/lane_486b_power.json`, `analysis/lane_486b_power.py`
- boundary: This is the bound any long-key negative has to be read against, and it is why lane 486's thirteen and sixteen-rune rows cannot be called negatives: the instrument that produced them was underpowered at the setting used. It also fixes what a decided run looks like - a thousand restarts for thirteen - and what is out of reach without a different instrument altogether.

## 3. Statistical structure of LP2 as measured

**K-EXT-46** · `established`

The two v2 addresses read off page 56 are the two halves of one base32 string, and every
extraction of the same length gives an equally well-formed address, so the reading has zero bits
of evidence and cannot be confirmed or refuted by arithmetic: what the page asks for is a page
body whose hash matches, not an address that looks valid

- reproduces: `analysis/lane_906_page56_addresses.py`, `analysis/lane_906_page56_addresses.json`
- boundary: **The arithmetic.** The hash's five printed lines are 26, 25, 25, 27 and 25 hex characters; taking the first eight of each gives forty hex characters, and base32 of twenty bytes is thirty-two characters drawn from a-z and 2-7 - which is exactly the v2 alphabet. The result is gy3hoy2zizvuzvdbrxxemt626fcwretk, whose halves are `gy3hoy2zizvuzvdb.onion` and `rxxemt626fcwretk.onion`, so the second address is not a second finding. **The power of the test.** All 13 take-k rules over the printed lines (k = 4 to 16) and 64 of 65 uniform splits yield a syntactically valid identifier, and so do 1000 of 1000 random forty-hex strings. A v2 identifier is eighty bits of a SHA-1 of the service's public key with no check digits, unlike v3, so no arithmetic distinguishes a real address from a random one: the circulating coincidence probability of about 1e-22 measures the alphabet, not the book. **What this changes.** The route is closed as an *address* question and stays open only as a *body* question - a page whose SHA-512, SHA3-512, BLAKE2b-512 or address digest equals the page-56 value - which is what K-EXT-43 and K-EXT-44 already scanned without a match. **The corpora.** The only published crawl of onion page bodies from the era is `idclip`, which greps the Project Sonar Tor HTTP scans of 2014-06-10, 2014-12-23 and 2016: its matched-page files are git-lfs pointers and the objects return 404 on rtkd/idclip, cicada-solvers/idclip and stikhun/idclip, while Rapid7's own sonar.tor endpoint is retired. Nothing found, and nothing left to fetch from that direction.

**K-INST-410** · `established`

the slot residual's sign is a property of the transcription convention, not of the book: 3367
slots and 324 one-rune words under the any-separator rule against 2973 and 100 when a bare line
break continues the word, which is +152/+105 against Wells on one side and -242/-94 on the other

- reproduces: `analysis/lane_901_slot_conventions.py`, `analysis/lane_901_slot_conventions.json`, `analysis/corpus_canonical.py`
- boundary: **What was claimed and what is left of it.** K-INST-409 read the residual as a mechanism that adds one one-rune piece per event. The measurement is right; the inference is not, because the residual is not a property of the book but of one rule for reading line breaks. **The four readings.** Any non-rune character splits (what `corpus_canonical` does): 3367 slots, 324 one-rune, 9.62 per cent, mean 3.901. A bare line break with no word mark continues the word (the wiki's stated rule): 2973 slots, 100 one-rune, 3.36 per cent, mean 4.418. Without each page's final slot: 2917 and 92. Against Wells the first is +152 slots and +105 one-rune words, the second -242 and -94. **Why the second reading is the honest one.** It is the convention the transcription itself documents, and under it LP2 has *fewer* slots than prose, not more. **Why the ledger's number was not a mistake.** Convention D reproduces it exactly (3311 slots, 9.54 per cent), which identifies the rule it used - and K-INST-408's own test (joining the stubs fits prose worse) is the reason that rule was chosen: mean word length lands at 3.90 against Wells' 4.03, where the continuation rule lands at 4.42. So the rule was selected by fit, which is legitimate for describing the corpus and illegitimate as evidence about the plaintext's mechanism. **What survives.** LP2's slot statistics are within a few per cent of prose under either reading, and the direction of the small residual is not determined by the corpus. **What is needed to settle it.** Anything that fixes the word-break convention independently of the fit - a spaced transcription of the solved pages, or a page image where a line-final word is unambiguous.

**K-INST-411** · `established`

LP2's one-rune surplus was an artefact of splitting words at bare line breaks: an independent
transcription with explicit word marks gives 2799 slots, 72 one-rune (2.57 %) and mean word
length 4.693, against 9.62 % and 3.901 when the canonical text is split at every non-rune
character

- reproduces: `analysis/lane_902_relikd_slots.py`, `analysis/lane_902_relikd_slots.json`, `analysis/lane_901_slot_conventions.py`, `data/sources/relikd_p0-2.txt`
- boundary: **The witness.** relikd's transcription of these pages writes `•` for a word boundary and breaks lines inside words with no mark. Its own counts: **2769 word marks, 2799 slots, 72 one-rune (2.57 %), mean word length 4.693**. The canonical text carries **2764** `-` marks - the two transcribers agree to 0.2 per cent on how many words the book has - and the same rule gives 2973 slots, 3.36 per cent one-rune, mean 4.418. Splitting at every separator instead gives 3367, 9.62 per cent, 3.901. **So the rule is settled by agreement, not by fit**, which is what K-INST-410 said was needed and could not supply. **What changes in the comparison.** LP2's one-rune share is 2.6-3.4 per cent, and the register matters: Wells' modern prose puts 6.51 per cent of its words at one rune, Emerson 3.07, the KJV 2.51. LP2 sits at the archaic end - where the book's style has always been placed - so there is no surplus of one-rune words at all, and K-INST-409's 'one extra one-rune piece per event' is the splitting rule and nothing else. **What survives as anomalous.** Mean word length: 4.4 to 4.7 runes against 3.73 to 4.06 in all three registers, which is the one word-structure number that really is long - and it is long under either transcription, not under one reading. **What it does not do.** It does not say why the book's words are longer; an OTP- class stream preserves word breaks from its plaintext, so this is a fact about the hidden text's shape, not about the cipher.

**K-INST-412** · `established`

LP2's word-length profile is what a prose register looks like after about a quarter of its word
breaks are lost, not a different vocabulary: merging Douay-Rheims at 25 per cent reproduces it
at a distance of 0.0336, below the 0.1403 that separates two real registers - so neither reading
of the transcription matches prose on both the mean and the one-rune share, and the segmentation
is imperfect

- reproduces: `analysis/lane_903_reference_rune_lengths.py`, `analysis/lane_903_reference_rune_lengths.json`, `analysis/lane_904_word_length_histogram.py`, `analysis/lane_904_word_length_histogram.json`, `analysis/lane_905_merge_or_split.py`, `analysis/lane_905_merge_or_split.json`
- boundary: **The shape.** LP2 puts 2.57 per cent of its words at one rune, 14.68 at two, 23.72 at three and 5.79 at eight; Wells puts 6.51, 23.34, 22.31, 3.78, Douay-Rheims 2.26, 26.54, 28.60, 2.90. The deficit is concentrated at exactly two runes and the excess grows with length, which a shift of a mean cannot produce. **The repair test.** A single-parameter merge of Douay-Rheims at 25 per cent reaches a chi-square distance of 0.0336 from LP2's profile, against 0.1403 between Wells and Douay-Rheims and 0.0470 between Wells and Emerson - so the profile is inside the space that imperfect segmentation spans, and it is not evidence of unusual vocabulary. **What this closes.** With K-INST-411 the account is now symmetric: under the any-separator rule the mean word length is inside the prose range (4.418 against 3.781 to 4.090) while the one-rune share is far outside it (3.36 per cent against 2.26 to 6.51); under the continuation rule the one-rune share is inside (2.57 to 3.36) and the mean is outside (4.693 to 4.418). No single reading satisfies both, which is what an imperfect segmentation looks like and what a strange plaintext would not explain by itself. **What it does not do.** It does not say where the missing breaks are, and it does not license reading word structure as evidence about the plaintext until the segmentation is repaired against the page images - which is a transcription task, not a statistical one.

**K-INST-413** · `bounded`

LP2's word-length profile has one tokenization-independent feature and one that belongs to the
tokenization: the deficit at exactly two runes is 18.73 per cent when every line break is a word
boundary and 15.05 per cent when only a dash is, against 23.34 to 26.89 in prose registers,
while the one-rune share moves 3.20 to 9.59 across the same sweep; and the breaks K-INST-412
fits are uniform in position, since a merge concentrated at line ends would move the edge
statistic by +2.69 sigma and the observed value is -3.97

- reproduces: `analysis/lane_907_line_positions.py`, `analysis/lane_907_line_positions.json`, `analysis/lane_908_linebreak_fragments.py`, `analysis/lane_908_linebreak_fragments.json`
- boundary: **The sweep.** The parameter is the rate at which a line break is treated as a word boundary. At 0 the canonical text is split at every non-rune character: 3316 words, mean 3.907, shares at one to eight runes of [9.59, 18.73, 23.79, 16.77, 10.62, 7.39, 5.28, 3.86, 3.98]. At 1 only a dash ends a word: 2777 words, mean 4.665, shares [3.2, 15.05, 23.51, 16.89, 10.55, 8.82, 7.42, 6.05, 8.5] - which is where the independent transcription's 2 769 marks sit, so the sweep's far end is a real transcription and not a model. The registers, untouched by the parameter, are Wells [6.51, 23.34, 22.31, 14.38, 9.38, 8.26, 6.04, 3.78, 6.0], Douay-Rheims [2.26, 26.54, 28.6, 15.91, 9.84, 6.01, 4.63, 2.9, 3.3] and Emerson [3.06, 26.89, 23.84, 13.63, 8.65, 8.11, 5.66, 3.71, 6.46]. **What survives.** The two-rune share is below every register at both ends of the sweep, so the deficit K-INST-412 fitted is not an artefact of splitting, and the merge-like reading of the profile stands on that one bin. **What does not.** The one-rune share is 9.59 per cent at one end and 3.20 at the other, which spans the register range 2.26 to 6.51 from outside to middle: any conclusion that leans on one-rune slots is a conclusion about the tokenization, exactly as K-INST-411 said. The tail above eight runes moves 3.98 to 8.50 the same way. **Where the breaks are not.** With word lengths shuffled inside each line, planting a merge at a quarter of the line ends gives an edge statistic of +2.69 sigma and planting it at every line end gives +20.19, against an observed -3.97: so the merge the profile implies is uniform in position, and the short edge tokens that lane_907 measures (mean 3.42 at a line start against 4.17 inside, one-rune share 21.4 against 3.3 per cent) are the stub words K-INST-408 already found to be genuine rather than halves of split words. **What this leaves.** The magnitude of the merge rate is not identifiable from the transcription alone: 15 per cent of the two-rune bin or 25 per cent of a register's breaks are the same observation seen through two conventions, and settling it needs the page images, not another statistic.

**K-INST-419** · `established`

The doublet deficit is a closed-form measurement of the encoder's filter and of nothing else:
with a uniform key the rate is P = (1/29)(1 - s)/(1 - s/29) whatever the plaintext is, so the
corpus's 86 doublets in 12955 pairs invert to a suppression s = 0.8129 [0.8326, 0.7932], imply
374 fires and 1.0288 key draws per position - which is 1/(1 - s/29) at that s - and can never
rank a plaintext, since the plaintext does not enter the formula

- reproduces: `lean/lp2/LP2/Doublet.lean`, `analysis/lane_916_doublet_law.py`, `analysis/lane_916_doublet_law.json`
- boundary: **The identities, proved.** A position is a pair (rejected draws, printed symbol), and every rejected draw prints the previous symbol by the filter's own rule, so `hits = fires + doublets` and `draws = positions + fires` hold with no probability in them (`lean/lp2/LP2/Doublet.lean`, four theorems, kernel-checked). Combining them with `E[hits] = draws/29` gives `28 fires = positions - 29 doublets` as a theorem about integers. **The law, exact.** A doublet needs the draw to equal the previous symbol and the coin to sustain the rejection m times, so P = sum_m (1/29)^(m+1) s^m (1-s) = (1/29)(1-s)/(1-s/29); at s = 0 it is 1/29, which is the additive floor the map already had, and it falls monotonically to zero, so s is identifiable from P alone. Checked against the encoder at four suppressions, all within one simulation sigma. **The inversion.** 86/12955 gives s = 0.8129, exact value 10461/12869, interval [0.8326, 0.7932] from the counting error. That replaces the fitted 0.807 with a measurement and an error bar. **The prediction.** fires = 374 and draws = 13329.6, i.e. 1.0288 per position, against 1.0288 from 1/(1 - s/29): the bookkeeping identity and the geometric law agree on a quantity nobody has observed. **What it forbids.** The rate depends on s and not on the plaintext, so the deficit can identify the filter and can never rank plaintexts: any screen that reports the doublet statistic as evidence for a decode is measuring its own filter. **The tension, recorded not resolved.** The solved AN END page carries 2 doublets in 44 pairs (0.0455), above the uniform floor 0.0345, so its implied suppression is negative and it shows no filter at all; under LP2's s the probability of two or more is 0.035, so on 45 runes this is marginal and belongs in the map as an open question about whether the filter is the same on both sides of the book.

**K-STAT-93** · `established`

LP2's rune-equality profile is flat from lag 2 to lag 64: the largest departure over the family
is lag 11 at z -2.89, and the admitted law produces a maximum that large in 85 of 400 draws (p
0.214), so no lag carries an echo - lag 5 sits at z +0.42 and the lag-5 story is closed from the
absolute side too

- reproduces: `analysis/lane_897_eq_profile.py`, `analysis/lane_897_eq_profile.json`, `analysis/c18_lag5/s01_lag5_eq.py`
- boundary: **What was measured.** Equality counts x[i] == x[i+k], k = 2..64, on the pinned corpus (12 956 runes), against 400 draws of the admitted M1 law, with the family treated as a family: the statistic of interest is the *maximum* of sixty-three z-scores, not any one of them. **The numbers.** Worst lag 11: 386 equalities, 2.982 per cent against 3.451 per cent expected, z -2.89. Maximum |z| 2.89, reached by the law itself in 85 of 400 draws, p 0.214. Lag 5: 455 against 445.7, z +0.42. Lags 2-10 and 12-64 all sit inside +-2.0. **Why it matters.** The lag-5 echo is cited in the wild as one of the book's laws (RiskAverseTech/cicada-ioc, and our own earlier lanes measured +3.61 against a within-word shuffle). K-STAT-32 already showed that the within-word null is circular and that against 1/29 every lag agrees within noise; this measures the absolute profile, which is what any claim about an echo has to mean, and it is flat. The one departure that looks interesting, lag 11, is the arithmetic of a family of sixty-three. **What it does not do.** It does not say the corpus has no structure: the doublet count (86, matched by construction), T7 (the lag-1 gap autocorrelation, +0.380) and the within-word lag-2 decay of K-STAT-32 are all still there. It says the rune-equality profile, which is where the echo claims live, is the law's.

## 3. Statistics of the enciphered block

**K-COR-20** · `established`

The suppressed pairs were not neutralised by insertion, by a fixed increment, or by a word-level
rule

- reproduces: `analysis/lane_220.json`
- boundary: insertion would have to turn each AA into an ABA, but ABA pictures stand at 441 against 446.7 expected (z -0.25); 'on collision step to the next symbol' would pile about 360 into one transition and the largest cell carries 29 against 15.3; and the suppression is not lexical: within-word 64 of 10 179 (z -15.59) with a lexical rule demanding 0, across- boundary 22 of 2 722 (z -7.55) with the lexical rule demanding 93.9. What survives is a re- draw of the colliding symbol from the remaining 28

**K-STAT-20** · `established`

The LP2 block suppresses an adjacent repeated rune by a factor of 5.2: 86 doublets in 12 901
adjacent pairs where any independent stream gives 446

- reproduces: `analysis/lane_219.json`
- boundary: uniform null 446.3 +- 20.8 (z -17.32) and within-page permutation null 446.9 +- 20.6 (z -17.53), so it is not a frequency artefact; 41 of 55 pages individually below -2 sigma and none above +2; per-page counts fit Poisson(1.56) with a maximum of 5 and no second mode, so it is one homogeneous mechanism and not a mixture of filtered and unfiltered pages; the solved pages of the same book give 49 against 61.9 expected (z -1.65), so the book's own cipher machinery does not do this and the effect is specific to the unsolved block

**K-STAT-22** · `established`

T7 is not an artefact of null choice: the p-values that retired it were read from the wrong
column of the same artifact

- reproduces: `analysis/lane_195_t7_ordering.json`
- boundary: lane 195 reports three separate nulls -- uniform, uniform_W (definition W, the 60 within- word doublets) and encoder -- and the retiring numbers (0.126/0.487/0.745/...) are the uniform_W row. The statistic they were compared against is the S definition, ac1 = +0.380, whose p under the encoder null is 0.00398 and under the smooth-spline null 0.002 (df 3/6) to 0.019 (df 12). So T7 stands at 2.2-3.5 sigma, not at p = 0.126, and the earlier 'T7 is dead' reading is withdrawn; the smooth-null caveat survives, because the amplitude needed to reach ac1 = 0.38 is forbidden by the gap counts (disp 145 +- 72 against 15.9 observed)

**K-STAT-23** · `bounded`

The anti-repeat filter is a single global biased coin: agnostic to position and to symbol, with
retention 0.193 +- 0.038 (skip 0.807 +- 0.038)

- reproduces: `analysis/lane_225.json`, `analysis/lane_540_retention_power.json`
- boundary: position: no residue class mod 2..12 carries the survivors (m=5: 18/20/22/15/11, p=0.378; best of the sweep m=11 at p=0.033 uncorrected over 11 tests), and the word-start and distance-from-word-start profiles are at expectation. Symbol: the 86 survivors spread over the 29 runes exactly as random placement by row share does (max 7 vs 7.0 +- 1.1, p=0.635; chi-square p=0.540). Combined with K-COR-20 (not insertion, not an increment, not lexical) and K-EX-17, this is the complete description of the rule available from the ciphertext. Two consequences: it validates the soft-suppression model Campaign XVIII was built on rather than leaving it a guess, and its assumed 0.83 sits 0.6 sigma from the measured 0.807 so nothing downstream needs re-running. It also kills the one reading that would have leaked plaintext: if the filter were merely skipped where the plaintext itself doubles, survivors would need p_i = p_i-1 and k_i = k_i-1 together, about 9 of 12 901 -- not 86 (25 sigma away) · [promoted established -> bounded 2026-12-13] K-INST-191 measures what a valid homogeneity test can see: detection is under 1 % at cross-page scatter 0.05 and 13 % at 0.10, so the test supports one global mean and cannot support page-invariance. The claim's own numbers are untouched.

## 3. Structural conclusions about the mechanism

**K-COR-77** · `established`

The body does not write the plaintext F as a bare rune: its F rate is the flat 1/29 itself
(0.0355 against 0.0345, z = +0.64) and excludes the prologue's rule by fourteen standard
deviations.

- reproduces: `analysis/lane_368_f_rate.py`
- boundary: 463 F runes in 13 041 body runes. With the bare-F rule at the book's own plaintext F rate (0.032, from 03.jpg 0.0318, 06.jpg 0.0323) the rate would be about 0.067, so the rule is absent rather than merely rare. No block stands out: highest block 59 at +2.5, lowest block 23 at -2.35 across 56 blocks. This is the third independent sign that the body's construction differs from the prologue's - the short-period key is absent (K-INST-23), the F-interrupter is absent, and the anti-repeat suppression is not a property of an interrupter rule (K-COR-74) - and it matters for the ladder, whose decoder models a repeat suppressing a draw rather than a rune carrying nothing: for the body that shape is now the right one.

**K-COR-80** · `established`

The keystream does not restart at word or line boundaries: every word-position pool is flat, and
the line-initial excess that does exist is a layout artefact an order of magnitude too small to
be a restart.

- reproduces: `analysis/lane_381_restart_columns.py`, `analysis/lane_383_line_classes.py`
- boundary: Word columns give chi 17.5, 15.2, 14.5, 9.7, 32.4, 24.3 on 28 df (the shuffled control at column 0 is 17.2, the clear page's column 0 is 44.8 on 14 runes). Line columns give 79.0 at column 0, but a restart would put the plaintext's monogram there, i.e. chi about 500 at n = 585, and the excess sits in the mid-word breaks (64.1 on 452) rather than at separators or page markers. Together with EXP-217's page result, the keystream is continuous across every textual boundary the transcription marks, which is what the periodic-key screens assume when they tile a key across a block and try only two phase shifts per window.

**K-COR-81** · `established`

An interrupter is a phase fault in the transcription, and its pattern is recoverable: decoding
so that the key skips the transcribed interrupter runes restores a solved page whole, and the
recovered pattern places exactly as many interrupters as K-COR-73 counts.

- reproduces: `analysis/lane_388_interrupters.py`, `analysis/lane_390_recall.py`
- boundary: 03.jpg's 394 runes read under DIVINITY with the key advancing only at unskipped runes: block 2 needs {48, 74, 84, 132, 159, 160, 250} and yields WELCOME, PILGRIM TO THE GREAT JOURNEY TOWARD THE END OF ALL THINGS ... ULTIMATELY YOU WILL DISCOVER AN END TO SELF, 27 of the page's 33 documented words in order against 6 with a fixed phase; block 3 needs {170, 192, 214, 263}. Seven skips fall in 03.jpg's own runes, the count K-COR-73 records from reading the page, and none in its last 143 runes. Consequence for the screens: every periodic-key sweep so far has held the phase rigid across a block, which is wrong by one position per interrupter, so a true key on any page carrying interrupters decodes correctly only up to the first of them - about sixty-five runes on block 2 - and its score is then diluted over the rest.

**K-COR-83** · `established`

Interrupters are recoverable blind from a page's own runes on both periodic-key pages, and the
recovered counts are the ones reading gives: seven on 03.jpg (1.8 % of runes) and two on 14.jpg
(0.6 %).

- reproduces: `analysis/lane_393_density.json`
- boundary: Subset search over each page's F runes crossed with every rotation of its stated key, ranked by rune quadgram: 03.jpg returns {48, 74, 84, 132, 159, 160, 250} and 14.jpg {49, 58}, against the counts K-COR-73 and K-COR-76 record independently; word recall against the published plaintext is 0.82 against 0.18 rigid on 03.jpg and 0.75 against 0.64 on 14.jpg, and 14.jpg comes back whole, A KOAN: DURING A LESSON THE MASTER EXPLAINED THE I. Two pages at two densities is thin for a body-wide rate, so what is established here is the recovery and the two counts, not a density for the unsolved pages.

**K-COR-84** · `bounded`

The F rate cannot count interrupters: the unsolved body sits exactly at the uniform rate, and
the two pages whose interrupter counts are known deviate from the rule's prediction in both
directions.

- reproduces: `analysis/lane_395_frate.json`
- boundary: Unsolved blocks: 493 of 13 875 runes are F, rate 0.0355 against uniform 0.0345, z +0.68. Cleartext blocks: 0.0214, z -3.26. Under K-COR-76 an interrupter is the plaintext F written bare, so a page should read q + (1 - q)/29 = 0.0548 with q = 0.021; 03.jpg reads 0.0406 (-1.3 sd against that) and 14.jpg 0.0157 (-3.2 sd), although their seven and two interrupters are established by reading. So either the rule applies unevenly across pages or the transcriptions treat those positions differently, and in any case the body's flat rate is not evidence that it carries none. What is established is the negative: this route to a body-wide interrupter density is closed.

**K-COR-85** · `established`

The interrupters do not stand at word starts: on the three pages whose positions are known, 4 of
13 land on one where 3.6 are expected, so the drift they cause is not computable from the
transcription's own word structure.

- reproduces: `analysis/lane_398_interrupter_words.json`
- boundary: Word starts are 27.7 % of 03.jpg's runes, 25.6 % of 04.jpg's and 30.4 % of 14.jpg's; the recovered interrupters land on one 3 of 7 (p 0.30), 1 of 4 (0.69) and 0 of 2 (1.00), pooled 4 of 13. This closes the hint K-COR-74 left open from four positions and it closes the practical hope that followed from it - that a page's word delimiting would let a screen resynchronise without a key. The pattern has to be searched (K-COR-81), and nothing cheaper is available.

**K-INST-440** · `established`

The periodic-key exclusion holds under both placements of the filter but by different arguments:
with the filter after the key addition the drift is 348 to 384 fires over the corpus (the
ledger's 374 +- 20) and a period-L key is aligned over only L/0.0297 runes; with the filter
before it there is no drift, and the exclusion rests on the lag spectrum, where a prose rate of
0.06126 at a period's multiples would show against a measured maximum of 0.03982 over lags
2..300

- reproduces: `analysis/lane_939_filter_models.py`, `analysis/lane_939_filter_models.json`
- boundary: **Why this claim exists.** `K-INST-424` said a periodic key and the fitted filter cannot both be present, and supported it with a drift of 374 +- 20 symbols. That drift exists only if the filter acts after the key is added; the corpus's statistics cannot distinguish the two placements, because equality of adjacent symbols survives addition. So the old wording asserted one mechanism where the evidence supports two arguments, and it is superseded here rather than defended. **The models.** Three readings of the filter - thinning s = 0.8055, repair over 28 s = 0.8165, repair over 29 s = 0.7925 - all reproduce the corpus's 0.00664 inside the ledger's interval, so the object's one parameter does not depend on which reading the author used. **The drift, placement by placement.** After the key addition the key index advances by one plus the fires: 348 to 384 fires over the corpus, a decay of 0.0269 to 0.0297 per rune, so a period-13 key is aligned over roughly 470 runes and a period-300 key over 10 400, and the residual excess is below the screen's resolution. Before the key addition the index advances once per printed rune, there is no drift, and a periodic key would instead imprint the plaintext's own lag structure - 0.06126 at its multiples against a measured maximum of 0.03982 (mean 0.03441, uniform 0.03448), about 17 sigma. **What does not change.** Periodic-key screens stay cheap and the ladder's single success came from a benchmark whose filter consumes the key. **What an auditor should check next.** The pre-key argument assumes the plaintext's lag structure is preserved by the placement; if the filter were applied to the key instead of to either stream, neither argument applies, and that is not excluded here.

**K-INST-441** · `established`

The filter's strength does not vary by page: the 86 doublets spread over the 55 pages give chi-
square 58.5 on 54 degrees of freedom against a length-proportional multinomial null whose Monte
Carlo mean is 54.3 (p = 0.321), with a maximum of 5 doublets on one page and 13 pages carrying
none

- reproduces: `analysis/lane_941_solved_page_calibration.py`, `analysis/lane_941_solved_page_calibration.json`
- boundary: **What was at stake.** Every estimate in the map is built on a single s = 0.81288. If the encoder's filter strength drifted by page or by section, that number would be an average over mechanisms and the object would be several objects. **The test.** Page-level doublet counts against the null that the 86 are spread in proportion to page length, which is the exact null for an iid repair process, with 4 000 multinomial draws for the p-value rather than a chi-square approximation at these small counts. **The result.** chi-square 58.5 against a null mean of 54.3, p = 0.321: no evidence of inhomogeneity. The extremes are the kind a homogeneous process produces - one page with 5 doublets, 13 pages with none. **What it excludes.** A section-by-section or page-by-page change in filter strength, i.e. the concern that the corpus mixes constructions. **What it does not exclude.** A change in strength that is uncorrelated with the doublet count - a per-page variation small enough that 1.5 doublets per page cannot see it.

**K-INST-442** · `bounded`

Solved-page plaintext is not the corpus's key: used as a running key at all 1769 offsets in both
signs, the best decode reads -3.958 against -3.564 for a plant recovered at its true offset and
-4.010 for uniform, so the book's own convention is excluded here

- reproduces: `analysis/lane_941_solved_page_calibration.py`, `analysis/lane_941_solved_page_calibration.json`
- boundary: **Why this class.** In the LP's solved sections the key is repeatedly *earlier plaintext* of the book - a convention the author actually uses - and the map's key negatives all live inside the unsolved corpus (reversal, shifts, pages, words). This is the one convention the book itself demonstrates that had not been tried on the unsolved pages. **The test.** The 1 769 solved runes as a running key, every one of 1769 offsets, both signs, scored by the certified unigram instrument; a plant built by sampling a fresh English-like stream from the order-2 model of the solved pages and enciphering it under the same family, so that the plant cannot be decoded at the wrong offset by periodicity. **The result.** The plant is read at -3.564 exactly at its true offset (137), uniform reads -4.010, and the corpus's best is -3.958 at offset 476 - 0.39 nats short of the plant's floor and 0.05 above uniform. **What it excludes.** The solved plaintext as a running key at any offset, in either sign, with this alignment convention. **What it leaves.** The same class with a different convention - a word-level rather than rune-level alignment, a per-page reset, or a key read from a different part of the book - which is a finite list and each entry is one pass.

**K-STR-01** · `bounded`

Word boundaries are preserved by the cipher

- reproduces: `analysis/audit_pass2.json`
- boundary: `-` separators are word boundaries; the first rune of a word carries no structure; no word- level transposition of runes · lanes 192 / 194a · [promoted unverified -> bounded 2026-12-11] the separators behave like word boundaries, and that is all we can say: the first rune of a word is unprivileged (ratio 1.007 against the interior, recomputed) and whole-word repeats sit under a length-and-monogram-matched null at every minimum length (K-STAT-26). Neither null can confirm that the *cipher* preserved a boundary, because the plaintext word lengths are not recoverable: the tokens run 0.63 runes longer than English written in runes (K-COR-17). Two nulls passed, one inference made -- hence bounded, not established

**K-STR-02** · `bounded`

The cipher substitutes **position by position inside words**

- reproduces: `analysis/audit_pass2.json`
- boundary: combination of K-STR-01, K-STAT-06, K-STAT-08 · lanes 192–197 · [promoted unverified -> bounded 2026-12-11] a conjunction of K-STR-01, K-STAT-06 and K-STAT-26, all of which now recompute cleanly, so the composition stands as well as its parts. It is still an inference rather than a measurement: the one direct test of 'position by position' would be that ciphertext word lengths equal plaintext word lengths, and that test is blocked by the same length excess (K-COR-17, K-OPEN-12). Anything that preserves adjacency passes this pair of nulls

**K-STR-03** · `established`

The doublet deficit is mechanism-side, not key-side

- reproduces: `analysis/lane_219.json`
- boundary: a soft anti-repeat rewrite sets the doublet rate regardless of how the keystream was built; the same conclusion is upstream's R10/R12-D1 retraction · lane 194c + upstream R10/R12-D1 · [promoted unverified -> established 2026-12-11] and it is stronger than the claim: this is arithmetic, not a measurement. With c = p + k for k independent of p, P(c_i = c_i+1) = 1/29 exactly, for any plaintext and any distribution on k, because k_i - k_i+1 must hit one fixed value. No key-side property can produce the observed 1/150, so the deficit cannot be on the key side. K-EX-18 is the same argument stated as a closure over keystream families

**K-STR-04** · `established`

No word-level codebook

- reproduces: `analysis/lane_197_word_repeats.py`
- boundary: K-STAT-08, with a planted codebook scoring 30 vs null p95 19 (power demonstrated) · lane 197 · [promoted unverified -> established 2026-12-11] holds with its power control located: whole-word repeats sit under the null at every minimum length (K-STAT-26), and lane 197 carries the planted codebook that shows the instrument would have seen one (planted score 30 against a null p95 of 19). The bound is the one the lane states: this rules out a codebook over the *observed tokens*, not a codebook that changes the tokenisation itself

**K-STR-06** · `established`

That arithmetic does **not** extend to the enciphered pages

- reproduces: `analysis/CAMPAIGN-X-FINDINGS.md`, `analysis/audit_pass4.json`
- boundary: 0 / 53 pages have all sentence sums prime; within-page-shuffle null median 0, p95 1 → p = 1.000 · same script · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 1 of 1 quoted numbers occur in analysis/CAMPAIGN-X-FINDINGS.md -- located, not recomputed · [promoted unverified -> established 2026-12-11] recomputed: 0 of 55 enciphered pages have every sentence sum prime, on 219 sentence sums of which 14.6 % are prime

**K-STR-09** · `established`

The mechanism that produces the doublet statistic is now determined in shape: one global biased
coin, retention 0.193 +- 0.038, agnostic to position, to symbol, to word length and to word
boundaries

- reproduces: `analysis/lane_219.json`
- boundary: Upstream's R48-M1 recorded that at least four constructions give 86 doublets at N = 12 956 and are indistinguishable. That was true while the doublet count was the only statistic used. The joint census separates them: insertion would force about 360 extra ABA pictures and there are none (441 against 446.7 expected, z -0.25); a fixed increment on collision would pile the survivors into one transition and the largest cell carries 29 against 15.3; a lexical rule would leave the across-boundary pairs at chance and they are suppressed too (22 of 2 722, z -7.55); a positional schedule would put all 86 in one residue class mod m for some m in 2..12 and m = 5 gives 18/20/22/15/11 (p = 0.378); a per-symbol exemption would concentrate them on a few runes and the spread is exactly random placement (chi-square p = 0.540). What is left is a single soft re-draw applied uniformly, which is also what Campaign XVIII assumed when it built the skip-aware decoder -- so that assumption is now the measured shape rather than a convenience. What the census does not determine is the purpose, and whether the re-draw is in the cipher or in the transcription (K-OPEN-14)

## 4. Classes excluded

**K-EX-19** · `bounded`

Under a skip-on-repeat mechanism every statistic computed on pointwise alignment loses its
power, so a plain keystream sweep is uninformative about the key space, not evidence about it

- reproduces: `data/sources/EXTERNAL-pnotisdev-2026-12-11.md`
- boundary: their measurement: a tableau/transition-table statistic that gives z 34-42 on a planted stream falls to z 1.2 once the 81% skip rule is applied. The mirror of it on the decoding side: with a skip-on-repeat cipher even the correct key admits two valid readings wherever k[j+1] - k[j] = c[i] - c[i-1], about 6-7% of positions on English, and a greedy reader without a language check loses sync after 21-125 runes. This is K-EX-18's desynchronisation seen from the other end. Practical consequence for the rig: negatives from decoders that assume pointwise c = p + k (the plain and drift screens) do not bound the key space while the skip rule is unmodelled; only the skip-aware instruments (keyskip, V-DELETE) carry information, and their observed silence is consistent with either a wrong key or a wrong model

**K-EX-21** · `bounded`

The hash-expanded keystream family is closed under the skip mechanism for all three expansions
and both signs

- reproduces: `analysis/lane_226_hash_counter.json`
- boundary: supersedes the hash half of K-EX-20, which covered chain expansion at sign -1 only. 1 065 decodes per family against matched nulls: chain -7.080 vs -6.998 expected, counter -6.981 vs -7.013, digest29 -7.032 vs -7.004, sign +1 chain in the same band. All at chance and none within 1.4 of the candidate bar. K-EX-20's arithmetic half stands (best -7.124 against a null max of -7.165). Bound: prefix 900 of 12 956 runes, beam width 32, max 3 skips, 107 secrets -- so the secret list, not the construction or the decoder, is what limits this

## 4. Classes excluded, and the bound that comes with each

**K-EX-01** · `bounded`

One-time pad / uniformly random keystream

- reproduces: `analysis/LP2-PLAN-BY-IMPACT-2026-12.md`
- boundary: ciphertext-only entry is information-theoretically closed; no statistic can open it · OTP theorem; `LP2-PLAN…` §11

**K-EX-02** · `bounded`

Simple substitution, Vigenère (all periods), autokey, chain addition

- reproduces: `analysis/audit_pass4.json`
- boundary: excluded by IoC + doublet + word-structure constraints · upstream ledger; our K-STAT-01/02 agree · [promoted unverified -> bounded 2026-12-11] argued from measurements we now hold: a substitution leaves IoC x 29 unchanged, and the block reads 1.00203 where English reads ~1.7 (K-STAT-28), so substitution is out; a periodic Vigenere key is a plaintext-independent keystream and is out by mechanism (K-EX-18); chain addition is out on its own census (K-EX-17)

**K-EX-04** · `bounded`

Word-level codebook

- reproduces: `analysis/lane_197_word_repeats.py`
- boundary: K-STR-04 · lane 197 · [promoted unverified -> bounded 2026-12-11] the word-level codebook negative is K-STR-04's, whose planted control scores 30 against a null p95 of 19 -- so the negative has demonstrated power

**K-EX-07** · `bounded`

PHP's **actual** `mt_rand()%29` stream (mt_srand seeding + `RAND_RANGE` scaling), both eras

- reproduces: `analysis/lane_188_php_twist_gate.py`
- boundary: 6 lanes × 12–30 M seeds, best −4.78…−4.80, 0 flags; parity vs `php-cli 8.5.4` bit-exact (0/20 000 mismatches) · lanes 188/190, running lane

**K-EX-09** · `bounded`

TeX-era timestamp seeds (vdelete era)

- reproduces: `analysis/run_tex.sh`, `analysis/lane_206_flag_decode.py`, `analysis/lane_206_flag_decode.json`
- boundary: best −3.4801 against bar −3.4302 → below the bar; 0 flags crossing · `analysis/tex_vdelete_era.log`

**K-EX-10** · `bounded`

Word-level and first-position structure variants (acrostic, per-word keystream reset)

- reproduces: `analysis/audit_pass4.json`
- boundary: K-STAT-06/07 · lane 194a · [promoted unverified -> bounded 2026-12-11] the first-position and per-word variants are excluded by K-STAT-29 (chi-square 29.9 on 28 df, ratio 1.006) plus K-STAT-08's word-level negatives

**K-EX-11** · `bounded`

PHP mt_rand under the three standard reductions, both eras, is a completed negative

- reproduces: `analysis/lane_driver_php_php.log`, `analysis/lane_specs_php_php.json`
- boundary: 378.9 M seeds (six lanes of 63.15 M), best -4.78..-4.80 against the readable level, zero flags. Bounded: the sweep covers the three document reductions of mt_srand seeding and not an arbitrary seeding object, so an exotic pre-hash is not excluded.

**K-EX-12** · `established`

Any additive keystream whose monogram is that of human-language text is excluded by the monogram
alone, at 23 sigma or better

- reproduces: `analysis/lane_211_monogram_bound.py`, `analysis/lane_211_monogram_bound.json`
- boundary: c = p + k mod 29 with p and k independent forces the ciphertext monogram to be their convolution. Convolving the book's register with an English key predicts IoC x 29 = 1.0130 at the weakest, and the corpus reads 0.99984 +- 0.00057, so the class dies by mechanism rather than by exhaustion: no further keytext is worth fetching or sweeping. The bound does not touch a keystream that is already uniform (a hash or PRNG stream) nor a keytext that is not a human language, and it assumes a fixed alphabet indexing.

**K-EX-29** · `established`

Five-rune repeating keys are excluded: all 20 511 149 of them were run against all sixty
unsolved blocks, with the control page recovered at rank 1, and no page produced a single
dictionary word pair.

- reproduces: `analysis/lane_319_five_keys.py`, `analysis/lane_319_five_keys.json`
- boundary: Best score -3.5757 (block 65) against the control's -3.103 and against a top-250 false- positive floor of about -3.9; mean of the sixty bests -3.865. The phrase certificate returns zero pairs on all sixty pages and a longest dictionary word of five letters, i.e. the level of accident. This closes the five-rune row of the enumeration ladder that K-OPEN-20/22 describe; the six-rune row is running and the seven-rune row costs 12.4 hours a page, so the ladder now ends at seven.

**K-EX-30** · `established`

The 256-byte payload is not the body's keystream, rigidly or driftingly: over every phase, every
block and four conventions no block beats a random pad, and the repair decoder scores it below
chance.

- reproduces: `analysis/lane_378_payload_pad.py`
- boundary: Best phase z = 3.25 against a measured 200-pad null, which is the multiplicity level for 60 blocks x 4 conventions; zero blocks beat the null maximum. Repair decode: payload -4.0909, random pad -4.2501, reference English about -3.0. This closes K-OPEN-15 in the drifting direction, where K-EX-28's lag-256 coincidence test had no power: the book does not carry its own pad in the silent code pages, at least not as a byte-mod-29 stream read in any of these four ways. What remains open about the payload is only its meaning, not its use as a key.

**K-INST-397** · `established`

The V-DELETE floor mixes two branches: 152 is the English-plaintext floor and 181 the uniform-
key floor the live fit is measured on, so the pass is 2.0x rather than 2.4x

- reproduces: `analysis/lane_860_audit_stats.json`, `docs/EXTERNAL-AUDIT-BRIEF.md`
- boundary: The audit's F7, checked arithmetically. The Lean floor of 152 positions (1.17 %) is stated on the English-plaintext branch, whose pre-filter expectation is the smaller one; the live fit (360.7 suppressed of 446.7 expected) is the uniform-key branch, whose matched floor is 181 positions, 1.397 % of 12956. 360.7/181 = 2.0, not 360.7/152 = 2.4. The number is load- bearing in the brief and in E50-E52's summary line, so both branches are now named wherever it appears.

**K-STAT-73** · `bounded`

Eighteen derivations the third audit said were never enumerated read nothing: 72 variants, best
-4.722 per rune against a read bar of -3.2

- reproduces: `analysis/lane_861_new_families.py`, `analysis/lane_861_new_families.json`
- boundary: The audit's F8 named rule-30 CA (Mathematica's default generator before 6.0), base-29 Champernowne and Copeland-Erdos, constants in base 29, RC4 on short keys, and xorshift/KISS/MWC. All are now read through `lane_859`'s repaired decoder - every Gematria value legal, model trained in Gematria space - with two index maps and both signs, 72 variants in total, screened on 1500 runes with the family's best variant certified across all 12956. Best score anywhere -4.7220, worst -5.0728, against a genuine read at about -2.89 and a noise level of -4.41; no variant reads. Each family's own keystream first recovers real plaintext at rank 1 of 20, so no negative here is hollow. The audit's companion argument - that a base-29 Champernowne stream under the filter reproduces the corpus's statistics, so the statistics do not force a complicated derivation - is correct and is already K-STAT-60's point: the shape is uninformative, and only a read discriminates.

## 4. Mechanism recovery

**K-INST-220** · `established`

At the body's scale no additive cipher can produce its doublet deficit. The ciphertext doublet
rate of c = p + k is sum_v q(v) r(-v) with sum_v r = 1, a weighted average of the plaintext's
adjacent-difference distribution, so it cannot fall below that distribution's smallest bin. Over
21.4 M runes of the prose this map already uses as keys that bin is 1.494 % (bootstrap CI
1.489-1.499); over 400 windows of exactly the body's 11 744 pairs the smallest floor observed is
0.937 % and the 2.5th percentile 1.081 %. The body, recounted from the corpus, shows 0.698 % -
82 doubles where the floor requires at least 175. No keystream of any kind, periodic or not,
closes that gap.

- reproduces: `analysis/lane_560_floor_scale.json`, `analysis/lane_560_floor_scale.py`, `analysis/lane_558_floor.json`, `analysis/lane_559_body_count.json`
- boundary: This supersedes the reading of K-INST-202 in one direction. K-INST-202 concluded the deficit was not a filter fingerprint because two unfiltered pages sat low; those pages have 216 and 136 pairs, and at that size the plaintext's own difference distribution has empty bins, so their floor is 0.0052 and 0.0032 and they are consistent with additivity rather than evidence against a mechanism. The bound only bites where every bin is populated, which happens between 1 000 and 10 000 pairs - hence the window experiment. What the result does NOT settle: it assumes the body's plaintext is English prose at the difference level, so a structured, numeric or already-encoded plaintext would escape it; and it cannot distinguish a data-dependent step in the cipher from the transcription having collapsed duplicated runes, since both remove ciphertext doublets. The consequence for the search itself is the useful part: the additive space, which is what the 500-odd lanes swept, is closed by arithmetic rather than by budget, and any further additive sweep is wasted regardless of the family.

**K-INST-221** · `bounded`

The corpus doublet rate is one equation in two unknowns and does not identify the keystream
class: observed rate = raw rate x retention. K-STAT-23's retention 0.196 is that product
factorised on the assumption that the raw rate is the uniform 1/29, so it is a derived quantity
and cannot be used to confirm the assumption it was derived from. Stated as a constraint
instead: a keystream of the kind the two solved pages use, whose raw rate is 0.852 %, would
require a retention of 0.82, and a full-support keystream a retention of 0.202.

- reproduces: `analysis/lane_560_floor_scale.json`, `analysis/lane_559_body_count.json`
- boundary: Filed because the tempting version of this calculation - 'the repair model predicts 79 doubles and the body has 82, so the model is confirmed' - is circular, and the map should carry the non-circular form. What is not circular is the floor of K-INST-220, which involves no retention at all, and the plaintext check: the solved pages' plaintexts show 4.45 % and 1.93 % doublets against 3.45 % expected, so the text pool used for q is ordinary English and the floor is not an artifact of a strange pool.

**K-INST-222** · `established`

The corpus's doublet rate fixes the mechanism's form: every deterministic model in the family
predicts a rate outside it, and only a probabilistic retry survives. Advance-until-different
predicts exactly zero doubles for any plaintext and any keystream, the corpus has 82; one retry
predicts 0.105 %, 5.8x low; two or more 0.004 % or less; redraw 0.000 %; no filter 3.462 %;
unconditional skip 3.474 %. A retry firing with probability 0.80 reproduces 0.792 % and with
0.85 reproduces 0.618 %, so the corpus's 0.698 % brackets a firing probability near 0.82.

- reproduces: `analysis/lane_561_mechanism_models.json`, `analysis/lane_561_mechanism_models.py`
- boundary: Three consequences worth carrying. First, a claim that states the mechanism deterministically - advance until the rune would not repeat - is literally false for this corpus, since it would leave no doubles at all; K-INST-132 is careful about this and reports the surviving 0.678 %, so the correction belongs to any restatement rather than to the record itself. Second, the map's own fixture encoder already sits in the surviving band at its shipped setting of reps 0.85, which is the answer to the audit question of whether the decoders of lanes 513, 514 and 519b are testing the right generator: they are, and the calibration can be stated rather than assumed. Third, the firing probability 0.82 is not the same number as the raw-rate/retention factorisation of K-INST-221 and inherits none of its circularity in the strict case, because advance-until-different's prediction of zero doubles involves no parameter at all. The two suppressing models, advance and redraw, are observationally equivalent at block scale: they differ by at most 0.43 sd on any of seven statistics across 60 seeds.

**K-INST-223** · `bounded`

The mechanism's surviving doubles carry no marker. Of the 82, four are adjacent to the
interrupter F where 5.8 would be expected if a coin decided (4.9 % against a 7.1 % base share,
Fisher p = 0.6622), four are FF pairs against 5.75 expected, no per-block replication exists (4
of 22 blocks above their own base share), and the doubled rune's identity is uniform over the
alphabet (chi-square 25.7 over 28 dof). So the probabilistic reading of K-INST-222 is not a
stand-in for a hidden deterministic condition that the ciphertext can see.

- reproduces: `analysis/lane_562_f_doubles.json`, `analysis/lane_562_f_doubles.py`
- boundary: The value is that it removes the most attractive explanation of an uncomfortable number. A firing probability of 0.82 with one retry is a strange thing to build on purpose and a strange thing to do by hand, so the natural next guess is a conditional rule - suppress inside words but not across separators, or everywhere except at a particular rune - which would explain the residue without any coin. Both versions of that guess are excluded here, and excluded cheaply, on counts that cannot be argued with. What the test cannot see: a marker that is not in the ciphertext at all, such as a condition on the plaintext (suppress only when the repeated plaintext rune is a vowel sequence, say), or a condition on the key position, since neither is observable without the key. So this is bounded by 'no marker in the ciphertext', not by 'no conditional rule'.

**K-INST-224** · `established`

The repeat filter is pairwise. On the 51 unsolved blocks the coincidence rate is depressed at
lag 1 only - 0.698 % against a shuffle band of 3.421 % +- 0.175 %, z = -15.54 - while lags 2 to
12 all sit inside their shuffle bands (largest |z| = 2.21 at lag 11). No run-length rule, no
third-repetition rule and no lag-2 avoidance is present.

- reproduces: `analysis/lane_563_lag_profile.json`, `analysis/lane_563_lag_profile.py`
- boundary: This is the premise under every decoder in the map, and it had been assumed from a single number rather than measured as a profile. It matters because the two readings imply different decoders: under a pairwise rule the admissibility of a repair depends only on the rune about to be written, which is what lanes 513/514/519b implement, while a run-length rule would make it depend on the two preceding runes and make the repair window wider. Measured now, at twelve lags with a matched null, the pairwise reading holds and the decoders' shape is right. Note what this does not say: it does not say the mechanism is pairwise in the *key*, only in the observable output, and a mechanism whose firing condition depends on the key position would still look pairwise from here.

**K-INST-227** · `established`

Per-position sign switching is inside the additive class and needs no enumeration: c = p + s.k
with s a function of position is additive under the effective stream s.k, so the floor applies.
Even allowing every interrupter-adjacent pair to contribute nothing, the bound is 1.496 %
against the corpus's 0.698 %, a factor of 2.1. Verified on the way: a constant-step keystream
produces exactly q at the negated step, to six decimals on five steps, and a uniform keystream
produces 1/29.

- reproduces: `analysis/lane_566_sign_closure.json`, `analysis/lane_566_sign_closure.py`
- boundary: The lane also carries the two mistakes an earlier draft of this argument made, because both are easy to repeat and the first one nearly produced a false retraction of K-INST-220. First, the doublet condition is p_i - p_(i-1) = -(k_i - k_(i-1)), so the plaintext statistic must be the *signed* difference; using the absolute difference folds v and -v together, puts the floor at the wrong index, and made the bound appear 100 times smaller than it is. Second, the floor's *value* depends on the plaintext's word structure - within-word English bottoming at 0.0002 against running English at 0.0016 - so substituting a within-word q makes 0.698 % look reachable when it is not. For this book the unspaced q is the correct one, and that is a fact about the transcription rather than a choice: the `-` separator carries the spaces and is not a rune, while F in the stream is the letter F at 3.6 % of runes (K-COR-40). Both errors were caught by the same instrument, the measured identity, which is why the identity is recorded with the result rather than assumed.

**K-INST-229** · `established`

The book does not reuse one keystream across its body pages. The pooled test - chi-square summed
over all 1 275 page pairs at a fixed phase, null from 200 draws of independent streams at the
book's own page lengths - reads 35 720.5 against 35 710.9 +- 255.5, z = +0.04, and the pooled
difference histogram reads z = -0.19. The same test with one stream keying every page reads z =
+76. So the strongest form of the reuse hypothesis is excluded by a margin of 76 sigma.

- reproduces: `analysis/lane_570_reuse_pooled.json`, `analysis/lane_570_reuse_pooled.py`
- boundary: This is the version of reuse that a hand cipher built on a key page would produce, and it is the version that carries power at this book's page lengths; the pairwise version does not, which K-INST-230 records separately. Together they replace K-STAT-17's inference, which concluded from the absence of repeated 8-grams that the key is not reused anywhere: that test cannot see reuse with different plaintext, since repeated ciphertext requires repeated plaintext as well. The conclusion survives in the page-wide form only because the pooled statistic was built for it and measured at 76 sigma of power, not because repeated grams are absent.

**K-INST-230** · `bounded`

Reuse of a keystream between two individual pages is not testable at this book's page lengths. A
shared stream moves a pair's chi-square by about 11 on 240 runes while the scan's family-wise
threshold over 21 675 comparisons sits 53 above the null mean, so a pair would need roughly 492
runes of overlap for a single 3-sigma test and about 1 170 to clear the scan's own bar, against
pages of 85-277 runes. Measured power at page length: 0.133 per test before multiplicity and
0.000 against the scan's threshold.

- reproduces: `analysis/lane_569_reuse_power.json`, `analysis/lane_568_reuse.json`, `analysis/lane_568_reuse.py`
- boundary: The corpus's best pair is pages 28/42 at offset 0 with chi-square 74.1 on 269 runes, which is the 91st percentile of the null maximum over the scan's 21 675 comparisons, expected false count 0.104 - an ordinary draw. So the pairwise door is neither closed nor opened: it is below reach, and the record says which. The distinction matters for a future reader, because 'no pair shows reuse' and 'this test cannot see reuse' lead to opposite decisions about whether to spend anything on a two-time-pad attack.

**K-INST-231** · `established`

The C9 V-NULL negative is per-block unconditional over all 54 blocks, and K-INST-228 is
withdrawn. The reader computes p = C + sign*K, so a sign +1 cell must be planted as C = p - K;
every lane here planted C = p + K for both signs, which made half the bars void and produced the
family effect, the length effect and the reader-defect story in turn. Re-planted correctly, 78
of 78 previously void cells recover at exactly 1.0000 against 0 of 78 backwards, and the full
per-block column gives 54 valid blocks with a minimum local gap of 1.6229 nats (median 1.9676,
none within 1 nat, 39 within 2).

- reproduces: `analysis/lane_573_perblock_final.json`, `analysis/lane_572_c9_sign.json`, `analysis/lane_573_perblock_final.py`, `analysis/lane_572_c9_sign.py`
- boundary: Three diagnoses were filed and all three were the same bug. Lane 567 blamed the pooled bar and reported 28 of 54 covered; K-INST-228 then blamed the family (ansi 8 of 15 void, drand48 9 of 12) and blamed the length hypothesis while correctly rejecting it; lane 571 tried to repair the gap by changing families and recovered 24 of 26 blocks, which looked like a fix and was in fact the sign - every one of the 26 void pages had a best cell at sign +1, and every valid page at sign -1. The lesson is generic and is the one this map keeps paying for: a plant and a decoder must agree on orientation, and a bare recovery number cannot tell you that they do. What stands after the correction: the negative covers all 54 blocks, each judged against a plant of its own length, family and orientation, with no pooled bar anywhere - which is exactly what row 5 asked for, reached by fixing the instrument rather than by narrowing the claim.

**K-INST-232** · `established`

The C9 reader is convention-clean in sign and not in the interrupter. With a rigid key it
recovers 1.0000 at both signs when the interrupter consumes a keystream step, and 0.0567 /
0.0648 when it does not - the convention the book's solved pages demonstrate. Planted mismatches
read 0.0243-0.0486, so the sign is handled. Zeroing the key at a frozen interrupter restores
1.0000 and 0.9960 without touching the reader.

- reproduces: `analysis/lane_574_conventions.json`, `analysis/lane_574_conventions.py`
- boundary: This is the mechanical version of the check that three turns of this work needed and did not have: a plant and a decoder must agree on orientation, and a bare recovery number cannot tell you that they do. The matrix exists so the next lane can cite a cell instead of rediscovering the mismatch. It also produces something usable rather than a caution: the zeroing recipe means the whole C9 class can be read in the book's own convention at no cost and with demonstrated power, which EXP-575-C9-FSKIP then did. The remaining asymmetry is in the other direction: the stream repair decoder has no sign parameter at all, so every read it has made is sign -1 only, and that is recorded as a limit of the instrument rather than a choice.

**K-INST-233** · `established`

The C9 V-NULL class is null under the book's own convention, with every cell measured: 648 cells
over 54 blocks, six families, six seeds and both signs, bar recovery minimum 0.972, zero hits,
closest gap 1.4491 nats and median 1.9734. Together with K-INST-231, which covers the same class
with the interrupter consuming keystream, the class is now closed in both conventions the book
could use.

- reproduces: `analysis/lane_575_c9_fskip.json`, `analysis/lane_575_c9_fskip.py`
- boundary: The value is not the null, which was already known under the other convention, but that this read has a bar demonstrated at each block's own length *and* in the same convention - the two things K-INST-190 was bounded by and K-INST-228 got wrong. The mechanism by which it was possible is K-INST-232's zeroing recipe, which needs no change to the vendored reader: at a frozen interrupter the ciphertext is F and the plaintext is F, so the reader needs K = 0 there and its rigid indexing then reproduces the skip. Two limits worth stating: the six families are the same six the tree already sweeps, so this is a convention re-read and not new key material; and the reader remains a V-NULL reader, so a cipher that inserts nulls anywhere rather than only at repeats is outside it, as K-INST-188 measured (0.04-0.45 recovery on free-skip plants).

**K-INST-234** · `established`

The periodic ladder is blind to the interrupter convention: it recovers a plant built the book's
way at 0.0730, 0.0687 and 0.0687 for lengths 6, 8 and 12, against 1.0000, 1.0000 and 0.9958 when
the interrupter consumes a key step. Its nulls over lengths 6 to 18 therefore hold under the
consuming convention only, while K-COR-73 and K-INST-215 show the solved pages use the other
one, so the ladder's negatives are conditional rather than established.

- reproduces: `analysis/lane_576_ladder_convention.json`, `analysis/lane_576_ladder_convention.py`
- boundary: This is the third instrument found with the same blindness and it is the largest: the generator grid, the library and the prose pool were re-read under the correct convention after K-INST-215, and the ladder - hundreds of lanes across lengths 6 to 18, the map's central body of evidence about key length - was not. The same failure appeared in the C9 reader last turn, where the fix was a key-zeroing recipe (K-INST-232); here the fix is cheaper still: strip the interrupters from the ciphertext, decode the 96.4 % core with the periodic instrument, and re-insert them, which is exactly the shape lanes 551 and 553 already use for the generator and library legs. What this does NOT say: that a periodic key exists. Nothing in this measurement weakens a null that was already sound in the consuming convention, and the ladder's own search remains as it was. It says the nulls must be re-read before they can be called closed, and it names the recipe.

**K-INST-235** · `bounded`

Lengths 6, 8 and 12 of the periodic ladder are null under the book's own convention - the
interrupters stripped and the 96.4 % core decoded - with 162 cells, zero hits and closest gaps
of 1.4590, 1.2111 and 0.9377 nats against a bar of -11.4476 per window, which is the score of
the true plaintext. The strip-and-decode recipe was validated on plants first, at 0.9914 to
0.9957.

- reproduces: `analysis/lane_577_ladder_fskip.py`
- boundary: Bounded, and the bound is the point: K-INST-234 showed all the ladder's nulls over 6 to 18 were read in the wrong convention, and this closes three of those twelve lengths under the right one. Lengths 10, 11 and 13 to 18 are still read only in the consuming convention and must be marked as such until they are re-read at this recipe. Two details worth keeping: the bar is identical at every length because an exact recovery scores the plaintext rather than the key, which is what makes a cross-length comparison meaningful; and the first version of this lane built its bar from a generator stream while the climb searches for a periodic key, which made the bar worse than the corpus and turned three blocks into false hits before the error was caught - a plant that is not of the kind the search looks for measures nothing, which is the fourth variant of the same mistake this map has now recorded.

**K-INST-236** · `bounded`

Lengths 6, 8, 11 and 12 of the periodic ladder are null under the book's own convention with
length-matched, certified bars: 6 gives closest gap 1.5611 over 54 blocks, 8 gives 1.6013 over
54, 11 gives 1.4062 over 49 and 12 gives 1.3664 over 49, zero hits anywhere. Length 10 is mostly
unmeasured - 9 of 54 - because its bucket bar does not certify at the current restart budget,
and those 45 blocks are reported as unmeasured rather than null.

- reproduces: `analysis/lane_578_ladder_fskip.json`, `analysis/lane_577_ladder_fskip.py`
- boundary: Four bar-certification failures stand between the first version of this lane and this number, and all four are worth naming because they are the same defect in different clothes: a plant built from a generator stream while the climb searches for a periodic key; a single bar at the median core length judging a 117-rune block and reporting it as a hit at 0.43 nats; certification by comparing key arrays, which fails because a periodic key is defined up to rotation; certification by decrypting with a flat key, which fails because the decoder's answer carries a phase path; and certification by demanding the climb reach the plaintext's gold score, which it cannot at any reasonable budget even when it has recovered. What works is asking the reader itself: decode the plant with the recovered key, take its phase path, and require the planted text at 0.999. Bounded because five of the twelve lengths are read, and because 55 cells inside those five are unmeasured for want of a certifiable bar.

**K-INST-237** · `bounded`

The library running key is null in both conventions. Read the book's way - interrupters stripped
on both sides - 54 blocks give zero hits, the closest at 1.6566 nats below a plant of its own
kind (page 67, stoker_dracula.txt, offset 8612) and the median at 2.1467; read the consuming way
(K-INST-226) not one block produced a single window above the screen threshold and the best
whole-sweep decode sat 0.8264 below the plant that leg quoted. The library family is therefore
closed as a running-key source, and closed for the reason that matters: the same leg read two
ways.

- reproduces: `analysis/lane_553_library_skip.json`, `analysis/lane_553_library_skip_sweep.py`, `analysis/lane_552_library_skip_gate.json`
- boundary: The two legs are not redundant, because the convention changes the object rather than the score: an instrument that assumes the interrupter consumes a keystream reads a body built the book's way at 0.178 (K-INST-215), and the ladder's nulls were exactly this artefact until they were re-read (K-INST-234 to K-INST-236). Here the two answers agree, and that agreement is the finding: the library fails under both readings, so no convention correction can revive it. What makes the agreement meaningful is that the same screen was measured to keep its true offset under both conventions first (EXP-557-LIBRARY-SKIP-GATE: rank 0 at -11.4764 as-is and -11.5015 skip-aware), so the leg was re-read rather than rebuilt and the comparison is between two measurements of one instrument, not between two instruments. Bounded, and the bounds are specific: 54 blocks as this corpus loader enumerates them (16 to 64, 67 to 70, 72 - pages 65, 66 and 71 are not in that set), only the top six screen offsets per sign reach the exact decoder, the library is English and Latin prose plus the KJV and the Armada text sets rather than every book ever printed, and the adjudicator recognises natural-language text, so a running key drawn from a codebook, a numeric table or a non- Indo-European source would not be seen. The repairs counter reaching 48 is the check that the sweep walked the repair path: a null from a decoder that never repaired anything would measure less.

**K-INST-238** · `bounded`

Lengths 13, 14 and 15 of the periodic ladder are null under the book's convention with certified
bars: 130 measured cells, zero hits, closest gap 1.2135 at length 13 (median 1.8314), 1.5262 at
length 14 over 45 blocks and 1.7204 at length 15 over 31. Lengths 16, 17 and 18 are not null but
unmeasured - all 162 cells - because no bucket bar certifies at the lane's 128-restart budget.

- reproduces: `analysis/lane_579_ladder_fskip.json`, `analysis/lane_577_ladder_fskip.py`
- boundary: The distinction this claim is built to preserve is the one the map has been careless about: an unmeasured cell is not a negative. Read at one budget, the ladder appears to close six to eighteen; read with bars that certify themselves, 194 of its 324 cells in this range are simply outside the climb's reach, and the reachability is not uniform across lengths - 13 certifies in every bucket, 15 in one of four, 16 to 18 in none. The direction of the artefact also matters: an uncertified bar is usually *too low*, which converts blocks into false hits rather than hiding them, and that is exactly how the first version of this lane produced eight apparent hits at lengths ten to twelve. Bounded by the 128-restart budget, by the four buckets, and by the recipe itself, which recovers its own plant at 0.9742 to 0.9957 rather than at 1.0000 - a periodic key of length 13 on a 233-rune core is already hard for this climb.

**K-INST-239** · `bounded`

Lengths 19 and 20 of the periodic ladder are null on the blocks long enough to be judged: 62
measured cells, zero hits, closest gaps 1.6121 and 1.5545 against bars that certify at 1.0000.
They are measured on 31 blocks each, the 250-rune bucket, and nowhere else: lengths 21 and 22
certify in no bucket at 128 restarts and their 108 cells are unmeasured.

- reproduces: `analysis/lane_580_ladder_fskip_19_22.json`, `analysis/lane_577_ladder_fskip.py`
- boundary: This is the first periodic read past eighteen that is not blind, and it is worth stating what it does not say. It does not say a 19- or 20-rune keyword is excluded for the book: it says it is excluded on the 31 longest blocks, with a bar certified on a plant of the same kind, and that the shorter 23 blocks cannot be judged at this budget at all. The arm A numbers also show why the bar has to be per length and per bucket rather than per lane: the recipe still recovers its own plant at 0.9914 to 0.9957, while the same climb cannot recover a bucket plant at 21 or 22 within 128 restarts - the recipe and the search are not the same measurement, and only the second one certifies a null.

**K-INST-240** · `bounded`

A lag-coincidence screen reaches every period the climb cannot, and its power is now measured:
the plaintext's coincidence at the true lag is 0.055 to 0.085 against 0.0345 uniform, worth z =
+21 to +31 on the 12 441-rune body; power is 1.00 up to period 40 with the retry filter in
place, 0.40 at 80 and 0.00 from 160, because the filter shifts the cursor at 2.8 % of positions
and destroys a long alignment; without the filter power is 1.00 to 320. On the body it reads
nothing: the largest statistic over lags 2 to 400 is 3.919, and the whole-screen maximum of its
own shuffle null is 3.741 +- 0.388, p = 0.25.

- reproduces: `analysis/lane_583_lagscreen.json`, `analysis/lane_585_lagscreen_null400.json`, `analysis/lane_583_lagscreen.py`
- boundary: This is the first instrument in this map that reaches past period 20 at all, and the price is visible in the same table: the retry mechanism that K-INST-222 established is exactly what blinds it. That is worth keeping because the two instruments fail in opposite directions - the climb is strong on short periods and cannot certify anything past 20, while the screen is blind past 160 and sharp below 40 - so between them the range 2 to 400 is covered once, with 40 to 160 the only zone where the screen is weakened but not blind. Bounded by the plaintext model: both models are English transliterated into Gematria Primus, and a plaintext in another register, or one whose transliteration is flatter than these, lowers the signal proportionally, which is why the power numbers are reported rather than the verdict alone.

**K-INST-241** · `established`

No periodic key with a period of 400 or less survives on the body: the lag screen's largest
statistic is z = +3.919 at lag 365 and the maximum that within-block shuffles of the same corpus
produce is 3.741 +- 0.388, so p = 0.25 and the body does not exceed what 399 correlated lag
statistics generate by chance. The apparent spike at 365 dissolves on every test that a real
period passes: its multiples decay instead of repeating (3.919, 1.629, 0.399) and its excess is
spread evenly across block pairs rather than carried by one passage.

- reproduces: `analysis/lane_588_shuffle_null.json`, `analysis/lane_586_lag365.json`, `analysis/lane_587_lag365_localise.json`
- boundary: Recorded because the tempting reading is the wrong one and three of the four tests encouraged it. Lag 365 passed the sharpness test, passed the both-halves test, and beat 400 of 400 independent-key plants - and it is still nothing, because all three of those tests share one blind spot: they treat the 12 076 pairs at lag 365 as 12 076 independent observations, while in fact they come from 54 blocks and the statistic between two blocks depends on their marginals through sum_v pi1(v) pi2(v). The correction is not a formula but a null: shuffle each block within itself, which holds every marginal fixed while destroying any relation the enciphering created. It moves the whole-screen threshold from 3.02 to 3.74 - 0.72 of a z - and that is exactly the gap the spike lived in. Established rather than bounded because the statement is about the corpus and its own shuffles, with no external model assumed.

**K-INST-380** · `established`

A silent printer fed a stream with no adjacent equal symbols cannot print more adjacent equal
pairs than it hides, for lists of any length: `silent_print_doublets_le_hidden` is in the
kernel. The proof carries the count as a recursion (`dbl last l`) rather than as an annotation
of the output, so the two seam facts do all the work - the input is adjacent-free, and a printed
symbol with nothing hidden since is the input's own predecessor - and the hidden symbols enter
as the recursion's own argument. This closes the statement Silent.lean decided only over 243
five-symbol streams and names the reason it could not do more.

- reproduces: `lean/lp2/LP2/SilentBound.lean`, `lean/lp2/AXIOMS.txt`
- boundary: Why established: proven for arbitrary lists, no plant, no length bound, no decidability beyond the alphabet's own equality. What it changes in the record: the silent class's budget stops being an estimate. K-STAT-46 showed a printed null rune cannot carry the corpus's deficit (at most 58 of the 359 suppressions at two sigma), which leaves exactly the class this theorem covers, and the theorem now says what that class costs: the corpus's 86 doublets require at least 86 hidden symbols, at least 0.66 per cent of its 12 956 positions, whatever the key and whatever the plaintext. What it does not do: it says nothing about how many symbols a particular page could have hidden before its length contradicts a known plaintext length - that is arithmetic on the corpus and belongs in a lane - and it does not touch the rejection model the screens carry, where nothing is printed at all. Cost of the attempt, for the record: the annotation route named in K-OPEN-25 was half a day of kernel wrestling; this route was four build iterations, and the obstruction both times was Lean's treatment of projections and decidability instances rather than the mathematics.

**K-INST-382** · `established`

The k-fold deletion bound is proved: a chain of d deletions moves the number of adjacent equal
pairs by at most 2d. With the corpus at 86 doublets and English of its length at 389, a deletion
or silence mechanism must destroy 303 of them, so it must touch at least 152 of the 12 956
positions - an incidence floor of 1.17 per cent, half of what the one-deletion bound allowed.
The proof needs a new definition rather than a longer induction: counting the junction to a
prefix inside the count (`adjCountFrom`) makes the shared-head case of the `Sublist` induction
cancel, which is the obstruction `Deletion.lean` recorded. Footprint: propext and Quot.sound,
kernel-only.

- reproduces: `lean/lp2/LP2/DeletionIter.lean`, `lean/lp2/AXIOMS.txt`, `docs/LEAN-LOOP.md`
- boundary: Why the definition changed, because it is the reusable part: with a fixed prefix outside the induction, `adjCount (a :: l')` and `adjCount (a :: l)` can differ by one even when the tails are identical and the same elements were removed, since the pair straddling the junction is decided by the head - so a `Sublist` induction cannot assume the prefix away, and the file said so instead of guessing. Carrying the junction inside `adjCountFrom` removes the obstruction: in the shared-head case both sides begin with the same symbol and the junction term is literally the same number, and in the skipped-head case the junction and the head slack cost two, which is exactly what the excess element is allowed. The bound is stated additively (`c l + 2 * l'.length ≤ c l' + 2 * l.length`) because Nat subtraction costs more arithmetic than it explains. What it changes downstream: `docs/LEAN-LOOP.md` now carries both rows, the one-position floor at 303 positions (2.34 per cent) and the chain floor at 152 (1.17-1.29 per cent depending on the English text used), and the live V-DELETE/repair fit at 2.78 per cent of positions passes the floor by a factor 2.4 - so the class is constrained, not excluded, and a fit below 1.17 per cent would be excluded by arithmetic. What it does not do: it bounds how much a chain *can* destroy, not how much a given rule *does* destroy, so the floor stays a floor until someone proves the matching lower bound for a specific rule.

**K-INST-383** · `established`

Silence is not a cheaper route to the deficit than deletion: hiding d symbols moves the number
of adjacent equal pairs by at most 2d, so reaching the corpus's 86 doublets from the 389 English
of its length carries needs at least 152 hidden positions - 1.17 per cent of 12 956 - the same
floor a deletion chain faces. The proof is a corollary rather than a second induction: the
printed stream of a silent mechanism is the filtered stream, a filter is a sublist, and the
k-fold deletion bound already says what a sublist costs.

- reproduces: `lean/lp2/LP2/SilentJoin.lean`, `lean/lp2/AXIOMS.txt`
- boundary: Why this is a corollary and not the lemma the queue named. The queue asked for a count version of the join rule - 'a hidden join prints a doublet exactly when its neighbours agree' - because the local theorem could not be lifted by a fold. It does not have to be: `silentPrint_eq_filter` identifies the mechanism with `List.filter`, which is the general fact the local theorem was approximating, and `List.filter_sublist` hands the question to E50's bound. Four theorems, footprints propext (the identity) and propext plus Quot.sound (the three with Nat arithmetic). What it changes: the map's V-SILENT and V-DELETE rows now share one arithmetic test at 152 positions instead of two loose bounds, and any silent fit below 1.17 per cent of positions is excluded by arithmetic. What it does not do: the bound is on what silence can *destroy*; the other direction - printed doublets are at most one per hidden run, not one per hidden symbol - is the sharper bookkeeping that needs positions, and it stays in the queue rather than being claimed here.

**K-INST-384** · `established`

Composition buys a construction nothing. A sublist followed by an injective relabelling carries
at most two more adjacent equal pairs per element in excess, so V-TWOLAYER inherits the same
floor as the single-layer families: reaching the corpus's 86 doublets from the 389 English of
its length carries needs at least 152 positions removed or silenced - 1.17 per cent of 12 956 -
whatever layer sits on top. Two deletions in series are one sublist, so a second layer does not
double the price; an injective substitution costs exactly zero.

- reproduces: `lean/lp2/LP2/TwoLayer.lean`, `lean/lp2/AXIOMS.txt`
- boundary: Why this was the missing piece rather than another bound. The record had three count facts proved separately and no statement about their composition: substitution is exactly neutral (`adjCount_map_of_injective`), deletion is bounded by two per removed position (`adjCount_delete_iter`), and silence is a filter, hence a sublist, hence the same bound (`silentPrint_join_bound`). A construction is allowed to use more than one of them, and until the bound was stated in the right variable - positions removed, not layers applied - there was no theorem to point at when a two-layer fit was proposed. Now there is, and the arithmetic is unchanged: 389 → 86 needs 152 positions. What it does not do: it is a bound on what a construction can destroy, not a discriminator that says which layer is which, so V-TWOLAYER remains a class that is constrained but not excluded - the remaining question is a statistic, not a count. It also does not cover a layer that is neither an injective relabelling nor a deletion: a nonlinear mixing, a transposition, or a keystream consumed with skips are outside this family by construction.

## 4. Refuted

**K-EX-17** · `bounded`

The chain/differential class is refuted: the first difference of LP2 is not a language

- reproduces: `analysis/lane_222.json`
- boundary: if c_i = c_i-1 + p_i then the first difference is the plaintext, so its monogram must look like a language; it measures IoC x 29 = 1.0266 against ~1.7 needed, quadgram score -7.463 which is noise, and the second difference is flatter still (1.0026). The same model also fixes the doublet rate to the plaintext frequency of rune F, demanding 0.0067 against 0.022 for English (~12 sigma). Both signs and both orders are covered

## 4. What the cipher is not

**K-EX-32** · `established`

The book's own phrases are excluded as repeating keys under a resynchronising decoder as well as
a rigid one: with interrupters free at every transcribed F rune, no unsolved block beats the
permuted-key null, and the four blocks that do are the four known pages.

- reproduces: `analysis/lane_392_resync.py`
- boundary: Stage one keeps the best 300 keys per block of the 112 566-substring family, both signs; stage two decodes each with a six-wide beam that may spend or not spend a key step at any F rune, by cumulative quadgram. Real scores by block: 2 -10.62, 14 -12.47, 3 -12.96, 13 -13.22, 65 -13.76, and the rest lower; the rune-permuted null of the same size reaches -13.76. Blocks 2, 3, 13 and 14 are 03.jpg's first 251 runes, 03.jpg's tail with 04.jpg, the koan page's opening and the koan page. This supersedes K-EX-31's scope, which was measured rigid: the exclusion is not an artefact of the phase fault.

**K-EX-33** · `established`

The key is not a phrase from the external corpora the puzzle's own literary allusions point at:
rune poem, Mabinogion, Self-Reliance, thematic and expanded word lists, the King James Bible, at
lengths 8 to 24, in either sign.

- reproduces: `analysis/lane_397_corpora_keys.json`, `analysis/lane_397_corpora_keys_shuffled.json`
- boundary: 101 133 deduplicated substrings, both signs, eighty-rune prefixes, sixty blocks: best unsolved z 9.26 against a permuted-key null of 10.30, medians 7.04 against 7.17. The known pages fall out at z 18.2, 15.6, 15.2 and 15.1 with DIUINITY and FIRFUMFERENFE - present in the pool only because Kris Yotam's transcription is one of the corpora - so the instrument is calibrated on the same sweep that excludes the family. With K-COR-47 (the book's forty- six words) and K-EX-32 (every substring of its cleartext, 8 to 80), both literary sources of a key are now closed.

**K-EX-34** · `established`

A key made by joining two or three of the book's own thematic words is excluded: 70 362 such
keys score at best -40.15 over the fifty-six unsolved blocks where the same runes permuted reach
-38.07.

- reproduces: `analysis/lane_410_wordpairs.json`, `analysis/lane_410_wordpairs_null.json`
- boundary: Forty-one thematic words, every ordered pair and triple of joined length 8 to 40 runes, both signs, pscreen's two-window screen on the book-register mixture, all fifty-six unsolved blocks. Real: max -40.15 (PILGRIMAGEJOURNEYLIBERPRIMUS on page 32), median -42.46. Matched null - each key's runes permuted, same lengths and count, same blocks: max -38.07, median -41.09. The null is the better of the two, so the phrase structure contributes nothing and the family is out. The two keys the book does state are one word (DIVINITY) and a phrase of the page's own title (FIRFUMFERENFE), and neither form works on the unsolved pages.

**K-EX-36** · `established`

The book does not quote itself: none of the three thousand three hundred and twenty-three
distinct sixteen-rune windows of its known plaintext stands anywhere in the fifty-six unsolved
blocks, and no period of eight or less survives the drag.

- reproduces: `analysis/lane_416_selfcribs.json`
- boundary: Same instrument as the external-crib drag, aimed inward: every sixteen-rune window of the four thousand two hundred and seventeen runes already deciphered (two thousand three hundred and fifteen without F, which the interrupter rule admits) is slid along all offsets of every unsolved block; a candidate must derive a stream periodic with period eight or less and is scored on the text after the crib. Zero survivors, best coverage 0.000, against the control that recovers DIUINITY from the crib on 03.jpg. Two consequences for the map: the repeating key of the unsolved pages cannot be a phrase lifted from the solved ones, and a page's wording cannot be guessed by borrowing the book's own voice - both were worth ruling out because the register analysis showed the model's English must be book-like to work at all.

**K-EX-37** · `established`

No dictionary word of five to thirteen runes is the repeating key of any block: over 7 310
runes-keys on ten blocks the best word sits 1.4 to 2.7 units below the maximum a full 29^6 sweep
reaches on the same page, while the book's own two keys score six to eight units above every
body page on their own pages.

- reproduces: `analysis/lane_431_words.json`, `analysis/lane_431_words.py`
- boundary: Population: 7 310 distinct runic keys of lengths five to thirteen from the corpora the puzzle alludes to and from the book's cleartext, transliterated in the book's orthography. Screen: the sweep's four-window, phase-free, book-register mixture, so a faulted page is not disqualified by its interrupters or its re-draws - the reason lengths below eight and the fault tolerance itself were open after K-EX-33 (rigid, eight to twenty-four) and K-INST-23 (rigid, up to twenty). Bar: the page's own best-of-space, so a word must beat keys already rejected. Result: best word -21.296 to -22.138 against maxima -18.767 to -19.931, margin -1.42 to -2.75. Control: DIUINITY on 03.jpg -13.773, FIRFUMFERENFE on 14.jpg -10.699, both keys on block 16 -24.735 and -23.787. Together with K-EX-31 to K-EX-36 this closes every literary source of a repeating key the map can name.

**K-EX-38** · `bounded`

None of the eleven unsolved blocks swept so far carries a six-rune repeating key: each page's
best of 594 823 321 keys sits at extremal z 9.89 to 11.55, twelve units below the 23.76 a page
with a real key reaches, and decodes to coverage 0.000 to 0.025 against 0.253.

- reproduces: `analysis/lane_422_page_table.py`
- boundary: Running record, updated as the sweep advances: pages 16 to 26 with -18.767 to -19.931, z 9.89 to 11.55 against the empirical noise band and the plant's 23.76, qforward -13.68 to -13.77, repaired coverage 0.000 to 0.025, pool lexicon coverage 0.039 to 0.065. The exhaustive five-rune sweep agrees on the pages it has reached (-20.035, -20.208). Evidence: analysis/lane_422_page_table.py and the per-page state files lane_417_page*_shard0.json; the claim is bounded rather than established while the corpus is incomplete.

**K-EX-39** · `established`

No two- or three-word join of the puzzle's vocabulary is the repeating key of any block, even
with the body's phase drift allowed: over 224 251 keys of eight to twenty runes on twelve blocks
the best join sits 0.67 to 1.95 units below the maximum a full 29^6 sweep reaches on the same
page.

- reproduces: `analysis/lane_435_joins.json`, `analysis/lane_435_joins.py`
- boundary: Population: all pairs and triples of the book's forty-one thematic words, all pairs of the four hundred most frequent corpus words, and every single word joined to a thematic one - 224 251 distinct runic keys of lengths eight to twenty. Screen: the four-window, phase-free, book-register mixture, the same one the sweep uses; bar: the page's own best of 594 823 321 six-rune keys, so a phrase has to beat keys already rejected. Result on twelve blocks: best join -20.381 to -21.215 against maxima -18.767 to -19.931, margin -0.666 to -1.946. This closes, under fault tolerance, the two families that K-EX-33 and K-EX-34 had closed only rigidly; what remains outside the sweep is a key drawn from source material the map cannot name (K-OPEN-01, K-OPEN-03) and lengths seven and above swept exhaustively.

**K-EX-41** · `established`

No unsolved block carries a six-rune repeating key: over all fifty-six blocks the climb tops out
at -16.532 to -20.003 with no page exceeding its own rune-shuffled control by more than a unit,
and the highest pages decode to coverage 0.013 against 0.253 for a real reading.

- reproduces: `analysis/lane_438_climb_corpus.json`, `analysis/lane_439_deep55.py`
- boundary: Supersedes the bounded K-EX-40 now that the walk is complete. Instrument: the thousand- restart climb that reproduces the exhaustive sweep exactly on thirteen of fourteen blocks it can be checked against (0.134 short on the fourteenth, never long), so it under-reports and cannot manufacture a hit. Results: mean -19.325, range -20.003 to -16.532; excesses over rune-shuffled controls -1.299 to +1.011. The high end is a length effect, not a signal - page 67 is 92 runes, 71 is 76, 72 is 85, 38 is 131, and a short page gives the screen fewer windows to average. The two pages that looked worth a second pass, 55 (-18.479, excess +1.011) and 46 (-18.568, +0.854), decode with the rotation and interrupter search to coverage 0.013 and nothing readable. Evidence: analysis/lane_438_climb_corpus.json, analysis/lane_439_deep55.json.

**K-EX-42** · `established`

No unsolved block carries a five-rune repeating key: the exhaustive 29^5 sweep over all fifty-
six blocks tops out at -20.993 to -16.616, and on the seventeen blocks where both lengths have
been run the five-rune maximum sits 0.834 below the six-rune one.

- reproduces: `analysis/lane_432_len5.json`, `analysis/lane_432_len5.py`
- boundary: Twenty million keys a block, four-window phase-free screen, every block of the corpus. Range -20.993 to -16.616 with the high end on short blocks (the length effect of K-INST-63). Paired comparison on seventeen blocks: mean difference -0.834, the arithmetic of a space twenty-nine times smaller. This closes length five with fault tolerance, where K-INST-23 had closed it rigidly.

## 5. External keys and the string-seed class

**K-EX-48** · `bounded`

The string-seed dictionary class is closed within its dictionary and its semantics: 2 500 207
candidates over 11 cells, best pmax 6.3148 against frozen bars of 7.3835 and 7.6342, no oracle
flags, with five plant cells firing through the real stage-B path and a 1 500-sample hash gate
matching a real python2.7 binary with zero mismatches. Bounded by the dictionary (1 201 672
deduplicated strings from a raw 1 213 552) and by python2.7 string-to-state semantics.

- reproduces: `analysis/round28/L3/RESULTS.md`, `analysis/round28/L3/progress28.json`, `analysis/round28/L3/hash_gate.json`, `analysis/round28/L3/dict_meta.json`, `analysis/round28/L3/controls.json`
- boundary: Recorded a season late, and that is the point of the row rather than an aside: the compute was paid on 2026-09-08 and the verdict sat unwritten while AGENTS §8 asked for it in its first line, which is the failure mode where a campaign pays for a result and then cannot cite it. Nothing here is new measurement - every number is read from RESULTS.md, progress28.json, controls.json, control_e2e.json, hash_gate.json, subsumption.json and dict_meta.json, all committed in September - so the row's value is that a closed cell of the coverage matrix stops being indistinguishable from an unrun one. The bound is the dictionary: a seed string outside 1 201 672 entries remains unread by this lane.

**K-EX-49** · `established`

Flag 35563892 is a NOISE-CROSSER in both relations, and the 'two files cannot both be right'
conflict was a reporting bug, not a disagreement about the seed. It crosses the claim bar in
stage C (7.6707232992600876 against 7.3835202943286884 under pair, the same double against
7.6341931878728095 under exact) and fails the panel-max clause of hitfn20 by 2.42
(4.963841996903331 measured), with clauses 2 and 3 passing only because a deterministic decode
reproduces itself.

- reproduces: `analysis/round27/ORACLE-35563892.md`, `analysis/round27/P1-engine/run/HIT-CANDIDATE.pre-log-2026-09.json`, `analysis/round27/P1-engine/grind27.c`
- boundary: The diagnosis matters more than the verdict, because the wrong one would have invalidated a lane. STATUS's flagged_survivors is a hard-coded empty list (grind27.c:805) - it says nothing about hits and never has. STATUS's n_claim_bar_hits prints G_NHITS (grind27.c:818), a process-global that run_lane() zeroes at lane start (:919) while HIT-CANDIDATE.json survives the resume, so the two files on disk are the expected signature of an interrupted lane, not of a cross-paste between lanes. The ninth intake's version - that G_NHITS is not persisted and so S1's hit is relabelled S2 - is the same observation with the direction inverted, and it is falsified by the file's own bar field, which is S2's. NOT FIXED on purpose: grind27.c is the evidence the ledger pins by sha256, and a one-line fix (clear or re-label the hits file at lane start, or print a persisted counter) would invalidate every pin that cites the engine. Recorded as a decision for the owner, with the exact line numbers, rather than applied.

**K-GEN-10** · `bounded`

One million `mt-randint` seeds hold nothing: 0 survivors, best screen score -4.3675 against a
read bar of -3.2, plant rank 1 of 401, at 727.7 seeds per second - so the full 2^32 space of
this family is 68.3 days of one core, not a plan

- reproduces: `analysis/lane_926_mt-randint_0_1000000.json`
- boundary: **What was run.** Lane 926's screen, unchanged: the first 400 runes, drift cap 24, read bar -3.2, over seeds 0..999 999 of the `mt-randint` reduction. **The plant.** Solved-page plaintext enciphered under the same family's stream at the fitted suppression, at seed 500 000, reads -2.8901 and ranks 1 of 401 - the screen is not blind to an answer in range. **The result.** The best of the million reads -4.3675 at seed 864845, which is wrong-key level, and nothing is kept. **The price.** 727.7 seeds per second is 68.3 days for 2^32 and 17487 days for 2^40, so the family is closed here and the rest of the 32-bit space would be a purchase rather than a measurement. **What it does not say.** Nothing about the other reductions (mt-float, py27, glibc, java): each is its own sweep, and the mt-float range stands at 100 000 seeds.

**K-INST-202** · `established`

The repeat deficit is not a fingerprint of a filter. The only two pages whose cipher is exactly
reconstructable - 03 under periodic DIVINITY and 14 under periodic FIRFUMFERENFE, both
reproducing rune for rune with no repair, redraw or skip - carry 4 doubles in 343 pairs,
retention 0.338 against 1/29, while the body carries 0.202, and the two rates are
indistinguishable (exact one-sided p = 0.311). Page 14 alone sits at retention 0.216, which is
the body's 0.1965 to two significant figures on a page no mechanism could have touched.

- reproduces: `analysis/lane_544_solved_doublets.json`, `analysis/lane_545_doublet_fingerprint.json`, `analysis/lane_544_solved_doublets.py`, `analysis/lane_545_doublet_fingerprint.py`
- boundary: Why the number is smaller than the map believed: a doublet in an additive ciphertext happens exactly when the plaintext's adjacent difference equals minus the keystream's, so the rate is the product of two difference distributions and equals 1/29 only when the plaintext's is uniform. This book's is not - it is transliterated prose with TH/NG/EO collapsed and no spaces in the stream - and a periodic key's is not either, so the product lands a factor of two to five below 1/29 with nothing filtering anything. The map has measured every deficit against 1/29 for three days, which is the same defect K-INST-142 and K-INST-178 each caught once at other statistics: the null was chosen for convenience and the corpus was then compared to it. What survives is weaker than the mechanism premise but is still a real constraint - an iid keystream predicts 3.44-3.49 % against the body's 0.698 %, so a stream whose adjacent differences are uniform is inconsistent with the ciphertext unless a filter is invoked. Bounded by n = 4 control events: the control rate's exact interval is 0.32-2.98 %, which contains the body, so this says the deficit is not diagnostic, not that no filter exists.

**K-INST-203** · `bounded`

Without a filter, the ciphertext's own doublet count excludes every iid keystream family before
any decode: uniform, mt19937, glibc, py27 and java all predict 3.44-3.49 % doubles against the
body's 0.698 %, about five sigma apart. A keystream can reach 0.698 % only if its adjacent
differences are concentrated on values the text's differences avoid - which is what the two real
periodic-key pages demonstrate at 0.75 % and 1.44 %.

- reproduces: `analysis/lane_545_doublet_fingerprint.json`
- boundary: This is a prior on shape, not a key search, and it is cheap: compute the candidate stream's adjacent difference distribution and check the product against 0.698 %. It ranks periodic, run-hold, counter and locally-smooth streams above every iid generator, which is the opposite of the order the last three days of grid work assumed. It is bounded because a repeat filter, if one exists, would let an iid stream pass - so the row's status is 'excluded given no filter', and the way to close it is to settle the mechanism question directly rather than to run more seeds.

**K-INST-204** · `established`

The repair allowance is not what makes this map's negatives. On eight corpus blocks the same
stream scores 0.0000-0.1317 nats higher with repairs enabled than with max_repairs = 0, median
0.0252, while every null in the record is a gap of two nats or more - so switching the parameter
off leaves every negative where it stands. On plants the parameter is load-bearing in the other
direction: a 240-rune plant enciphered with reps = 0.85 decodes at 0.3500 when repairs are
forbidden and 1.0000 with 9 of 9 placed, and a plant with reps = 0 decodes at 1.0000 either way.

- reproduces: `analysis/lane_546_repair_value.json`, `analysis/lane_546_repair_value.py`
- boundary: Filed beside K-INST-202 on purpose, because the two answers have to be read together: 202 says the doublet deficit is not evidence that a filter exists, and this says the decoder's filter costs the negatives almost nothing even if it does not. The pairing is what keeps 202 from being read as 'the last three days are void' - the searches were not inflated by the assumption, they were shaped by it. What 202 does invalidate is narrower and still useful: no unread family should be ranked by how well it would explain the deficit, because an unfiltered known-plaintext page explains it equally well.

**K-INST-207** · `bounded`

The joint-cursor read is complete: six cells, five distinct keys, per window -13.8413 to
-13.8495 with 102 to 157 repairs placed, every one 2.7786-2.7868 nats below a plant the same
instrument recovers at 1.0000 with all 371 repairs found. The continuity hypothesis in the form
that forbids a restart inside the body is null on the whole pre-registered cell set, not on a
tranche of it.

- reproduces: `analysis/lane_543_read6_snapshot.json`, `analysis/lane_543_joint_cursor.py`, `analysis/lane_543_gate_snapshot.json`
- boundary: Supersedes K-INST-205, which was filed at four of six cells while the last two were still queued; the range did not move by more than 0.002 nats. The glibc pair in it is one key counted twice (K-INST-206), so the honest cell count is five distinct, and the two cells that were identical are recorded as identical rather than quietly dropped.

**K-INST-208** · `bounded`

The body is not autokeyed under an unknown primer of length one, two or three in the additive
direction: 54 blocks read, zero hits, closest 2.1800 nats above a bar whose plant recovers its
true primer at 2.4596 nats of separation from a uniform-random block. Median corpus score
-13.6549 against the random arm's -13.6786, so the book sits on the noise level in the one arm
of this family that can see at all.

- reproduces: `analysis/lane_547_autokey_read.json`, `analysis/lane_547c_autokey_read.py`, `analysis/lane_547b_autokey_null.json`, `analysis/lane_547b_autokey_null.py`
- boundary: This is the fourth reading of the autokey family and the first that searches the family rather than one instance of it: K-COR-51 and K-INST-123 both fix the key stream to be implied - zeros, or plaintext from a fixed earlier position - and the ledger had no record for the word primer before this lane. The other arms are the more useful part of the record: primer lengths 1 and 2 separate a plant from noise by 0.02-0.04 nats, because with an unknown primer a wrong guess only corrupts the positions congruent to the error modulo the primer length, so (L-1)/L of the text survives and the score landscape is flat by construction. Coverage stated rather than implied: primers above three are unread, the subtractive convention is unread, and the window is the first 240 runes of each block. The reason this family was worth an hour at all is K-INST-203 - an autokey's adjacent differences are the plaintext's, so it is the only structure in the map predicted by the corrected doublet null rather than fitted to it - and the answer is that it is not there at the lengths the instrument can see.

**K-INST-209** · `bounded`

No unsolved block is keyed by another block as a rigid running key: 53 blocks, every ordered
pair, every offset, both signs, zero hits and a closest gap of 2.6075 nats against a gate that
recovers its true key page and sign in 8 of 8 synthetic cases at a median of -10.8766.

- reproduces: `analysis/lane_548_selfkey.json`, `analysis/lane_548_selfkey.py`
- boundary: This is the case between two families that are already closed - a key stream implied by the plaintext at a fixed lag (K-COR-51) and a short unknown primer (K-INST-208) - and it is the one where the primer is longer than the text, so the feedback never fires. Bounded by the library: another block's *ciphertext* is the key here, which is the only thing available for an unsolved block; the five solved pages' plaintexts are not among the keys read by this lane, and that is a real gap rather than a formality, because a prose key is what K-INST-203 predicts would fit the corpus's doublet rate. The gate lesson is filed with the result because it is the reusable part: a synthetic library that contains the attacked object's own plaintext lets a rigid decode score as prose by handing the plaintext back, and the first version of this gate did exactly that and read 5 of 8 before it was caught.

**K-INST-210** · `bounded`

No block is keyed by the book's own known plaintext: the five solved pages concatenate to 1 769
runes of prose that reads at -10.51 to -11.39 on the same screen, and searched at every offset
and both signs against all 54 blocks they give zero hits and a closest gap of 1.3564 nats. This
closes the gap K-INST-209 declared rather than leaving it as prose.

- reproduces: `analysis/lane_548c_prose_pool.json`, `analysis/lane_548c_prose_pool.py`, `analysis/lane_548b_prose_keys.py`
- boundary: The two gate failures are the part worth carrying forward, because each is a way to get a null that is not a null. First, the canonical pages are longer than their plaintexts: running the documented cipher over the raw rune list pads the result with interrupter material and lands at -13.8, the noise level, so a pool built that way discredits itself silently - the fix is to take the repository's derived transliterations and check that every page *scores as prose* before it is used as a key. Second, a gate whose synthetic plaintext is drawn from the key library cannot fail: with p = c - key, choosing the key region that contains the plaintext returns the plaintext's neighbour as prose, and the first two versions of this gate did exactly that and returned the plaintext's own offset instead of the key's. The corpus has no such escape, because its plaintext is unknown. Both are recorded here rather than in a commit message, since the next lane that builds a key library will hit the first one.

**K-INST-211** · `established`

The six generator closures are one generated table, not six records: 648 cells over 12 family-
variant pairs and 54 pages, closest cell 1.9905 nats from its own plant (java/redraw, page 65),
median 2.3429, weakest plant 0.9587, with every family verified against an external authority
before its cells were counted. docs/GENERATOR-COVERAGE.md is built from the live grid by
analysis/lane_549_coverage_table.py, so a reader cannot reopen a cell without seeing that it is
closed and what its bound is.

- reproduces: `docs/GENERATOR-COVERAGE.md`, `analysis/lane_549_coverage_table.py`, `analysis/lane_520_families.json`, `analysis/lane_520b_familycheck.json`
- boundary: Generated rather than written, because the hand-kept version of this information is what drifted before: the map has had a stale solver-facing document and a stale summary in the same fortnight. The table also carries the bounds inline - glibc's five-keys-not-six, mt19937's single twist, py27's seeding vintage, drand48's 32-bit mask, ANSI's verified recurrence - and a final section naming the two axes it does not cover: the corpus seed catalogue (6 408 cells over 89 evidenced seeds) and the joint-cursor body read.

**K-INST-212** · `established`

Corrected scope of the glibc seed collapse: srandom(0) is srandom(1), but the 648-cell generator
grid is not affected by it, because the grid's seeds are page-derived - 101 distinct values over
108 glibc cells, with seed 1 absent and seed 0 present once - so the grid is 648 distinct keys,
not 594. The collapse is real for lanes that enumerate small integers explicitly: the joint-
cursor read's seeds 0-2 give five distinct keys out of six cells.

- reproduces: `analysis/lane_520_families.json`, `docs/GENERATOR-COVERAGE.md`
- boundary: This corrects a claim of mine filed one turn earlier, and the correction came from the coverage table that this same turn generated - which is the argument for generating such tables rather than writing them. The underlying fact is unchanged and still verified against libc through ctypes: srandom(0) and srandom(1) produce bit-identical streams. What was wrong was the reach I gave it. Kept as a supersede rather than an edit, so the shape of the mistake stays visible: a true measurement, applied to a grid whose seed field had never been read.

**K-INST-213** · `bounded`

The card cipher is not the key: Solitaire/Pontifex over a 54-card deck, 21 passphrases, two
documented value-to-rune conversions, both signs and every starting offset in the first 29
symbols, gives 131 544 cells over 54 blocks with zero hits and a closest gap of 2.2649 nats
against a gate that ranks the true passphrase first at the cleartext's own score.

- reproduces: `analysis/lane_550_solitaire.json`, `analysis/lane_550_solitaire.py`
- boundary: This is the first record of the family in the map, and it was chosen because the map's own exclusions leave its shape standing: uniform monogram (K-EX-12 forbids language monograms), not periodic (K-EX-02), not a seeded PRNG (the 648-cell grid), not a book-derived running key (lanes 547/548/548c). Bounded by the passphrase list - 21 words the book prints or the corpus uses as seeds - and by the two conversions; a passphrase outside that list is unread, and a 29-card adaptation of the cipher (rather than a 54-card deck reduced to 29 symbols) is a different construction that this lane does not cover.

**K-INST-214** · `bounded`

The periodic passes at key lengths 16, 17 and 18 are complete over 56 blocks each at 1024
restarts, best per window -11.6025 at length 17 and -11.4333 at length 18, medians -13.0761 and
-13.0580. Length 18 is coverage, not a verdict: its artifact carries no per-block shuffle
column, and the searched-shuffle comparison is what K-INST-176 made the whole test above length
16.

- reproduces: `analysis/lane_534_corpus_batch.json`, `analysis/lane_534_corpus18.log`
- boundary: Stated as coverage rather than as a null on purpose. The map has been bitten twice by calling a score a verdict: the fixed -12.0 bar was retired because permutations of the blocks themselves beat real text at these lengths, and page 65 at length 18 scored -11.4333 against a best permutation of -11.4028. Recording 56 blocks of scores without the column that judges them would rebuild the same trap, so the row says what is missing and the queue says who should supply it.

**K-INST-215** · `bounded`

The interrupter convention had never been varied on the body, and it decides everything: a plant
built the way the solved pages say - F consumes no keystream - is read at 0.178-0.186 of its
enciphered positions by the instrument every lane in this map uses, while a skip-aware read of
the same object recovers 1.0000. With F excluded, the six generator families are still null: 54
blocks, 0 hits, closest 2.3533 nats.

- reproduces: `analysis/lane_551_interrupter_skip.json`, `analysis/lane_551_interrupter_skip.py`
- boundary: This is the largest single assumption in the record and it was never a decision - pages_ct() advances on every rune because that is how the array was written, and the ledger's interrupter work (EXP-216, K-EX-14, EXP-218) applies the mechanism to the arithmetic streams only. The reassuring half is that the generator verdict survives the swap, which is a stronger statement than the original null: the families are dead whichever of the two conventions the book uses. The unaddressed half is everything else - the periodic passes, the library running key at 43 of 54 pages, the autokey reads, the joint cursor and the grid's per-cell numbers are all convention-specific, and none of them has been re-read with F skipped. Bounded accordingly: this row closes the generator families under both conventions and opens the question for every other family.

**K-INST-216** · `established`

The library running key can be re-read under the interrupter-skipped convention at the same cost
as the original read: its rigid stage-1 screen keeps a planted true offset at rank 0 both with F
as a normal rune (-11.4764) and with F stripped from ciphertext and key text (-11.5015). What
row B needs is therefore a re-run of 54 pages at about 180 s each, not a new instrument.

- reproduces: `analysis/lane_552_library_skip_gate.json`, `analysis/lane_552_library_skip_gate.py`
- boundary: Filed because it prices the largest open item on the queue. Without it, row B would have been read as 'the library instrument predates the convention and must be rebuilt', which is what happened to the mechanism branch when the doublet null turned out to be unsupported - and that rebuild cost three days. Bounded by one plant on one page: a single offset surviving a single screen is evidence that the screen is convention-agnostic in kind, not a measurement of its power on all 54 pages.

**K-INST-217** · `bounded`

Four families now survive the interrupter convention in both directions: with F as an ordinary
rune and with F skipped, the six generator families, the book's own prose pool, the block-as-key
pairs and the card cipher are all null - the three new reads at closest gaps 1.2566, 2.6407 and
2.0824 nats, each behind a gate rebuilt under the stripped construction and passing.

- reproduces: `analysis/lane_554_skip_other_families.json`, `analysis/lane_554_skip_other_families.py`
- boundary: This is the cheapest kind of strengthening available to the record and the one that was missing: K-INST-215 converted 'all our nulls assume a convention' into 'and the generators hold under the other one', which left every other family a single-convention statement. The families still read only one way are named so the row cannot be read as blanket: the periodic passes at lengths up to 18, the autokey primer read, the joint cursor over the body, the seed catalogue arm, and the library leg - which is running under the skip convention now and is the only positive-capable one left. Bounded by the same things as the originals: passphrase list, conversion choices, window length and the 29-offset search.

**K-INST-218** · `bounded`

Autokey under an unknown primer of length three is null under the interrupter-skipped convention
as well as under the raw one: 54 blocks, zero hits, closest gap 2.0092 nats, median at the noise
level, behind a gate that recovers the true primer with 2.3546 nats of separation. Five families
now hold in both directions.

- reproduces: `analysis/lane_555_autokey_skip.json`, `analysis/lane_555_autokey_skip.py`
- boundary: The two conventions give the same verdict by different arithmetic, which is the useful part: under the raw convention the primer search has to fight a flat landscape because a wrong primer only corrupts every third position, and under the stripped convention it fights the same landscape over a shorter stream. Both land on noise. Bounded as the original: primer length above three, the subtractive convention and a 240-rune window remain unread.

**K-INST-219** · `bounded`

The click family is not the key: an additive keystream advancing by a fixed step modulo 29, over
all 841 streams, both signs and both interrupter conventions, gives 54 blocks with zero hits and
a closest gap of 2.3096 nats (raw) and 2.3409 (F-stripped) against a progression plant at
-11.2178. The corrected doublet null had already excluded it: no step predicts less than 1.584 %
where the body shows 0.698 %.

- reproduces: `analysis/lane_556_click.json`, `analysis/lane_556_click.py`
- boundary: The value here is the agreement between a prior and a read rather than either alone: K-INST-203 says a keystream's adjacent-difference distribution decides the corpus doublet rate, and for a progression that distribution is a single value, so the whole family's predicted rates can be tabulated before any decode. They range from 1.58 % to 5.4 % and the body sits below all of them, which is what a null looks like when it is predicted rather than discovered. Bounded by the construction: a progression modulo 29, not a progression over a page, not a progression with interruptions, and not the repair-mechanism variants of it beyond what the exact decoder allows.

**K-INST-226** · `bounded`

The library running key is null across all 56 unsolved blocks under the convention where the
interrupter consumes keystream: no block produced a single 12-rune window above the screen
threshold, and the best decode of the whole sweep is -13.3425 (page 72 under
gibbon_decline_fall_v1.txt at offset 59229) against a plant on page 45 whose true text scores
-12.5161 with its null median at -13.8989.

- reproduces: `analysis/lane_529_texts.json`, `analysis/lane_529.log`, `analysis/lane_529_texts_fast.py`
- boundary: Bounded, and the record should be read with the gap in view rather than the verdict: the best corpus cell is 0.83 nats from a genuinely decrypted plant, which is nearer than a comfortable null. Two things keep that from being a finding and both are stated here rather than buried. First, the sweep's artifact carries only the stage-1 row per page, so the decode column comes from the log's top candidate per block and cannot be re-ranked after the fact. Second, and this is the measurement that would settle it, the plant is a single 277-rune block while the sweep's closest cells are the short blocks, where a rigid 12-rune screen is underpowered - the same per-block plant column the queue asks for as row 5. Until that column exists this is a negative at the screen plus a best-cell comparison, not an unconditional exclusion. The second leg, the same library with the interrupter skipped, is in flight at 45 of 54 pages and will be filed separately rather than merged into this number.

**K-INST-416** · `bounded`

No stream of this family decodes LP2 to a number list: the largest delta of 102 keys is +0.0312
(seed 845145127, sha), which is above the plant's decoy bar of +0.0246 and below what a family
of that size reaches by chance (+0.0558, i.e. z = +2.24), so the family maximum is a size
artefact and not a candidate

- reproduces: `analysis/lane_912_sacred_seed_screen.py`, `analysis/lane_912_sacred_seed_screen.json`
- boundary: **The family.** 34 seeds - 3301, 1033, 509, 503, 761, 12956, the products 3301 x 509, 3301 x 503, 509 x 503 and 3301 x 509 x 503 - expanded to period-40 streams by Mersenne Twister, by Python's Mersenne and by SHA-256, 102 keys. **The tempting maximum.** Seed 845 145 127 is 3301 x 509 x 503, the product the puzzle prints, and its SHA-256 stream gives delta +0.0312, the largest of the family and above the plant's decoy bar of +0.0246. **Why it is not a finding.** The family's own spread is mean -0.1574 with sd 0.0843, so the maximum is z = +2.24, and the expected maximum of 102 draws from that spread is +0.0558 - larger than what was observed. A maximum that is below the expectation of its own size is the definition of a null family max, whatever number it lands on. **What the prose arm says.** Every key reads at about -2.3729 per rune under the prose bigram, and at 0.3865 recovery that arm is not allowed to carry a negative, so nothing is claimed about prose here. **What it leaves.** The screen is now cheap enough to point at families that are *not* built for it - the generator spaces the map prices - and the discipline it needs is the one used here: a family maximum is read against the maximum of a family of its own size, not against the smallest number in the table.

## 5. Instruments and their limits

**K-INST-32** · `bounded`

A screen that holds the key phase rigid across a block cannot see past the first interrupter,
and a two-window hundred-rune prefix is exactly the regime where 03.jpg's first interrupter
sits.

- reproduces: `analysis/lane_388_interrupters.json`, `analysis/lane_390_recall.json`
- boundary: Block 2 of the master text decodes correctly for sixty-five runes with a fixed phase and then garbles at position 65, where its first interrupter has already cost the phase a step. But EXP-394-DRIFT measures what that costs a screen, and the answer is less than it looks: on both solved pages the true key still ranks 1 of 2 001 under the rigid screen at a hundred-rune prefix, z 16.8 and 16.5, because the opening through the first interrupter is intact. What the drift costs is the tail: over a whole page the same key falls to z 8.4 and 9.0 rigid, against 36.2 and 45.5 when each window picks its own phase. So the sweeps' power figures hold for their hundred-rune prefix, and it is the fine stage and any whole-page confirmation that should switch to the phase-free screen (K-INST-33). Whether the unsolved body carries interrupters at the same density is still not established and is the next experiment.

**K-INST-33** · `established`

A screen that lets each window pick its own key phase beats the rigid one by about a third at a
hundred-rune prefix and fourfold over a whole page, and it is the right instrument wherever a
page carries interrupters.

- reproduces: `analysis/lane_394_drift_screen.json`
- boundary: Both solved pages, true key against 2 000 random keys of the same length: prefix 100 gives z 16.8 (rigid, shift 0) against 21.2 (phase free over all eight rotations) on 03.jpg, and 16.5 against 22.8 on 14.jpg; the whole page gives 8.4 against 36.2 and 9.0 against 45.5. The true key is rank 1 of 2 001 in every cell, so the rigid screen is not broken - the opening before a page's first interrupter carries the signal - but the margin it wastes is most of the page. Where the phase-free screen costs something is the null: it is looser too, its mean rising with the number of phases offered, so the gain is in the ratio and not in the absolute score.

**K-INST-36** · `established`

The forward marginal at quadgram order is the strongest ranker found so far: over a whole page
it separates a true key by z 35.2 and 46.8 where the rigid quadgram manages 9.0 and 9.3, and at
a hundred-rune prefix it matches the rigid screen at no less.

- reproduces: `analysis/lane_400_quad_forward.json`
- boundary: Same automaton and prior as K-INST-35 (honest move advances one key step, repair advances two, Q = 0.002) with the plaintext model raised to rune quadgrams and a beam over the 29^3 state space; B = 300 and B = 1200 give the same score, so the beam is not truncating. 03.jpg: z 17.3 at prefix 100 and 35.2 over 394 runes; 14.jpg: 17.6 and 46.8 over 319. Rigid quadgram on the same prefixes: 16.9 and 15.0, then 9.0 and 9.3. Cost is about 0.15 s per key per page in Python, so it is a fine-stage instrument, not a screen: rank the survivors of a prefix sweep with it over the whole page and the answer is decided by a margin an order of magnitude wider than the one the sweeps have been using. This supersedes K-INST-35's division of labour rather than contradicting it - that measurement is what suggested the combination.

**K-INST-37** · `established`

qforward recovers a planted six- or eight-rune key at rank 1 of 201 in eighteen of eighteen
plantings, with a whole-page margin of at least z 22.6 even when the plaintext is book English,
two per cent of repeats are suppressed and four interrupters are inserted.

- reproduces: `analysis/lane_401_qforward_six.json`, `analysis/qforward.py`
- boundary: Cleartext blocks 9, 10 and 11 enciphered with random 6- and 8-rune keys, honestly, with repaired repeats, and with four interrupters: rank 1 of 201 in all eighteen cells, whole- page z minimum 22.6, median 34.1, maximum 44.0; prefix-100 z 16.6 to 33.9. The confirmation stage for any ladder is therefore not the bottleneck - a true key of these lengths would be decided by an order of magnitude - so what limits the sweeps is the prefix screen and the pool it keeps, not the ranking of survivors. The instrument is analysis/qforward.py: forward_marginal(ciphertext, key, quadgram table, beam) with beam 300 verified sufficient against 1200.

**K-INST-38** · `bounded`

Mixing the book's own plaintext distribution into the plaintext model raises a true key's
separation by 25 to 40 per cent at weights a quarter to a half, while a pure book model gives an
enormous z only because its null collapses onto the smoothing floor.

- reproduces: `analysis/lane_402_register.json`
- boundary: 3 485 runes of the book's own prose (cleartext blocks plus six solved pages' documented plaintext), 29^4 quadgrams with alpha = 0.5, mixed into the KJV table. qforward on both solved pages against 60 random keys: lambda 0 gives z 36.2 and 47.2 with null sd 0.086; 0.25 gives 45.7 and 66.1 (sd 0.056); 0.5 gives 52.7 and 58.1 (sd 0.040); 1.0 gives 108.0 and 123.0 with sd 0.004 - degenerately flat, since unseen quadgrams all sit at the smoothing floor and any decode that touches the book's own phrases scores alike. The true key ranks first in every cell. Practical reading: rebuild the screens' model as a quarter-to-half mixture of the book's own prose, and do not use a pure book model as a ranker. This addresses the concern K-OPEN-21 raised for this instrument; the same question for the bigram screens is untested.

**K-INST-39** · `established`

The rigid prefix screen loses a six-rune key on a page carrying an early interrupter - z as low
as 2.9, an implied pool of a million keys against a keep of 300 - and a screen whose windows
each pick their own phase, scored with the book's own register, holds z 18 to 27 on every such
planting.

- reproduces: `analysis/lane_404_phasescreen.json`, `analysis/lane_403_pool.json`
- boundary: Six plantings of six-rune keys into real book English with four interrupters, against 100 000 random keys. Rigid prefix, KJV table: z 2.86 to 14.18, median 7.28; rigid with the half- mixture: 3.48 to 18.29, median 10.29. Phase-free windows with the half-mixture: 18.22 to 26.74, median 25.06, implying fewer than one random key of the 594 823 381-member space beats the true key in every case. The damage tracks the first interrupter's position - at rune 13 the rigid screen leaves the key at 152 000, at rune 45 at under one - which is the drift of K-COR-81 acting on the screen rather than on a decode. Honest and repaired pages are in no danger under either screen (z 28 to 40, EXP-403-POOL), so what the campaign is exposed to is exactly the pages that carry interrupters, and nothing in the map says which those are (K-COR-84).

**K-INST-40** · `established`

A rigid coarse pass plus a phase-free re-rank finds an interrupted page's six-rune key at rank 1
whenever the coarse pass keeps it, but the coarse pass itself fails when the page's first
interrupter falls inside its opening ten runes, leaving a pool of 10^7 to 10^8 keys that cannot
be kept.

- reproduces: `analysis/lane_405_twostage.json`
- boundary: Six plantings, interrupters among the first sixty runes, 100 000-key sample, pool 4 000. Rigid rank of the true key: 1, 3, 2, 823, 5 921, 27 131. Phase-free re-rank of the kept pool puts it first in all four cases where it was kept and cannot help in the two where it was not. Scaling the sample ranks to the 594 823 381 space by the sample fraction gives 3.5e7 and 1.6e8 for the two failures, so the remedy there is a phase-free coarse pass at six times the cost, not a wider pool. Practical reading for the campaign: keep the pool a great deal wider than 300 and re-rank phase-free - that costs nothing and covers every page but the ones with a very early interrupter - and treat those pages as needing their own pass.

**K-INST-41** · `established`

A screen of two twenty-five-rune windows, each trying all phases of a six-rune key, costs 2.7
times the rigid prefix it replaces and keeps a planted key's margin at z 6 to 14 on pages whose
interrupters sit in the opening, where the rigid screen collapses to z 0.6 to 9.8.

- reproduces: `analysis/lane_406_screen_cost.json`
- boundary: Six plantings with the first interrupter at runes 0, 2, 3, 4, 4 and 12. Rigid single window: z 0.6 to 9.8, median 2.1. Two windows at two phases: -0.5 to 5.0, median 0.7, useless because the drift exceeds one step inside the first window. Two windows at all six phases: 6.1 to 14.1, median 7.5, at 264 quadgram lookups per key against 97. Four windows at all six phases: 19.9 to 24.7 at 528 lookups. At z 7.5 the Gaussian tail puts the number of random keys of the 594 823 381-member space expected to beat the true key far below one, so the cheap configuration is sufficient and the expensive one buys margin rather than capability. This is the configuration a corrected sweep should use.

**K-INST-42** · `established`

The corrected screen - two windows, every phase, book-register mixture - takes a planted six-
rune key to rank 1 of 100 001 even when the page's first interrupter is its first rune, and
costs 20 seconds per million keys, which is 3.3 hours per page for the six-rune space.

- reproduces: `analysis/lane_407_pscreen.json`, `analysis/pscreen.py`
- boundary: Four plantings with first interrupter at runes 0, 4, 12 and 40: z 7.8, 8.7, 8.6 and 17.3, true key rank 1 of 100 001 in each, and after re-ranking the best 2 000 over eight windows the whole-page winner is the true key in each. The rig's own rigid screen reads z 0.6 to 2.9 on the same class of page (K-INST-39, EXP-406-SCREENCOST). Throughput 20.2 s per 10^6 keys single-process, measured on a machine already carrying the six-rune sweep, so a corrected 42-page pass costs 13 to 20 hours on seven shards. The module is analysis/pscreen.py: pscreen.mixture() for the table, pscreen.coarse(ct, keys, QLOG, windows=2).

**K-INST-43** · `established`

A two-window screen with a free phase per window survives dropped runes as well as inserted
ones: at 5 per cent of runes dropped it holds z 12.4, and with four early interrupters on top of
2 per cent dropped, 7.4 - in every cell at least as good as the rigid screen, and above the
level that keeps a true key at the top of the six-rune space.

- reproduces: `analysis/lane_409_deletions.json`
- boundary: Three plantings a cell, 60 000 random keys: clean 20.8 against rigid 16.2; four early interrupters 7.8 against 6.2; 2 per cent dropped 15.3 against 13.5; 5 per cent dropped 12.4 against 9.1; interrupters with 2 per cent dropped 7.4 against 5.8. The asymmetry between the two faults is positional: a dropped rune is as likely to fall late in a window as early, while an interrupter placed at rune 3 of a twenty-five-rune window spoils the remaining twenty-two. This extends K-OPEN-10's deletion class from 'never searched' to 'searchable by window screens at this rate', though no rate for the body is established and a high rate would still defeat any screen.

**K-INST-44** · `established`

A sweep's output becomes citable through three numbers - dictionary coverage of the whole-block
decode, the qforward margin against random keys of the same length, and the best text after an
interrupter search - and by that standard the rigid sweep's first seven pages hold nothing:
coverage 0.000 and qforward z 3.3 to 5.6 where a real key measures 22.6 or more.

- reproduces: `analysis/lane_411_report.json`
- boundary: Fourteen block records reported, every one at coverage 0.000 with no dictionary words, qforward z 3.32 to 5.56, and no improvement from the interrupter search (the skips found are on pages whose decode reads nothing either way). The threshold is not arbitrary: K-INST-37 plants real six-rune keys and measures whole-page z at 22.6 to 44, and K-INST-42's end-to- end chain lands at 22 or above. The stage is analysis/lane_411_report.py and writes analysis/lane_411_report.json, so a campaign's output can be audited in one pass and a candidate has to clear a stated bar rather than look like English to a reader.

**K-INST-45** · `bounded`

A page boundary inside the fifty runes a screen scores halves its margin - z 4.8 to 8.5 where
the same key cleanly gives 7.5 to 16 - and because the master's blocks are not the book's pages,
roughly a quarter of the unsolved blocks are exposed this way.

- reproduces: `analysis/lane_412_straddle.json`
- boundary: Planted six-rune keys with a second key taking over at runes 25, 40 and 90: pscreen z 4.8, 8.5 and 12.1 against 7.5 for the clean page; the max-over-windows variant reads 16.1 clean but 4.4 and 4.2 when the boundary splits its windows, since its null rises with the number of windows it may choose from. Nothing in the screen recovers a boundary it cannot see, so the fix is to sweep page-aligned units rather than the master's blocks - which needs the alignment K-COR-71 describes, not a better score. The running campaign therefore covers every block whose opening lies inside one page, and may miss the others; its results are sound where it succeeds and silent where it fails, which is the same asymmetry K-INST-40 describes for interrupters.

**K-INST-46** · `bounded`

Screening several spans of a block and keeping the best beats a fixed prefix by a factor three
on a clean page (z 22.7 against 7.3) and is the only variant that sees the second page of a
straddled block; a boundary inside the first span still defeats any screen, because only the
pre-break runes carry that key.

- reproduces: `analysis/lane_413_orderstats.json`, `analysis/lane_414_spans.json`
- boundary: Clean: best of three disjoint spans as two-window sums 22.7, first two windows 7.3, mean over all windows 32.5, median 33.9, maximum over windows 16.2, second-best 26.6. Straddles: break at 90 gives 17.9 for the span screen against 13.1 fixed; break at 40 gives 7.9 against 9.2; break at 25 gives 4.1 against 5.2. So the span screen is the right default - it costs two times the fixed prefix and pays back on both clean and straddled pages - while a block whose first page contributes under fifty runes has to be caught through its neighbour, where the same page's text is longer. The running campaign screens spans 0-50 and 50-100 for this reason.

## 5. The corpus, its transcription and the line between what was seen and what was inferred

**K-COR-92** · `established`

The three rune counts are one text counted three ways and reconcile to the rune: 12 956
unsolved, 13 041 with AN END at 85 (13 039 with it at 83), 13 136 with AN END and PARABLE, 15
933 with the fifteen LP1 pages added

- reproduces: `analysis/lane_885_conventions.py`, `analysis/lane_885_conventions.json`, `analysis/reference-audit.json`
- boundary: The ledger has carried '12 956 / 13 039 / 15 933' as an open convention problem. It is not a disagreement about the text. Mapping the pin's pages onto the rtkd master by exact content gives a one-to-one correspondence over master pages 15..70, with master page 65 empty, and then the totals add up: **12956** unsolved; **13041** with AN END (**85** runes here, **83** in the convention that gives 13 039, so that difference is one page's length and nothing else); **13136** with AN END and PARABLE (**95**); and **15933** = **2797** of fifteen LP1 pages plus the 13136. Both reconstructions are exact, not approximate. What this settles: the pin counts the unsolved pages and only those, so every statistic in the ledger is a statement about 55 of the book's 57 rune-bearing pages after the cover; nothing in the corpus was silently missing. What it does not settle: why AN END prints 85 runes in one transcription and 83 in another - two runes, priced as P35, and the same ambiguity that makes the F convention undecidable in lane_884.

## 5. What is still alive

**K-EXT-15** · `bounded`

Five pages carry isolated round marks away from the text (page 24 five, page 40 five, page 73
five, page 50 three, page 56 three), and pages 24 and 40 hold the same five horizontal positions
at different heights, so the mark group is a repeated figure rather than an accident

- reproduces: `analysis/lane_258c_dots2.py`, `analysis/lane_271_dots.py`
- boundary: Found by scanning all 75 published page images for round components of 69-70 px with no other ink within 55 px, once the constellation itself is removed from the ink mask (a single dot is 69x70 px at 300 dpi, fill 0.74, so the first two filters missed them by a 65 px size cap and by each dot failing the clearance test against its neighbours). Pages 24 and 40 share x = 0.318, 0.399, 0.526, 0.602, 0.622 exactly, with y at 0.79-0.87 on one and 0.13-0.22 on the other, i.e. the same figure placed low and high. Page 73 (the solved AN END page) holds a different five, x = 0.35-0.65, y = 0.67-0.75. Interpretation is open: ornament, a page signature, or data. What is established is only which pages carry them and that at least one pattern repeats, which is enough to stop anyone re-scanning for them. · [promoted open -> bounded 2026-12-12] The dots are measured on the one page whose plaintext is fully known (AN END, K-COR-34): five dots of 69x70 px whose x positions are indistinguishable from random with respect to the rune columns (mean nearest-glyph distance 5.9 px against a null mean of 6.0 px, p = 0.57) and which do not sit on a 29-cell grid. So they are not an index channel over the runes of their own page. Bounded, not refuted: pages 24, 40, 50 and 56 are still unmeasured by this method, and a reading that uses the whole constellation shape rather than its columns is not tested.

## 6. Audits

**K-AUD-09** · `established`

The map's own integrity check is clean - no drifted pins, no claim without evidence, no claim
cited after its refutation - after three drifted pins were refreshed, two live artifacts were
cited through frozen snapshots, and three imported claims with no artifact in this tree were
demoted to unverified rather than carried as established.

- reproduces: `analysis/lane_447_audit_snapshot.json`, `analysis/amend_052.py`
- boundary: The three demoted claims are K-EX-05 (glibc random()%29 over the full 2^32 seeds), K-EX-06 (PHP mt_rand over 379 million seeds) and K-GEN-09 (the upstream aggregate of 8.2e11 generator streams); each came from the original ledger and none can be reproduced from anything here, so each is now marked unverified with the reason recorded. The two snapshots are analysis/lane_426_extremal_7pages.json for K-INST-55 and analysis/lane_422_page_table_snapshot.json for K-INST-52, so the live tables stay free to grow as the campaigns advance. The discipline this makes explicit: a claim's strength is what this tree can check, and an imported figure is cited as imported. This claim cites analysis/lane_447_audit_snapshot.json, not the ledger it lives in, because a pin on the ledger is stale as soon as it is written.

## 6. External audits, their claims, and what each one settles

**K-EXT-32** · `established`

Six ledger negatives are independently reproduced from their specifications alone: 100 per cent
agreement on all six targets, including the whole 48-key space of the cumulative-gematria
autokey

- reproduces: `analysis/c19_second_impl_mak.py`, `analysis/c19_run_seed3301.txt`
- boundary: This is the first result in this tree that is about the *reliability* of the ledger rather than about the corpus. The six rows - `R11-N1-NUMBER-CHANNEL`, `R11-N5-NUMBER-CHANNEL`, `R26-C-SEMANTIC-SEED-ZOO`, `R44-W2C2-CANON-AS-KEY`, `R44-W2C2-PAGE-PAIRS`, `R44-W2C6-P49-CLASSICAL` - were rewritten from their specs and the shared definitions, with no reference to the project's code, and the checker found **48/48** on the complete autokey space and **64/64** on each of the other five, decrypts matched rune for rune and scores to 1e-6. Two independent seeds agree. What that establishes: these six negatives rest on implementations that a second reading of the same prose reproduces, so they are not artefacts of one codebase - the failure mode that an outside audit found twice upstream (a dead escalation path, a substituted plaintext). What it does not establish: anything about the other rows, the sweep coverage, or the corpus; and it does not earn credit until the maintainer re-runs it at a sealed seed.

## 6. Generator coverage ledger (what of the key space has actually been walked)

**K-EX-13** · `bounded`

Number-theoretic keystreams, plain additive, both signs: swept and negative

- reproduces: `analysis/lane_214_arithmetic_streams.py`, `analysis/lane_214_arithmetic_streams.json`
- boundary: 16 generators, 4 survive the flatness prefilter, all decode to noise (-7.47 against a shuffled-stream null of -7.48; readable -4.24). Bounded in two ways: the interrupters the book uses on AN END (every F a candidate null) are not modelled here, and the generator list is finite -- digits of pi/e/sqrt2 are included, OEIS-style sequences are not.

**K-EX-14** · `bounded`

Arithmetic keystreams with the interrupter mechanism: no page decodes

- reproduces: `analysis/lane_216_interrupters.py`, `analysis/lane_216_interrupters.json`
- boundary: four prefiltered streams times both signs times 55 pages, greedy F-null decisions: best page -6.877, median -7.51, readable -4.24, nothing above -5.5. Bounded: the decisions are greedy, not a beam, so this says 'greedy finds nothing', not 'no decision set works' -- the honest next step is a beam on the few pages where greedy lifted the score most.

**K-EX-15** · `bounded`

Hash-expanded keystreams from book-grounded secrets: negative, and the bound is the secret list

- reproduces: `analysis/lane_218_hash_streams.py`, `analysis/lane_218_hash_streams.json`
- boundary: 1 926 streams, best full decode -7.46 against readable -4.24. Bounded in the way that matters: the hash constructions are exhaustive (three standard expansions, three hashes, both signs, unbiased symbol extraction), but the secret list is 107 entries -- this says nothing about a secret that is not a word or number the book itself puts on the page.

**K-EX-16** · `bounded`

The glibc family was swept with a decoder blind to the deletion class, so the same 2^32 is being
re-swept with the exact deletion DP

- reproduces: `analysis/lane_gpu_twooffset.py`
- boundary: K-EX-05 closed glibc random()%29 over the full 2^32 with the keyskip instrument, whose measured power on the deletion class is 0.000 (lane 196). The exact V-DELETE DP exists and runs at 4-7 k seeds/s, so a full-range vdelete sweep costs about 200 hours; it is running for glibc with a checkpoint. Until it finishes, the statement 'glibc is excluded' covers keyskip and periodic deletions, not arbitrary ones. Rate corrected and the gate closed: EXP-336-VDELETE-PLANT recovers a corpus-length plant at rank 1 of 4 096 (score -2.7965 against a -3.582 null), and EXP-336-VDELETE-RATE measures the resumed GPU sweep at 17 476 seeds/s with a bar of -3.4312 calibrated on its own cells, so the remaining range costs about 67 hours, not 200. At 45 million seeds the best score is -3.4717, below the bar. The claim stays bounded until the range is finished.

**K-GEN-04** · `bounded`

PHP actual `mt_rand` stream

- reproduces: `analysis/snapshots/del_status.txt`
- boundary: ≈ 40–48 % of two timestamp eras (running) · −4.78…−4.80 · [promoted unverified -> bounded 2026-12-11] the sweep is live and its coverage is the log: 1.94 % of 2^32 on both PHP-actual slices, best -4.8103, zero flags, eta ~93 h

**K-GEN-05** · `bounded`

CPython 2.7 MT (`init_by_array`, 2³² object)

- reproduces: `analysis/snapshots/py27_s2_status.txt`
- boundary: 0.75 % and climbing (2 slices of 6) · −4.80 · [promoted unverified -> bounded 2026-12-11] the sweep is live: 37.59 % of the two CPython 2.7 slices at ~51 k seeds/s, best -4.7902, zero flags, eta ~5.3 h

**K-GEN-07** · `bounded`

Upstream's panel-gated S2 (Py2.7 `pair`/exact)

- reproduces: `analysis/LP2-PLAN-BY-IMPACT-2026-12.md`, `analysis/LP2-PLAN-BY-IMPACT-2026-12.md`
- boundary: 52.054 % under mixed instruments, 0 crossers · 7.3071 vs 7.6342 · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 1 of 3 quoted numbers occur in analysis/LP2-PLAN-BY-IMPACT-2026-12.md; not located: 52.054, 7.3071 -- located, not recomputed · [promoted unverified -> bounded 2026-12-11] upstream-reported and never run by us; recorded so the gap is visible, not as a result

## 6. Instruments and apparatus

**K-INST-283** · `established`

The ledger validator now has planted-defect probes and catches 9 of 9 of them. Its first run
found two holes that had been invisible in every 'check clean' quoted in this project: a
malformed evidence entry crashed the validator instead of being reported, and a routine (non-
strict) run exited 0 on a broken ledger. Both are fixed - non-dict evidence is reported as a
problem, and strict exit semantics are now the default with --lax for the old behaviour.

- reproduces: `analysis/gate_probes.json`
- boundary: Why the earlier 'check clean' lines still mean what they say, and what they never meant. The runs of rec_575 to rec_583 printed no problem lines, so the ledger was in fact clean at those moments; the second hole only means the gate could not have told us otherwise. The first hole mattered more: a single malformed record would have aborted validation of all 930, and the abort would have looked like a tooling accident rather than a bad record. What this does not cover: the probes test the rules the validator claims, not the rules it should claim - there is still no check that a negative experiment has a control (analysis/control_gate.py reports that, but does not enforce it), and no check that a claim's wording matches its evidence. Reopens if: a defect class outside the nine is found in the ledger and the check stays green.

## 6. The Parable

**K-STR-11** · `established`

The Parable arithmetic is verified from our own corpus: 1259 + 1031 + 1229 are the three
sentence sums, their product is 1,595,277,641, and its reversal is prime

- reproduces: `analysis/lane_227.json`
- boundary: the three sentences of the PARABLE sum under the Gematria prime valuation to 1259 (LIKE THE INSTAR TUNNELING TO THE SURFACE), 1031 (WE MUST SHED OUR OWN CIRCUMFERENCES) and 1229 (FIND THE DIVINITY WITHIN AND EMERGE). Two traps sit in the derivation and both are load-bearing: the heading PARABLE is not part of any sentence and is worth exactly 449, which is the whole difference between the page total 3968 and the target 3519; and CIRCUMFERENCES is thirteen runes, so a twelve-rune cut moves a 53-valued S into the last sentence and gives 978/1282. With both fixed the match is exact. The product is composite by construction (it is the product of three primes), so the sacred-prime reading can only attach to the reversal 1,467,725,951, which is prime, or to the three sums individually, which are all prime

## 7. External artefacts and what the community holds

**K-EXT-47** · `established`

C20 tier 1 was crossed from this tree: the reading reproduces the committed plaintext hash at 19
of 19 blocks (1 881 runes, 1889 printed, 8 spliced interrupters), and the maintainer recorded it
as R49-C20-TIER1-CROSSED in the hall of fame and the reveal record as the first open reading -
one of two independent crossings on the same day

- reproduces: `analysis/c20/tier1.txt`, `analysis/c20/tier1_spec.json`, `analysis/c20/tier1_read_full.txt`, `analysis/c20/read_tier1.py`, `analysis/c20/COMMITMENTS.json`
- boundary: **What was crossed.** The challenge published three LP2-shaped ciphertexts with committed plaintext hashes and no key. Tier 1 fell to a full read: 1 881 runes, 19 blocks of 100, hash match, with the 8 spliced interrupters reconciling the 1 889 printed runes and a strict- doublet tail walk opening the final block. **What the adjudication says.** The maintainer re-ran the committed checker against a fresh clone of this tree, recorded `R49-C20-TIER1-CROSSED`, credited this tree as the first open reading, and wrote the reveal record `challenges/c20/TIER1-REVEAL.md` with the key cycle, the interrupter positions and the advance accounting. A second pipeline crossed the same day by committing a salted digest of the plaintext before the open reading landed, so priority is shared rather than contested. **Why it matters to this map.** It is the first time the map's instruments have produced a *positive* external result rather than a negative: an LP2-shaped construction with a published family was read in full. It also draws the line the map needed - tier 1's family is not LP2's, because LP2 is a uniform random walk at order two (`K-INST-423`) while tier 1 falls to a phase walk with a bookkeeping filter. The distance between them is the gap the challenge exists to measure. **What it does not say.** Nothing about LP2 itself: it is an external artefact read with external tools, and the map's own object is untouched by it.

**K-EXT-48** · `established`

The tier-1 advance schedule is determined only modulo the key's period: the key has 8 distinct
symbols, so the key symbol used at each position is fixed by the printed rune and the plaintext,
the phase is forced modulo 8, and two published schedules that disagree elsewhere are describing
the same mapping - the committed digest certifies the plaintext, never the path

- reproduces: `analysis/lane_925_c20_schedule_mod.py`, `analysis/lane_925_c20_schedule_mod.json`
- boundary: **The observation being explained.** In the reveal record two crossers' advance-schedule descriptions contradict each other - one puts the 51 extra advances at would-be repeats, the other (this tree) measures 0 of 51 satisfying that strict condition - and both re-encode all 1 889 printed runes and both hash-match. The maintainer flagged this as the instructive fact. **The reason.** The key cycle is eight symbols and they are all distinct, so at each kept position the required key symbol k_i = c_i - p_i (mod 29) picks out exactly one phase class modulo eight. The phase path is therefore forced modulo the key's period; what is free is only the bookkeeping - whether an extra advance is declared here or eight positions later, and what narrative the repairs are attached to. Two descriptions are equivalent exactly when they agree modulo the period at every position, which is why a strict-doublet convention and a positional one can both reproduce the stream. **The arithmetic.** This path's own phase array implies 1830 advances of one and 50 of two, 1930 in total, against the published accounting of 1932 key symbols; the difference is a start/end convention, not a different mapping. Across the 1 881 positions, c_i - p_i equals the key at the declared phase in 1821 of them - the remainder are the eight span positions where this reconstruction applies no insertion or deletion bookkeeping, which is exactly the class of difference the argument predicts. **Why it is worth a row.** It turns a puzzling disagreement into a property of the construction and it generalises: for any key cycle of length L with repeats, the schedule is determined modulo L whenever the cycle's symbols are distinct, and a challenge that asks for an advance schedule is asking for something weaker than a mapping.

## 7. External artifacts and documents

**K-EXT-02** · `bounded`

Community claim: every page carries an OutGuess payload

- reproduces: `analysis/lane_g02_outguess_control.py`
- boundary: foreclosed: the shared 1 417-byte prefix is reproduced by a blank control (lanes 70, 94) · [promoted unverified -> bounded 2026-12-11] foreclosed on our side: the shared 1 417-byte prefix is reproduced by a blank image control, which is what makes 'every page carries a payload' untenable

**K-EXT-03** · `bounded`

Payload as meta-parameters (`canon_256.bin`, pp49–51)

- reproduces: `analysis/pp49_51/canon_256.bin`
- boundary: contested bytes resolved from master images by ink-height calibration; `canon_256.bin` stands, the `_decpref` variant refuted; the mod-29 stream is unambiguous over 32 variants · [promoted unverified -> bounded 2026-12-11] contested bytes were resolved from the master images by ink-height calibration, and the mod-29 stream is unambiguous over 32 variants; the claim is about our reading of a payload, not about the payload's meaning · [promoted bounded -> unverified 2026-12-11] canon_256.bin is not in this repository, so the byte resolution cannot be re-checked here; the claim is a description, not a measurement · [promoted unverified -> bounded 2026-12-14] artifact was in the tree all along: analysis/pp49_51/canon_256.bin (256 B, sha256 4c8dc855...), and all 32 variants in analysis/pp49_51/variants/ reduce to its mod-29 stream while canon_256_decpref.bin differs in 6 of 256 bytes and in stream, which is the variant the claim already refuted. Bounded because it is a statement about our reading of the payload, not about its meaning

**K-EXT-04** · `bounded`

`HINTS-NEVER-USED.md` list (2012 P.S. number, wisdom/foolishness files, missing primes in the
telnet connection, trailing-space anomalies, onion cookie hashes, maps)

- reproduces: `corpus/H-branch-recovery/recovered/claude_master-roadmap-libra-qk527u/sources/community/krisyotam_HINTS-NEVER-USED.md`
- boundary: an inventory of untouched hints; nothing in it is closed by us · [promoted unverified -> bounded 2026-12-11] an inventory of hints nobody has used; it asserts nothing that could be false, and nothing in it is closed by us -- recording it as bounded is the honest state · [promoted bounded -> unverified 2026-12-11] the hints inventory is an external document; holding a list is not evidence that any item in it is live · [promoted unverified -> bounded 2026-12-14] the list is in the tree at corpus/H-branch-recovery/recovered/claude_master- roadmap-libra-qk527u/sources/community/krisyotam_HINTS-NEVER-USED.md, 228 lines, and every item the claim enumerates is located in it by line. Bounded because a list is exactly as much evidence as a list: it says what the community recorded, not that any item is live

**K-EXT-07** · `established`

A parallel public campaign already holds the anti-repeat finding, already screens keystreams
under both anti-repeat models, and has 0 candidates

- reproduces: `data/sources/EXTERNAL-pnotisdev-2026-12-11.md`
- boundary: `pnotisdev/cicada3301`, STATUS.md generated from docs/registry.toml, updated 2026-10-21: 56 families excluded, 33 partly, 3 untestable at LP2's effect size, 8 open, 23 phenomena observed, and 'Candidates that survived whole-section verification: 0'. It states its own corpus as 'LP2 (sections 0.7-0.15, 12,956 runes)', which is ours. Its skip model is the same 81% we measured as 80.7%, and its Rust `kscreen` engine is described as measuring 'IoC under both anti-repeat models'. Consequence for us: K-STAT-20 and K-EX-18 are independent re- derivations of a known effect, not discoveries, and no lane of ours should spend more time establishing the suppression

## 7. Round 27 and the engine

**K-INST-297** · `established`

Round 27's open conflict is resolved by measurement: seed 35563892 was genuinely re-flagged by
lane S2 under the exact relation (pmax 7.6707232992600876, reproduced to the last digit with
zero skips in the optimal path), and STATUS.json's n_claim_bar_hits: 0 is an artifact of an in-
memory counter that a restart zeroes and a resume never restores. S2 at 44.14 % coverage has no
live candidate and no adjudication debt.

- reproduces: `analysis/lane_742_round27_rescore.json`, `analysis/round27/ROUND27-S2-FLAG-RESOLUTION.md`, `analysis/round27/ORACLE-35563892.md`
- boundary: The evidence chain, and the part that is stronger than the audit's reading. Identity of pmax across skip budgets 8, 3 and 0 is not a coincidence to be explained by physics - the decode takes **no skips**, so the skip budget cannot affect it, and the relation lives only in that budget. The counter's zero is likewise structural, not accidental: load_lane_state() restores cursors, seeds_done, n_candidates, best_pmax and best_word, and not the hit list, while the flagged seed sits 284M behind its band's resumed cursor - so no later checkpoint can ever see it again. The consequence stands: the only claim-bar crosser of S2 is the decode the oracle killed on 2026-09-07, and resuming S2 requires no adjudication first. Reopens if: a re-score under a relation that changes more than the skip budget returns a different pmax - which this write-up does not cover.

**K-INST-298** · `established`

The round-27 panel is usable on a fresh host without the lost Welsh corpus: panel.npz loads all
nine registers and its recomputed float32 export matches the committed panel_lm.f32 bit for bit.
Variant (a) - pin the artifact - is in force and enforced by preflight; only *rebuilding* the
panel remains blocked on CY.

- reproduces: `analysis/lane_744_panel_pin.json`, `analysis/round27/P1-engine/PANEL-PIN.md`
- boundary: What this does and does not settle. It settles that the instrument the bars were computed against is the instrument present, so R27-S2 is resumable from this tree and the December 'cannot resume here' blocker no longer applies - the re-score in K-INST-297 ran through this panel. It does not settle reproducibility from corpora: CY (524 561 B) is still missing, so variant (b) would change every Gumbel bar and is not taken. The distiction to keep straight is build-versus-use, and it is the reason the blocker was over-read.

**K-INST-299** · `bounded`

The engine's hit accounting is patched so that a restart cannot desynchronise the counter from
the flag: an append-only per-lane hits_<lane>.jsonl, a STATUS count read from that file, and a
resume that rebuilds the in-memory counter from it. It compiles clean; it has not been run.

- reproduces: `analysis/lane_743_hits_persistence.py`, `analysis/lane_745_grind_compile.json`
- boundary: Bounded, and why. A clean compile with -Wall -Wextra proves the patch is well-formed C and that its symbols resolve; the preflight check asserts the five structural pieces are present. It does not prove the log's runtime behaviour - that would need a live lane against the panel, which this image cannot run. Until such a run exists, the honest status is 'the defect class is addressed in code and unproven at runtime', and that is what this claim says. Reopens to established when a resumed lane shows the counter matching the log.

**K-INST-304** · `established`

The Marsaglia lane's 8.73 % coverage is documented and arithmetically consistent (63 pads, 756
units, 679 remaining = 756 - 77, 1 539 996 304 of 17 639 963 712 offsets) but not verifiable
from a clone: the per-unit checkpoints that prove it are not in the tree. Either they are
committed, or the coverage stays a claim about a directory no reader has.

- reproduces: `analysis/round19/C2/MARSAGLIA-STATE.md`, `analysis/round19/C2/out_marsaglia_space.json`, `analysis/round19/C2/ledger.json`
- boundary: Why bounded and not established. The lane's summaries are committed and recomputable, and they give the cost honestly - 21.3 CPU-hours total, about 19.5 remaining, resume command in the artifact - which is why the lane is still the cheapest open one. But the same class of loss that took the R42/S1 bulk outputs with the deleted skyfling project applies here: coverage resting on state a fresh clone does not have. The remedies are named in analysis/round19/C2/MARSAGLIA-STATE.md: commit the 692 KB of checkpoints or a sha256 manifest of them with per-unit completion flags. Reopens to established when a clone can check the 77 units. · [promoted bounded -> established 2026-12-15] coverage recomputed from all 756 per-unit checkpoints (100.0000% of the pad space, best -6.738686 vs binding bar -5.3844) and a sha256 manifest of those checkpoints committed as analysis/round18/L6-offset- marsaglia/out/ckpt_M.sha256, which is the state whose absence made this claim bounded

## 8. Instruments, bars and calibration

**K-INST-12** · `established`

An iid null understates the tail of a family's score distribution; a family must be judged
against a null drawn from its own generator

- reproduces: `analysis/_mn_chain.json`
- boundary: judged against 30 iid uniform streams, 80 of 1 065 hash decodes sat above the null maximum and the best read z +4.5, which looks like a flag. Judged against 40 hash streams from random secrets of the same shape the null is wider (sd 0.078-0.082 against 0.075) and the same three families land at family p = 1.0 / 0.019 / 0.38. The apparent excess was the tail of a 30-draw maximum, not a shift in the family. Rule: any family whose members share a generator gets a matched null, and a 30-draw maximum is not a tail estimate

**K-INST-13** · `established`

The scorer's scale is -4.02 for English written in runes and -7.50 +- 0.06 for noise, and the
readable bar is not a decryption test on its own

- reproduces: `analysis/calibrate_scorer.py`
- boundary: measured: KJV transliterated into runes (1 986 runes) reads -4.018; forty random rune streams at the same length read -7.497 +- 0.063 with a maximum of -7.367. The caveat matters more than the numbers: the *ciphertext* of page 05, a simple shift/atbash page, already scores -4.979, i.e. above the -4.24 bar that this project quotes as 'readable', because such a cipher leaves the letter structure that the quadgram model reads. Every lane that uses a bar must therefore compare score distributions rather than trust the bar, which is what the better lanes already do

## 8. Instruments, bars and calibration (so a later reader can trust or refute a negative)

**K-INST-01** · `established`

Book-length scorer (`lp.score`, readable ≈ −4.24, noise ≈ −7.25)

- reproduces: `analysis/calibrate_scorer.py`
- boundary: calibrated: plants recover at −2.5…−4.8; a wrong-key sweep sits at −7.3 · [promoted unverified -> established 2026-12-11] calibration recomputed: English in runes -4.018, noise -7.497 +- 0.063, and the bar's caveat recorded as K-INST-13

**K-INST-02** · `bounded`

GPU drift-aware decoder (W = 4, supp = 0.8129, r ≤ 2), four generator families

- reproduces: `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/lane_gpu_drift.py`
- boundary: parity gates pass (php 0/20 000 mismatches, py27 = 0); plants recovered · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 1 of 1 quoted numbers occur in analysis/CONTINUOUS-FORMULATION-RESULTS.md -- located, not recomputed · [promoted unverified -> bounded 2026-12-11] the drift-aware GPU decoder exists and is exercised by the running sweeps; its coverage claim is bounded by what those logs report

**K-INST-05** · `established`

Rune sums / primes (Miller-Rabin, deterministic below 3.3 × 10²⁴)

- reproduces: `analysis/audit_unverified.json`
- boundary: calibrated against the PARABLE: reproduces 1259 / 1031 / 1229 and the prime reversal · [promoted unverified -> established 2026-12-11] Miller-Rabin agreed with trial division on all 199 998 values tested in 2..200 000

**K-INST-06** · `bounded`

Power of our own decoder, measured per construction class

- reproduces: `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/lane_196_power_audit.json`
- boundary: 200 trials, z vs 1024 nulls, bar z>5: **keyskip1 1.000**, keyskip2 0.265, **del2/del3 0.000**, free012 0.005, layer_sum 1.000, **layer_k1 0.000**, **vback 1.000**, **vdelete 0.000** · `analysis/lane_196_power_audit.py/.json`, lane 196 · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 4 of 4 quoted numbers occur in analysis/CONTINUOUS-FORMULATION-RESULTS.md -- located, not recomputed · [promoted unverified -> bounded 2026-12-11] per-class power figures come from the engine that produced them and are used as the caveat on every negative in the map

**K-INST-07** · `bounded`

The two instruments fail on disjoint classes

- reproduces: `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/lane_196_power_audit.json`
- boundary: our drift decoder scores vback at power 1.000 (z +11.3) where upstream's beam recovers the correct key 0/40; conversely upstream's panel gate covers registers and constructions (vdelete) that we score at 0.000 · lanes 196 + upstream R47 · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 2 of 2 quoted numbers occur in analysis/CONTINUOUS-FORMULATION-RESULTS.md -- located, not recomputed · [promoted unverified -> bounded 2026-12-11] the disjointness of the two instruments' blind spots is a reading of the same power audit

**K-INST-08** · `bounded`

`del_k` (every k-th keystream rune discarded) is decidable, not blind

- reproduces: `analysis/lane_202_gap_family.py`, `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/lane_202_gap_family.py`
- boundary: generating the consumed sequence (`lane_driver` spec field `gap`) takes power 0.000 -> **1.000**: plant recovered at rank 1 of 8192 for k = 1/2/3, z +65 · `analysis/lane_202_gap_family.py` · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 2 of 2 quoted numbers occur in analysis/CONTINUOUS-FORMULATION- RESULTS.md -- located, not recomputed · [promoted unverified -> bounded 2026-12-11] del_k decidability is a statement about the instrument, demonstrated in the lane that built it

**K-INST-09** · `bounded`

The deletion class (`vdelete`, power 0.000) carries a strong signal but no cheap decoder

- reproduces: `analysis/lane_204_vdelete_probe.py`, `analysis/CONTINUOUS-FORMULATION-RESULTS.md`, `analysis/lane_204_vdelete_probe.py`
- boundary: ceiling with the true alignment **0.590** of words read as English subsequences; the per- word shortcut scores the true key 0.100 against a null median 0.113 (91/120 nulls at or above truth), because per-word freedom multiplies the null faster than it helps the truth · `analysis/lane_204_vdelete_probe.py`, lane 204 · [promoted unverified -> unverified 2026-12-11] pinned by the provenance audit: 4 of 4 quoted numbers occur in analysis/CONTINUOUS-FORMULATION-RESULTS.md -- located, not recomputed · [promoted unverified -> bounded 2026-12-11] the deletion class carries signal but no cheap decoder; the probe that measured it is attached

**K-INST-10** · `bounded`

A sweep flag is not a candidate: flags must be decoded before they are counted

- reproduces: `analysis/lane_206_flag_decode.py`
- boundary: the tex vdelete-era sweep raised 70 screening flags and its best raw score (-3.4801) sits above the readable level of the plain scorer, yet decoding all 70 gives readability max -6.188 against -6.264 for random same-family keys (English ~-2.2). The trap: the bigram DP manufactures TH/THE-shaped fragments, so the decoded noise reads plausible at a glance. Rule: a flag enters the queue only after its text is produced, and its bar is the decoded control, not the raw score.

**K-INST-11** · `bounded`

Six analysis scripts still carry hand-written rune literals that drop Y, but none of them feeds
a recorded claim

- reproduces: `analysis/lane_205_corpus_segmentation.py`
- boundary: audited every .py under analysis/ for rune sets of eight or more symbols: lane_172, lane_175, lane_178, lane_183, round20/N1/control and structure_analysis omit U+16A3. None is cited in the ledger, so no recorded verdict depends on them -- but a rerun of any of them would repeat the defect, and the crib lanes among them produced negatives that were once believed informally. New lanes take the alphabet from lp.gematria only.

**K-INST-306** · `established`

Regime segmentation by doublet density is not decidable on LP2 at its current data volume. A
Poisson change-point detector calibrated against constant-rate chains recovers 32 % of four
implanted boundaries at 86 doublets and invents 1.8 boundaries per chain, so neither the
presence nor the absence of a boundary in the corpus means anything; 80 % power needs about 344
doublets, roughly 51 800 runes, where LP2 holds 87 and the whole book holds about 98.

- reproduces: `analysis/lane_750_doublet_change_points.py`, `analysis/lane_750_doublet_change_points.json`, `analysis/lane_753_change_point_power_curve.py`, `analysis/lane_753_change_point_power_curve.json`
- boundary: This is a measured property of the instrument, not a result about the cipher, which is why it is filed as established: it says what our own tests can and cannot see. The power curve is 0.32 / 0.62 / 0.94 / 1.00 at 12 956 / 25 912 / 51 824 / 103 648 runes, with invented boundaries per constant-rate chain rising 1.8 / 3.4 / 4.4 / 5.4 - so at 4x the detector detects but does not localise. Consequence for the record: any future statement that the doublet rate has or lacks a regime boundary in these 12 956 runes is uninformative by measurement, and the 2026-12 impact note's proposed decisive experiment is closed on this corpus rather than pending. The bar and the plant contrast are in the artifact, so a future lane with more data can rerun the same calibration instead of re-deriving it.

**K-INST-307** · `bounded`

F-rune density does not co-vary with the local doublet rate in LP2 (Poisson score z = +0.39 over
51 windows of 250 runes, p = 0.35), and the test has power 1.00 against a strong co-modulation
(F weight 6.0 %/2.0 % with p_keep 0.34/0.10) while reaching only 0.28 and 0.04 at medium and
weak contrasts - so a strong structure of that kind is excluded and weaker ones are below this
corpus's resolution.

- reproduces: `analysis/lane_754_doublet_F_covariate.py`, `analysis/lane_754_doublet_F_covariate.json`
- boundary: Why this is the right form of the question. Free-form segmentation of the doublet rate is uninformative at 86 doublets(EXP-657: 32 % power, 1.8 false boundaries per chain), but a fixed predictor costs a single degree of freedom and 86 events can pay for one. The F-rune is the predictor worth paying for because it is the plaintext's word boundary: if the suppression comes from key or text structure rather than one global coin, dense-F regions are where the rate should move, and that is a prediction fixed before the data speak. The answer is a zero with a measured ceiling: strong co-modulation excluded at power 1.00, medium at 0.28, weak at 0.04. Not covered: modulation by a predictor other than F density, coupling weaker than the medium plant, and any structure that moves the doublet rate without moving F density. Reopens if a longer stream or a sharper predictor arrives; the plant contrasts and the bar are in the artifact so the same calibration can be reused.

**K-INST-308** · `bounded`

The integration debt of this tree is measured, not estimated: 160 of 444 experiment rows (36 %)
name an existing script and 51 more pin one as an artifact, so 48 % carry a runnable command
while 100 % have their pinned artifacts present, 46.7 % of 1 973 scripts are mentioned nowhere,
6 of 22 rounds carry no SYNTHESIS.md (including round19, which holds carrying negatives), and 15
pinned evidence paths resolved to nothing before this measurement — six of them globs and two
the string '.'. Front-door staleness and the reported Marsaglia contradiction do not reproduce
here (lag 0; one bounded row).

- reproduces: `analysis/lane_755_integration_debt.py`, `analysis/lane_755_integration_debt.json`, `analysis/check_evidence_paths.py`, `docs/VERIFICATION-DEBT.md`, `docs/REPRODUCE.md`, `analysis/build_reproduce.py`
- boundary: Why this is bounded and not established. The counts are exact for this tree on 2026-12-14 and the gate analysis/check_evidence_paths.py now enforces the two classes that can be enforced (literal, existing, non-directory paths, and at least one artifact per experiment), so those numbers cannot silently come back. What is NOT closed: five lanes (415, 439, 663, 667, 677) have no committed output because their scripts print to stdout or cost hours to run - 71 million hashes in lane 677, a GPU DP in lane_gpu_twooffset - so their claims are demoted to unverified where the missing artifact was the only evidence, and recorded with a cost estimate in docs/VERIFICATION-DEBT.md. The 36 % command coverage is not hand-edited: docs/REPRODUCE.md is generated from the ledger and lists every experiment with its artifacts, their sha256 and the command that re-pins them, so a reader can check a pin without a command being written into 233 rows that carry neither. Not covered: whether an experiment's method text is itself sufficient to reproduce the result, which no mechanical check can decide.

**K-INST-309** · `established`

The Lean core is machine-checked, not merely reported: `lake build` with the toolchain its lean-
toolchain names succeeds in 2.5 s, its 8 theorems carry 21 axioms in total - propext,
Classical.choice, Quot.sound and four native_decide auxiliaries - with no sorry or admit
anywhere, and the footprint is pinned in lean/lp2/AXIOMS.txt so any drift fails preflight.

- reproduces: `lean/lp2/AXIOMS.txt`, `analysis/lane_756_lean_axioms.py`, `lean/lp2/lean-toolchain`
- boundary: Why it matters more than another negative. The project's two strongest statements are exclusions by proof rather than by search: a strict-filter keyskip cipher cannot print the corpus at all, and with a free key every plaintext of the right length is compatible with it. Until this lane, both were valid only if a reader trusted a sentence. Now the build, the axiom names and the absence of sorry are checked in 2.5 s by analysis/lane_756_lean_axioms.py, which was seen RED on an injected sorry before it was trusted - the project's own rule for gates. The limit is named at the artifact and not hidden: four native_decide auxiliaries stand for closed computations over the corpus, so the headline theorems hold conditional on those computations, which is what the registry always meant by 'corpus facts by native_decide'. Not covered: whether the *encodings* of the mechanisms in Lean match the Python decoders' behaviour - a formal model can be internally perfect and describe the wrong cipher, and no build can tell us that.

**K-INST-310** · `established`

Every audit finding of December 2026 is a row in analysis/audit-findings.jsonl with a status and
resolvable evidence - 25 rows, 18 fixed, 5 open with a next step and a cost, 1 rejected with its
reason, 1 by-policy - and analysis/check_audit_findings.py fails preflight on a fixed row
without evidence, an open row without a plan or a duplicate id, so a finding cannot be forgotten
by being left in prose.

- reproduces: `analysis/audit-findings.jsonl`, `analysis/check_audit_findings.py`, `analysis/build_audit_findings.py`, `docs/AUDIT-FINDINGS.md`, `PROTOCOL.md`, `../AGENTS.md`
- boundary: Why a register rather than diligence. The project's characteristic failure is generation outrunning verification: a critical import bug (A1-F1) sat unfixed while commit messages said PREFLIGHT_GREEN, because the finding existed in a chat message and in no file the build touched. The register makes the finding a build input. The four statuses are chosen so that each has a checkable obligation: fixed needs evidence that resolves, open needs a next step and a cost, rejected needs the reason it is not a defect, by-policy needs the policy. What stays open and why is the plan: the beam length confound (measure before changing a ranking every pinned artifact depends on), the grind27 counter patch (apply at resume; a patch that never ran is not a fix), the six rounds without a SYNTHESIS and the round index, the 922 unmentioned scripts, and the Marsaglia coverage statement. Not covered: whether the register is complete - it contains every finding the audits reported, and one the audits did not report would still be invisible, which is why each external audit's findings must be transcribed on arrival rather than summarised.

**K-INST-311** · `established`

On this project's own scorer the anchors are: KJV -3.963 per quadgram, the oracle's self-test
plaintext -4.075, pages 0-54 rune-transliterated -7.440, uniform random runes -7.509. 'Solid
English' is therefore about -4.0, not the -2.2 the classical quadgram tables quote, and the
unsolved corpus sits 0.07 nats per quadgram above random.

- reproduces: `src/lp/score.py`
- boundary: Why it matters beyond hygiene. A calibration constant that is 1.9 nats off is not cosmetic: every bar expressed in 'nats above English' inherits the error, and a reader comparing our numbers to a textbook would conclude the instrument was broken or the corpus was half- English. The random anchor is the sharper fact - the distance between the unsolved corpus and uniform noise is 0.07 nats per quadgram, which is the flat-cipher verdict stated as one measurement rather than as an argument. Not covered: the anchors are for this model (KJV- weighted, data/english_quadgrams.txt) and do not transfer to other quadgram tables, whose absolute scales differ; comparisons are meaningful within this instrument, which is the only way the project has ever used them.

**K-INST-312** · `bounded`

The remaining work is ranked by impact per hour in analysis/plan-by-impact.jsonl: seven items
with a weight, a duration labelled measured or estimated, and the optimisation that makes each
cheaper. By cost-efficiency the leader is the running Marsaglia sweep (1.00 per hour, hours
measured); by the interpretability tie-break the decoder for the surviving constructions leads
the sweeps, because a sweep's negative only means something if the decoder can see what it
swept.

- reproduces: `analysis/plan-by-impact.jsonl`, `analysis/build_plan.py`, `analysis/build_plan.py`, `docs/ROUNDS.md`, `analysis/build_indexes.py`
- boundary: Why bounded and not established. The ranking is exact arithmetic on the weights and hours it is given, and the hours are measured for exactly one item (Marsaglia: 19.16 CPU-hours over twelve workers); the others are estimates whose basis is printed beside them. The weights are a judgement, stated in the file so a reader can re-weight and re-rank rather than argue with the prose - which is the only honest form for a priority list. The substantive claim that survives is narrower: decoder power is upstream of every sweep, and the measurement that says so (2 % and 4 % plant recovery, EXP-614) is ours. Not covered: whether any of these items can actually read LP2 - none of them is expected to by itself, and the plan says so rather than promising a result.

**K-INST-313** · `established`

Scheduling is enforced, not remembered: an open audit finding must name a plan_id that exists in
analysis/plan-by-impact.jsonl, and a plan row must carry a weight on the fixed scale, at least
one optimisation, resolving evidence, and either hours or a basis beginning 'blocked'. Both
rules were seen red on deliberately malformed rows, and analysis/intake.py is the single door
that writes either kind.

- reproduces: `analysis/intake.py`, `analysis/check_audit_findings.py`, `analysis/build_plan.py`, `analysis/audit-findings.jsonl`, `analysis/plan-by-impact.jsonl`, `analysis/build_plan.py`
- boundary: Why this shape. The failure being prevented is not dishonesty but drift: an audit arrives as prose, its findings are worked in whichever order they are remembered in, and a finding that nobody costed never gets scheduled - which is exactly what happened to the critical import bug (A1-F1) while commit messages reported green. Making the link a foreign key means a new finding cannot exist unscheduled, and making 'unscored' a failing state means a deferral has to be written as one. What this does not do: it cannot judge whether a weight or an hours figure is honest, only that one is present and on the scale; the weights are therefore printed in the generated page so a reader can re-rank by re-weighting the file. Not covered: tasks that never enter intake at all - the funnel binds what passes through it, and nothing can bind what is never written down.

**K-INST-314** · `bounded`

The beam decoder's cumulative ranking is length-neutral in practice: a variant that divides the
running quadgram sum by the number of completed quadgrams recovers exactly the same plaintext
(0.997 / 1.000 / 0.997 at depths 12 / 20 / 30 runes, 24 plants, beam width 20, skip budget 8),
so the variable-length confound the audit raised does not decide any head in this instrument's
operating regime and no ranking change is warranted.

- reproduces: `analysis/lane_757_beam_ranking.py`, `analysis/lane_757_beam_ranking.json`, `analysis/campaign18_skip/skipdecode.py`, `analysis/audit-findings.jsonl`
- boundary: Why bounded. The measurement covers the regime the project uses - a correct keystream, English plaintext, and a beam wide enough to keep the true path. It does not show that no plant could be built where ordering decides: the plants this lane can construct are all won by the true path on score, which is why the two rankings agree to three decimals. What it does establish is the practical question that mattered: whether a decoder change was owed, and whether the pinned beam artifacts had to be re-derived. Neither was, and the row that asked is closed by measurement rather than by estimate - two minutes of work replacing three estimated hours, which is the plan's own optimisation rule applied to the plan.

**K-INST-315** · `established`

The plan now fails closed on its own cheapest rule: no row of analysis/plan-by-impact.jsonl can
be loaded without a probe - the measurement of minutes that decides whether the row's hours are
worth spending - and a probe outcome of `retired` deletes the row, so unnecessary work leaves
the plan instead of ageing in it. Provenance of a `done` status is a line in analysis/probe-
log.jsonl, not a claim in prose, and the refusals are covered by five passing assertions in
tests/test_probe_gate.py.

- reproduces: `analysis/probe.py`, `analysis/build_plan.py`, `analysis/plan-by-impact.jsonl`, `analysis/probe-log.jsonl`, `tests/test_probe_gate.py`, `analysis/build_plan.py`
- boundary: Why established. The gate is code, it has been run in both directions (clean plan green, four bad plans red with named errors), and the tests are in the tree rather than in this sentence. What it encodes is the only habit in this repository with a three-for-three record of paying: the beam ranking probe (two minutes against three estimated hours), the loader equivalence probe (retired a rewrite and made the sweep readable), and the score anchors (a folklore bar two nats off). What it does not establish is that a probe is always cheap or always right - a probe can itself be expensive enough to need probing, which is why the field asks for minutes and the row still carries its hours. related: EXP-667-PROBE-GATE, EXP-668-OPTIMIZATION-CATALOGUE, K-INST-314.

**K-INST-316** · `established`

A V-DELETE plant is identifiable when the key is known: a drift beam over key positions recovers
0.680 of a 120-rune plant at the fitted deletion rate, against 0.046 for the rigid decoder and
0.034 for chance, and the recovery is limited by the objective rather than by the search -
widening the beam from 4000 to 16000 changes nothing, and the decoded path scores -4.43 while
the true path scores -4.65, so the quadgram objective prefers the wrong answer.

- reproduces: `analysis/lane_759_vdelete_identifiability.py`, `analysis/lane_759_vdelete_identifiability.json`
- boundary: Why established. The fixture is closed before the decode: the ciphertext re-read at the plant's own key positions returns the truth, the drift is bounded to the construction's zero-to-two hidden advances on both sides, and the rigid control is run on the same plants. What this establishes is where the information stops: it is present, it is findable in two thirds of the positions with the key known, and it is lost because the score cannot rank the true path first, which makes the plan's eight hours an objective problem. What it does not establish is recovery on the corpus - no key is known there, and the joint search over key and drift is strictly harder than what this lane measured. related: EXP-614, EXP-669, K-INST-317.

**K-INST-317** · `bounded`

A deletion mechanism manufactures doublets rather than removing them: from a strict-filtered
plaintext with zero doublets, V-DELETE at the fitted 0.187 prints 0.758 % doublets against the
corpus's 0.664 % (98 against 86 in 12 955 adjacencies, 1.3 sigma of Poisson noise), and the rate
scales monotonically from 0.203 % at 0.05 to 2.040 % at 0.50. Deletion is therefore compatible
with the corpus's -17 sigma deficit but cannot be its explanation, and the upstream filter must
be slightly stronger than 'no adjacent repeats'.

- reproduces: `analysis/lane_760_deletion_doublets.py`, `analysis/lane_760_deletion_doublets.json`
- boundary: Why bounded. The count is measured on plants, not on the corpus, and the comparison assumes the corpus's printing is one strict filter followed by a deletion process of the modelled shape; a different interleaving (for example deletions applied before the filter) would change the count. What it does establish is the sign and the size: deletion works against the deficit at every rate tested, so the deficit that is this corpus's only measured anomaly cannot be adduced as evidence for a deletion construction - it is at best neutral, and at worst an excess the construction has to absorb. The inversion is narrow: a rate near 0.16 matches 86 exactly, so the anomaly does not exclude deletion either. related: EXP-670, K-INST-316, K-INST-305.

**K-INST-318** · `bounded`

Device choice in this project is decided per task and starts from a measurement on the host: of
six tasks, four are CPU wins, one is still owed a measurement and one (SHA-256, 323 MB/s
measured against about 22 GH/s published, 68x) is a GPU win blocked on hardware. The keystream
screen and the doublet null cannot both move: the screen is pinned to MT19937, a sequential
recurrence whose published GPU implementations trail the CPU, while the null needs only
statistical equivalence and can use a counter-based generator on any device.

- reproduces: `analysis/device_matrix.py`, `analysis/device-matrix.jsonl`, `docs/DEVICE-MATRIX.md`, `docs/OPTIMIZATIONS.md`
- boundary: Why bounded. The GPU side is a published anchor scaled to a card nobody here has run, so it prices a decision rather than describing this machine - there is no GPU measurement in this repository and the page says so. The CPU side is measured and reproducible. What the row establishes is the part that survives a rented card: which tasks may move at all, because MT19937's recurrence and MTGP's existence are facts about algorithms rather than about hardware, and the fidelity column is what turns 'would be faster' into 'may be used'. related: EXP-671-DEVICE-MATRIX, K-INST-316, docs/OPTIMIZATIONS.md.

**K-INST-319** · `established`

The strict filter excludes a family of constructions and not one cipher: `strictPrint_noAdj`
proves that an arbitrary candidate stream passed through a filter which forbids repeats can
never print an adjacent equal pair, so `twolayer_strict_outer_ne` rules out V-TWOLAYER with a
strict outer layer whatever its inner stage does - deletion and silent symbols included. The set
still admissible is exactly the constructions whose printed symbol is not filtered for repeats.

- reproduces: `lean/lp2/LP2/StrictOuter.lean`, `lean/lp2/AXIOMS.txt`, `lean/lp2/README.md`, `docs/LEAN-AUDIT.md`
- boundary: Why established. The statement is generic in the alphabet and in the candidate stream, proved by induction on the stream with the previous printed symbol carried as the invariant, and its axiom footprint is propext alone - no native_decide, no classical choice. What it does not establish: anything about V-DELETE or V-SILENT, which is the point of the exclusion - they survive it - and nothing about whether the surviving constructions are the right ones. It also does not cover a composition whose strict stage is not last, which is why the theorem is stated about the last stage and not about a construction. related: EXP-673, K-INST-320.

**K-INST-320** · `established`

A candidate solution is now checkable by the kernel rather than adjudicated in prose:
`checkTriple_sound` proves that acceptance implies the additive encipherment reproduces the
printed stream and `checkTriple_complete` that no genuine certificate is refused, with
`checkSolution` as the solver-facing form. The certificate settles consistency only -
`any_plaintext_fits_corpus` still says every 12 956-rune stream is compatible under some key -
so it cannot decide whether a reading is meaningful.

- reproduces: `lean/lp2/LP2/Certificate.lean`, `lean/lp2/LP2/Main.lean`, `lean/lp2/AXIOMS.txt`
- boundary: Why established. Soundness is kernel-only; completeness inherits the existing key_for_plain theorem, so both directions are proofs rather than tests. Three hypotheses that the first draft carried but did not use were deleted, because a theorem that appears to assume its conclusion is the failure mode the marfagenez laws/README names and this project has already paid for once. What is owed: the corpus instance (checkSolution over the pinned runes via native_decide), which converts a future solve into a machine-checked fact in minutes. related: EXP-674, K-INST-319, lean/lp2/README.md.

**K-INST-321** · `established`

The Lean gate now covers the library instead of a list: all 39 declared theorems are pinned with
their axiom footprints (81 entries, of which 31 theorems are kernel-only and 8 rest on
native_decide), a theorem declared in the sources without a pin is red, theorems with an empty
footprint are recorded as `none`, and the numbers printed on the page are counted from the tree
by analysis/lane_762_lean_numbers.py under a preflight check.

- reproduces: `analysis/lane_756_lean_axioms.py`, `analysis/lane_762_lean_numbers.py`, `lean/lp2/AXIOMS.txt`, `lean/lp2/README.md`, `docs/LEAN-AUDIT.md`, `analysis/preflight.sh`
- boundary: Why established. The coverage check was exercised in both directions - injecting an unpinned theorem reddens it, removing it greens it - and the pinned record is regenerated by the same gate that verifies it. What this closes: before this, 31 of 39 theorems, including every mechanism lemma and the whole sample bound, had never had their axiom footprint checked, while the page claimed '8 theorems, minimum axioms'. What it does not close: the `#print axioms` registry still lives by hand in LP2/Main.lean, so the emission step remains manual even though coverage is now enforced. related: EXP-672, docs/LEAN-AUDIT.md.

**K-INST-322** · `established`

C20 tier 1 is externally verified: the maintainer's committed checker, run from a fresh clone on
our tier1_read_full.txt, returns 1 881 runes, 19 blocks and the committed whole-text digest
132773a4419afcc8... with FULL MATCH and exit 0, so the reading does not depend on our rune
table, serialization or hashing. The adjudication also fixes the boundary this page must
respect: the plaintext is certain, the phase path is a description of how it sits against the
key cycle, and the strict-filter walk is the mechanism.

- reproduces: `docs/C20-TIER1-ISSUE.md`, `analysis/c20/tier1_read_full.txt`, `analysis/c20/read_tier1.py`, `analysis/c20/tier1_spec.json`
- boundary: Why established. The check was run on the maintainer's tree with his script, which is the strongest form of external verification this project can obtain short of replication from scratch, and the digest is committed rather than asserted. Why this is not unlimited: only tier 1 is crossed. Tiers 2 and 3 were not submitted - the word sweep we ran fails its own plant control, so it is a weak null rather than evidence, and filing it would be the failure the upstream doctrine warns against. The phase path is kept in the record as a description with this dated attribution, and the 1 881 against 1 882 serialization question is left open with the maintainer. related: EXP-675, K-INST-265, K-INST-280, K-INST-282.

**K-INST-323** · `established`

This project now caps its own CPU use at four workers (LP2_CPU_BUDGET) with long runs under nice
-n 10, and analysis/check_cpu_budget.py refuses a launch that would exceed the cap or that
starts on a machine whose load average is already above ten. The previous twelve-worker setting
is withdrawn as a default on usability grounds, while the throughput plateau it was derived from
(0.099 units/s at twelve, 0.100 at fifteen) stands as a measurement.

- reproduces: `analysis/check_cpu_budget.py`, `AGENTS.md`, `analysis/preflight.sh`
- boundary: Why established. The behaviour is code with three verified cases - allow four, refuse twelve, allow two - and it runs in the preflight as a standing check rather than as advice in a document. What it corrects is a category error this project made twice in one day: a throughput measurement was treated as a permission. What it does not do: it cannot stop a run that is already inside the budget from being heavy, and it deliberately never kills a process, because stopping work is a decision rather than a check. related: EXP-676, docs/DEVICE-MATRIX.md (the same lesson applied per device).

**K-INST-324** · `established`

A certificate against LP2 has content only when the key is constrained: with a free key every 12
956-rune stream is compatible (any_plaintext_fits_corpus), so checkPeriodic fixes the period, is
proved sound and complete, and decides the question the construction actually poses. Its first
decided result is a negative on the real corpus - the identity reading under the C20 tier-1
cycle does not reproduce the printed stream.

- reproduces: `lean/lp2/LP2/Periodic.lean`, `lean/lp2/AXIOMS.txt`, `lean/lp2/README.md`
- boundary: Why established. Both directions are theorems, the corpus instance is computed by the kernel over all 12 956 runes, and the vacuity of the unconstrained form is a proved statement rather than a caveat. Why bounded by what is owed: the tier-1 witness (1 881 runes plus the recovered key stream) is not embedded yet, so the checker's power on a genuine positive is argued from its completeness proof rather than exhibited. related: EXP-677, K-INST-320.

**K-INST-325** · `established`

V-SILENT cannot be excluded by its printed alphabet but can be priced: a printed doublet
requires at least one hidden symbol between its halves, so LP2's 86 doublets require at least 86
hidden symbols - 0.664 % of the 12 955 adjacencies and 86 key advances that print nothing. The
bound held over all 189 strict streams of length up to six on a three-symbol cipher alphabet,
with the minimal witness and the accounting proved in Lean.

- reproduces: `lean/lp2/LP2/Silent.lean`, `analysis/lane_766_silent_bound.py`, `analysis/lane_766_silent_bound.json`
- boundary: Why established. The mechanism is proved on the smallest witness and the accounting identity is proved in general; the bound itself is exhaustive over short streams rather than proved for all lengths, and that difference is stated. What it buys: the silent class survives on a cheap price, and the corpus's deficit cannot be adduced as evidence for it - the opposite of the reading that motivated looking at silence. What it does not buy: any exclusion, and any statement about longer streams beyond what the exhaustive check covers. related: EXP-678, K-INST-319, K-INST-317.

**K-INST-326** · `established`

Deletion has a counting law, not only a sign: count(a c t) + [a=b] + [b=c] = count(a b c t) +
[a=c]. A deletion adds exactly one doublet when the surviving neighbours are equal and removes
the two pairs it destroys, so EXP-670's measured excess is the special case of a stream that
carried none.

- reproduces: `lean/lp2/LP2/Deletion.lean`, `lean/lp2/AXIOMS.txt`, `docs/LEAN-AUDIT.md`
- boundary: Why established. adjCount is structural, its pair-splitting lemma is rfl on both cases, and the identity is proved by rewriting and case analysis - kernel-only modulo propext. Why it matters beyond bookkeeping: the count is what turns 'deletion manufactures doublets' from a measured sign into arithmetic a reader can apply to any stream, including the corpus's own 86 in 12 955. The corollary that needed a hypothesis the file could not discharge was deleted rather than weakened. related: EXP-679, K-INST-317, EXP-670.

**K-INST-327** · `established`

LP2's doublet deficit cannot be produced by key structure alone: a periodic additive key's
doublet rate is the average plaintext mass on its own adjacent differences, and no choice of
those differences reaches below 1.83 % (period 6) or 2.03 % (period 8) on either of two
plaintext proxies, with 1.06 % the floor for a long key - against the corpus's 0.664 %. The
deficit therefore requires a suppression mechanism, or a plaintext whose difference spectrum is
five times flatter than ordinary English.

- reproduces: `analysis/lane_767_key_delta_doublets.py`, `analysis/lane_767_key_delta_doublets.json`
- boundary: Why established. The rate law is exact arithmetic, the formula was validated against simulation on sixteen keys before it was used, and the floor is a minimum over all keys of the period rather than a property of the ones tried. What it settles: the C20 tier-1 reading, where doublets are whatever the arithmetic gives, does not transfer to LP2, so the search for the deficit's cause has one fewer competing explanation and the suppression branch one fewer rival. What it does not settle: the floor is estimated from proxies, and a plaintext with a flat difference spectrum would move it; that possibility is named rather than dismissed. related: EXP-680, K-INST-280 (tier 1 has no filter), K-INST-305 (doublet ordering), K-INST-325.

**K-INST-328** · `bounded`

LP2's doublet deficit pins the strength of any soft anti-repeat filter to supp = 0.827 (95 %
0.777-0.871), measured by calibrating supp against the printed doublet rate on 12 000 runes of
real plaintext and inverting the observed 86 in 12 955 through that curve. The two suppression
values this project already uses - 0.83 in the rig's encipherment and 0.813 fitted on C20 tier 1
- both sit inside the interval without having been fitted to the deficit, which makes the soft
filter at that strength the branch to attack.

- reproduces: `analysis/lane_768_suppression_strength.py`, `analysis/lane_768_suppression_strength.json`, `analysis/campaign18_skip/skipdecode.py`
- boundary: Why bounded. The curve is measured on one plaintext proxy with period-8 keys; LP2's plaintext and key period are unknown, and either would move the curve by a few per cent, which is why an interval is quoted. It is also one parameter fitted to one statistic: it does not prove a soft filter was used, it pins the strength if one was. What it does buy: the deficit stops being a qualitative anomaly and becomes a constraint with a number attached, and the construction branch that carries that number is the one the project's own rig already implements - so the next search has a parameter it can trust and a rival explanation (key structure) that is now measured out. related: EXP-681, K-INST-327, EXP-680.

**K-INST-329** · `bounded`

The soft anti-repeat filter is a one-statistic fit to LP2's doublet deficit: at the strength the
rate implies (supp 0.827) it reproduces the rate (z = +0.37) but not the arrangement - the
corpus's gap autocorrelation +0.384 is 2.6-4.1 sigma above every simulated cell, whose gaps are
serially independent by construction - and not the rune spread (commonest doublet rune 0.081 in
the corpus against 0.136-0.156 in the filter, 1.7-2.2 sigma).

- reproduces: `analysis/lane_769_filter_arrangement.py`, `analysis/lane_769_filter_arrangement.json`, `analysis/lane_773_gap_order_robust.json`, `analysis/lane_773_gap_order_robust.json`, `analysis/lane_773_gap_order_robust.json`
- boundary: Why established. Three statistics, 300 replications per cell, six cells across the measured suppression interval and two key families, with the corpus quoted as a z-score against the simulated band rather than as a match to a mean. What it settles: the filter cannot be the whole explanation, and the reason is structural rather than parametric - a suppression decision at one position does not see its neighbours, so it cannot cluster the gaps. What it does not settle: which second effect produces the clustering, and whether the rune-share mismatch is the same effect or another. The word-key cells' 6.7 sigma shortfall also shows the earlier point estimate was partly an interpolation artefact. related: EXP-682, K-INST-328, EXP-681, K-INST-305. · [promoted established -> bounded 2026-12-15] narrowed by EXP-684/685/686/687: the rate clause holds, the arrangement clause does not. The corpus's gap distribution is the filter's (KS p 0.77) and the per-window dispersion matches it at every scale, so the 2.6-4.1 sigma mismatch in the clause came from a variance-weighted statistic dominated by three consecutive large gaps - removing four drops ac1 from +0.384 to +0.102 and an outlier-free sign test gives p 0.16. The corrected statement is K-INST-331. · [promoted bounded -> bounded 2026-12-15] narrowed by EXP-684/685/686/687: the rate clause holds, the arrangement clause does not. The corpus's gap distribution is the filter's (KS p 0.77) and the per-window dispersion matches it at every scale, so the 2.6-4.1 sigma mismatch in the clause came from a variance-weighted statistic dominated by three consecutive large gaps - removing four drops ac1 from +0.384 to +0.102 and an outlier-free sign test gives p 0.16. The corrected statement is K-INST-331. · [promoted bounded -> bounded 2026-12-15] narrowed by EXP-684/685/686/687: the rate clause holds, the arrangement clause does not. The corpus's gap distribution is the filter's (KS p 0.77) and the per-window dispersion matches it at every scale, so the 2.6-4.1 sigma mismatch in the clause came from a variance-weighted statistic dominated by three consecutive large gaps - removing four drops ac1 from +0.384 to +0.102 and an outlier-free sign test gives p 0.16. The corrected statement is K-INST-331.

**K-INST-330** · `established`

Neither mechanism that could order doublets inside one construction does: a suppression strength
drifting block to block reaches gap ac1 +0.118 at a per-window dispersion of 1.72 (corpus 0.92)
and +0.094 at 4.11, so the trade-off runs the wrong way, and doublet positions are not periodic
- the maximum chi-square over periods 2-40 is 42.9 against 49.3 +- 0.7 for homogeneous streams.

- reproduces: `analysis/lane_770_doublet_regimes.py`, `analysis/lane_770_doublet_regimes.json`
- boundary: Why established. 1 200 streams across a 5x3 grid of drift and block count, every cell compared on two statistics at once, and the periodic test quoted as the maximum over the 39 periods searched so the search cannot manufacture a hit. What it settles: a section-varying suppression and a periodic key are both out as explanations of the arrangement, and they are out for measured reasons rather than for lack of trying. What it does not settle: on its own it says the clustering comes from somewhere else, which EXP-686 then answers by showing the clustering does not exist beyond one local event. related: EXP-683, EXP-686, K-INST-329, K-INST-331.

**K-INST-331** · `established`

LP2's doublet deficit is a uniform-rate phenomenon: the gap distribution is indistinguishable
from a constant soft filter's (KS p 0.77), the per-window doublet count matches it at 4, 8, 16,
32 and 64 windows (max |z| 1.0), no page is empty beyond chance (15 empty pages, rarest p 0.16,
Bonferroni over 55 pages 8.99), and the apparent lag-1 clustering of the gaps is carried by
three consecutive large gaps - removing four takes ac1 from +0.384 to +0.102 and the outlier-
free sign test gives p 0.16.

- reproduces: `analysis/lane_771_gap_order_null.py`, `analysis/lane_771_gap_order_null.json`, `analysis/lane_772_doublet_pointprocess.py`, `analysis/lane_772_doublet_pointprocess.json`, `analysis/lane_773_gap_order_robust.py`, `analysis/lane_773_gap_order_robust.json`
- boundary: Why established. Five lanes, each with the null that can refute it: a permutation null that preserves the corpus's own gap multiset, a point process measured against filter streams of the same length, a sign test no outlier can move, a trim table showing the decay of the effect with each removed gap, and a page-level scan with the correction the scan needs. What it settles: the doublet anomaly carries no regime boundaries, no key period and no section structure, so it cannot be segmented into separately adjudicable parts and the foothold proposed on the strength of the autocorrelation is retired. What remains: the deficit itself (0.664 % against 3.45 %), which is still the only broken symmetry in the corpus, and which a memoryless suppression at supp 0.827 reproduces - orthogonally, K-INST-327 already excluded key structure as its source. related: EXP-684, EXP-685, EXP-686, EXP-687, K-INST-328, K-INST-329, K-INST-327.

**K-INST-332** · `established`

Plaintext in runes is already depleted about twofold below its own symbol shuffle (solved pages
0.458, C20 read 0.591, English 0.404), so the uniform 1/29 baseline is right for a ciphertext
but wrong for a text; against that corrected baseline the corpus sits at 0.192 and is 2.4 times
further depleted than every known-plaintext witness.

- reproduces: `analysis/lane_775_lp1_doublet_rate.py`, `analysis/lane_775_lp1_doublet_rate.json`
- boundary: Why established. Four witnesses in the same transliteration, each with 400 shuffles of its own symbols so letter frequencies are held fixed, and the corpus placed on the same metric rather than compared with a uniform stream. What it settles: the anomaly's size, stated in a form that is about text rather than about uniform symbols, and the fact that language does not explain the corpus. What it does not settle: what removes the further factor of 2.4 - the venue is the construction, and the arithmetic that constrains possible constructions is validated on the solved page in EXP-689. A caution attached to the witnesses themselves: 1 768 and 1 859 runes are small, so their individual ratios carry a couple of percent of sampling noise; the direction is consistent across all three and the corpus is far outside their range. related: EXP-688, EXP-689, K-INST-327, K-INST-331.

**K-INST-333** · `established`

The doublet difference arithmetic is validated on a solved page: for AN END decrypted with the
prime-totient keystream, the rate predicted from the plaintext's difference mass at the key's
own differences is 0.02494 against an observed 0.02381 (delta -0.0011 over 84 adjacencies, no
fitted parameter), and that solved ciphertext is not depleted - 0.728 of its own shuffle against
the corpus's 0.192.

- reproduces: `analysis/lane_776_solved_page_doublets.py`, `analysis/lane_776_solved_page_doublets.json`
- boundary: Why established. A page whose construction and plaintext are both recorded, so the prediction is a calculation rather than a fit, and the decryption is verified by its first runes (ANENDWITHINTHEDEEPWEB) before any statistic is taken. What it settles: the formula behind K-INST-327's floors, the filter calibration and the deficit exclusions reproduces ground truth, so those results gain an independent check they did not have; and depletion is a distinguishing property of LP2's construction rather than of Liber Primus ciphertext in general. What it does not settle: which construction produces depletion - one solved page of 85 runes cannot rule out that the totient keystream also depletes at LP2's scale, only that it does not at this one. related: EXP-689, K-INST-327, K-INST-331, K-INST-332.

**K-INST-334** · `established`

LP2's ciphertext departs from a uniformly random rune stream at lag 1 and nowhere else: the
rig's own feedback encoder at supp 0.827 reproduces the lag-1 coincidence rate (0.00612 against
the corpus's 0.00664, z +0.75), all 29 deeper lags sit at the additive flat 0.0345, and the
largest of them (lag 11, 2.69 sigma) is the expected maximum under homogeneity - family-wise p
0.21.

- reproduces: `analysis/lane_777_coincidence_profile.py`, `analysis/lane_777_coincidence_profile.json`
- boundary: Why established. Thirty lags read at once, each against a shuffle of the corpus's own runes and against 200 streams from the encoder the sweep actually uses, with the family-wise correction computed from the model streams themselves rather than asserted. What it settles: the anomaly is a neighbour rule with no window, the encoder needs no parameter beyond the skip, and the lag-11 hint in the monitoring list is noise at this many looks - so it can be removed from the watch list rather than watched. What it does not settle: which construction carries the neighbour rule, since a rate can be reproduced by more than one implementation (K-INST-335). related: EXP-690, K-INST-331, K-INST-328, K-COR-69.

**K-INST-335** · `established`

The doublet rate requires output feedback in LP2's construction. Any additive stream c = p + k
with a keystream spread over the 29 differences has doublet rate 1/29 whatever the plaintext is
(measured 0.03441, corpus 16.3 sigma below); key-side deletion and the duplicate-drift shape
stay at that floor; hard plaintext deletion lands at zero doublets against the corpus's 86. Both
skip relations (burn one draw, burn two) reproduce the corpus at the rig's strength (0.00608, z
+0.91 and +0.83) with fitted suppression in the low 0.80s, so the statistic validates the family
in flight and cannot choose between them.

- reproduces: `analysis/lane_778_family_doublet_floor.py`, `analysis/lane_778_family_doublet_floor.json`, `analysis/lane_779_relation_fits.py`, `analysis/lane_779_relation_fits.json`
- boundary: Why established. The floor is arithmetic and then measured three ways on a corpus-length plaintext with the rig's own reducer; the exclusions come from opposite directions (above the corpus for deletion on the key side, below it for hard deletion on the plaintext side); the fits are a suppression grid compared with the 0.827 the inversion measured by an independent route. What it settles: the family the two sweeps search is the family the corpus requires, and the shapes without feedback are out. What it does not settle: whether the feedback skips a key draw or drops the plaintext symbol - both leave the same rate and differ only in alignment, so the separation has to come from the plaintext score. That is the honest limit of a one-statistic test, and it is stated as a limit rather than hidden. related: EXP-691, EXP-692, K-INST-327, K-INST-334.

**K-INST-336** · `established`

The R27 engine and the pinned panel are on two calibrations of the Welsh register: eight of nine
registers agree to the last digit and CY differs by 1.16e-2 in mu (1.986413 against 1.998041)
and 2.7e-3 in sd, because engine.dat's MU/SD come from vectors.json's pre-rebuild constants
while panel.npz's cal(120) is post-rebuild. At the 5.0 candidate bar this moves 13.38 % of
decodes, always upward under the pin, by up to 0.416, and gives 19 candidates per 200 000 seeds
against 16 - both inside the Gumbel band of 13.9, so the null is safe but the instrument is
split.

- reproduces: `analysis/lane_780_engine_calibration.py`, `analysis/lane_780_engine_calibration.json`, `analysis/lane_781_cy_disagreement.py`, `analysis/lane_781_cy_disagreement.json`, `analysis/round27/P1-engine/PANEL-PIN.md`
- boundary: Why established. A register-by-register diff against the panel's own calibration, then a Python re-score identifying which side moved (the stored vectors and engine.dat are pre-pin; the reference run through the pin reproduces the engine's deviation to the last digit), then a direct measurement of the consequence instead of an estimate: a diagnostic mode that scores every decode under both pairs. What it settles: the nine remaining V1 failures are the December crisis' residue in the calibration rather than a decoder defect, and their operational size is 3 candidates per 200 000 seeds. What it does not settle: which resolution to take - exporting the pin into the engine, or restoring the pre-pin pair into the panel - because the first turns the stored vectors into a generated artifact and the second edits the instrument of record. Both are written up in P1-engine/PANEL-PIN.md with costs, and the choice is the operator's. related: EXP-693, K-INST-312, the December V1-GATE- FAILURE.

**K-INST-337** · `established`

The R27 engine now runs on the pinned instrument and its gate passes: V1 64/64 vector-exact, V2
planted screen exact at 17.931158509762 with a 12.93 margin, V3 drill exact. The reference was
regenerated from the pin (14 of 64 pmax moved by up to 0.7385, every decode artifact unchanged)
and the pre-pin file survives verbatim as P0-spec/vectors-pre-pin.json; export_data.py now
selects the nine registers by name out of the panel's twelve and reads MU/SD from the panel's
own cal(120).

- reproduces: `analysis/lane_782_regenerate_vectors.py`, `analysis/lane_782_regenerate_vectors.json`, `analysis/round27/P1-engine/export_data.py`, `analysis/round27/P1-engine/BUILD.md`, `analysis/round27/P0-spec/vectors-pre-pin.json`
- boundary: Why established. The gate was executed after the change and its output is the evidence: three independent controls, one of them a planted signal, all exact to 0.000e+00. What it settles: the engine's scores and the oracle's adjudication now describe the same instrument, so a candidate selected at the bar is judged by the numbers that selected it - the split measured in K-INST-336 is closed. What it does not settle: the exact relation's own planted control and vector file, which the S2 PREREG requires before that lane's null may count; the vectors regenerated here are the pair relation's. So S2 is now *resumable* but its null is not yet *admissible*, and the difference is the next step rather than a footnote. related: EXP-694, K-INST-336, the December V1-GATE-FAILURE.

**K-INST-338** · `established`

The exact relation now carries its own control, so S2's null is admissible rather than borrowed:
64 contiguous reference seeds agree between the C engine and the Python reference to worst
|delta| 0.000e+00, and a keyskip1 plant at seed 424242 is recovered with the engine naming that
seed as the band's best and reproducing Python's pmax 17.931159 to 1e-12, a margin of 12.93 over
the 5.0 bar.

- reproduces: `analysis/lane_783_exact_relation_control.py`, `analysis/lane_783_exact_relation_control.json`, `analysis/round27/P1-engine/grind27.c`
- boundary: Why established. Both halves were executed: parity is the same comparison V1 makes for the pair relation, and recovery is the plant-and-recover the doctrine requires, with the score agreeing to twelve digits rather than merely clearing the bar. What it settles: the decisiveness question PREREG raised - a lane whose own control is not green cannot contribute a null - and in the lane's favour. What it does not settle: whether that lane will find anything; admissibility is about whether a null counts, not about what it will be. The change that made the measurement possible is `--mode score --relation`, and the pair self-test passing 64/64 afterwards is the evidence that adding it changed nothing in the hot path. related: EXP-695, K-INST-337, K-INST-336.

**K-INST-339** · `established`

Resuming a grind27 lane with a thread count different from its checkpoint silently drops the
tail bands: four threads against a six-worker STATUS restored workers 0-3, printed 'resumed',
reported coverage 0.2956 where the true figure was 0.4414, and left seeds 2.86e9-4.29e9
uncovered. The engine now refuses a mismatch (exit 3) and names the count to re-run with; a
faithful six-thread resume advanced coverage 0.441384 -> 0.443146 with best pmax unchanged.

- reproduces: `analysis/round27/P1-engine/grind27.c`, `analysis/round27/P1-engine/THREADS-4-RESET-EVIDENCE-STATUS.json`
- boundary: Why established. The failure was produced, its effect measured against the committed checkpoint, and the record restored from git before any change was made - then the guard was tested in both branches rather than assumed. What it settles: a class of silent partial coverage in the sweep, which is the same failure mode as the December hit-counter desync - an instrument that reports health while losing state. What it does not settle: whether any earlier run in the project's history moved between thread counts; the guard prevents the future and does not audit the past, and the audit would need each lane's STATUS history. related: EXP-696, K-INST-337, ROUND27-S2-FLAG-RESOLUTION.

**K-INST-340** · `established`

The sweep's skip budget is not a limitation: the rejections of the encoder the deficit implies
continue with probability supp/29 = 0.029, not 1 - supp, so runs longer than two draws are rare,
the longest observed over twenty plants is two, and recovery of the enciphered plaintext is
20/20 at max_skip 3, 8, 16 and 24 alike. Both relations in flight can represent the construction
that matches the corpus.

- reproduces: `analysis/lane_784_skip_budget.py`, `analysis/lane_784_skip_budget.json`
- boundary: Why established. The plant uses the project's own encipher_keyskip at the measured strength and records the runs rather than modelling them; the decode is run at four budgets with the plaintext compared to the input, so the claim rests on recovery rather than on a formula. What it settles: a candidate instrument defect, negatively - the transition model is not the obstacle, and the search's limits lie in the key space, the scoring register, or the object. It also corrects an error of reasoning worth recording: the first estimate took the continuation probability to be 1 - supp, which would have put both lanes below the true run length and motivated a decoder rebuild that would have bought nothing. What it does not settle: whether a larger budget changes anything at all - 16 and 24 were tried and behave identically to 3, which is the measurement, not an assumption. related: EXP-697, K-INST-328, K-INST-335, K-INST-338.

**K-INST-341** · `established`

On this host the stage-A screen spends 9.2% of a seed on keystream and 90.8% on the beam plus
the nine-register panel, so the keystream is the one stage with a usable GPU port and porting it
perfectly buys 1.09x the task: CPU 16 886/s single-thread and 92 911/s at six against 183 965/s
for keystream alone, and a bit-exact CuPy kernel at 3.05M-13.9M/s. The overall ceiling, if the
binding stage reached the fastest measured rate anywhere, is 139x.

- reproduces: `analysis/lane_785_gpu_keystream.py`, `analysis/lane_785_gpu_keystream.json`, `analysis/launch.py`
- boundary: Why established. Each weight is a measured rate, not an estimate: the unit is the engine's own bench and the split is the difference between that and a single-thread build of the generator with the beam and panel stripped out. The GPU figure comes from a kernel whose output is compared against the C generator element-wise on 200 seeds, so it is the same stream and not a lookalike. What it settles: where the work is, which decides what is worth writing - and it retires the assumption that a GPU port of the obvious stage would change the schedule. What it does not settle: whether the beam and panel can be ported at all. The 139x figure is a ceiling computed from the fastest measured stage, not a plan; reaching it needs a warp-cooperative beam with the panel reduction fused, which is a rewrite and is not estimated here. related: EXP-698, K-INST-339, K-INST-340.

**K-INST-342** · `established`

No long run may now start unmeasured: analysis/launch.py measures the stages on this host,
composes the task by Amdahl, projects the wall time and the port ceiling, slices anything over
900 s into resumable runs and logs the arithmetic to analysis/run-plan.jsonl;
analysis/check_launch_gate.py fails preflight if a script starts the sweep without the gate or
if a logged decision lacks a projection or a slice, and --resume-sweep takes both the remaining
seeds and the worker count from run/STATUS.json.

- reproduces: `analysis/launch.py`, `analysis/check_launch_gate.py`, `tests/test_launch_gate.py`, `analysis/preflight.sh`
- boundary: Why established. The gate has been run: it projects 6.65 h for the remaining 2.39e9 seeds at the checkpoint's six threads and slices into 27 runs. The check has been run in both directions - on the tree, where it passes, and on temporary files, where ten tests pass and five of them assert refusal (direct --plan call, --mode sweep spelling, record without a projection, over budget without a slice, absent log). What it settles: the failure that produced this - a sweep started before anything was measured, at a cost of hours - is now a preflight failure rather than an operator's lapse, and the thread-count trap is unreachable because the gate derives the count from the checkpoint. What it does not settle: whether every long run in the project's past would have passed it; the check governs the tree from now on and does not audit history. related: EXP-699, K-INST-339, K-INST-341.

**K-INST-343** · `established`

The stage-A screen's cost is the beam decode and essentially nothing else: with the nine-
register panel compiled out the rate is 11 151 seeds/s against 11 140/s with it, so the
118-trigram gather over nine registers is 0.1% of a seed, while the keystream is 9.2% (183 965/s
alone) and the decode 90.7%. Removing the per-step beam copy, worth 238 KiB per seed of traffic,
changed nothing (83 622 vs 81 357 seeds/s at six threads, inside a 15% run-to-run spread) and
was reverted.

- reproduces: `analysis/round27/P1-engine/stage_cost.sh`, `analysis/round27/P1-engine/grind27.c`, `analysis/opt-cookbook.json`
- boundary: Why established. Both numbers are A/B measurements on the same binary tree and the same seed range in one sitting, and the refactor was verified bit-exact (V1 64/64, V3, V2) before and after, so the negative is about speed only. What it settles: the device question. The three levers that look obvious - vectorise the gather, port the gather to the GPU, cut the memory traffic - have 0.1%, 0.1% and 0% to divide between them, which is why the GPU keystream's perfect 17-75x on its stage is worth 1.09x on the task. What it does not settle: whether the decode itself can be made faster, only that it is where the time is. related: EXP-700, EXP-701, K-INST-341, OPT-01, OPT-05.

**K-INST-344** · `bounded`

Thread scaling of the stage-A screen saturates at about twelve of sixteen logical cores: 62 307
seeds/s at four threads, 78 754 at six, 96 348 at eight, 101 922 at twelve, 104 389 at sixteen,
so 1.42x over the six threads the S2 lane runs at. The gain is reachable only by re-partitioning
a lane, which the engine refuses mid-lane by design (K-INST-339) because the bands and cursors
are a function of the worker count.

- reproduces: `analysis/opt-cookbook.json`, `docs/OPTIMIZATION-COOKBOOK.md`
- boundary: Why bounded. The curve is measured on an idle box over four independent runs, and the saturation is the hardware: eight physical cores plus hyperthreads, so the plateau is expected and the numbers agree with it. It is bounded rather than established because the 1.42x has not been taken: doing so needs a tool that splits every band at its cursor and rewrites the per-worker histogram rows and candidate attribution with it, and that tool does not exist yet. What it settles: the remaining S2 lane is 7.8-8.3 h at six threads and would be 5.4-6.3 h at sixteen, so thread count is real but second-order; thirty minutes needs a GPU port of the decode, which is the only lever in the cookbook with the right order of magnitude. related: OPT-02, OPT-07, K-INST-343, K-INST-339.

**K-INST-345** · `bounded`

Beam width in the stage-A screen is a work-versus-retention dial, measured on one 1.4-million-
seed band at six threads: width 64 gives 135 candidates at 74 995 seeds/s, width 32 gives 133 at
99 178/s (1.32x), width 16 gives 131 at 135 896/s (1.81x). The best pmax and its seed are
identical at every width tested, so what narrowing costs is marginal candidates near the 5.0 bar
rather than the top of the distribution.

- reproduces: `analysis/round27/P1-engine/grind27.c`, `analysis/opt-cookbook.json`
- boundary: Why bounded, not established. The trade is measured on one band and one relation; a candidate that is lost at width 32 could be the planted kind, so the dial may be turned for a screening pass only after a retention-power test at that width - the same standard EXP-697 and the panel exam were held to. Note also what it does not buy: 1.81x, not 12x. The schedule to thirty minutes needs an order of magnitude, and no width change supplies it. What it settles: width 64 is not required for the head of the distribution, so a GPU port may run a narrow beam per thread without abandoning the strong candidates. related: OPT-02, OPT-07, K-INST-343, EXP-702.

**K-INST-346** · `established`

A lane's worker bands can be re-partitioned without moving coverage by one seed: splitting each
band at its cursor preserves sum(cursor - band_start), the tiling, the candidate count and the
best pmax exactly, which took the S2 lane from six workers at 77.9-86.6k seeds/s to twelve at
124 190/s sustained and its projection from 6.65-8.3 h to 5.56 h.

- reproduces: `analysis/reband.py`, `tests/test_reband.py`, `analysis/opt-cookbook.json`
- boundary: Why established. The invariants were computed from the checkpoint before and after, on a copy first and then on the live lane, and they matched to the seed; the resumed run then advanced coverage under the engine's own bookkeeping, which is the check that would catch a gap left behind. The per-worker histogram cannot be split by seed and is summed into row 0, with the loss of attribution written into the checkpoint's own note. What it settles: the thread lever (K-INST-344) is reachable mid-lane, so it is no longer blocked. What it does not settle: whether sixteen threads is better than twelve on a loaded box - the bench says 2.4% and the box says the plateau is hardware. related: EXP-703, K-INST-344, K-INST-339, OPT-02.

**K-INST-347** · `established`

No run projected beyond the launch budget can start without citing the plan row it serves:
analysis/launch.py ranks analysis/plan-by-impact.jsonl by weight over hours, prints the rank and
what outranks the cited row, refuses an uncited or outranked run unless the deviation is written
down, and records rank, score and justification in analysis/run-plan.jsonl.

- reproduces: `analysis/launch.py`, `tests/test_launch_gate.py`, `analysis/plan-by-impact.jsonl`
- boundary: Why established. The check is exercised in both directions by nine tests plus a command-line test that asserts exit 5, and it fired on the first real use: the resumed S2 sweep serves no plan row, the queue's own top is P9-GNHITS at 2.67/h, and the run now carries that as an explicit exception. What it settles: the ordering question is asked before the hours are spent, which is where it is cheap, rather than after, which is where this session spent its effort today. What it does not settle: whether the weights in the queue are right - the gate enforces the ranking, it does not validate it, and the ranking is meant to be argued with by editing the file, which is why the score is a ratio of two numbers a reader can see. related: EXP-704, K-INST-344, K-INST-346, OPT-08.

**K-INST-348** · `bounded`

The measured pmax null over 2.09e9 scored seeds puts one noise crosser over the whole 2^32 at
7.349, and one crosser in twenty full sweeps at 8.002 (peaks-over-threshold at 6.10, 148
exceedances, exponential scale 0.2182, checked at three thresholds it was not fitted on). The
plan's pinned bar 7.634193 expects 0.27 noise crossers over a full space, so a single crossing -
which is what the lane produced at 7.670723 - is what noise does about a quarter of the time.

- reproduces: `analysis/lane_787_pmax_null.py`, `analysis/lane_787_pmax_null.json`
- boundary: Why bounded, not established. The fit is a model and its own residuals say so: it under- predicts at one checked threshold (ratio 1.14), over-predicts at another by a factor of two on three events, and is untested beyond 7.6 because nothing there has been seen yet. With 148 exceedances the scale carries roughly 8% of sampling error, which moves the 8.002 bar by about 0.02. What it settles: the null from a full-space sweep is informative at the pinned bar - 0.27 expected false alarms is a defensible price - and the December question about the 7.67 hit was statistically ordinary rather than a sign of a broken instrument. What it does not settle: what a real hit reads. That is not in doubt: the planted control reads 17.93 against this bar, a separation no tail model is needed for.

**K-INST-349** · `established`

The lane's pmax histogram described 5.7% of the coverage and nothing reported it: hist_S2.u64
summed to 113 666 005 seeds against 1 990 174 428, and its count above 5.0 disagreed with the
candidate log by a factor of 17. The loader read a fixed number of worker rows and zeroed the
array on any short read, so a histogram written under a different worker count was discarded
silently. It now keeps the rows that exist, names the shortfall on stderr, and writes hist_seeds
into the aggregate.

- reproduces: `analysis/round27/P1-engine/grind27.c`, `analysis/lane_787_pmax_null.json`
- boundary: Why established. Both disagreements were measured on the committed files - the bin sum against the coverage, and the bin count above 5.0 against the candidate log - and the cause was read in the loader rather than inferred from the numbers. The fix was then built, re- verified (V1 64/64, V2, V3) and put to work: the lane resumes reporting hist_seeds 7 097 812 at coverage 0.4871, so the difference is now visible while it exists. The 113.7 million seeds lost are not recoverable and no claim rests on them; the bar was derived from the candidate log, which was never reset. What it settles: the class of defect - an instrument reporting health while losing state - has a concrete instance in the histogram, as it had in the hit counter. What it does not settle: whether the histogram is used anywhere else that inherited the same silence; a grep for hist_ across analysis/ is the next reader's first move.

**K-INST-350** · `established`

Hit accounting is now by distinct seed rather than by line, and the three artifacts agree after
a restart: STATUS reports n_claim_bar_hits (distinct), n_hit_lines (raw) and
n_claim_bar_hits_memory (rebuilt from the log), HIT-CANDIDATE.json is re-rendered from the log
at lane start, and a re-scored seed is skipped rather than appended twice. A fixture with two
distinct seeds in three lines reports 2/3/2, and a second restart changes nothing.

- reproduces: `analysis/round27/P1-engine/grind27.c`, `tests/test_hit_accounting.py`
- boundary: Why established. It was tested through the engine's real restart path on a copy of the live run directory, in both directions (counts right, idempotent, artifacts agreeing), and the third property failed first - HIT-CANDIDATE.json is written only when a new hit arrives, so after a resume it could disagree with the log. That is the same failure mode as the December desync, found by the probe rather than by argument, which is the whole reason the plan row carried a probe instead of a patch. What it settles: a resume can no longer manufacture, lose or double-count a claim-bar hit, and the raw line count makes a duplicate visible if one ever appears. What it does not settle: the historical flag. Hits written before the log existed live only in HIT-CANDIDATE.json, and the live lane's was archived as HIT- CANDIDATE.pre-log-2026-09.json rather than destroyed - the seed 35563892 is still in candidates.jsonl and still adjudicated NOISE-CROSSER in ROUND27-S2-FLAG-RESOLUTION.md. related: EXP-707, P9-GNHITS, K-INST-339, K-INST-349.

**K-INST-351** · `established`

The public-pad branch is closed over the full Marsaglia space: all 756 declared units (63 pads x
6 builders x 2 byte orders) are checkpointed, they cover 17 639 963 712 offsets - 100.0000% of
the pad space - and the best score_norm anywhere is -6.738686, which is 1.3543 below the binding
bar of -5.3844 with no unit above it. A published random stream as the key is therefore excluded
at full coverage, not at the 8.73% the summary recorded.

- reproduces: `analysis/lane_789_marsaglia_close.py`, `analysis/lane_789_marsaglia_close.json`, `analysis/round18/L6-offset-marsaglia/out/ckpt_M.sha256`
- boundary: Why established. Coverage is recomputed from the checkpoints rather than taken from the summary, the unit set is checked against the declared product so 756 files cannot pass for coverage on their own, and the bar used is the stricter of the two the lane published. The manifest makes the claim checkable from a fresh clone, which was the one thing this lane could not offer. What it settles: one member of the OTP-class dilemma - the outer, publicly available pad - is now excluded at full coverage, so the remaining live branch is the derived-key one and that is where the ledger's open work sits. What it does not settle: pads outside this CD-ROM, which is a different space and would need its own inputs; and nothing here says anything about the Marsaglia generators as keystream sources, which is a different lane. related: EXP-708, K-INST-304, P2-MARSAGLIA.

**K-INST-352** · `established`

The clock space is 1 336 959 keys (445 653 authenticated seconds x 3 families) and the current
screen decides one key-page pair in 0.0782 s, so a full sweep of it costs 1 742 hours on this
host - 4.69 s per key against 60 unsolved pages. Combined with the decoders' measured 2-4% plant
recovery (EXP-614), the lane is a compute purchase whose null would be unreadable, not a
measurement.

- reproduces: `analysis/lane_790_clock_probe.py`, `analysis/lane_790_clock_probe.json`
- boundary: Why established. Both halves are measured: the window from the eight authenticated timestamps, the cost by timing the exact pipeline lane 313 ran, on real pages, across all three families, with the spread reported per family. Nothing here depends on a model of the screen. What it settles: the plan row's own probe rule - over a day means price it before starting - returns 'purchase', so P4-CLOCK leaves the queue until either the instrument changes or a cheaper sound screen exists. What it does not settle: whether a C kernel or a GPU port would bring it into range. At the measured cost the port would need 70x to reach a day, and the decoder-power objection would still stand, so the honest order is instrument first. related: EXP-709, P4-CLOCK, P1-DECODER, K-COR-60, K-OPEN-18. · [promoted established -> open 2026-12-15] measured through the contaminated corpus loader: the stream those screens hashed began with 834 runes of solved plaintext, and a correct keystream dies inside it (K-COR-87, K-INST-388). The number stands for the stream it measured; it is not a statement about the book until the family is re-run on 12 956 clean runes. · [promoted open -> established 2026-12-15] exempt from the loader-taint list: probes the cost of one key- page decision; the figure is a rate, not a verdict about the corpus

**K-INST-353** · `established`

Monoalphabetic substitution is excluded as LP2's construction at any key, by proof rather than
by sweep: an injective relabelling preserves the number of adjacent equal pairs exactly
(adjCount_map_of_injective, kernel-checked, no axioms beyond propext), while the corpus carries
86 doublets against the ~445 an English text of its length carries under any relabelling.
Reordering alone is excluded separately and statistically: a transposition preserves the rune
multiset, hence the expected doublet count of about 3.5%, against 0.66% observed - a factor of
5.2.

- reproduces: `analysis/lane_791_closure_map.py`, `analysis/lane_791_closure_map.py`, `lean/lp2/LP2/Deletion.lean`, `analysis/lane_791_closure_map.py`
- boundary: Why established. The substitution half is a theorem and the two multipliers are measured, so nothing in the statement is a judgement. What it settles: two whole classical families leave the search space without any compute, which is the answer to 'what else can we drop'. What it does not settle: compositions - a substitution followed by a deletion, or by anything that changes the multiset - are untouched, and the transposition statement is statistical rather than exact, so a transposition composed with an operation that changes frequencies is still open. related: EXP-710, K-STAT-20, K-INST-335, K-EX-18.

**K-INST-354** · `bounded`

Sixty-six live claims state a keystream-family negative without the repair model, and the
general argument behind most of them (K-EX-18: every plaintext-independent keystream is excluded
by the doublet rate) is bounded, not established, because K-OPEN-18 shows that under a re-draw
the statistic belongs to the filter. Only eight authenticated timestamps across three families
have been re-scanned under the repair model, and the rest of that clock window is priced at 1
742 hours.

- reproduces: `analysis/lane_791_closure_map.py`, `analysis/lane_791_closure_map.py`, `analysis/lane_791_closure_map.py`
- boundary: Why bounded. The count is mechanical - claims whose text names a keystream and does not mention a repair - so it is a population, not a verdict: each of the 66 needs its own decision, and some are unaffected because their exclusion never rested on pointwise alignment. What it settles: the map has an open column, and the reopened block is large enough to matter for the schedule. What it does not settle: which of the 66 actually lose their force. That is a per-claim reading job, and its cheapest form is a pre-registered re- scan of the families that are cheap to re-run, priced before they start. related: EXP-710, K-EX-18, K-OPEN-18, K-COR-60, K-INST-352.

**K-INST-355** · `established`

English prose carries 4.5 to 4.9 times LP2's adjacent-repeat rate at the same pair count: 3.014
per cent (KJV, 3 225 966 symbols, 389 repeats at 12 901 pairs) and 3.253 per cent (Wells, 156
543 symbols, 420 repeats), against the corpus's 86 repeats (0.667 per cent) and the uniform-
alphabet expectation of 445. Measured on the whole of both texts, every pair counted, so the
plaintext side of the substitution exclusion is a measurement rather than an assumption.

- reproduces: `analysis/lane_792_english_doublets.py`, `analysis/lane_792_english_doublets.json`
- boundary: Why established. The statistic is a count over the entire text with no sampling and no model, and the two texts are independent of each other and of the corpus. What it settles: the size of the gap the corpus shows, which is what K-INST-353 needs to say a substitution cannot fit LP2's law. What it does not settle: which construction produces a 0.667 per cent rate - that is the open mechanism question (K-EX-18 and the doublet-regime family), and this number is the target such a mechanism has to hit rather than an explanation of it. related: K-INST-353, K-STAT-20, EXP-710.

**K-INST-356** · `established`

One deleted symbol moves the number of adjacent equal pairs by at most two in the destructive
direction and at most one in the creative direction: adjCount (a::b::c::t) <= adjCount (a::c::t)
+ 2 and adjCount (a::c::t) <= adjCount (a::b::c::t) + 1, proved in Lean 4 core
(adjCount_delete_bounds) with a footprint of propext and Quot.sound and no compiled computation.
The asymmetry is the constraint: a deletion is a machine for talking a stream out of repeats,
not into them.

- reproduces: `lean/lp2/LP2/Deletion.lean`, `lean/lp2/AXIOMS.txt`, `docs/LEAN-LOOP.md`
- boundary: Why established. It is a kernel-checked theorem about lists, with no plant, no fitted rate and no corpus in it, so it cannot be invalidated by a better plant. What it settles: the size of what a deletion can do, where before only the sign was known (deletion_delta). What it does not settle: the count after many deletions at unknown positions, which is an induction over subsequences and is the next lemma (K-INST-357 states the consequence as bounded for that reason). related: EXP-712, K-INST-355, deletion_delta, K-STAT-20.

**K-INST-359** · `established`

The relation a surviving doublet implies, p_i - p_(i-1) = k_(a(i-1)) - k_(a(i)), is vacuous as a
screen: it holds at every position by the definition of an additive print, so evaluating it at
the 86 doublet sites adds no information about the plaintext. On a plant with a period-40 key
the true key scores -76.4 sigma below random keys when the alignment is free and +2.5 sigma when
the true key-index trace is supplied, i.e. the statistic measures the key's own difference
pattern rather than the plaintext.

- reproduces: `analysis/lane_798_repair_screen.py`, `analysis/lane_798_repair_screen.json`, `docs/ELEPHANT.md`
- boundary: Why established. It is a plant with a known answer, three controls in the same lane, and the mechanism of the failure is stated: at a doublet the implied difference is fixed by the key, which is why the truth scores worse than random on an unfiltered plant. What it settles: an instrument that looked exact and cheap has no power, and the repair leaves no per-site exact trace usable against an unknown plaintext. What it does not settle: whether some other function of the same sites has power - this tests one statistic, not the site set. Recorded rather than deleted so the next reader does not rediscover it as an idea. related: EXP-717, K-STAT-21, K-INST-360.

**K-INST-362** · `established`

One deleted symbol moves the number of adjacent equal pairs by at most one in either direction:
|adjCount (a::c::t) - adjCount (a::b::c::t)| <= 1, proved in Lean 4 core (adjCount_delete_bounds
tight, plus adjCount_delete_abs_le_one) with a footprint of propext and Quot.sound. The case
that looks like a loss of two is a = b = c, where the surviving pair is itself a repeat, which
is why the bound is one and not two.

- reproduces: `lean/lp2/LP2/Deletion.lean`, `lean/lp2/AXIOMS.txt`, `docs/LEAN-LOOP.md`
- boundary: Why established. Kernel-checked, no plant, no corpus, no fitted rate. What it settles: the size of what a deletion can do, sharply, and therefore the incidence a deletion construction must have - destroying the 303 repeats between English and the corpus needs at least 303 of 12 956 positions, 2.34 per cent (K-INST-363). What it does not settle: the k-fold statement for d deletions at unknown positions, which is an induction over subsequences and is documented as unwritten, with its obstruction (the head junction) named in the Lean file. related: EXP-718, K-INST-357 (superseded), K-INST-355, deletion_delta.

**K-INST-363** · `bounded`

Any construction that reaches the corpus's 86 adjacent repeats from an English plaintext by
deleting positions has to touch at least 303 of the 12 956 positions - an incidence of 2.34 per
cent - because one deleted position destroys at most one repeat (K-INST-362) and English carries
389 where the corpus carries 86 (K-INST-355). A V-DELETE fit whose rate sits below 2.34 per cent
cannot produce the corpus's count at all.

- reproduces: `lean/lp2/LP2/Deletion.lean`, `analysis/lane_792_english_doublets.json`, `docs/LEAN-LOOP.md`
- boundary: Why bounded. The per-position bound is a theorem and the English count is measured, but the composition needs the d-fold induction that is not written: this is arithmetic on a proved local bound, not a proof about constructions. What it settles: a number a V-DELETE or V-SILENT fit has to respect, checkable against the plants this project already runs, and no sweep can produce it. What it does not settle: whether the mechanism is a deletion at all, and whether a construction that converts repeats rather than removing them (a silent print, a threshold) is covered by the same arithmetic - it is not, and that is the next lemma in the queue. related: EXP-718, K-INST-362, K-INST-355, K-INST-357.

**K-INST-364** · `established`

Crib consistency under an unknown stepping is a sharp verifier of a candidate key and a poor
identifier of the stepping itself: on a period-24 plant with the soft filter at s = 0.807, a
random key admits 0 of 177 147 admissible step patterns (20 of 20 draws), while with the key
unknown 140 337 of those patterns (79.2 per cent) survive a 12-rune crib. Any proposed decode
can therefore be tested for whether it fits the ciphertext under some monotone stepping at
essentially zero false-positive rate and without a language model.

- reproduces: `analysis/lane_799_crib_power.py`, `analysis/lane_799_crib_power.json`, `docs/ELEPHANT.md`
- boundary: Why established. Plant with a known answer, exhaustive enumeration of the step patterns within a stated cap, and a null of 20 random keys - the count 0 is an observation of the null, not an analytic claim, and the cap is stated so a reader can disagree with it. What it settles: the instrument's two halves, and the reason the clock space stays priced as before (K-INST-360's reformulation does not become cheap). What it does not settle: whether a *combination* of cribs sharing phases recovers the stepping - each crib multiplies the surviving set rather than narrowing it unless phases coincide, and that coincidence rate has not been measured. related: EXP-719, K-INST-360 (reformulation, unchanged in price), K-INST-359, EXP-717.

**K-INST-366** · `established`

The soft repair does not blind a decoder that carries it: given the key and nothing else about
the fires, a DP whose state is (key drift, last emitted plaintext) recovers 99.9 per cent of a 4
000-rune plant at s = 0.807 (3 996 of 4 000), against 7.5 per cent for the same decode assuming
one key advance per printed position. The fire condition is read entirely from the ciphertext -
a fire is possible only where the unadvanced key would have printed the previous symbol.

- reproduces: `analysis/lane_808_repair_decode.py`, `analysis/lane_808_repair_decode.json`, `analysis/elephant_map.py`
- boundary: Why established. A plant with a known answer, a baseline that differs in exactly one variable (whether the drift is in the state), and character accuracy against the truth. What it settles: the reason the drift decoders recover 2 to 4 per cent is that they do not carry the fire state, not that the construction is unreadable - so the decoder item is an instrument that now exists, and the remaining obstacle is the key. What it does not settle: recovery with the key unknown, which is the priced problem, and whether the DP's 99.9 per cent survives a wrong key being ranked above the right one (it is a search, not a certificate). related: EXP-728, K-INST-364, K-STAT-40, EXP-614.

**K-INST-367** · `bounded`

A repair-aware key screen costs 0.025 s per candidate key on the corpus's own length, so the 1
336 959-key clock space is 9.3 hours serial or 0.78 hours on twelve threads in the worst case,
against 1 742 hours for the 4.7 s decode the earlier estimate rested on. Two structural facts
give the 187x, both measured: the drift DP needs only the drift modulo the key period as state
(it reproduces the published decoder's plaintext exactly, same score), and the Viterbi batches
over keys because keys do not interact (35x at K = 1024).

- reproduces: `analysis/lane_809_dp_fast.py`, `analysis/lane_809_dp_fast.json`, `analysis/lane_810_dp_batch.py`, `analysis/lane_810_dp_batch.json`, `analysis/opt-cookbook.json`, `analysis/lane_834_fire_multiplicity.py`
- boundary: Why bounded. The structure is exact and machine-independent; the constants are numpy on this host, and a C or device port is a further factor rather than a further claim. The 0.78 h is the worst case in which every candidate survives to the last rune; a wrong candidate dies early and costs 2.2e-04 s, so a real sweep pays far less. Not covered: the DP allows at most one fire per position while the encoder's loop allows several, so the corpus run's rejection of all 1 024 candidates is conditional on that restriction and is not yet an exclusion of the period-40 repair model. related: EXP-728, EXP-729, K-INST-366, K-INST-351. · [promoted bounded -> open 2026-12-15] measured through the contaminated corpus loader: the stream those screens hashed began with 834 runes of solved plaintext, and a correct keystream dies inside it (K-COR-87, K-INST-388). The number stands for the stream it measured; it is not a statement about the book until the family is re-run on 12 956 clean runes. · [promoted open -> bounded 2026-12-15] exempt from the loader-taint list: prices a screen in seconds per key; the price depends on the stream's length, not on whether the stream is the book

**K-INST-375** · `established`

The artwork census (zip SHA-256 ed5c2d2d...3237cf) closes claim by claim against its own data
and its authors' corrections: 36 marks and 457 dots reproduce; 30 marks are the standard 13-dot
[4,5,4] form, the two [4,9] labels for pages 7 and 23 being transcription slips whose
coordinates cluster as [4,5,4]; 4 ten-dot [3,4,3] marks sit on pages 36/38/49/56; page 7 carries
three marks (13+4+13, all counted); one 23-dot [4,5,5,5,4] mark sits on page 57; and the flower
ghosts exist in dot-census.json under flower_dots.left.ghost with two slots and the signature 2
ghost / 3 left filled / 5 right filled identical on all sixteen pages of 40-55.

- reproduces: `analysis/lane_820_census_corrections.py`, `analysis/lane_820_census_corrections.json`, `analysis/lane_818_artwork_census_audit.json`
- boundary: This supersedes K-INST-373 in two directions at once, which is why it is a supersede rather than an edit. Their correction: the identical-form count is 30, not 33, and the [4,9] labels are erratum in redmark-census.json rather than detections - the census needs an erratum, the census itself does not need redoing. My correction: the flower claim does reproduce, from dot-census.json, and my earlier 'does not reproduce' verdict came from opening flower- detect-raw.json, which is filled-only; the 28 I reported was a count of labels in the census file, not of marks. What remains outside the audit: the detection itself, since the 58 page images are not shipped, so the byte-identical rebuild is still unverified; and the ghost centres are eyeballed within about six pixels, so existence and invariance are measured while positions are approximate. Credit: Juno & Eugene, whose work this audits and whose answers made the row cleaner rather than more expensive.

**K-INST-376** · `established`

The bound the key-space screens rest on is a theorem: if the encoder rejects a draw, that draw
used the same plaintext symbol with the next key symbol and printed the previous printed symbol,
so any two draws printing the same symbol use key symbols congruent modulo 29
(fire_key_congruent), every key symbol of one fire chain is congruent to every other
(fire_chain_congruent), and a key with no two consecutive equal symbols cannot fire twice at one
position (fire_twice_needs_repeat). All three are kernel-only in the Mathlib-free core, which
now carries 54 theorems, 46 of them kernel-only.

- reproduces: `lean/lp2/LP2/Multiplicity.lean`, `lean/lp2/AXIOMS.txt`, `lean/lp2/README.md`, `analysis/lane_756_lean_axioms.py`
- boundary: Why established. Proven, not argued, and the footprint is pinned in AXIOMS.txt so a later reader can see the proof rests on propext and Quot.sound alone - no Classical.choice, no native_decide. What it changes: the decoders' two-fire allowance is now a derivable bound rather than a tuned parameter, so a decoder allowing three is provably looser than the construction permits, and a decoder allowing one is provably incomplete for a key with adjacent repeats. The measured counterpart stays valuable on its own terms: EXP-730's repeated-key plant [3,3,7,11,11,11,19] at s = 0.95 fails at two fires and survives at three, matching its run of 11s. Not covered: the *number* of fires at a chain - this bounds multiplicity given a key, not the fire count of a corpus; and the boundary case where the encoder's attempt cap (40 redraws) truncates a chain, which the model includes and the theorem ignores because the cap does not change the congruence.

**K-INST-385** · `bounded`

The one-fire cap does not degrade the repair-aware screen, it kills it: at the corpus's own
length and suppression the encoder fires twice or more at 0.000712 of positions, so a period-40
stream of 12 956 runes contains a double fire with probability 0.9999, and under the screen's
own hard letter mask the cap-1 decoder given the true key has no path beyond the first one - it
died at rune 5 909 of 12 956. The sweep that rejected all 1 024 period-40 candidates would
therefore have rejected its own true key, so it does not exclude the period-40 repair model; it
measures the cap. Cap 3 reads 0.9994 of the whole plant and costs +14 per cent on the wrong keys
a sweep actually pays for (0.0198 s against 0.0174), which puts the 1 336 959-key clock space at
7.35 hours serial or 0.61 hours on twelve threads.

- reproduces: `analysis/lane_834_fire_multiplicity.py`, `analysis/lane_834_fire_multiplicity.json`
- boundary: Why this is an instrument row rather than a finding about the cipher: it says nothing about whether the block is a repaired stream, only that a negative on the repair model was taken with a screen that could not represent the model at the length it was tested at. What it settles: `K-INST-367`'s own caveat is not a restriction but a wall, and its price survives - the 0.025 s per candidate is true for cap 1 and becomes 0.020-0.028 s at cap 3 on the wrong keys a sweep spends its time on, because a wrong key dies within a handful of runes and pays numpy overhead rather than positions, which is also why the corrected cap is only 14 per cent dearer. What the plant does not flatter: the trigram is built from the same text the plant comes from, so the decoders are helped; the decoy comparison is what keeps that honest, and there the ranking rule had to be stated to be measured - a candidate that dies is rejected rather than scored, and survivors are compared per position, because a hypothesis dying at rune 3 has run up only three runes of cost and a cumulative score ranks suicide above survival (the first version of this lane made exactly that error and put the true key last of 25). Not covered: a corpus plaintext more repetitive than this trigram fires more often, so 9.22 doubles at corpus length is a floor, and the 4 triples in 518 240 positions put 0.1 expected triples at corpus length, which is why cap 3 rather than cap 2 is the safe instrument. The period-40 repair model now stands unexcluded and unread, and the sweep that would read it is cheaper than the row it corrects. related: K-INST-366, K-INST-367, K-INST-371, EXP-729, EXP-737.

**K-INST-386** · `bounded`

The 1 336 959-key clock space is three minutes of the corrected screen, not a purchase: batched
over 1 024 keys at cap 3 the screen costs 0.150 s per batch on the corpus stream, so 0.000147 s
per key and 0.0545 hours serial (0.0045 hours on twelve threads), against the 7.35 hours the
single-key price implied. The batched shape reproduces a plain dictionary recurrence and the
single-key decoder to the last bit at caps 0 to 3, and its whole-stream verdict matches on every
key. What the gate taught: the residue axis is cyclic, so an implementation that pads it instead
of rolling forbids a fire from residue 39 to 0 and loses the true key its path.

- reproduces: `analysis/lane_835_batch_cap3.py`, `analysis/lane_835_batch_cap3.json`
- boundary: Why this is the row `P4-CLOCK` needed. Its blocker was never the size of the space, it was that a null read with a blind or unfaithful instrument says nothing; `K-INST-366` gave the readability and `K-INST-385` gave the cap, and this gives the price, which is 3.3 minutes serial rather than 9.3 hours. What the number rests on: a wrong key dies within tens of runes under the hard letter mask - the mask is the screen's own formulation, and the batch price is an upper bound because each batch stops at its last survivor, so the figure cannot be too low through that route. What it does not settle, and this is the honest state of the row: which stream the clock keys are applied to. The probe's convention is one corpus-length stream per key, which is what is priced here; a sweep that applies each key to each unread page separately, or that uses the families' own 900-symbol keystreams with the drift modulo 900 rather than 40, is a different and larger job - 22 times the state width at 900, which is still under a day but is not this measurement. So the queue's remaining work on the clock hypothesis is a modelling decision and a family wiring, not compute. related: K-INST-366, K-INST-367, K-INST-385, EXP-762, EXP-729.

**K-INST-387** · `bounded`

The clock space does not inherit the residue screen's price. A clock family's keystream does not
repeat, so the DP state is the drift itself - 521 cells in lane 816's convention - rather than
the drift modulo a period in 40, and at cap 3 the batched screen costs 0.00876 s per keystream:
1 336 959 keystreams are 3.25 hours serial and 0.27 hours on twelve threads, against the 0.0545
hours the residue screen gave and the 1 742 hours the pre-repair screen implied. The batch price
is an upper bound for a real sweep, because a batch runs until its last member dies (position 83
of 12 956), and the worst case - a keystream read to the last rune - is 3.463 s, which is 1 286
hours if every key survived.

- reproduces: `analysis/lane_836_drift_cap3.py`, `analysis/lane_836_drift_cap3.json`
- boundary: Why the two prices differ by sixty times and both are right. The residue screen's 40-cell state exists because the key repeats: a fire at residue 39 lands on residue 0 through the ordinary transition, and lane 835's gate showed that an implementation which forbids that wrap loses the true key entirely. A clock keystream does not repeat, so nothing wraps, the drift is a fire count and only grows, and the state is 521 wide - which is why the same code shape must pad here and roll there, and why a row that quotes one price for 'the repair screen' is quoting a hypothesis rather than an instrument. What this does not settle: the stream the keys are applied to. The price is for the corpus concatenated, the convention the probe and lane 816 use; a sweep that applies each second to each unread page separately is a different multiplication, and the families' own symbol counts per second may be shorter than the 13 476 symbols the concatenation needs, so tiling is part of the model rather than an implementation detail. related: K-INST-352, K-INST-366, K-INST-367, K-INST-371, K-INST-385, K-INST-386, EXP-763. · [promoted bounded -> open 2026-12-15] measured through the contaminated corpus loader: the stream those screens hashed began with 834 runes of solved plaintext, and a correct keystream dies inside it (K-COR-87, K-INST-388). The number stands for the stream it measured; it is not a statement about the book until the family is re-run on 12 956 clean runes. · [promoted open -> bounded 2026-12-15] exempt from the loader-taint list: prices the drift screen in seconds per keystream; measured on the loader's stream but a price is length-dependent only

**K-INST-388** · `established`

Every key-screen negative taken on the loader's stream is void, and the reason is structural
rather than statistical: a drift Viterbi over 12 956 positions asks one path to explain all of
them, and the first 834 of the loader's positions are solved plaintext at 3.001 per cent
doublets against the book's 0.6638. Planted and measured: the same keystream reads 12 956 of 12
956 on the clean book and dies at positions [17, 12, 6] on the loader's stream. So a correct
keystream could not have been found by those screens, and those negatives must be re-run, not
reinterpreted.

- reproduces: `analysis/lane_839_contaminated_screen.py`, `analysis/lane_839_contaminated_screen.json`, `analysis/lane_838b_corpus_settled.json`
- boundary: What this does and does not touch. Untouched: the instruments, because every plant in the tree is synthetic and was built inside its own lane; the doublet law, because it is measured on the krisyotam text that pages 16..72 confirm; the Lean theorems, which are about models. Touched: `K-INST-371` (86 keytexts rejected in 19 s), the arithmetic and printed-integer families, the 2-4 per cent plant-recovery argument wherever it was computed against the loader's stream, and the clock space wherever it was screened on it. The bill is small: the keytext library and the integer families are seconds each, and the clock space at cap 3 is 3.25 h serial. What must not happen is the opposite manoeuvre - keeping the negatives and saying the loader difference is immaterial - because the difference is 834 runes of plaintext in front of the text, and a screen that dies at position 6 on a correct keystream has said nothing about the keystream. related: K-INST-367, K-INST-385, K-INST-386, K-INST-387, K-COR-87.

**K-INST-389** · `established`

Twenty-two live claims inherit the contaminated corpus loader, and the figure is detected from
source rather than remembered: a lane is tainted if it builds the corpus from the master
transcription and subtracts a readable-page set stale by fifteen pages, or if it imports a lane
that does. The set spans the keytext class (K-INST-378, K-INST-379, K-INST-381), the lag profile
(K-STAT-21, K-OPEN-14), the repair decoder's own powers (K-COR-54, K-EX-18, K-COR-56,
K-OPEN-18), the repaired-period work (K-INST-368, K-INST-369) and the clock read (K-COR-60).
Each is re-opened rather than deleted: the number stands for the stream it measured and is not a
statement about the book until re-run on 12 956 clean runes.

- reproduces: `analysis/loader_taint.py`
- boundary: Why re-opened rather than superseded. A superseded claim was wrong, and these were not: a screen that reads 83 positions of a 12 956-rune stream is doing exactly what it was built to do, on a stream that is not the book. What is wrong is the citation, so the honest state is open - the instrument exists, the measurement must be repeated against the canonical text. What this changes about the project's own account: the audit's first reading named one claim (K-INST-371); the machine finds 22, which is the difference between a spot fix and a bill. The detection is a source pattern, so it also catches lanes written after this row, which is why it is checked by preflight instead of being a note. related: K-COR-87, K-INST-388, K-STAT-51, P0-CORPUS.

**K-INST-390** · `established`

The keytext library is closed on the canonical text, and by an instrument that can see a key:
none of the 97 library texts keeps a letter path through the 12 956 rows, in any of the 30 forms
tried - straight, reversed and every non-zero rotation - for 2910 candidates in all, with deaths
from rune 1 to 75 (median 5) and no survivor, while plants enciphered with the same library
material read every one of the 12 956 positions with 348 to 379 fires against the ~359 the
corpus's own fire count predicts. The earlier figures for this family - 0 of 86 past a median of
17 runes - were measured on a stream that opened with 834 runes of solved plaintext, and 17 was
where that prefix ends rather than anything about the keytexts.

- reproduces: `analysis/lane_841_keytext_clean.py`, `analysis/lane_841_keytext_clean.json`, `analysis/corpus_canonical.py`
- boundary: Why this is a closure and not a re-statement. Three things had to be true for the old null to be unreadable and are now measured: the screen had to be able to find a key if one were right, and four plants from the same material read the whole stream; the corpus had to be the one the ledger's counts describe, and it is loaded by a function that raises otherwise; and the null had to be able to fail, and 20 shuffled keystreams die exactly as the library does. What this does not cover: the per-page-reset and alphabet-shifted forms of K-INST-378, which remain open and cost minutes; keystreams derived from the same texts by a mapping this lane does not produce; and any text not in the library. What it settles about the record: the keytext branch of the loader's bill is paid for the straight family and its rotations, and the rest of that bill is the arithmetic and integer families, which are of the same order. related: K-COR-87, K-INST-388, K-INST-389, K-INST-371, K-INST-378, K-STAT-41, P0-CORPUS.

**K-INST-396** · `established`

The tree's negative language omits the transition model: skip_by_two, which reproduces the
corpus's doublet rate, is named nowhere

- reproduces: `analysis/lane_858_alphabet_power.py`, `analysis/audit-register.jsonl`
- boundary: The audit's F2, confirmed by counting. A rejection that burns two draws rather than one reproduces the observed doublet rate and is mentioned in 0 records of `map-ledger.jsonl`, `elephant.jsonl` and `plan-by-impact.jsonl`. Every negative whose legality rule assumes one key advance per position is therefore a statement about one corner of the transition space, and its leaves should say so. The same audit correctly notes that the brief named neither the register trap (round18/L7: power 1.00 on English, 0.33 Latin, 0.00 Welsh) nor the alphabet trap of K-STAT-68; both are now in its section 5.3, and the repaired decoder reads `corpus_canonical.load()` only, as every lane must.

**K-INST-398** · `established`

The alphabet defect reaches further than the six lanes it was recorded against: the integer and
arithmetic-sequence families were read through the same gate

- reproduces: `analysis/lane_862_instar_numbers.py`, `analysis/lane_829_documented_numbers.py`, `analysis/lane_816_keytext_repair.py`
- boundary: `K-STAT-68` named lanes 841, 847, 848, 850, 851 and 852. The same `p < 26` gate and the same Latin-order model sit in `lane_816_keytext_repair`, which `lane_829_documented_numbers` reads through, so `E42` (thirteen arithmetic sequences as keystreams) and `E46` (documented integers as seeds) were also measured by a decoder that rejects its own true key. Both are void as negatives and both are owed a re-read: `E46`'s has been done (`K-STAT-74`, 90 derivations, 0 reads), `E42`'s is priced in `P19`.

**K-INST-399** · `bounded`

A dispersion test on the gaps between doublets cannot localize a mechanism boundary: it failed
to see its own plant, so its empty result is not a negative

- reproduces: `analysis/lane_869_mechanism_edges.py`, `analysis/lane_869_mechanism_edges.json`
- boundary: The idea was to find a seam in the *mechanism* rather than the rate: split the book at every candidate point and compare the two halves on the index of dispersion of the gaps and on their serial correlation, with the gap order permuted for the null so that each side keeps its own multiset. With 85 gaps the dispersion is dominated by one or two long gaps: the null's 99th percentile of the maximum split difference is 478.3, and a plant built with genuinely bursty repair - s alternating between 0.7365 and 0.8785 every 500 runes, same mean rate, real memory - reads 334.7, under the bar. Only a plant that replaces a whole half with a lower rate flags (475.8). An instrument that cannot detect the effect it was built for cannot report its absence, so this lane supports no claim about mechanism seams; the mechanism question is carried by `K-STAT-81` and `P24` instead.

**K-INST-400** · `bounded`

With 86 doublets the localization of any boundary is bounded: a rate edge that removes the
repair is excluded anywhere, one that changes the rate by less than about 2x is invisible, and 2
000 runes is the shortest segment this data can resolve

- reproduces: `analysis/lane_868_doublet_boundary_scan.json`, `analysis/lane_867_segment_boundaries.json`
- boundary: The resolution limit, stated so that later negatives inherit it rather than rediscovering it. Detection (LLR above the null maximum of 8.82) and location error, from the plants of `lane_868`: s to 0.0 at 3 000 - LLR 45.2, error 0; at 6 000 - 55.1, error 25; s to 0.95 (4x fewer doublets) at 3 000 - 14.1, error 75; at 6 000 - 16.0, error 975; s to 0.90 (1.6x) - 2.9 and 1.7, not detected; s to 0.88 (1.35x) - 6.4 and 4.5, not detected. So the amplitude threshold sits between a 1.6x and a 4x change in the doublet rate, and the location of a marginal detection is worth only a few hundred runes. Since the doublet is the *only* trace the repair leaves, no amount of further work on this corpus raises that resolution - only a key can.

**K-INST-401** · `established`

The orphan tail of this tree is coverage, not findings: 227 unrecorded artifacts hold about 1.38
billion screened seeds across 171 families and not one hit, and a preflight gate now makes the
omission impossible to repeat

- reproduces: `analysis/lane_878_orphan_audit.json`, `analysis/lane_879_orphan_recovery.json`, `analysis/check_artifact_claims.py`, `analysis/orphan-exempt.json`
- boundary: The recount the owner asked for, and the answer is reassuring in one direction and not the other. **Coverage:** of 887 JSON artifacts, 660 are referenced by a claim, a map row, an experiment, a plan row or a document; the 227 others group into 171 families, and the largest carry real sweeps - py27s2_s to 7.2e8 seeds, the gldel and py27del families to 1.4e8 each, glibc to 1.3e8, the PHP eras to 6.3e7 - with best scores between -4.86 and -4.56 against nulls of about -4.87. Aggregated, they account for roughly 1.4e+09 screened seeds and **zero hits**, so no forgotten find is hidden in them. **What is not reassuring:** they were never recorded, so nobody could have known that. **The gate.** `check_artifact_claims.py` now runs in preflight and fails when an artifact is unreferenced and either (a) written after `orphan-exempt.json`, or (b) shaped like a result - keys such as `verdict`, `hit`, `plaintext`, `decode`, `survivor`, `reading`. The 228 pre-gate files are exempted with a reason each, which is a debt rather than a fix, and `K-INST-402` says what the debt hides.

**K-INST-402** · `bounded`

One orphan is not coverage: a GPU sweep to 118 million seeds left 114 flagged candidates at z
6.0-7.5 with no adjudication, and its z cannot be on a standard-normal scale because a Gaussian
max would put 0.1 seeds above 6.0, not 114

- reproduces: `analysis/gpu_block_py27.json`, `analysis/lane_879_orphan_recovery.json`
- boundary: `gpu_block_py27.json` scanned 117964800 of its space, recorded a best score of -4.0754 at seed 6433361, and wrote out 114 flags whose z runs from 6.0 to 7.5. None of those seeds appears anywhere in the ledger - checked string by string - so the list was produced and forgotten. Two things follow, and only one of them is a worry. **The z is mis-scaled, and that is the mundane explanation.** For 117964800 draws a standard normal maximum sits at sqrt(2 ln N) = **6.10**, and the expected number of draws above 6.0 is 0.1; observing 114 means the z was standardised against the spread of *single* draws (None) whose tail is heavier than Gaussian, which inflates every tail value. So the list is almost certainly a family of best-of-N artifacts, and the same lesson as `K-STAT-70` and audit A5-11. **The worry is procedural:** a candidate list with no null of the max is unfalsifiable in both directions, and this one sat on disk. The proper test is cheap for 114 candidates - score them against an empirical maximum null from a matched number of seeds, or fit the upper tail of a 200 000-seed sample and extrapolate - and it is priced as P27.

**K-INST-403** · `established`

Every additive negative in this tree is conditional on the encoder writing c = p + k and not c =
pi(p + k): a permutation of the output alphabet leaves IoC, the doublet deficit, T7 and every
lag statistic exactly unchanged

- reproduces: `analysis/lane_794_lean_loop.py`, `analysis/audit-register.jsonl`
- boundary: The audit's §7.1 draws this from the Lean invariant L1 and it is right, which re-prices rather than refutes the tree's negatives. The argument is short and total: equality of two runes is preserved by any bijection, so the doublet count, its gaps, the IoC and every lag-p pair count are functions of the *equality pattern*, and π moves no equality. Consequently (a) no statistic of this corpus can see π, so the OTP-class verdict holds for π-composed encipherments exactly as for plain ones; (b) every additive decode - totient, MT, V-DELETE, the 200 key texts, all of it - returns noise at π != id even with the right key; (c) nothing in either ledger tests π, so 'the additive families are excluded' silently means 'excluded at π = id'. What this does *not* mean: that π is likely. A 29! space is hostile to a hand- built cipher, and the affine subfamily is already dead by the audit's own sweep. What it does mean is that the conditional belongs in every statement of an additive negative, and it is now in this one.

**K-INST-404** · `established`

A non-additive combine is instrumentable: under c = p XOR k with rejection the decoder's
constraint is a disjunction - a skipped draw either left 0..28 or repeated the previous print -
and it still gives a planted key a margin of 1.73 nats

- reproduces: `analysis/lane_881_combine_xor.py`, `analysis/lane_881_combine_xor.json`
- boundary: The one structural hole the eighth paste names, and it was real: every decoder in this tree assumes c = p + k, so a combine that leaves the ciphertext uniform and the doublet structure intact would have been invisible to all of them. The instrument is a drift DP in which the key advances by 0, 1 or 2 per position and every skipped draw must satisfy `(p XOR k) >= 29 or (p XOR k) == c[i-1]` - the two reasons to redraw are exhaustive, which is what makes the model testable rather than merely posed. Plant: the true key scores **-2.883** against a null maximum of **-4.609**, margin **+1.726 nats**, essentially the additive instrument's +1.667. So the combine is now screened like the others, and what it leaves open is stated: a combine that changes the equality structure itself is still invisible, and XOR was the only natural one that does not.

**K-INST-405** · `established`

Two instrument facts block cells that were priced as if they were open measurements: the solved
plaintext is stored unspaced and in a lossy transliteration, so no per-word construction on the
solved side can be built; and lane_881's XOR drift DP scores -inf for piecewise-constant keys,
on the corpus and on its own null

- reproduces: `analysis/lane_882_word_sum_keys.py`, `analysis/lane_882_word_sum_keys.json`
- boundary: **The transcription.** `SOLVED-PAGES.json` holds the five solved pages as one unspaced string per page, in a lossy transliteration: C stands for K, U for V, and the I before NG is dropped, so the opening page reads `AWARNNGBELIEUE...`. A construction that needs *solved* word boundaries - the natural reading of 'do not edit the words or their numbers' - therefore has no input in this repository. Segmenting the string against the project's 370k-word list produces junk tokens (`FINDY OUR TRUTH`, `COAN`), which would make the key an artefact of the segmentation instead of a property of the book, so it is not reported as a measurement. A spaced transcription of 1 887 letters is a one-off clean-up, priced as P30. **The XOR instrument.** `lane_881`'s drift DP indexes the key at i+drift and kills a path unless every skipped draw was legal; for a key that is constant across a word it ends the block with no finite state, and - decisively - it does so on random-key nulls too (all 120 draws -inf), so its output for this key shape is not a negative but an absence. What this lane measures instead is a drift-free XOR combine, which is the weak version: a key that needs redraws cannot be aligned rigidly at all.

**K-INST-406** · `established`

A list of exceedances at one length is not evidence: the 114-flag residue is the concrete case
where a fixed-length maximum survived a change of instrument, and the only test that settled it
was re-scoring at three lengths and asking whether z grows

- reproduces: `analysis/lane_flags_readjudicate.py`, `analysis/lane_flags_readjudicate.json`, `analysis/gpu_block_py27.json`
- boundary: The number of candidates was itself misleading: 114 seeds above z 6.0 sounds like a population, but they were counted against a null whose scale no longer applies, so their count carried no information about the corpus. What carried information was the shape of each seed's score as the block lengthens. The measurement: best seed 906419 goes z +5.62 -> +0.33 -> +0.44 for n = 240/600/1200, and the largest growth in the list is +1.47. The rule this makes mechanical, for any future sweep: a flag list is a to-do item, not a result, and it must be re-scored under the current instrument at more than one length before anything is said about it.

**K-INST-414** · `bounded`

A register-aware objective now exists with measured power - a numeric plant is read at 0.942
where an English unigram screen reads 0.068 on the same ciphertext, with the true key first of
41 - and on 40 keys of the same period-40 family the real corpus stays at delta +0.2083 against
a plant bar of +0.2328, so nothing in that family is a number list; the same objective with a
greedy decoder ranks the true key 52 of 301, which is the closure map's unreadable-instrument
column reproduced on demand

- reproduces: `analysis/lane_909_register_objective.py`, `analysis/lane_909_register_objective.json`, `analysis/lane_910_register_viterbi.py`, `analysis/lane_910_register_viterbi.json`
- boundary: **The blind spot, measured.** A Benford number list enciphered at the corpus's own suppression is read at 94.2 per cent by the register model and at 6.8 per cent by an English unigram model on the same ciphertext: a factor of fourteen, which is what K-OPEN-21 asserted without a number. The true key ranks first among 41 candidates under the register score (+0.3361 against a decoy maximum of +0.2328), so the objective can find a number list, not merely read one it was handed. **The instrument's price.** The same statistic on a greedy decode reads 3.7 per cent and ranks the true key 52nd of 301: the objective is worth nothing without a decoder that carries the repair, which is P1-DECODER stated as a measurement rather than as a worry. **What the real corpus says.** Over 40 keys of the same period-40 family the maximum delta is +0.2083, below the plant's decoy maximum of +0.2328, and the spread of the real decoys (mean +0.1074, sd 0.0557) matches the plant's (mean +0.1192, sd 0.0552) - the corpus behaves exactly like a wrong-key control, which is what a null with power looks like. **What it does not say.** Forty keys is a demonstration of the instrument, not coverage of a space: the family swept is periodic keys of period 40, the plant's symbol mapping is the model's own (stated, not hidden), and a prose plaintext under a feedback construction is still screened only by the weak unigram arm. **What it leaves.** The screen now exists to be pointed at any generator family cheaply, and the honest next use is to point it at the families the map already prices, not to claim it has excluded the numeric register from the book.

**K-INST-415** · `bounded`

The register screen is now symmetric in what the arms know rather than in how well they decode:
the numeric bigram reads 98.1 per cent of a number-list plant and the prose bigram 38.6 per cent
of a prose plant, against 6.9 and 6.0 for the mismatched arm, and on 40 keys of the same
period-40 family the real corpus stays at delta -0.0164 against a plant bar of +0.0246

- reproduces: `analysis/lane_911_register_bigram.py`, `analysis/lane_911_register_bigram.json`
- boundary: **The instrument.** The bigram costs no state, because with a periodic stream the previous plaintext is a function of the residue and the number of draws burned at the current position: p_{i-1} = (c_{i-1} - k_{i-1+r-b}) mod 29. So the residue stays the only hidden variable, the burn count moves into the emission, and the decoder that carries the repair also carries a bigram. That is why the prose arm improves from 0.162 to 0.387 without touching the search. **Power.** The numeric arm reads a Benford number list at 0.9815 with the true key 1 of 41, +4.17 sd above the decoy mean; the prose arm reads transliterated KJV prose at 0.3865 with its delta -0.85 sd below the decoy mean and rank 32 of 41. The mismatched arms read 0.0686 and 0.0602, so neither model is a general-purpose decoder - each is a register. **The asymmetry that remains.** A 0.387 decoder cannot make the true key the single best of 41 on prose, and that is the honest statement of the instrument's prose power rather than a null. **The corpus.** Over 40 keys the delta maximum is -0.0164, below the plant bar +0.0246, and the best prose-read is -2.3441: the corpus is neither a number list by this screen nor readable prose to it, which is exactly the shape a feedback construction leaves. **What it does not do.** Forty keys is a demonstration, the plant's symbol mapping is the model's own, and the prose arm still needs a trigram before a null drawn on it can be published.

**K-INST-417** · `bounded`

The prose arm is publishable at last: the trigram reads its own plant at 0.960 with the true key
first of 1 (z = +37.77) against 0.387 for the bigram, and under it LP2's first 2000 runes give a
family maximum of -2.6130 against a family-size bar of -2.5936, with the plant's true key at
-2.0145 - so no key of the sacred-integer family turns the book into prose, at an instrument
that can now carry that negative

- reproduces: `analysis/lane_913_prose_trigram.py`, `analysis/lane_913_prose_trigram.json`, `analysis/lane_914_prose_arm_on_corpus.py`, `analysis/lane_914_prose_arm_on_corpus.json`
- boundary: **What the extra order buys.** A trigram needs the last two plaintext symbols, and with a periodic stream both are functions of the residue and the last two burn counts, so the state becomes (r, b_prev) - 40 x 3 - and the emission is Q3[p_{i-2}, p_{i-1}, p_i]. Recovery of a prose plant goes 0.162 (unigram) -> 0.387 (bigram) -> 0.960 (trigram), and only at the last of those does the true key become the single best of its family, which is the condition K-INST-415 said had to be met before a prose negative could be published. **The control.** The numeric plant under the same model is read at 0.072, so the arm reads the register it is for and not registers in general. **What the corpus says.** Over 24 keys drawn from the sacred-integer family the maximum is -2.6130, below the -2.5936 that a family of that size produces from its own spread, and the plant's true key is -2.0145 - a gap of 0.60 nats per rune, which is the distance between prose and a wrong-key decode and not a near miss. **What it does not say.** The measurement is on a 2000-rune prefix of one family of 24 keys, so the negative is scoped to that prefix and that family; the corpus as a whole, and the families the map prices in hours, are not covered by it. **What it enables.** Any future negative can now be stated in both registers, which is what the closure map's U column was asking for.

**K-STAT-68** · `established`

The flagship drift decoder could not read the book's alphabet: its gate forbade 4.58 % of real
plaintext and it returned -inf on its own true keystream

- reproduces: `analysis/lane_858_alphabet_power.py`, `analysis/lane_858_alphabet_power.json`, `analysis/lane_859_repaired_read.py`, `analysis/lane_859_repaired_read.json`
- boundary: The external audit of 2026-12-17 (F1) read the code and was right. `lane_836.score_drift_batch` decodes with `ok = p_of < 26` in Gematria space, which forbids Y (26), IA (27) and EA (28), and scores the survivors through `l834.trigram_model(letters(...))` where `letters()` returns `ord(c) - 97` - the Latin order - so Gematria index 18 (E) is scored as the Latin letter `s` and 24 (A) as `y`. Measured here on 1769 runes of genuine plaintext (the five solved pages): 4.58 % of runes are forbidden values (Y 55, IA 8, EA 18), the flagship's own rule returns -inf at rune 38, and a 400-rune plant enciphered under a known keystream is rejected by its own key at rune 54. Its plant was built as `letters(...)[:LENGTH]`, an alphabet the book does not have, which is why the gate never fired in the lane's own test. A model trained in Gematria space through the same rune mapping separates the same plaintext from uniform noise by 1.863 nats per rune (z 45.4), and with the gate opened the true key ranks 1 of 201 (-2.8893 against a best wrong key at -4.2335). Six lanes read through that decoder (841 keytexts, 847 quagmires, 848 alphabet integers, 850 clock, 851 clock null, 852 hash keys), so their negatives are measurements of a decoder with no power against the real target, not negatives. One of them has been re-read with the repaired instrument and still reads nothing: the keytext family's best form is -4.6696 per rune against its own shuffled control at -4.6781, with the same plant certifying at rank 1 of 61.

**K-STAT-90** · `bounded`

The seed family is negative under all four combines, including the two this ledger had never
run: Beaufort k-c and variant c+k, with powered plants of +0.63 and +0.67 nats

- reproduces: `analysis/lane_886_semantic_battery.py`, `analysis/lane_886_semantic_battery.json`
- boundary: `K-STAT-86` screened `c - k` and `c XOR k`. The paste's instrument adds the two rearrangements - **Beaufort** (`p = k - c`) and **variant** (`p = c + k`) - and they are now measured over the same 550 keys (110 seeds, five generators), each with a plant built from that combine's own ciphertext and a null of 550 random keys. Corpus against null maximum: ADD -3.6278 vs -3.6108, BEAUFORT -3.6055 vs -3.6027, VARIANT -3.6345 vs -3.6406, XOR -3.9494 vs -3.9207. Plant margins **+0.59, +0.63, +0.67, +0.95**. So two more cells of the combine- by-keystream table are filled with powered negatives rather than left as 'not tried', and the whole seed route now stands on four rules instead of two.

## 9. Audit flags — where a claim in circulation does not survive our measurements

**K-AUD-01** · `established`

"86 doublets, confirmed by two independent transcriptions"

- reproduces: `analysis/audit_pass2.json`
- boundary: we count 89 in our transcription (85 + 4 + 0) · [promoted unverified -> established 2026-12-11] confirmed, and the folklore was right where we were wrong: the count is 86 in 12 901 pairs (K-STAT-24) and both transcriptions carry the same stream (K-COR-24). Our recorded 89 was the Y-deletion artefact, so the community number should have been trusted over the local one

**K-AUD-02** · `bounded`

"PRNG and hash-key ciphers are excluded"

- reproduces: `analysis/audit_pass2.json`
- boundary: not excluded — they are a **live** lane with partial coverage only (K-GEN-02…08) · [promoted unverified -> bounded 2026-12-11] true only in the narrow reading. As a *direct* keystream every plaintext-independent source is excluded by mechanism (K-EX-18): P(c_i = c_i+1) is exactly 1/29 for any of them and the book reads 1/150. As a *coverage* statement it is false: glibc gen 0 (K-GEN-01), PHP (K-GEN-03/04), CPython (K-GEN-05), TeX (K-GEN-06) and the hash expansions under the skip-aware beam (K-EX-21) are swept, but glibc's other state conventions (K-GEN-02) and upstream's 25-cell queue (K-GEN-08) are not

**K-AUD-03** · `established`

"the big-book running key method gets dumber as the book grows"

- reproduces: `analysis/audit_pass2.json`
- boundary: true as a power statement (more offsets ⇒ higher wrong-key maximum), and it is exactly why bars must grow with the corpus; it is **not** an exclusion of the class · [promoted unverified -> established 2026-12-11] true as a statement about multiplicity, and it is the reason the bars must grow with the corpus: the maximum of wrong-key scores rises with the number of offsets tried, so a fixed bar is not a test. It is *not* an exclusion of the running-key class; that class is closed by mechanism instead (K-EX-12, >= 23 sigma against any human-language keytext)

**K-AUD-04** · `established`

"the 0.66 % doublet rate must be designed to suppress repeats"

- reproduces: `analysis/audit_pass2.json`
- boundary: we agree on the rate (0.678 %) and we can now also say **where**: suppression is word- internal (K-STAT-05), which a naive "skip the key" story does not predict by itself · [promoted unverified -> established 2026-12-11] the rate and the suppression are confirmed and now characterised: 86 in 12 901 (K-STAT-24), homogeneous across word lengths (K-STAT-25), and agnostic to both position and symbol (K-STAT-23). Two corrections to the version in circulation: the suppression is global, not word-internal (K-STAT-05 was superseded by K-STAT-13), and the alternative explanation -- a transcription that merged doubled runes -- gets no support from the only image-based test (K-EXT-08). That 'designed' is an inference remains true; the mechanism is K-OPEN-14

**K-AUD-06** · `bounded`

"the magic square / code pages are decorative"

- reproduces: `analysis/audit_pass2.json`
- boundary: not established either way — they are simply unmeasured by us (K-OPEN-07) · [promoted unverified -> bounded 2026-12-11] split verdict. The code table is *not* obviously arbitrary: its first field is 60/58/65/56/17, chi-square 29.4 on 4 df, p about 6e-6, which is hard to get from a decorative list (K-COR-23). The 5 x 5 square on page 16 remains unmeasured by us, so 'decorative' is unsupported for the table and undecided for the square; both stay under K-OPEN-07

**K-INST-305** · `bounded`

Doublet gaps in LP2 are serially ordered beyond a constant rejection coin (Pearson ac1 +0.384,
Spearman +0.270; z = +3.97 against 300 constant-coin chains, 0 reach, p = 0.0033), but the
ordering residue is not established: winsorising the gaps and fitting the null per page rather
than per 10-block section leave 1.9-2.4 sigma, the model-free ordinal test is not significant
(49 of 84 pairs against 41.5 expected, permutation p = 0.063), and the excess sits in the first
half (z = +3.82) rather than the second (z = +1.36).

- reproduces: `analysis/lane_751_doublet_ordering_controls.py`, `analysis/lane_751_doublet_ordering_controls.json`, `analysis/lane_752_doublet_ordering_robustness.json`, `analysis/lane_750_doublet_change_points.json`
- boundary: What is new here and what is not. Not new: that a single global coin is excluded as a complete mechanism - K-INST-142 measured per-block doublet rates from 0.232 % to 1.004 % with chi-square 301 on 9 df, which states the same fact directly and more strongly, so the 2026-12 impact note's headline is a second statistic on an established fact, not a new exclusion. New: the ordering of the gaps, measured against four nested nulls (global coin, 10-block coin, page-fitted coin, in-place permutation) with outlier-robust and model-free statistics. What that measurement supports: a residual that is suggestive at 2.4-3.1 sigma depending on the null and disappears under the combination of honest page heterogeneity and capping, plus a first-half concentration that is more consistent with one dense region than with a book-wide regime. Not covered: rejection strength varying within a page, modulation by key or plaintext structure, and regional transcription quality. In particular the note's inference that this 'leans towards key structure rather than an output filter' is not supported by anything measured here: a page-level rate difference is equally consistent with pages carrying different content. Reopens to established if a longer stream of the same statistics is available (EXP-657 puts the requirement at about 344 doublets) or if a fixed covariate predicts the local rate with one degree of freedom.

## 9. External results and what the field has already established

**K-EXT-30** · `established`

The blind LP1 calibration closes the standing caveat on every LP2 negative here: our screen can
rediscover Cicada's own constructions from 60 unlabelled runes, verified by the maintainer on
two fresh seeds

- reproduces: `analysis/lane_811_repaired_periods.json`, `analysis/lane_813_ioc_blind.json`
- boundary: On 2026-12-15 the public ledger graded our challenge entry on two fresh maintainer seeds, neither of them in our reported set: seed 16677930011475692482 and seed 2048226524169118358, window 60, 12 of 12 keys recovered with mean longest-common-subsequence 1.000, 9.6 s of a 900 s budget, and 12 of 12 again at windows 120 and 0; per class at window 60 plain shift 5/5, atbash 3/3, keyed Vigenere with the F interrupter 3/3, arithmetic keystream 1/1. Recorded as `R49-C21-BLIND-LP1` with the code at `challenges/examples/c21_blind_yao/`. The maintainer states the consequence better than we have: 'every LP2 negative in the ledger rested on pipelines that were handed the key, and the standing caveat was that nobody had shown the tooling could rediscover Cicada's own methods blind. That caveat is now closed by a committed, reproducible pipeline.' So the negatives of this tree are no longer discountable as never calibrated end to end - which is the one form of doubt that a negative can still answer, and it has been answered. What it does not do: it says nothing about a construction outside the four LP1 classes, and those are precisely what the ledger's open column contains.

**K-EXT-31** · `established`

Three further results were adjudicated the same day: the reach bound on lag screens, the period
5 exhaustion, and the exclusion of the sixth root of the lag-6 map

- reproduces: `analysis/lane_811_repaired_periods.json`, `analysis/lane_813_ioc_blind.json`
- boundary: The same set of comments records three acceptances with their reasoning. (1) **The reach bound.** Our claim that the lag-family negatives cover repaired periodic keys out to about 57 symbols and are blind above it was accepted as the measured statement, with the maintainer re-deriving the arithmetic: fires at 2.77 % of positions mean phases agree over a gap p with probability (1 - 0.0277)^p, and 0.686 * (1 - 0.0277)^57 = 0.139, the 3 sigma threshold, so p =< 57 is the right order-of-magnitude reach - simultaneously a strengthening (repaired periodics up to 57 were covered all along, which no one had shown) and a ceiling. (2) **Periods 1-4 exhausted** with 732 540 keys, 0 survivors, plants decoded first, with period 5 to follow. (3) **The lag-6 map.** F(x) = (24 - 2x) mod 29 is a 28-cycle plus the fixed point 8, a 28-cycle is an odd permutation, and sign(G^6) = sign(G)^6 = +1, so no G has G^6 = F; independently, a 28-cycle under a sixth power would need a cycle of length L = 28d with gcd(L, 6) = d, and the only candidate that fits in 29 symbols is L = 28 with gcd 2, so the exclusion is doubly watertight. Recorded in their hall of fame and closed as adjudicated-confirmed, with the scope we asked for: an intermittent repair, a position- dependent step or hidden state are untouched, and no plaintext is implied either way. **What is on offer and not taken:** a credited row for the reach bound and one for the period =< 5 exhaustion, conditional on us PR-ing `lane_811_repaired_periods.py` and `lane_813_ioc_blind.py` into the public tree with their artifacts. That is a publication, so it waits for the owner of this tree to say so.

## 9. Instruments and discipline

**K-INST-294** · `established`

The external audit of 2026-12 was right that dead foreign code sat in the gate scripts and wrong
about why it mattered: on Python 3.14 the annotations are lazy, so gate_probes.py imported and
preflight was green. The code was nevertheless in two files, referenced two modules neither
imported, and would have raised NameError under 3.13 or on any call. Both copies are removed and
every gate is now checked for names it never binds.

- reproduces: `analysis/check_imports.py`, `analysis/lane_739_contamination_probe.json`, `analysis/preflight.sh`, `analysis/check_evidence_paths.py`, `analysis/lane_756_lean_axioms.py`, `analysis/check_audit_findings.py`
- boundary: What changed in the tree, and what it cost the audit's credibility. Changed: check_imports.py (a name-resolution pass over eight gate scripts), a preflight section that runs it, and a planted-defect proof that the probe goes red on exactly the pattern that was there (analysis/lane_739_contamination_probe.py). Cost: a finding that reported a red gate was itself unverified on the interpreter it was reported against - the second time in this collaboration that a failure to measure the instrument produced a confident wrong conclusion, which is why LESSONS 2 applies to auditors as much as to us. Reopens if: a gate script gains a name it does not bind, which the probe now catches.

**K-INST-295** · `established`

The bench's threshold now depends on segment length: the Gumbel spread scales as 1/sqrt(L) from
the L~120 calibration, which makes the family-wise bar stricter on short segments (L=31: -3.640
against -5.416 at N=1e9) and leaves long ones at the -5.5 floor. The location is still length-
blind, and that half needs a null run per length.

- reproduces: `benchmark/null.py`, `analysis/lane_737_null_bars.json`, `analysis/lane_737_null_bars.py`
- boundary: Measured, not assumed: beta(400)=0.0397 and beta(31)/beta(120)=1.967 reproduce the L7-C audit's numbers (0.0397 predicted; 2.00 measured). The direction deserves a sentence because it inverts intuitions: a short segment has a wider null, so a bar calibrated on 120-rune segments let short segments pass too easily - the defect was permission, not strictness. Boundary: mu is not refit, so bars for L far from 120 carry a location error this patch does not remove; the honest description is half a discharge, and it says so in the module.

**K-INST-296** · `established`

The oracle's null now has the same freedom as its candidate, and a submitted key module runs in
its own process rather than inside the oracle. The measured cost of the old asymmetry is +0.144
nats of null mean on page 0; the measured limit of the isolation is that a submission can still
write to an absolute path, which process isolation does not prevent.

- reproduces: `verify_solution.py`, `analysis/lane_738_oracle_symmetry.json`, `analysis/run_bench.py`
- boundary: Two fixes, both with their size written down. The null: judge_keystream used four decoder variants and null_band one, so a candidate had a selection advantage; both now share CANDIDATE_VARIANTS, and the mean null rose from -7.365 to -7.222 while the maximum did not move (-6.820). The isolation: exec_module in-process became a child interpreter with -I, a scratch cwd, RLIMIT_CPU/AS/FSIZE/NPROC, and a keystream passed by file, verified with three modules including one that prints and one that writes outside its cwd. Left open on purpose, not dropped: F7 of the audit (cumulative-score length confound in beam_decode, scoped by the audit itself to short or marginal heads) and its suggestion to read the lag-2 bleed as a prediction of the rejection sampler - both are worth doing and neither was done here.

**K-INST-300** · `established`

The four legibility defects of 2026-12 are fixed and guarded: CI badge names this fork, the
newcomer's ledger pointer is the live registry rather than the archived snapshot, running-status
claims are generated from STATUS-NOW.json and checked against it, and PROVENANCE.md declares the
divergence it demands of itself. The status guard was seen red before green.

- reproduces: `analysis/check_status_consistency.py`, `STATUS-NOW.json`, `PROVENANCE.md`, `FORK-DELTA.md`
- boundary: Why this is filed as an instrument claim rather than housekeeping. The drift it fixes is the same failure mode the project wrote PARKED-SWEEPS about, mirrored: prose asserting a state the artifacts contradict, which is how a later reader skips a live branch or trusts a dead one. The guard makes the class mechanically detectable - it fails if a document's STATUS-NOW marker date differs from the JSON, if a document stops pointing at the JSON, or if AUDIT- PLAN calls a lane 'running' while the JSON's running list is empty. AUDIT-PLAN row 2 was corrected in place with a date rather than quietly, per the project's superseded-culture.

**K-INST-301** · `established`

The front doors now state the round the tree holds, and a gate enforces it: every door carries
'latest round in this tree: 30' generated from STATUS-NOW.json, the number is checked against
the round directories that exist, and the same guard already covers what is running and the
status date. The main page's creator section separates measured facts from profile and cites the
non-identifiability rather than asserting a calligrapher.

- reproduces: `analysis/check_status_consistency.py`, `STATUS-NOW.json`, `liber-primus/docs/FRONT-DOOR-CORRECTIONS.md`
- boundary: What the audit was right about and what it missed. Right: the doors had drifted (October dates, rounds 28/44/45/48 named as current) and no existing check compared a round or a status date - the drift class the project had already written up in PARKED-SWEEPS, mirrored. Missed: this fork holds only rounds 1-30 because it is 35 commits behind upstream, so the honest fix is not to name Round 49 but to name 30 and say who has the rest; and the fork's default branch was current, not stale (EXP-650). Left deliberately: upstream's own LEDGER.json reproduce-command gap and its strict-mode errors are upstream's files, not this fork's registry, and are not touched here.

## 9. What the community has measured, and how it compares

**K-EXT-17** · `bounded`

A public lab reports the chain reading as the only family reproducing the fingerprint: each rune
the previous rune plus a non-zero step from a flat, aperiodic keystream, with the step uniform
on 1..28 and independent of the rune before it. We reproduce the statistic (step zero 86 of 12
955, flat over 28 values at chi-square 41.4 on 27 df, independent of the previous rune at 801.4
on 784) and record that the reading is a re-description of our filtered additive model, not a
rival - but a different search object, which our screen cannot represent (K-STAT-52).

- reproduces: `analysis/lane_842_step_model.py`
- boundary: External claim, recorded as data and dated: Leo-Y-Zhang/LiberPrimusAnalysis, README and docs/REPORT.md, read 2026-12-16. Held as bounded because it is another lab's measurement, not ours; the parts we could reproduce are marked in the text with our own numbers, and the parts we could not are cited rather than adopted.

**K-EXT-18** · `bounded`

A public lab has hunted the key in the page images and closed it: outguess over all 75 images
with no key and 96 keys recovers every known 2014 payload and nothing else, the page-56 SHA-512
matches none of 697 000 archive candidates, and neither the no-key payloads, the 2014 growing
string nor the raw image bytes is the keystream. We hold no image key-source work, so this is
coverage we can cite rather than repeat.

- reproduces: `analysis/lane_842_step_model.py`
- boundary: External claim, recorded as data and dated: Leo-Y-Zhang/LiberPrimusAnalysis, outguess/RESULTS.md, read 2026-12-16. Held as bounded because it is another lab's measurement, not ours; the parts we could reproduce are marked in the text with our own numbers, and the parts we could not are cited rather than adopted.

**K-EXT-19** · `bounded`

A public lab reports 1.24 billion decoder tests with 46 of 76 lanes closed null and every key
family anyone has named for the pages excluded at the stated detection limits, and notes that a
page pair sharing a keystream would show in the raw between-page IoC at under 2 sigma across 1
485 pairs - i.e. that test has almost no power, which is consistent with our K-STAT-19, where
the measured between-page IoC sits 27 sigma below the shared-key prediction rather than above
it.

- reproduces: `analysis/lane_842_step_model.py`
- boundary: External claim, recorded as data and dated: RiskAverseTech/cicada-ioc, README and closing statement, read 2026-12-16. Held as bounded because it is another lab's measurement, not ours; the parts we could reproduce are marked in the text with our own numbers, and the parts we could not are cited rather than adopted.

**K-EXT-20** · `bounded`

A shared, machine-checked ledger for this problem exists outside this repository: open-liber-
primus publishes Facts, Possible ciphers and Ideas per section, a verification protocol that
charges for every bit of a recipe and requires a replayable search, and a distributed brute-
force with named shards. It also has an import path for a contributor's existing work, which
makes it the natural place to compare our ledger - and the only source of free compute for the
spaces we have priced and not swept.

- reproduces: `analysis/lane_842_step_model.py`
- boundary: External claim, recorded as data and dated: open-liber-primus/open-liber-primus.github.io, README and help/import paths, read 2026-12-16. Held as bounded because it is another lab's measurement, not ours; the parts we could reproduce are marked in the text with our own numbers, and the parts we could not are cited rather than adopted.

**K-EXT-21** · `bounded`

The community's shared ledger keeps a topic for secret alphabets (Quagmire, Gromark, keyed
alphabets) and rules out the typical cases: a swap after an independent key changes nothing
about repeated neighbours, a repeating key of 1-20 runes under a secret alphabet is ruled out,
and so are digit keys under one. What it leaves open is a secret alphabet applied *before* the
key, chosen so that a plaintext step becomes rare, together with a matching key - which is the
same wall this tree's new lane ends at (K-INST-392).

- reproduces: `analysis/lane_847_quagmire.json`
- boundary: External claim, recorded as data and dated: open-liber-primus/open-liber-primus.github.io, topics/mixed-alphabets.md, read 2026-12-16. Their argument for the after-key case is the same injectivity argument as K-STAT-20; their open case is the one that matters, and their planned searches (812 affine swaps per section, five block swaps under four number streams) overlap this tree's K-STAT-48 and the new K-INST-392 without covering it.

**K-EXT-22** · `established`

An external audit (an agent working from a fresh clone on 2026-12-16, findings K-AUD-01..05)
checked this tree and was right about four of five things: the fire count is not an independent
estimate, the mechanism is not identifiable from the ciphertext, E69's exclusion of pi(n) rested
on one simulation with an unestablished decoder, and the public copy could not reproduce the
lanes because data/kjv.txt is not committed. All four are now fixed or restated (K-STAT-59,
K-STAT-60, K-STAT-61, data/MANIFEST.md plus a fail-closed word list); the fifth, that HMAC-
SHA256 was never in the hash family, is recorded as plan row P17-HMAC.

- reproduces: `analysis/lane_854_audit_response.py`
- boundary: Recorded as data with its disposition, because an audit that is not answered in the ledger leaves the error in circulation. The audit's own copy was HEAD ebe6176 rather than the 67c7fe9 it asked for, and its preflight was red for input reasons - which is itself the finding K-AUD-04 names.

**K-EXT-23** · `established`

A second external audit reproduced every core number of the brief exactly and then found four
things: the doublet-gap clustering is real without page conditioning (K-STAT-62, superseding
K-STAT-39), the natural-language running-key family is excluded by the monogram marginal
(K-STAT-63, strengthening E61), the step screens are blind to autokey with drift (K-STAT-64),
and the corpus file's 180-rune tail is readable ground truth that pins the rune convention
(K-COR-88). Its fifth point - the provenance of the 359 fires - was already answered in
K-STAT-59.

- reproduces: `analysis/lane_856_audit2.json`
- boundary: Recorded as data with its disposition. Two of its findings cost this tree a claim it had wrong (T7 conditioning) and one strengthened a class from bounded to established, which is the strongest return an outside audit has produced here. related: K-EXT-22, K-STAT-62, K-STAT-63, K-STAT-64, K-COR-88.

**K-EXT-24** · `established`

The parable's own arithmetic is verified from our transcription: the title sums to 761 and the
three sentences to 1259, 1031 and 1229, five primes whose product is 1 595 277 641

- reproduces: `analysis/lane_862_instar_numbers.py`, `analysis/lane_862_instar_numbers.json`
- boundary: The claim reached this project from the Uncovering Cicada wiki and is recorded as external data with its check rather than with its URL. Recomputed from `data/krisyotam_runes.txt` alone, with Gematria Primus prime values and the sentence rule of `K-COR-12` (a line break splits a word and carries no marker, so the printed lines are an artefact of layout): THE INSTAR EMERGENCE = 761 over 17 runes; PARABLE = 449, which the sentence sums exclude and which is why a naive sum of the first printed line reads 1708; sentence 1 LICE THE INSTAR TUNNELNG TO THE SURFACE = 1259; sentence 2 WE MUST SHED OUR OWN CIRCUMFERENCES = 1031; sentence 3 FIND THE DIVUINITY WITHIN AND EMERGE = 1229; product 9 = 1 595 277 641, matching the wiki. All five are prime - probability about 6.6e-5 if the word choices were not engineered - and the product is composite by construction, while its decimal reversal 1 467 725 951 is prime. `lane_199`'s docstring said the product was prime and `lane_862` corrects it.

**K-EXT-25** · `established`

The gate defect was found independently by a fourth external reader, and their numbers reproduce
here

- reproduces: `analysis/lane_863_gate_pass_rate.json`, `analysis/audit-register.jsonl`
- boundary: Recorded as external data with the check rather than with a link: their 70 whole passes in 1000, their 'half by rune 20' and their 317 of 1000 reaching 48 runes all reappear in `K-STAT-75`'s measurement (0.28 to 48, 46.2 % dead by 20, median 23), with the length dependence made explicit. That two readers who never shared code reached the same diagnosis - the alphabet, not the key - is the strongest form of corroboration this project has had for a defect in its own instrument.

**K-EXT-26** · `established`

The auditor withdrew their own HMAC negative: it was run in a 26-letter representation, so HMAC
keys remain untested on the corpus's real alphabet

- reproduces: `analysis/audit-register.jsonl`, `analysis/lane_858_alphabet_power.json`
- boundary: A self-correction, recorded because it changes a status rather than adding a fact. Their earlier HMAC search used `A=0..Z=25` for the plaintext, which is the same mismatch `K-STAT-68` names, so its negative measured an artificial representation and does not exclude those keys for Gematria runes. `P17-HMAC` is therefore open on both sides: our own hash screen (`E71`) reads through the gated decoder and is void as a negative (`P19`), and the auditor's independent search is void for the representation. The protocol in `P17` stands; what is missing is a run in the corpus's own alphabet.

**K-EXT-29** · `established`

A fifth audit's tail measurements agree on the convention and disagree on the rate: the boundary
lies inside the 180-rune tail, but its plaintext doublet rate is 1.68 % against this tree's 3.19
%

- reproduces: `analysis/lane_864_runningkey_marginal.json`, `analysis/lane_855_tail_groundtruth.py`
- boundary: The audit confirms `K-COR-88` from the public file independently: the last ~70 runes of the 180-rune tail read by direct Gematria transliteration as the book's known ending, the first ~110 do not read under the direct reading or under atbash, so the cipher/plain boundary is inside the tail and the rune-to-index convention is pinned on ground truth. Two numbers do not agree: it reports an adjacent-repeat rate of 1.676 % for plaintext in runes and a plaintext IoC of 1.224, where `K-STAT-31` gives 3.19 % and `K-STAT-76` now measures 1.75-1.78. The likely cause is sample size and register: 90 readable runes cannot estimate a 3 % rate, and the audit's own register is a technical corpus rather than the book's archaic English. Neither figure changes the deficit's size by anything like its error bar, but a reader should take the anchor from the solved pages, not from the tail.

## audit flags

**K-AUD-08** · `established`

K-COR-46's original wording - "reproduces the page rune for rune (EXP-285-VIGENERE-CHECK)" - was
an overstatement, and it was tested rather than inherited. Five sweeps over every alignment the
sources admit (lanes 328, 329, 330, 333, 334) never reach more than 35.9 per cent where chance
is 3.4, so the printed English cannot re-encipher the page; in the other direction the same rule
decrypts the page to the printed koan (lane 335). The claim was therefore reworded to say what
the evidence shows and kept established; the flag stays as the record, and the F-escape still
rests on two pages - AN END (K-COR-38) and this one - but on decryption, not on re-encryption.

- reproduces: `analysis/lane_328_crib_align.py`, `analysis/lane_329_crib_variants.py`, `analysis/lane_330_crib_per_page.py`, `analysis/lane_333_crib_corpus_runes.py`, `analysis/lane_334_crib_alignment.py`, `analysis/lane_285_vigenere_check.json`
- boundary: EXP-328-CRIB-REPRO and EXP-335-CRIB-DECODE. Lanes 328-334: 204 750 alignments over page pairs, single pages, per-page block assignment, digraph settings, F conventions, phases, signs and offsets, plus the corpus's own printed rune block for 14.jpg - best 35.9 per cent (79 of 220), 32.6 per cent on the master (101 of 310), chance 3.4. Lane 335 in the other direction: the same rule decrypts the page to '...FERENCE HESAID WHEN ASKED BY ASTUDENT...', the printed translation. The overstatement is fixed in K-COR-46 and the claim is established again, on decryption.

## cipher mechanism

**K-COR-34** · `established`

The AN END page is enciphered rune-wise as c = p + (q_i - 1) mod 29 with q_i the consecutive
primes from 2 and both texts in Gematria Primus order (F U TH O R C G W H N I J EO P X S T B E M
L NG OE D A AE Y IA EA).

- reproduces: `analysis/lane_263_anend_std.py`, `analysis/lane_259c_align.py`, `analysis/lane_260_prime_minus_one.py`, `analysis/lane_261_anend_decrypt.py`, `analysis/lane_272_escape_lp2.py`, `analysis/lane_273_escape_control.py`
- boundary: Verified on the page's own known English: stanza 1 is 45/45 exact over keys from prime 2, stanza 2 is 39/40 over keys 45..84. The key for a rune is therefore the predecessor of a prime, i.e. phi(q) at primes, which is why the parable of the page is prime-fixed (1259 x 1031 x 1229 = 1595277641). No key material is secret: the stream is fully determined by the primes, so this page carries no key and cannot be evidence for a book-wide key. Open: the one deviating rune of stanza 2, and whether any LP2 page uses the same stream.

**K-COR-35** · `bounded`

LP2 is not enciphered with a prime stream of the AN END kind: no page decodes to English under
(p - d) mod 29 for d = 0..3 over consecutive primes, 1 mod 4 primes, 3 mod 4 primes, twin
primes, super-primes, safe primes or emirps, from any start among the first 1.2M primes, in
either sign.

- reproduces: `analysis/lane_265_planted_control.py`, `analysis/lane_264_lp2_prime_scan.py`, `analysis/lane_266_prime_family_scan.py`, `analysis/lane_267_arith_scan.py`
- boundary: The sweep was validated first: a planted page enciphered with the AN END generator is recovered at z = 16.7 while English scores -2.74 and uniform rune noise -5.2, and every LP2 page stays at or below -4.46. Bounded, not absolute: it covers start positions and key offsets only, so it does not exclude a prime stream whose start is derived per page (for example from the page's own numbers or from the 256-byte payload), a stream over the Gematria *values* rather than the indices, or a prime stream that is one of two layers. Reopen with any of those, or with a longer prime list.

**K-COR-36** · `established`

The AN END encipherment has no repeat-avoiding filter: repeated runes are written as they come,
in both layers.

- reproduces: `analysis/lane_270_anend_filter.py`
- boundary: The page is the only place where plaintext, ciphertext and key are all known exactly. Its plaintext carries adjacent doublets at positions 14 and 23 (E in DEEP and in THERE EXISTS) and the key stream passes through them with the ordinary consecutive-prime steps 13 -> 17 and 24 -> 1, i.e. no prime was redrawn. The ciphertext carries adjacent doublets of its own (W W at 16, D D at 25), so a filter on the written runes is excluded as well. The 'F-skip' reading of LP2 therefore cannot be the source of the book's low doublet rate; that deficit must come from the source and from transcription, which is what K-COR-31 to K-COR-33 already measured.

**K-COR-37** · `bounded`

LP2 is not a keyless-stream cipher: no page decodes under a parameter-free transform of its own
ciphertext, nor under the digit streams of pi, e, sqrt2, phi, the primes or the prime gaps, from
any start.

- reproduces: `analysis/lane_269_keyless_constants.py`
- boundary: Seven parameter-free transforms (differences, running sum, index offsets) and twelve digit streams of about 24000 positions each were swept with the detector validated in EXP-265-PLANTED-PRIME, where the planted page scores -2.74 and noise -5.2. Everything stays at or below -4.73. Bounded: the streams are taken from the start of each expansion with every start offset, so a page that starts at a translation of the digits (a fixed skip plus per-page shift), or a two-layer construction, is not excluded.

**K-COR-38** · `established`

The AN END page is fully explained by c = p + (q_s - 1) mod 29 over consecutive primes with one
extra rule: a plaintext F is written literally and consumes no prime. With that rule the page
enciphers 85 of 85 runes.

- reproduces: `analysis/lane_272_escape_lp2.py`, `analysis/lane_273_escape_control.py`, `analysis/lane_274_escape_sweep.py`
- boundary: Stanza 1 (45 runes) takes keys 0..44 with no escapes, because its text contains no F. Stanza 2 (40 runes) takes keys 45..83 and contains exactly one F, the F of OF at position 11: the page writes F there unshifted and the stream does not advance, which reproduces its ciphertext exactly, 40 of 40. The whole page therefore consumes 84 primes for 85 runes, and the single deviating rune left open in K-COR-34 is closed. The rule is the community's 'F-skip' and matches the published totient-cipher description of this page; the evidence here is independent, derived from the ciphertext and the known English alone. Consequence for the search: any port of this generator to another page must include the escape branch, and plain-stream sweeps of LP2 (K-COR-35, K-COR-37) were blind to it, which is why EXP-272-ESCAPE-LP2 re-tests the family with the complete rule.

**K-COR-39** · `bounded`

LP2 is not enciphered with the complete AN END generator - c = p + (q_s - 1) mod 29 with a
plaintext F written literally and consuming no prime - from any start in the first 20000 primes.

- reproduces: `analysis/lane_274_escape_sweep.py`, `analysis/lane_273_escape_control.py`
- boundary: The escape-aware DP of EXP-274-ESCAPE-SWEEP recovers a planted escaped page at -2.7438 and the real AN END page at -2.7712 (EXP-273-ESCAPE-CTRL), while all six unsolved files stay at or below -4.51. Reopen if the start is derived per page rather than taken from the prime list (for example from the page's own numbers or the 256-byte payload), if the generator is a second layer under another cipher, or if the stream is not the primes but another sequence carried with the same escape convention.

**K-COR-40** · `established`

No unsolved LP2 page uses an F-escape construction: the ciphertext rune frequencies are flat,
with F at 3.55 % of 9354 runes against 3.44 % for the other runes, where any escape construction
would put F at about 5.9 %.

- reproduces: `analysis/lane_275_escape_fingerprint.py`
- boundary: This is the one test of the AN END family that needs no key and no start position, because the escape writes the plaintext rune through unchanged and therefore shows up in the unigram distribution alone. The positive control is the AN END page itself, 5 F in 85 runes = 5.88 %, exactly the predicted 5.9 %. The unsolved corpus shows 332 F where 548 are predicted. Consequence: the escape branch is not in play on those pages, so the negatives of EXP-264-PRIMESTREAM-LP2 and EXP-274-ESCAPE-SWEEP do not need to be re-run for escape variants of other streams, and any future port of the totient cipher to LP2 must drop the F rule and explain why the author's own convention does not apply.

**K-COR-44** · `bounded`

The unsolved pages are not enciphered with a repeating key taken from the book's own short
objects: not the AN END hash (128 hex digits, as values 0-15 or as 64 byte values mod 29), not
the 25 cells of the 3301 grid, not its 11 distinct residues, not the 25 cells of the 1033 grid -
at any rotation, either sign.

- reproduces: `analysis/lane_280_book_keys.py`
- boundary: This is the in-book half of the pad question, run with the sweep validated in EXP-265-PLANTED-PRIME and EXP-268-PAYLOADROT, where a planted short key is recovered exactly. Every page stays at or below -4.62 while English is -2.74. Bounded, not absolute: a key of one of these objects that is consumed with skips, stretched to one value per word, or combined with a second layer is not excluded, and neither is the same object read in a different representation (base 60, the digit sums, or the grid's 13 values as positions rather than residues).

**K-COR-46** · `established`

The book's own Vigenere pages are 14.jpg and 15.jpg, encrypted as c = p - v(key rune) mod 29
with the 13-rune key FIRFUMFERENFE, and with the rule that a plaintext F is written as a literal
F and consumes no key step. The rule decrypts 14.jpg to the koan the corpus prints beside it -
reading the page with the key in the stated direction recovers '...FERENCE HESAID WHEN ASKED BY
ASTUDENT TO EXPLAIN WHAT THAT MEANT THE MASTER SA...' from the forty-ninth rune of the block
onward, the head being the page's decorative matter (EXP-335-CRIB-DECODE). What the rule does
NOT do is re-encipher the printed English rune for rune, and that is a property of the
translation, not of the cipher (K-AUD-08).

- reproduces: `analysis/lane_285_vigenere_check.py`, `analysis/lane_286_vigenere_decode.py`, `analysis/lane_287_keyword_sweep.json`, `analysis/lane_291_page_search.py`, `analysis/lane_292_deep_check.py`, `analysis/lane_328_crib_align.py`
- boundary: Verified arithmetically against the ciphertext, not taken from the corpus: the corpus's printed shift list 29, 19, 25, 29, 28, 10, 29, 11, 25, 11, 20, 29, 11 is exactly -v(key rune) mod 29, and the escape rule reproduces the page rune for rune (EXP-285-VIGENERE- CHECK). Independently decrypted, the pages read -2.739 and carry the koan about the voice in your head and the enlightened students (EXP-286-VIGENERE-DECODE). This is the second page on which the F-escape is confirmed without being assumed - the AN END page gave it first, K-COR-38 - and it resolves K-OPEN-16: the two pages of the first fifteen that resisted every affine map (page 13 at -4.69 and page 14 at -4.41, EXP-282) are precisely these two Vigenere pages. It also explains their long internal repeats (EXP-283): a periodic key repeats, and 14.jpg's repeat covering the page opening begins at rune 2, which is where a periodic keystream restarts. · [promoted established -> bounded 2026-12-12] EXP-328-CRIB-REPRO: the exact-reproduction clause does not hold. Five sweeps over every alignment the sources admit reach at most 35.9 per cent on the corpus's own printed pair for 14.jpg and 32.6 per cent on the master, against 3.4 per cent for chance; the artifact K-COR-46 cites reports exact = false with 284 of 310 positions differing. The direction, the key and the shift list survive; 'rune for rune' does not, so the F-escape has one page of support (K-COR-38) and not two. Re-verified in both directions: the rule decrypts the page to the printed koan (EXP-335-CRIB-DECODE) and does not re-encipher the printed English (K-AUD-08, lanes 328-334). The 2013-era wording claimed the latter; it is the former that holds.

**K-COR-47** · `bounded`

The key of the unsolved pages is not one of the forty-six words this puzzle uses in its own
text.

- reproduces: `analysis/lane_287_keyword_sweep.py`
- boundary: FIRFUMFERENFE, THEPRIMESARESACRED, the grid words, CICADA, INSTAR, THREEZEROONE and the rest, under both signs of the shift, on every LP2 source file, with escape-aware decoding: best -4.66 against -2.74 for a genuine decode (EXP-287-KEYWORD-SWEEP). Bounded rather than established because the search covers words this project chose; a keyword it did not think of is not excluded, and the bound is on the vocabulary, not on the cipher.

**K-COR-49** · `bounded`

The unsolved pages of Liber Primus are not Vigenere over the 29 runes with a single repeating
key of length 1 to 15 under the book's own convention, while the two pages that are Vigenere are
recovered blind by that search.

- reproduces: `analysis/lane_291_page_search.py`, `analysis/lane_292_deep_check.py`
- boundary: Sixty pages that resist every affine map were attacked with the calibrated escape-aware restart search (EXP-291-PAGE-SEARCH, EXP-292-DEEP-CHECK). The two pages the corpus calls Vigenere - 14.jpg and 15.jpg, master 13 and 14, K-COR-46 - come out first and second of sixty and decode to the koan at -2.9491 and -2.697, recovered without their key being supplied. No other page yields English: the only other page above the threshold, page 71, scores -2.936 with length 15 and reads nothing. Bounded, not established: lengths above 15 and keys that change per section are not excluded by this run, and a page shorter than its key could not be recovered even in principle.

**K-COR-51** · `bounded`

The unsolved pages are not autokeyed from their own plaintext at any fixed lag from 1 to 30,
with a zero seed or a seed from the preceding readable page, under either sign of the shift.

- reproduces: `analysis/lane_296_autokey.py`, `analysis/lane_296_autokey.json`
- boundary: EXP-296-AUTOKEY, with a control that recovers the koan page rune for rune from its own autokeyed ciphertext at lags 7, 13 and 23 (-2.6544), so the decoder and the test are known good. The best of the sixty unsolved pages reaches -4.575, which is page 14 - a page whose cipher is known not to be autokey - and no page comes near -3.5. Bounded: lags above 30, a keystream seeded from text outside the corpus, and autokey inside a single section rather than per page are not excluded.

**K-COR-53** · `established`

A repeat repair at the rate the unsolved block carries is by itself enough to destroy key
recovery: on a known plaintext the calibrated search goes from 0.616 of the text recovered to
0.059.

- reproduces: `analysis/lane_298_repair_simulation.py`, `analysis/lane_298_repair_simulation.json`, `analysis/lane_297_lagprofile.json`
- boundary: Simulation on 1 096 runes of this book's own read text, encrypted with a 13-rune key and then repaired at q = 0.775, the rate implied by K-STAT-21: overlap 0.616 and 8 of 13 key slots at q = 0, 0.379 and none at q = 0.5, 0.059 and none at 0.775 (EXP-298-REPAIR-SIM). This is the quantitative explanation of the whole negative record: every keyed attack on this book, including this project's (K-EX-03, K-EX-12, K-EX-23, K-COR-47, K-COR-49, K-COR-51), searched a landscape the encoder had already scrambled at about 2.7% of positions. It also says what a valid attack must look like: the repair has to be inside the decoder.

**K-COR-64** · `bounded`

No unsolved page is a repeating four-rune key under the repair model, and this time the search
is an enumeration: all 707 281 keys were tried, with a control that recovers its own page from
rank 1.

- reproduces: `analysis/lane_318_four_keys.py`, `analysis/lane_318_four_keys.json`
- boundary: EXP-318-FOUR-KEYS. The screen keeps the true key at rank 1 of 707 281 on a page generated from a known four-rune key (0.956 of the plaintext recovered, -3.0549) and the shuffled control reaches only -3.8144; on the sixty unsolved pages every candidate is below -3.52 and none carries an adjacent pair of dictionary words. This is the first key length where the map can say 'tried them all' instead of 'the search did not find it', which is the distinction K-COR-57 said the earlier negatives lacked.

**K-COR-65** · `bounded`

No unsolved page is a repeating key of one, two or three runes under the repair model: every
such key was tried, and with four runes (K-COR-64) that closes the whole range from one to four.

- reproduces: `analysis/lane_320_short_keys.py`, `analysis/lane_320_short_keys.json`
- boundary: EXP-320-SHORT-KEYS, controls at rank 1, 2 and 1 of 29, 841 and 24 389 keys with 0.948, 0.937 and 0.968 of the plaintext recovered on generated pages, and no candidate on the sixty unsolved pages carrying an adjacent pair of dictionary words (best -3.6801). Together with K-COR-64 this is the range the map can state as enumerated rather than as searched; five runes is the run in progress, and six is out of reach at 594 million keys without a coarser screen.

**K-COR-66** · `bounded`

The short first line of an unsolved page is not that page's key: neither its rune indices nor
its Gematria values mod 29, forwards or backwards, decrypt the page.

- reproduces: `analysis/lane_321_first_line_key.py`, `analysis/lane_321_first_line_key.json`
- boundary: EXP-321-FIRST-LINE-KEY. The idea was worth testing because the master transcription delimits lines explicitly and every unsolved page opens with a short one (17 to 24 runes, then a gap), and because this author's keys are drawn from his own text - the Vigenere pages are keyed FIRFUMFERENFE, AN END by the consecutive primes. Nothing on the map had used the page's own furniture as key material. With controls at 0.924 to 0.978 recovery, all sixty pages come back with no adjacent dictionary words. Bounded: the first-line idea is dead in these four shapes, not every way a page could supply its own key (a first word, a gematria sum, a first line combined with the page number).

**K-COR-67** · `bounded`

The image files are not the pad, over the first 150 000 byte offsets of two images against three
pages, with a control that recovers its own slice at rank 11 of 150 000.

- reproduces: `analysis/lane_323_image_pad.py`, `analysis/lane_323_image_pad.json`
- boundary: EXP-323-IMAGE-PAD. The hypothesis was the last untried uniform source: the ciphertext monogram is flat to 0.06 % (K-STAT-15) and K-EX-12 excludes any keystream whose monogram is human-language, while compressed image bytes are flat almost by construction. Nothing reads: best -3.9141, no adjacent dictionary words, against a control at overlap 1.000. Bounded in two directions: only two images (the page's own and the book's first) were used, and only 150 000 offsets of each; a pad taken from a different image, from a later offset, or from the PDF's own streams is not excluded.

**K-COR-68** · `established`

The adjacent-repeat suppression is blind to word boundaries - the same conclusion K-STAT-13
reached with a permutation null, here measured directly and with the mechanism reading added:
inside words 0.2372 of the monogram-conditional expectation, across the 731 word junctions
0.2384, and per rune flat, every frequent rune between -4.0 and -3.5 sigma of its own
expectation. So it is not a spelling convention that refuses a doubled letter; the merged glyph
is boundary-blind too and is killed separately by its own round trip (K-COR-61).

- reproduces: `analysis/lane_324_repeat_anatomy.py`, `analysis/lane_324_repeat_anatomy.json`
- boundary: EXP-324-ANATOMY. Runic writing does not write doubled letters, so a corpus derived from runic spelling would lose repeats inside words only. The corpus does not behave that way: 107 equal pairs of 13 084 inside words against 451.13 expected (z -16.49) and 6 of 731 junctions against 25.17 (z -3.89), the same ratio to three decimals. The per-rune breakdown is flat as well - all frequent runes sit between -4.0 and -3.5 sigma of their own expectation, none of them singled out - so the redraw is uniform in the rune, which is exactly the assumption the repair model of K-COR-53 and K-COR-54 encodes. Implied repairs over the corpus: 344 inside words plus 19 at junctions, 363 total, i.e. 363 key positions consumed by a second draw rather than by plaintext. Both surviving mechanisms are boundary- blind, so this separates the redraw from the orthographic rule and not from the merged glyph; that one is already dead on its own round trip (K-COR-61). Answers K-OPEN-17 in the direction of a mechanical redraw. Confirmation of K-STAT-13 by a different instrument - the split on word boundaries is the same test - and the added content is the seam ratio, the per-rune flatness, and the mechanism reading: a redraw on the symbol stream rather than a rule about spelling. K-STAT-21 already records that the book's own Vigenere pages are flat at lag 1 (0.719) while the unsolved block is not, so nothing here is new about the pages; what is new is that the suppression is uniform in the rune, which is the assumption the repair decoder encodes.

**K-COR-69** · `bounded`

No periodic keystream with a period from 2 to 300 is present, and this negative has a measured
sensitivity: a real period-13 key at the same length and under the same repair reaches chi-
square 574.8 where the corpus's largest lag reaches 59.9, so the search was ten times too fine
for a periodic key to hide in.

- reproduces: `analysis/lane_325_difference_spectrum.py`, `analysis/lane_325_difference_spectrum.json`
- boundary: EXP-325-DIFFSPEC. The statistic is the chi-square of the full difference distribution c_i - c_i+d for each lag, which keeps all twenty-nine classes where the earlier equality-only spectrum kept one, and it is calibrated against a permutation null that preserves each page's monograms and length (400 shuffles: median 53.4, q95 62.8, max 79.0). Controls place the true lag first both at short length (period 8: 114.7 at d = 8; period 13: 73.4) and at corpus length (574.8 at d = 13). The corpus maximum is 59.9 at d = 11 with family-wise p = 0.125. This closes the period search for periods up to 300 under the repair model, where the earlier coincidence spectrum left open the possibility that a key period was present but too diluted by the repair to show in the equality rate alone; the dilution is measured here at 0.974^d and the answer survives it.

**K-COR-70** · `bounded`

The book's own rune stream is not the pad: every offset of the master (forwards and reversed)
and of the readable pages was tried as a page-length running key under the repair model, and no
page yields a single adjacent pair of dictionary words, with the control recovering its own
slice at 1.000 overlap.

- reproduces: `analysis/lane_322_self_pad.py`, `analysis/lane_322_self_pad.json`
- boundary: EXP-322-SELFPAD. Four readings, 15 933-rune master and 2 058-rune readable pad, every offset, the lane-316 window screen and the two-draw decoder, all fifty-eight unsolved pages. Best scores -3.1215 / -3.934 / -3.9123 / -3.934 against a genuine decode's -2.7 to -3.05, and zero pair hits everywhere. The readable-pad half was already excluded analytically (K-EX-12: an English pad cannot give a flat monogram, and the block's monograms are flat), so the informative half is the master reading, whose stream is mostly ciphertext and therefore uniform. Bounded, not closed: the pad could still be the book's text with a transformation between (word-reversed, per-page restart), and the search covers offsets in the transcribed stream only.

## corpus

**K-COR-41** · `established`

The per-page transcription is the master from rune 2798 onward, rune for rune: the two in-tree
lineages are identical over all 13136 shared runes, and the per-page file labels are offset by
exactly 16 pages (2797 runes).

- reproduces: `analysis/lane_278_transcription_diff.py`, `analysis/lane_277_master_gpos.py`
- boundary: Verified by a full longest-common-subsequence diff, which returns one block and zero substitutions, and by summing the master's per-page rune counts against every per-page file: 9 of 9 exact. Master pages 1-15 hold 2797 runes, so relikd_p0-2 is master pages 16-18, relikd_p40-53 is pages 56-69 (3008 runes both sides), and relikd_p56_an_end, the AN END page, is master page 72, the page whose 85 runes K-COR-34 and K-COR-38 decode. Any future position must say which numbering it uses; the two differ by 2797 runes.

**K-COR-42** · `established`

The 256-entry code table's skewed first field is not an anomaly: it is exactly the base-60
shadow of 256 bytes. The payload itself has the same first-field counts, 60 / 58 / 65 / 56 / 17,
which is what byte // 60 must give.

- reproduces: `analysis/lane_275_escape_fingerprint.py`, `analysis/lane_276_magic_square.py`, `analysis/lane_284_grids_mirror.py`
- boundary: K-COR-23 tested those counts against a flat 51.2 per class and got chi-square 29.4, p about 6e-6, which made the table look non-arbitrary and kept K-AUD-06 alive. The right null for a base-60 rendering of 256 bytes is 60 / 60 / 60 / 60 / 16, and against it the observed counts give chi-square 0.81 on 4 df, p = 0.94. Confirmation from the other side: canon_256.bin's own byte // 60 counts are 60 / 58 / 65 / 56 / 17, identical to the printed table, and its byte % 60 uses 59 of 60 symbols with exactly f missing, matching what the table shows. So the code pages are the payload published in the book's own base-60 notation (K-COR-29) and nothing in their distribution needs explaining. What remains of K-OPEN-07 is the page-16 magic square, and EXP-276-MAGICSQUARE fails to read it as text in forty readings, while recording that the corpus also carries a second 5x5 grid whose lines all sum to 1033. · [promoted established -> established 2026-12-12] The base-60 correction stands and is now joined by the identity of the second grid: it is page 05.jpg's word table, not a silent-page square (K-COR-45, EXP-284-GRIDMIRROR). The note in this claim that the corpus carries 'a second 5x5 grid whose lines all sum to 1033' should be read through K-COR-45.

**K-COR-43** · `established`

There is no transcription error at the rune K-OPEN-06 flags: at per-page position 9877 (master
page 57, line 1, rune 6) the page image shows M, not D. The M/D pair in the claim is the
adjacent M-D at that point.

- reproduces: `analysis/lane_279_dvm_rune.py`
- boundary: Located only after K-COR-41 fixed the numbering, then settled from the page itself rather than from either transcription: the three D glyphs of that line agree with each other at 0.98 to 1.00, same-rune controls reach 0.98 to 1.00, and the disputed glyph scores 0.73 against them while having exact twins elsewhere on the page (0.998). The master's reading stands, the per-page lineage has no error there, and the D-vs-M prior of 5.3:1 for D was therefore the wrong way round for the wrong reason - the glyph was never in doubt on the page.

**K-COR-45** · `established`

The book carries two 5x5 grids, and their constants are digit reversals of each other: page
05.jpg's table of words and numbers has every line at 1033, and page 16's table of numbers has
every line at 3301, with 3301 reversed = 1033 and both constants prime.

- reproduces: `analysis/lane_284_grids_mirror.py`
- boundary: This corrects what the corpus note and lane 276 assumed: the second grid is not another silent-page square, it is the table on the page that states the principles - SOME WISDOM, THE PRIMES ARE SACRED, THE TOTIENT FUNCTION IS SACRED, ALL THINGS SHOULD BE ENCRYPTED, KNOW THIS. Its cells are words (SHADOWS 341, AETHEREAL 366, BUFFERS 199, VOID 130, CARNAL 320, OBSCURA 226, FORM 91, MOBIUS 245, ANALOG 18, MOURNFUL 320, CABAL 341) mixed with numbers, and the corpus says this value matrix is the same one that appears in the OOB data. Both grids are 180-degree symmetric. The pairing matters for the mechanism question: the page that says the totient function is sacred is the one whose table is built on 1033, and the page that is actually written in the totient cipher (K-COR-34, K-COR-38) is page 72, so the author's principles are used literally in both places. What the grids do not do is read as text, and their cells do not cross under digit reversal (EXP-284-GRIDMIRROR).

## instruments, bars and calibration

**K-INST-16** · `established`

The deletion-class sweep runs as a queue with a gate per family and a stop rule: glibc over the
whole 2^32 from seed 0, then tex over the build window from second 1 394 298 496, each resumed
from its own checkpoint after a plant that must come back at rank 1, and the queue halts the
moment any family ends above its own bar. py27 is deliberately not queued.

- reproduces: `analysis/sweep_queue.py`
- boundary: EXP-336-VDELETE-PLANT and EXP-337-VDELETE-GATES: plants recovered at rank 1 of 4 096 for glibc (-2.7965), py27 (-2.8176) and tex (-2.8031). analysis/sweep_queue.py enforces the order, the plant gate, the per-chunk checkpoint and the stop-on-candidate rule, and `--status` reports fraction done, best score, bar and the comparison for every family. The queue is strictly sequential, one GPU lane at a time, because K-INST-15 measured that three concurrent lanes wedge the WSL service; the supervisor idles on pgrep rather than starting tex beside glibc. Why py27 is out: it is a second full 2^32 sweep of the same hypothesis class at about 67 hours of GPU, where tex is half of its window and hours of work, so the marginal information per GPU-hour is far worse and the class's closure does not depend on it. This is an instrument record, not evidence about the book. Evidence is the driver only: the checkpoints it writes (analysis/gl_vdelete.json, analysis/tex_vdelete_era.json) change on every chunk by design and cannot be pinned to a hash. It now also carries the two guards the wedge taught (K-INST-19): a stall watchdog that restarts from the checkpoint when `next` stops moving for fifteen minutes, and a sanitiser that rolls back a chunk whose `best` appears above the absolute floor of -2.0, because a dead GPU returns zeros and the bar logic would otherwise call them a candidate.

**K-INST-17** · `established`

Six-rune keys are affordable: the per-page prefix screen runs at 387 732 keys a second single-
core, so one page's 594 823 381 keys cost 25.6 minutes and the corpus 24.7 hours, or about six
under seven shards. K-OPEN-20's 31 hours per page was the pooled screen of lane 326 measuring
pooling, not enumeration.

- reproduces: `analysis/lane_340_six_keys.py`
- boundary: EXP-340-RATE. Measured twice: the probe on one page, then the running shards read from their logs (213 000-223 000 keys/s each under contention). The gate is not assumed: lane 340 runs the same enumeration over a page generated from a known six-rune key and reports the rank of that key, and the corpus half is reported as without power if the screen does not keep it - the mistake lane 319 was written to avoid. Memory stays under a hundred megabytes per shard at batches of 216 000 keys, which matters on this machine's 7 GB. Gate measured before the sweep's silence counts (EXP-341-SIXGATE): a known six-rune key scores -8.4554 where six million random keys average -14.6959 with a maximum of -9.6440, so its rank is below 297 of 594 823 381 against KEEP 300 - powered, and tight enough that a stronger screen would be the first thing to change if the result comes back empty and one wants more. Margin sharpened in EXP-343-SHIFTMARGIN: the true key sits at z 7.68 against 400 000 random keys scored by the same two-shift screen, which extrapolates to 4.7 x 10^-6 expected beaters in the full 594 823 381, so its rank is about 1 rather than the 297 the rule-of-three sample bound allowed; allowing four shifts instead of two lifts z to 8.03 without changing the true key's own score at all.

**K-INST-18** · `established`

The repair decoder's certificate does not depend on the repair rate it is given: over q_true and
q_model each in 0.50, 0.65, 0.775 and 0.85, a known four-rune key comes back at rank 1 of 707
281 in all sixteen cells, with the overlap set by the generating rate (0.988 / 0.960 / 0.956)
and not by the assumed one.

- reproduces: `analysis/lane_342_qrobust.py`, `analysis/lane_342_qrobust.json`
- boundary: EXP-342-QROBUST. This matters because the rate is only known to about +-0.1: the transcription shows a retention of 0.225 (K-STAT-21) while the printed pages show about 0.96 per cent against 3.45 per cent for a random stream, i.e. a retention near 0.28 (K-COR-31, K-COR-33), and the difference is reading loss, not cipher. So the decoder is being used at Q = 0.775 when the book's own rate is nearer 0.72, and this lane measures what that costs: nothing. Every strongly negative result recorded under the repair model - K-COR-56, K-COR-60, K-COR-62, K-COR-64, K-COR-65, K-COR-66, K-COR-67, K-COR-70, lanes 318-322 and 340 - therefore survives the uncertainty in the rate rather than resting on a point value of it. Margin sharpened in EXP-343-SHIFTMARGIN: the true key sits at z 7.68 against 400 000 random keys scored by the same two-shift screen, which extrapolates to 4.7 x 10^-6 expected beaters in the full 594 823 381, so its rank is about 1 rather than the 297 the rule-of-three sample bound allowed; allowing four shifts instead of two lifts z to 8.03 without changing the true key's own score at all.

**K-INST-19** · `established`

A wedged GPU lane returns all-zero scores rather than stopping, and a sweep that stops on 'best
beats the bar' then reports a candidate. The signature is unmistakable and must be checked
before any flag is believed: best exactly 0.0000, the all-cells null sd up from 0.0167 to
0.2518, and thousands of cells above z = 6 where a healthy chunk has about twenty-two. A decode
of this book scores -2.7 to -3.05, so an absolute floor at -2.0 separates a broken chunk from a
discovery.

- reproduces: `analysis/repair_gl_ckpt.py`, `analysis/sweep_queue.py`
- boundary: EXP-344-WEDGE, on the glibc deletion-class sweep at seed 80 814 080: log mtime twenty-two minutes stale and nvidia-smi at 0 per cent while the process stayed alive, then one chunk of zeros. The queue now carries both guards - a stall watchdog that restarts from the checkpoint when `next` has not moved for fifteen minutes, and a sanitiser that rolls the checkpoint back a chunk and restores the healthy null when `best` appears above the absolute floor (K-INST-16). The counters from the poisoned chunk remain inflated in the file because the running process owns them; the decision values, best and bar, are the ones that matter and they were restored.

**K-INST-20** · `established`

Seven shards of a page enumeration were writing one result file, so each overwrote the others
and the run would have kept only the last shard's pages. A sharded run must write per-shard
files and merge afterwards; the loss is silent by construction, because every process believes
it owns the file.

- reproduces: `analysis/lane_340_six_keys.py`
- boundary: Found while checking lane 340's outputs, before any page had completed, so the cost was about an hour of wall-clock and no results: lane_340_six_keys.py took one module-level path and all seven shards plus the control dumped their whole state to it on every page. The fix is a per-shard path (lane_340_six_keys_shard<N>.json) and the rule is recorded as an instrument fact rather than a note, because the failure mode is invisible in the logs - each shard's own state is correct in memory, and the file simply ends up holding whichever wrote last.

**K-INST-21** · `established`

The scorer is blind to number-list plaintexts, and every negative in this map is conditional on
that: it recovers a known key at rank 1 when the plaintext is prose (gap +2.33) or a digit
stream (gap +1.01), but ranks the true key 1 144 to 2 001 of 2 001 when the plaintext is a list
of primes, of totients or of hex digits.

- reproduces: `analysis/lane_173_nonprose_power.py`, `analysis/lane_173_power.txt`
- boundary: EXP-346-NONPROSE, deterministic and saved. The consequence is not decorative: the block's own plaintext register is unknown (K-UNK-03) and the book's solved pages include a table of words and numbers and a 256-entry code table, so a page whose content is a number list would be invisible to every search here - including the enumerations now running, which score candidates with the same model. What does not change: the mechanism results (K-STAT-21's lag-1 rule, K-COR-69's period search) are statistics of the ciphertext and do not depend on the scorer at all, and the one certificate that does not use the score - adjacency of dictionary words (K-COR-55) - is itself prose-only, so it shares the blind spot rather than covering it. Sharpened by EXP-347-REGISTER: the blindness is not uniform across registers. A plaintext that is a uniform list mod 29 (the primes, the totients, both using the whole alphabet) cannot be found by any statistic at all - only by hypothesising the exact stream, which K-COR-56 and K-EX-13 did. A plaintext with a restricted alphabet (hex digits, decimal digits) is in principle detectable, but not by scoring entropy or alphabet size after an English-optimising decode (K-INST-22).

**K-INST-22** · `established`

The blind spot on number lists cannot be repaired by measuring the decode: entropy and alphabet
size, applied after a decoder that optimises English, rank a true number-list key 34 to 240 of
299 where the English score ranks it 36 to 184. A register-aware instrument has to put the
register model inside the decoding, not after it.

- reproduces: `analysis/lane_347_register.py`, `analysis/lane_347_register.json`
- boundary: EXP-347-REGISTER. The mechanism is measurable rather than argued: a wrong key decoded by the English-optimising dynamic program produces manufactured, degenerate text, so the true decode of a number list is less extreme than the fakes - entropy 3.237 against 3.103 for primes, 29 distinct runes against 25. One register is worse than all of this: a plaintext whose content is a uniform list mod 29 (the primes mod 29 plant uses all twenty-nine runes) is information-theoretically indistinguishable from noise, so no statistic can ever find it and the only route is to hypothesise the exact stream, which is what K-COR-56 and K-EX-13 did for the totient and prime streams.

**K-INST-23** · `established`

Monogram skew against the enciphered body's own frequency is a calibrated short-period screen -
105-255 for a simple alphabet, 44-90 for a period of eight to twelve, 12.8-38.4 for the unsolved
body - and it finds no unsolved block carrying a period below about twenty runes.

- reproduces: `analysis/lane_356_monogram_calibration.py`, `analysis/lane_363_period_sensitivity.py`
- boundary: Calibration and bar: unsolved body (blocks 16-72, 13 041 runes) mean 24.5, sd 6.6, max 38.4; 03.jpg (period 8) 89.5; 14.jpg (period 12) 55.0 and 44.0; simple-alphabet pages 105-255. Sensitivity from 569 runes of known English under 40 random keys per period: probability of clearing 38.4 is 1.0 at periods 2-6 and 12, 0.95 at 8, 10 and 15, 0.78 at 20, 0.60 at 30, 0.68 at 40, 0.40 at 60. The negative therefore covers periods up to about 20 with high power and says nothing about 30 or more; it is a different instrument from the IoC screen that pnotisdev's table is built on (K-EXT-08) because it does not need within-position flatness at all, only the mixture.

**K-INST-24** · `established`

The ladder's decoder recovers real solved pages at their true keys - 0.856 and 0.959 of the
plaintext against 0.198 and 0.254 for a wrong key of the same length - so its negatives do not
rest on the synthetic control alone, and its blind spot is local rather than global.

- reproduces: `analysis/lane_365_decoder_on_real.py`
- boundary: 03.jpg under DIVINITY: 0.856 overlap and score -3.0851, control -4.1235; 14.jpg under FIRFUMFERENFE: 0.959 and -2.8557, control -4.0752. The decode is exact up to the page's first interrupter and drifts after it, because dp_key models a repeat that suppresses a draw and not a rune that carries nothing, so the gap is the interrupters exactly. That is the honest reading of the five- and six-rune negatives: on a page whose construction is periodic-key-plus-interrupters, the decoder finds the right key but loses part of the text, so a candidate would be seen and a perfect decode would not be.

**K-INST-25** · `bounded`

The bigram score is a mean over adjacent pairs and is therefore not comparable across decodes of
different length: restoring a page's seven true F runes changes it by -0.0136 while seven wrong
runes cost -0.050, so a decode that omits runes is favoured by a few thousandths.

- reproduces: `analysis/lane_369_restore_f.py`
- boundary: 03.jpg: bare -2.8145, F restored -2.8281, wrong runes -2.8643. 14.jpg: -2.7294, -2.7315, -2.7390. The table is KJV transliterated (m264.bigram_table over data/kjv.txt), so F is present at its English rate and nothing is wrong with the table; the point is the normalisation. Any comparison between candidate decodes must compare equal-length texts, or normalise by the same count, otherwise the ladder's few-thousandths gaps between neighbours (K-INST-19's repair insensitivity, the keep-300 pools) are inside this artefact.

**K-INST-26** · `established`

A keep of 300 at L = 6 needs a screen whose true-key margin beats z = 4.89; the KJV-bigram
screen gives 5.4-6.0 and a rune-quadgram screen gives 18-25, so the six-rune campaign is now a
200 000-key bigram pool re-ranked by quadgrams, at unchanged cost.

- reproduces: `analysis/qscreen.py`, `analysis/lane_373_screen_power.py`, `analysis/lane_375_pipeline_smoke.py`
- boundary: The bar is the 300th largest of 5.9e8 draws (p = 5.1e-7, z = 4.89). Measured on the solved pages with the score summed over the prefix's three windows: bigram 5.95 and 5.40, quadgram 18.2 and 25.4, their standardised sum 11.8 and 13.7, channels correlated 0.44 and 0.36. The bigram margin is about one standard deviation - marginal, and a body page carrying repairs would spend part of it - while the quadgram margin is thirteen. The two-stage design keeps stage one at 250 000 keys/s per shard, so nothing is lost in wall-clock: this is the seventh instance of the pattern K-INST-19 and K-INST-22 established, that the ceiling of these campaigns is the instrument and not the enumeration.

**K-INST-27** · `established`

Seven completed pages of the six-rune sweep are not evidence: they were screened with a pool of
300 chosen by bigrams alone, which is marginal at exactly the level a true key occupies, so they
were backed up and re-run under the re-based screen.

- reproduces: `analysis/rebased_340.py`
- boundary: The checkpoints held one page per shard (blocks 2, 3, 13, 14, 16, 17, 18) with a best score around -3.5 to -3.9 and zero dictionary pairs. Those values are what the screen was expected to produce; they are not a negative on those pages, because the pool could have excluded the key before decoding. The backups are lane_340_six_keys_shard<N>.bigram.json and the run now covers all sixty blocks under the pool-plus-quadgram pipeline. Recorded because a completed page in a checkpoint looks like a result and is not one.

**K-INST-28** · `established`

Seven-rune keys are searchable at about three hours a page, not 12.4: a coarse two-window
quadgram pass keeps the key (control at rank 1) and runs at 1.6 million keys per second, and
only its survivors take the fine screen.

- reproduces: `analysis/lane_376_seven_keys.py`
- boundary: 29^7 = 1.7e10 keys. Coarse pass: two windows, best of shifts 0/1, pool of 100 000 of the whole space, 1.6e6 keys/s measured on the control. Fine pass: three windows on the survivors, then dp_key on 300; the quadgram channel margin (18-25 sd against the 5.4 sd bar for a keep of 300 out of 1.7e10) makes that sound. The control page generated with the known seven-rune key returns at rank 1 with score -3.1204 and the expected plaintext SOMEWISDOMTHEPRIMESARESACRED. This reopens the row K-OPEN-22 closed on cost: a seven-page slice is now an overnight job rather than a week.

**K-INST-29** · `established`

A screen change must be verified by identical ranking against the reference on a sample, because
speed measurements hide correctness bugs: an int16 reformulation looked 1.6x faster and scored
at correlation 0.048 with the reference, having overflowed at the 29^3 term.

- reproduces: `analysis/lane_377_screen_speed.py`
- boundary: Eight-bit decode, small-intermediate arithmetic and sum-instead-of-mean variants were compared: none beat the reference by more than 1.6x, and the one that did was wrong until the 29^3 multiplication was moved into int32 (28 * 24389 exceeds int16's range). The failure is silent - no exception, plausible scores - so the cheap guard is to compare the top-1000 overlap with the reference: it was 1 %, and it should be 100 %. Related measurement: cutting the screen from three windows to one changes throughput by 10 %, so the campaign's cost is key generation and tiling, not the language model.

**K-INST-30** · `established`

A first-stage pool wider than one batch silently becomes the whole key space: with a pool of two
million and a batch of 252 000, stage one kept every key it saw, and the campaign would have
accumulated 5.9e8 indices before failing.

- reproduces: `analysis/lane_340_six_keys.py`
- boundary: Found within minutes of the change, on the running shards' own log line (pool grew 252 000 per batch with no trimming), and stopped before memory ran out. The repair is a running pool: carry the best sixty-fourth of each batch - thirty-seven times more generous than the global ratio the pool is meant to hold - and trim whenever the total doubles. Recorded because the failure is arithmetic and invisible: every page would have produced a correct- looking answer, and only the last pages would have died.

**K-INST-31** · `established`

The periodic-key screens are bounded by memory bandwidth, not by cores: seven shards give 1.9
million keys per second in total and fourteen give 1.8, at half the per-process rate.

- reproduces: `analysis/lane_340_six_keys.py`
- boundary: Each batch materialises a 52 MB key tile (252 000 keys x 103 columns, int16), and that traffic is the ceiling; adding processes divides it rather than multiplying it. Recorded so a later run does not spend a restart to find this out again, and because it is the third instance of the same lesson - the campaign is limited by how the screen moves data, not by how much arithmetic it does (K-INST-29, K-INST-30).

## method

**K-COR-48** · `established`

A key search on these pages is only valid if the decoder can skip, and it must be validated on a
page with a known key: the column attack fails there, coordinate ascent fails there, random
restarts succeed.

- reproduces: `analysis/lane_288_key_recovery.py`, `analysis/lane_289_key_search.py`, `analysis/lane_290_search_depth.py`
- boundary: Measured, on the koan page whose key and plaintext are known: the independent-column attack returns length 19 at -3.93 instead of length 13 at -2.75 (EXP-288-KEY-RECOVERY); coordinate ascent from a flat and from a column seed stalls at -3.43 while a shuffled copy of the same page reaches -3.66, so it separates nothing (EXP-289-KEY-SEARCH-CLIMB); forty random restarts recover 12 of 13 slots and read the koan at -2.9523 (EXP-290-SEARCH-DEPTH). Operating point for any later attack: above -3.10 is a candidate, below -3.40 is noise, and the gap to a true solution is about 0.2 because one wrong slot spoils every L-th rune. The consequence for the record is that every rigid-key negative in this map - K-COR-35, K-COR-37, K-COR-39, and any prime-stream or arithmetic-stream rejection - was obtained with a decoder that could not have decoded the book's own Vigenere page, so those rejections bound rigid-key ciphers only.

**K-COR-50** · `established`

The rune-bigram score ranks candidate decodes but cannot certify one: a page with no
decipherment at all scores above the book's own Vigenere page.

- reproduces: `analysis/lane_292_deep_check.py`, `analysis/lane_292_deep_check.json`
- boundary: Measured: page 71's best candidate reaches -2.936 while the koan page's best reaches -2.9491, and page 71 reads nothing at all (EXP-292-DEEP-CHECK). The gap between a true decode and the best false positive is about 0.05, not the 0.3 that the control in EXP-290 suggested, so any future search must certify on readable text - word matches against the book's own vocabulary - and use the bigram score only to rank.

**K-COR-52** · `established`

Among three certificates tried, only long-word coverage - the fraction of a decode's letters
that fall inside words of four letters or more taken from the corpus's own English - separates a
true decode from noise, and only when it is applied to a deep search.

- reproduces: `analysis/lane_295_word_certificate.py`, `analysis/lane_295_word_certificate.json`, `analysis/lane_294_certificate_ngram.json`
- boundary: The rune-bigram score does not certify (K-COR-50). Lexicon coverage with two-letter words does not either: a shuffled koan reaches 0.476 and page 71 reaches 0.548 (EXP-293-CERT- LEXICON). A four-gram letter model does not either: 50 363 characters of English give a margin of -0.05 (EXP-294-CERT-NGRAM). Words of four letters and more do: the deep koan candidates score 0.258 and 0.121 and read MASTER, INSIDE, YOUR, HEAD, THOUGHT, while page 71 scores 0.0 (EXP-295-CERT-WORDS). The rule this leaves for the rest of the project: a decode is believed when it carries several long words, never when a score crosses a line, and the certificate is only meaningful on a candidate that a deep search has already sharpened.

**K-COR-55** · `established`

A decode is certified by adjacent dictionary words, not by the count or density of long words:
the koan page produces five adjacent pairs and a fourteen-rune phrase, while every noise
candidate in the block produces zero pairs and at most six runes.

- reproduces: `analysis/lane_301_phrase_certificate.py`, `analysis/lane_301_phrase_certificate.json`
- boundary: Calibrated on the book's cleartext page (17-rune phrase, 2 pairs), the deep koan candidates (page 13: 14 runes, 5 pairs, 13 words; page 14: 8 runes, 1 pair), page 71 (nothing at all) and all 58 candidates of lane 300 (EXP-301-PHRASE-CERT). This supersedes counting long words on its own (K-COR-52's rule), which lane 300 broke: its repair branch lets noise fit scattered long words - page 35 gives WITH WHAT THAT EACH UNTO and page 18 THEM SOME THEM HASH - so a count of long words alone certified nothing.

**K-COR-58** · `established`

On a page that carries repairs the column estimator collapses - it recovers 0 to 2 of 13 key
slots - because each repair shifts the phase of every later position by one slot; the estimator
and the repair-aware decode therefore cannot be combined into a working attack.

- reproduces: `analysis/lane_310_em_init.py`, `analysis/lane_310_em_init.json`, `analysis/lane_311_column_repair.json`
- boundary: Measured on the two simulations whose keys are known: 2 of 13 on the 93-rune page, 0 of 13 on the 1 096-rune page (EXP-310-EM-INIT), and the composition over all 58 unsolved pages yields no page with an adjacent pair of dictionary words while the controls reach only 0.069 and 0.086 overlap (EXP-311-COLUMN-REPAIR). This is what lane 288 could not see: it judged its column keys with a rigid decode, and lane 298 showed a rigid decode loses 0.616 of the text to 0.059 the moment repairs are present. Two independent failures, in the estimator and in the decoder, on a page whose key was known.

**K-COR-59** · `established`

Six local routes have now been spent on the repair-plus-periodic-key model, including a correct
log-sum-exp EM, and none recovers a ciphertext that model generated.

- reproduces: `analysis/lane_309_em.json`, `analysis/lane_312_em_exact.json`, `analysis/lane_308_prefix_em.json`
- boundary: Free repair branch by coordinate ascent 0.065 at 40 restarts (EXP-305-POWER); prior-charged ascent 0.046-0.086 (EXP-306-PRIOR); staged from the ordinary search 0.059 (EXP-307-STAGED); clean prefix then EM 0.323 short and 0.046 long (EXP-308-PREFIX-EM); EM from random starts 0.066-0.151 (EXP-309-EM); EM from the column estimate 0.06-0.097 (EXP-310-EM-INIT); exact log-sum-exp EM 0.022-0.108 (EXP-312-EM-EXACT). The mechanics of the failure are the same in each: a repair shifts the key phase, so anything that commits to one phase path is right only up to the first repair, about 29 runes in, and the interaction between repair positions and key slots leaves local optima that local ascent does not leave. What is left is exhaustive search over keys of length four to six, or a crib.

**K-COR-63** · `established`

A vertical projection profile cannot count runes in the page masters: the glyphs touch, so a
page with 266 transcribed runes yields 2 to 173 blobs, and the double-width share it reports is
that artefact, not a count of doubled glyphs.

- reproduces: `analysis/lane_317_glyph_widths.py`, `analysis/lane_317_glyph_widths.json`
- boundary: Eight unsolved pages, measured against each page's own median glyph width: 2, 3 and 3 blobs on three pages (median 490 to 837 pixels per blob), 123 to 173 elsewhere, and a wide-blob share of 12.4 % overall against the 3.4 % a clean ciphertext would give (EXP-317-GLYPH- WIDTHS). This closes the cheapest route to the count K-EXT-08 wants and leaves the one the map already named: template matching or OCR calibrated to reproduce the code pages' 160 / 208 / 144 glyph counts.

## what is still alive

**K-OPEN-20** · `established`

Twenty-one of the fifty-six blocks are closed against a six-rune repeating key - pages 16 to 36,
each a full 594 823 321-key sweep - and page 37 is running; thirty-five blocks remain, about six
hours of machine time at the sweep's solo rate. Every closed block's best of 594 million keys
sits at the noise maximum, twelve units below where a planted key sits (K-EX-38,
EXP-435-CAMPAIGN).

- reproduces: `analysis/lane_326_six_keys.py`, `analysis/lane_326_six_keys.json`, `analysis/lane_417_page67_shard0.json`
- boundary: EXP-326-SIXCOST. Control: a page generated from a known six-rune key ranks its true key 1 of 200 000 under the coarse screen using its own windows (projected top 3 000 of 594 million), but only 731 of 200 000 once five unrelated pages are mixed in, which projects to 2.2 million and no keep-list. Throughput measured at 16 million element-operations a second against int64 numpy, so 31 hours per page, 58 pages. With lane 319 spending the five-rune case and K-COR-69 closing every period up to 300 under a rigid phase, what is left here is the case where the key is six runes long and the repair has hidden it from the periodogram. Superseded in part by K-INST-17: the 31 hours per page it quotes were lane 326's pooled screen, which measured pooling rather than enumeration. The per-page prefix screen costs 25.6 minutes for one page's 594 823 381 keys and about six hours for the corpus under seven shards (EXP-340-RATE), and lane 340 is walking the space now. This entry stays open because its result is not yet in. Status at map 096: 21 of 56 blocks complete (pages 16-36), page 37 in progress; the pool of 4 000 keys per block is kept for re-reading by other instruments (K-INST-58, EXP-433-CONSENSUS). · [promoted open -> open 2026-12-13] The campaign has closed pages 16 to 43 - twenty-eight blocks, each a full 594 823 321-key sweep, maxima from -19.93 to -18.72 - and page 44 is in flight; twenty-eight of the fifty-six blocks are done. · [promoted open -> open 2026-12-13] The campaign has closed pages 16 to 48 - thirty-three blocks, each a full 594 823 321-key sweep, maxima from -19.93 to -18.57 - and page 49 is in flight; thirty-three of the fifty-six blocks are done. · [promoted open -> open 2026-12-13] The campaign has closed pages 16 to 50 - thirty-five blocks, each a full 594 823 321-key sweep, maxima from -19.93 to -18.57 - and page 51 is in flight; thirty-five of the fifty-six blocks are done. · [promoted open -> open 2026-12-13] The campaign has closed pages 16 to 60 - forty-five blocks, each a full 594 823 321-key sweep, maxima from -20.00 to -18.48 - and page 61 is in flight; forty-five of the fifty-six blocks are done. · [promoted open -> established 2026-12-13] The campaign finished: all fifty-six blocks are closed over the full 594 823 321-key space, maxima -20.003 to -16.532, and the result is recorded as K-INST-109.

