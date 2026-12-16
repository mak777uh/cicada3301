# The plan, ranked by impact per hour

Generated from `analysis/plan-by-impact.jsonl` by `analysis/build_plan.py`. Do not edit by hand.

`score = weight / hours`, with the weights printed below so the ranking can be argued with by re-weighting the file rather than by re-writing the prose. `hours` says **measured** where a measurement exists (with its source) and **estimate** otherwise, and the difference is not smoothed over.

| # | item | hours | score | can it read? | hours measured? |
|---|---|---|---|---|---|
| 1 | `P0-CORPUS` | 0.4 | 7.50 | maybe | measured |
| 2 | `P17-HMAC` | 0.4 | 5.00 | maybe | measured |
| 3 | `P11-LEAN` | 0.5 | 4.00 | maybe | measured |
| 4 | `P37-C19-SUBMIT` | 0.5 | 4.00 | no | estimate |
| 5 | `P13-KEYSEARCH` | 1.0 | 3.00 | maybe | measured |
| 6 | `P14-CHAIN` | 1.0 | 3.00 | maybe | measured |
| 7 | `P15-OLP` | 0.5 | 2.00 | maybe | estimate |
| 8 | `P20-LOWER-TAIL-GATE` | 1.5 | 2.00 | no | estimate |
| 9 | `P35-ANEND-LENGTH` | 1.0 | 2.00 | no | estimate |
| 10 | `P26-SOURCE-PDF-OSINT` | 2.0 | 1.50 | no | estimate |
| 11 | `P21-FRONTDOOR-STALENESS` | 1.5 | 1.33 | no | estimate |
| 12 | `P30-SPACED-SOLVED-TRANSCRIPTION` | 1.5 | 1.33 | no | estimate |
| 13 | `P18-AUTOKEY-BEAM` | 3.0 | 1.00 | maybe | estimate |
| 14 | `P23-PAYLOAD-BYTES` | 3.0 | 1.00 | maybe | estimate |
| 15 | `P24-SEGMENT-PREREG` | 2.0 | 1.00 | no | estimate |
| 16 | `P32-WORD-SLOTS` | 3.0 | 1.00 | maybe | estimate |
| 17 | `P38-C5B-SMOOTHED-SCAN` | 2.0 | 1.00 | no | estimate |
| 18 | `P22-JAVA-LCG-SELFREF` | 3.0 | 0.67 | maybe | estimate |
| 19 | `P25-CHEAP-GENERATOR-RESIDUE` | 3.0 | 0.67 | maybe | estimate |
| 20 | `P33-EXTERNAL-COVERAGE-DIFF` | 3.0 | 0.67 | no | estimate |
| 21 | `P36-T7-MODULATED-S` | 3.0 | 0.67 | no | estimate |
| 22 | `P19-ALPHABET-RE-READ` | 5.0 | 0.60 | maybe | estimate |
| 23 | `P28-PI-COMPOSITION-MCMC` | 6.0 | 0.50 | maybe | estimate |
| 24 | `P31-FLAG-LISTS` | 4.0 | 0.50 | maybe | estimate |
| 25 | `P34-ARTWORK-LAYOUT-NULL` | 5.0 | 0.40 | no | estimate |
| 26 | `P6-C17` | 3.0 | 0.33 | no | estimate |
| 27 | `P7-ROUNDS` | 2.0 | 0.25 | no | estimate |
| 28 | `P10-GPU` | 12.0 | 0.17 | maybe | estimate |
| 29 | `P5-PUBLISH` | 6.0 | 0.17 | no | estimate |

Weights: **3** — can yield a reading; **2** — removes an exception or lifts every decoder; **1** — external artifact or external check; **0.5** — reader access only

## Completed, kept as record

- `P2-MARSAGLIA` — done 2026-12-15: the sweep had already finished - 756/756 units, 17 639 963 712 offsets = 100% of the pad space, best -6.738686 vs binding bar -5.3844, zero units above it; closed from the checkpoints with a sha256 manifest rather than re-run (K-INST-351) _Finish the Marsaglia public-pad sweep: 679 of 756 units were never run_
- `P9-GNHITS` — done 2026-12-15: counts distinct seeds, reports raw lines beside it, skips a re-scored seed, re-renders HIT-CANDIDATE.json from the log at lane start; three tests through the real restart path (K-INST-350) _Make the round-27 hit counter persistent, so a resume cannot manufacture a contradiction_

## The same list, restricted to items that could produce a reading

Cost-efficiency and strategy disagree, and the disagreement is the useful part: the cheapest item overall is a closure that is
 nearly finished, while the cheapest item that could put plaintext on the page is not the cheapest item overall.

| item | hours | score |
|---|---|---|
| `P0-CORPUS` | 0.4 | 7.50 |
| `P17-HMAC` | 0.4 | 5.00 |
| `P11-LEAN` | 0.5 | 4.00 |
| `P13-KEYSEARCH` | 1.0 | 3.00 |
| `P14-CHAIN` | 1.0 | 3.00 |
| `P15-OLP` | 0.5 | 2.00 |
| `P18-AUTOKEY-BEAM` | 3.0 | 1.00 |
| `P23-PAYLOAD-BYTES` | 3.0 | 1.00 |
| `P32-WORD-SLOTS` | 3.0 | 1.00 |
| `P22-JAVA-LCG-SELFREF` | 3.0 | 0.67 |
| `P25-CHEAP-GENERATOR-RESIDUE` | 3.0 | 0.67 |
| `P19-ALPHABET-RE-READ` | 5.0 | 0.60 |
| `P28-PI-COMPOSITION-MCMC` | 6.0 | 0.50 |
| `P31-FLAG-LISTS` | 4.0 | 0.50 |
| `P10-GPU` | 12.0 | 0.17 |

**The tie-break that used to be interpretability has been spent, by measurement.** A clock-space or pad sweep returns a negative that only means something if the decoder can see the construction it swept. That was open when this section first said so - the drift decoders recovered 2 and 4 per cent of a plant (EXP-614) - and it closed on 2026-12-15: a DP carrying (key drift, last emitted symbol) reads 99.9 per cent of a plant once the key is known, against 7.5 per cent for the same decode without that state (EXP-728, K-INST-366). So no item has to precede the sweeps any more, and the obstacle the sweeps address - the key - is exactly what is left. The order above is therefore cost per point of weight, with no interpretability override.

The techniques that make each row cheaper, separated into what has been measured on this host and what is only reported
elsewhere, are kept in [`OPTIMIZATIONS.md`](OPTIMIZATIONS.md). The rule they encode is the one this plan is built on: measure
whether the work is worth doing before measuring how fast it can be done.

## The first hour, before any of the above is started

Every row above carries a *probe*: the smallest measurement - minutes, not hours - whose outcome decides whether the row
deserves its budget. This is the habit the audits paid for three times over. The beam-ranking probe took two minutes and
retired a three-hour lane; the loader-equivalence probe retired a rewrite of the sweep; the score anchors retired a
folklore threshold that was two nats off. None of these were planned as probes; they were what a careful reader did
before starting, and each one was worth more than the work it replaced.

So it is a field now, and `analysis/build_plan.py` refuses a row without one. The probes still owed, cheapest first:

| item | budget it decides | what the probe measures |
|---|---|---|
| `P17-HMAC` | 0.4 h | Check HMAC-SHA256 output against hmac.new for three keys and confirm a plant reads 12 956/12 956. 10 min. |
| `P15-OLP` | 0.5 h | Fetch their facts page and diff its claim list against ours. 20 min. |
| `P35-ANEND-LENGTH` | 1.0 h | diff the AN END transcriptions of relikd and the master and report how many positions differ at all; if more than five, the item is a transcription project and not an hour. 20 minutes. |
| `P20-LOWER-TAIL-GATE` | 1.5 h | regenerate elephant-view.json with a lower_tail_p field on every max-z row and confirm the two arms of K-STAT-70 come out as measured. 20 min. |
| `P21-FRONTDOOR-STALENESS` | 1.5 h | regenerate PROBLEM.json and show that its open list no longer contains a family the ledger marks eliminated. 20 min. |
| `P30-SPACED-SOLVED-TRANSCRIPTION` | 1.5 h | transcribe page 1 (199 characters) with spaces and check the concatenation equals the stored string. 15 minutes. |
| `P24-SEGMENT-PREREG` | 2.0 h | fit K = 2 with the boundary free and report the profile likelihood over positions 500..12 456, against the same profile on 200 null streams. If the corpus curve is inside the null's envelope everywhere, the anomaly is not a boundary and the three causes shrink to transcription. 40 minutes. |
| `P26-SOURCE-PDF-OSINT` | 2.0 h | search the archived cicada3301.org and the community mirrors for `liber_primus.pdf` (and any `.ps`), record size and SHA-256, and grep the raw bytes for `/Producer`, `/Creator`, `/BaseFont`, `/CreationDate`. 40 minutes. If the producer string is a LaTeX or dvips one, the encoder was likely a script and the sweep families narrow accordingly. |
| `P38-C5B-SMOOTHED-SCAN` | 2.0 h | run the scan-max statistic at 20 streams per class; if its power is above 0.7 without a threshold choice, the remaining work is calibration, and if it is below 0.5 the block approach is dead and the answer is the bound direction with ten statistics. |
| `P7-ROUNDS` | 2.0 h | Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min. |
| `P18-AUTOKEY-BEAM` | 3.0 h | Decode the audit's plant with beam 10^3 and 10^4 and report recovery; if 10^4 does not recover it, the lane is not worth its hours. 20 min. |
| `P22-JAVA-LCG-SELFREF` | 3.0 h | run the LCG family alone (three constants, no string hash) through lane_859's decoder with its own plant. 30 min. |
| `P23-PAYLOAD-BYTES` | 3.0 h | transcribe the first 32 bytes, publish them with the image crop, and check the reading against the site's own published table if one exists. 40 min. |
| `P25-CHEAP-GENERATOR-RESIDUE` | 3.0 h | sweep bash $RANDOM's 32 768 seeds through the alphabet-correct sieve and report the best of them against a same-size null. If the best is inside the null the space is closed for the price of a compile. 25 minutes. |
| `P32-WORD-SLOTS` | 3.0 h | measure the dictionary rate of the words a *random* key produces against a planted English key on 600 runes; if the two overlap, the metric is dead before any lane is written. 30 minutes. |
| `P33-EXTERNAL-COVERAGE-DIFF` | 3.0 h | transcribe njloof's 26 multiplicative scalings and check how many are already inside our affine family; if all 26 are, the diff is one page of paperwork and the item shrinks. 40 minutes. |
| `P36-T7-MODULATED-S` | 3.0 h | fit a two-piece model with the break at the best of 12 000 candidate positions and report the gain in log-likelihood against its bootstrap distribution under a constant rate. 40 minutes, and it decides whether three hours are owed. |
| `P6-C17` | 3.0 h | Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min. |
| `P31-FLAG-LISTS` | 4.0 h | re-score the 89 entries of gl_vdelete_hi.json at n = 240 and 1200 and report whether any z grows; if none does, the parent list of 3 228 is a null of the maximum and the item shrinks to paperwork. |
| `P19-ALPHABET-RE-READ` | 5.0 h | re-read the quagmire family (98 alphabets x 104 keys) with the repaired decoder and its own plant; if the plant certifies and nothing reads, the family is closed honestly. 25 min. |
| `P28-PI-COMPOSITION-MCMC` | 6.0 h | run the audit's own positive control here: sweep the 812 affine pi over one numeric stream at offset 0 and check that the true pi is recovered. If this tree cannot reproduce that, the instrument is not ready and the 6 hours start with the objective. 30 minutes. |
| `P5-PUBLISH` | 6.0 h | Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min. |
| `P10-GPU` | 12.0 h | Re-price: the screen this row was priced for now runs in 0.78 h on the CPU (EXP-729, K-INST-367), so the device case is the language-model beam and not the key screen. Measure the beam's share of a sweep before renting anything. 15 min. |

Record the outcome with `python3 analysis/probe.py --id <row> --outcome needed|retired --note "<what it measured>"`.
`retired` removes the row from this file: an item whose probe made it unnecessary is not pending work, it is done.

## Recorded but blocked on input

- `P8-MEDIA` — Nothing yet, because there is no video: measured on 2026-12-15, this tree and the operator's download folder hold no LP source video, and the host has neither ffmpeg nor OpenCV. Recorded as a conditional item so the idea is not lost and so nobody re-proposes it as if it were ready. **Cost basis.** blocked on input: needs the video's path and its properties (duration, fps, resolution), which decide whether frame extraction is a 20-minute job or a 12-hour one

## 1. Re-run the cheap screens on the clean corpus, now that the loader is known to have been feeding them plaintext

**What it buys.** Every negative that used the contaminated loader becomes a measurement instead of an anecdote. The keytext library, the arithmetic streams and the printed integers cost seconds each; the clock space costs 3.25 h serial at cap 3. Until this is done, the tree's most-quoted rejections are statements about a stream that begins with 834 runes of solved plaintext.

**Cost.** 0.4 h — measured 2026-12-16: the loader fix is one page list (K-COR-87), the keytext library screened 86 texts in 19 s under the old loader (K-INST-371), the arithmetic and integer families are of that order, and the clock space at cap 3 is 3.25 h serial / 0.27 h on twelve threads (K-INST-387)

**The probe that decides it** (done). Load the corpus through the fixed page list, assert 12 956 runes and 86 doublets, then re-run one cheap family (the keytexts) end to end. 10 min.

**How it gets cheaper.**
- fix the page list once - pages 16..72 of rtkd_master, or krisyotam truncated at 12 956 - and load through it everywhere
- assert the corpus length and doublet count inside the loader (12 956 and 86), so a contaminated stream cannot be screened silently
- re-run in cost order: keytexts, integers, arithmetic streams, then the clock space
- keep the old artifacts and mark them as loader-contaminated rather than deleting them

**Evidence it rests on.** `analysis/lane_838b_corpus_settled.json`, `analysis/lane_839_contaminated_screen.json`

## 2. Run the keyed-hash family the audit named, with test vectors and plants before the family

**What it buys.** The hash lane covered SHA-256 in counter mode (both orders), SHAKE-128 and mt19937 seeded by the hash; HMAC-SHA256 was never in it, and the audit is right that this is an unexamined derivation a puzzle-maker could have used. It is cheap under the read-length sieve and it is the only family an outside reader has proposed with a concrete construction.

**Cost.** 0.4 h — measured: the hash lane screened 20 076 keystreams and read every survivor whole in under a minute

**The probe that decides it** (pending). Check HMAC-SHA256 output against hmac.new for three keys and confirm a plant reads 12 956/12 956. 10 min.

**How it gets cheaper.**
- reuse lane_852's sieve and stage-2 read rather than writing a second pipeline
- test the generator against a reference HMAC implementation before any family (the audit asks for test vectors)
- screen both roles: as a symbol keystream with repair, and as a step keystream

**Evidence it rests on.** `analysis/lane_852_hash_keys.py`, `analysis/lane_854_audit_response.json`

## 3. Poll Lean every cycle and give each surviving construction the lemma it needs

**What it buys.** The only one of the three kinds of research that removes a class without searching it, and the only one whose marginal cost is seconds: the core builds without Mathlib. Two classes left the space this way (substitution, strict keyskip) and a third constraint came out with a number attached (152 positions). analysis/lane_794_lean_loop.py refuses a class labelled 'proved' that no theorem carries, so the loop cannot quietly become a folder.

**Cost.** 0.5 h — measured: the core builds in seconds and the loop regenerates docs/LEAN-LOOP.md in under a second

**The probe that decides it** (done). Add the next lemma in the queue (d deletions move the count by at most 2d) and see whether it closes in one sitting. If it does, the incidence law becomes a test rather than an estimate; if it does not, the queue is wrong about the cost and should be re-ordered. 30 min.

**How it gets cheaper.**
- write the lemma the surviving class needs, not a lemma that is easy: the queue is in docs/LEAN-LOOP.md and is ordered by which class it unblocks
- keep the core Mathlib-free: the periodic-key question is the one row that needs it, and 3 h of build for 10 GB is a different purchase than seconds
- state every new theorem with its footprint printed in Main.lean, so a reader sees kernel-only against native_decide
- when a theorem and a measurement combine into a number, compute the number in a lane rather than in prose

**Evidence it rests on.** `lean/lp2/AXIOMS.txt`, `docs/LEAN-LOOP.md`, `analysis/lane_794_lean_loop.py`

## 4. Submit the C19 second implementation for a sealed-seed run, and take the credit on six ledger rows if it stands

**What it buys.** `K-EXT-32` is finished work with no reader: six ledger negatives reproduced from their specs alone, 100 per cent agreement on all six targets including the whole 48-key autokey space, under the project's own checker. Two failure modes an outside audit found upstream - a dead escalation path and a substituted plaintext - are exactly what a second implementation is for, so a sealed-seed pass is worth more than another sweep here: it converts six rows from 'we measured this once' to 'two readings of the prose agree', and it costs a file and a sentence.

**Cost.** 0.5 h — the file exists and passes locally; the work is a submission note and the maintainer's re-run at a sealed seed

**The probe that decides it** (not_applicable). blocked on the maintainer: there is nothing left to measure here, because the submission is itself the probe - if their sealed-seed run disagrees anywhere, the disagreement is a finding about their code, which is the challenge's other finish line.

**How it gets cheaper.**
- the submission is one file plus the local transcript; do not re-implement anything
- state plainly that the six targets were reached at 48 and 64 keys here, and that the sealed run is the maintainer's

**Evidence it rests on.** `analysis/c19_second_impl_mak.py`, `analysis/c19_run_seed3301.txt`

## 5. Screen the priced key spaces with the batched repair-aware DP

**What it buys.** Rejects a whole key family in one pass at 0.025 s per candidate: a candidate whose implied fire pattern cannot be realised with the corpus's doublet structure is refused before any language model runs, and a candidate that survives arrives with its plaintext already repaired rather than garbled by the fires.

**Cost.** 1.0 h — measured 2026-12-16: the screen is 0.020 s per candidate key at cap 3 and 0.017 s at cap 1 (EXP-762), so the clock space is 0.61 h on twelve threads instead of 0.54 - the one-fire restriction this row's hour was meant to lift is lifted, and it was not cosmetic: at cap 1 the screen has no path past the first double fire, which occurs 9.22 times per corpus-length stream (K-INST-385). The hour now goes to wiring the families, not to the cap.

**The probe that decides it** (done). Time the Python DP on one key page and multiply by the clock space; if a C port is needed to make the lane cheaper than the 1 742-hour full decode, say so before starting. 20 min.

**How it gets cheaper.**
- state is the drift modulo the key period - 40 cells per position, and the last symbol is not part of it (OPT-10)
- batch 1 024 keys per step, because keys do not interact: 35x on the CPU alone (OPT-11)
- cap the fires at three per position, not one: cap 1 loses the true key at corpus length (K-INST-385)
- screen with the score only and decode the survivors: a wrong key dies within a handful of runes, so the sweep pays numpy overhead rather than positions
- plant-and-recover every port before pointing it at the corpus, as EXP-728 did

**Evidence it rests on.** `analysis/lane_798_repair_screen.py`, `analysis/lane_808_repair_decode.json`, `analysis/lane_834_fire_multiplicity.json`, `docs/ELEPHANT.md`

## 6. Build the differential screen the chain reading needs, and point it at the families already priced

**What it buys.** The public labs' reading of the corpus - each rune the previous plus a step from a flat keystream - is not excluded by anything we have, and our drift screen cannot see it: it searches a symbol keystream, so a correct chain key dies in it exactly as a wrong one does (K-STAT-52). A differential screen (c_i - c_(i-1) against a step keystream, with the same repair state) makes every family we have already enumerated searchable under the other reading, for the price of one instrument.

**Cost.** 1.0 h — measured: the screen and its power measurement took one lane (analysis/lane_843, 3 minutes of compute); what remains is one loop over the family lists at the same cost per candidate, and the keytext family is already through it

**The probe that decides it** (done). Encode a plant under a chain keystream and confirm the differential screen reads it while the symbol screen does not. 30 min.

**How it gets cheaper.**
- reuse the drift kernel with the step stream as the observation, so the repair state is the same object
- measure power on plants before any family: a screen that cannot read a chain plant excludes nothing
- run the families already enumerated (keytexts, printed integers, arithmetic streams, clock window) rather than inventing new ones

**Evidence it rests on.** `analysis/lane_842_step_model.json`, `analysis/lane_841_keytext_clean.json`

## 7. Compare this ledger against open-liber-primus, and spend its distributed shards on the spaces we have priced

**What it buys.** Two ledgers of the same negatives exist and have never been compared: ours, and a shared machine-checked one with a replay protocol. The comparison is where a disagreement between labs becomes visible, and the shards are the only free compute this problem has - the clock space is 0.27 h on twelve threads here and would be a donation there.

**Cost.** 0.5 h — estimate: their import path takes a contributor's record, and the comparison is a diff of two machine-readable ledgers

**The probe that decides it** (pending). Fetch their facts page and diff its claim list against ours. 20 min.

**How it gets cheaper.**
- import rather than re-derive: their protocol is replay-based, which is what our ledger already is
- send the priced-but-unswept spaces to the shards instead of running them locally

**Evidence it rests on.** `analysis/map-ledger.jsonl`, `analysis/elephant-view.json`

## 8. Put a lower-tail p beside every max z this tree reports, and gate both tails

**What it buys.** Every bar in the tree is one-sided (bar 4.2 = sqrt(2 ln 4000)), so 'too flat' was never a flag and the audit is right that the missing gate is a defect in the instrument rather than a missing result. K-STAT-70 measures where two of the tree's own maxima sit: one at the bottom of its null (p 0.005 / 0.015), one in the middle (p 0.79). The gate makes the distinction automatic for the dozens of maxima the view reports.

**Cost.** 1.5 h — one function in elephant_view.py plus the nulls already computed in lane_860

**The probe that decides it** (pending). regenerate elephant-view.json with a lower_tail_p field on every max-z row and confirm the two arms of K-STAT-70 come out as measured. 20 min.

**How it gets cheaper.**
- reuse lane_860's page-aware and permutation nulls
- report both tails and the draw count for every maximum

**Evidence it rests on.** `analysis/lane_860_audit_stats.json`

## 9. Settle the AN END page at 83 or 85 runes, the two runes that make 13 039 and 13 041 two conventions

**What it buys.** The convention problem in the ledger collapses to one page's length: 13 039 = 12 956 + 83 and 13 041 = 12 956 + 85, and the page is 85 runes in the rtkd and relikd lineages we hold. Two runes decide it, and those two runes are almost certainly the ambiguous pair that `lane_263` already met - the same ior/ear ambiguity, and the same one that makes the F convention undecidable. Settling it fixes the length of the page that every totient-class exclusion rests on, and it tells us whether 13 039 is 'our 12 956 plus a page transcribed elsewhere' rather than a different corpus.

**Cost.** 1.0 h — compare the three transcriptions of AN END rune by rune against the page image description, decide the two positions, and restate the totals in the ledger; no search

**The probe that decides it** (pending). diff the AN END transcriptions of relikd and the master and report how many positions differ at all; if more than five, the item is a transcription project and not an hour. 20 minutes.

**How it gets cheaper.**
- start from lane_263, which already isolates one mismatch at the ior/ear position
- do not re-derive the totient alignment; take the established one
- the answer is a decision about two runes, so record it as a claim with the alternative kept visible

**Evidence it rests on.** `analysis/lane_885_conventions.json`, `analysis/lane_263_anend_std.py`, `analysis/lane_884_anend_f_escape.json`

## 10. Obtain the book's source PDF/PostScript and read its metadata: producer, creator, base fonts, kerning

**What it buys.** Every internal channel in this tree is flat, and the seventh audit is right that a file's metadata is a channel the ciphertext does not have. A PDF from 2014 names its producer (`/Producer`, `/Creator`), its fonts (`/BaseFont`, subset tags) and its layout, and the layout names the tool that made it - a LaTeX/dvips build, a Word export, an Illustrator save, a hand-run PostScript program. From there the encoder's language and library follow, and with them the PRNG families worth sweeping. This tree holds **no** PDF of the book (four unrelated documents only), so the first half of this item is acquisition, not analysis.

**Cost.** 2.0 h — architecture search and download from the archived sites, then one metadata pass; the analysis is minutes once the file is in hand

**The probe that decides it** (pending). search the archived cicada3301.org and the community mirrors for `liber_primus.pdf` (and any `.ps`), record size and SHA-256, and grep the raw bytes for `/Producer`, `/Creator`, `/BaseFont`, `/CreationDate`. 40 minutes. If the producer string is a LaTeX or dvips one, the encoder was likely a script and the sweep families narrow accordingly.

**How it gets cheaper.**
- check whether a copy already exists inside any fetched corpus archive before searching the web again
- record the file's own SHA-256 and size, so a later reader knows which of several circulating copies was read
- run the metadata pass on the images too: TIFF/JPEG EXIF and the PDF's image XObjects carry producer strings as well

**Evidence it rests on.** `analysis/audit-register.jsonl`, `docs/EXTERNAL-AUDIT-BRIEF.md`

## 11. Generate PROBLEM.json's search-space status from the live ledger, and gate cross-artifact staleness in preflight

**What it buys.** PROBLEM.json is the machine-readable front door and its status block is a summary of a snapshot; AGENTS already says LEDGER.json is stale. An agent that reads the front door first can re-run a closed lane. Generating the status from map-ledger.jsonl (as docs/MAP-STATE.md already is) plus a preflight check that fails when the two disagree removes that failure mode.

**Cost.** 1.5 h — one generator edit plus one preflight check

**The probe that decides it** (pending). regenerate PROBLEM.json and show that its open list no longer contains a family the ledger marks eliminated. 20 min.

**How it gets cheaper.**
- reuse build_problem.py's existing structure
- make the check an equality test between the generated status and the live counts, so it cannot drift

**Evidence it rests on.** `PROBLEM.json`, `analysis/map_ledger.py`, `analysis/audit-register.jsonl`

## 12. Write the five solved pages out with word boundaries, so 'do not edit their numbers' can be tested on the solved side at all

**What it buys.** `K-INST-405`: the repository stores the solved pages as one unspaced string per page, in a lossy transliteration (C for K, U for V, I dropped before NG). Every construction that needs *solved* word boundaries - the gematria sum of each word as a running key, as a period, as an alphabet index - therefore has no input here, and the segmentation workaround produces junk tokens that would make the key an artefact of the segmentation. The fix is 1 887 letters of well-known English typed once, checked against the unspaced string (concatenation must reproduce it character for character). Same file also unblocks a second cell: the filtered-XOR model for piecewise-constant keys, because a word-length key is exactly that shape and the existing drift DP scores -inf on it.

**Cost.** 1.5 h — type 1 887 letters with spaces and verify by re-concatenation against SOLVED-PAGES.json; no statistics

**The probe that decides it** (pending). transcribe page 1 (199 characters) with spaces and check the concatenation equals the stored string. 15 minutes.

**How it gets cheaper.**
- verify with a single assertion: the spaced text with spaces removed must equal the stored transliteration, so a typo cannot pass
- keep the lossy spelling (C for K, U for V) so the rune mapping stays the one the ledger's counts are stated for

**Evidence it rests on.** `analysis/lane_882_word_sum_keys.py`, `analysis/corpus_canonical.py`, `SOLVED-PAGES.json`

## 13. Build the drift-aware beam decoder for autokey inside the repair rule, and run it on the plant that already exists

**What it buys.** The second audit showed the step screens have no power here (K-STAT-64) and specified the instrument that does: under autokey the recovered plaintext *is* the keystream, so a hypothesis about a plaintext prefix generates the key for the next position and a beam over (drift, last letters, score) can carry it. The plant is already built and measured (12 956 runes, 94 doublets, 411 fires), so a decoder that cannot return it is disqualified before it touches the corpus.

**Cost.** 3.0 h — estimate from the audit's specification: one lane for the beam, one for the plant power curve, one for the corpus pass; beam 10^4 over 12 956 positions is about 10^8 state updates

**The probe that decides it** (pending). Decode the audit's plant with beam 10^3 and 10^4 and report recovery; if 10^4 does not recover it, the lane is not worth its hours. 20 min.

**How it gets cheaper.**
- reuse lane_836's legality rules (p < 26, and a repair must reproduce the previous ciphertext) rather than inventing them
- score with the corpus's own tail as the plaintext model (K-COR-88), not a Latin Bible
- measure recovery on the plant at beam widths 10^3, 10^4, 10^5 before the corpus run

**Evidence it rests on.** `analysis/lane_856_audit2.json`, `analysis/lane_853_autokey.py`, `analysis/lane_855_tail_groundtruth.py`

## 14. Transcribe the 256-byte block from the page image, then test derivations from it with the repaired decoder

**What it buys.** Every claim about the payload's role in this tree rests on its lag fingerprint (`lane_256`) because its bytes were never transcribed; a fourth auditor's 6 656-check experiment on hash expansions of it therefore cannot be checked here. Without the bytes, no derivation from the payload - hash expansion, seed, alphabet, code table - is testable at all.

**Cost.** 3.0 h — two readings of the page image by different people, cross-checked byte by byte, then one lane through the certified decoder

**The probe that decides it** (pending). transcribe the first 32 bytes, publish them with the image crop, and check the reading against the site's own published table if one exists. 40 min.

**How it gets cheaper.**
- read the image twice independently and record every disputed byte rather than a verdict
- reuse the auditor's 32 variants as the disputed-byte set
- test expansions with lane_859.score_batch

**Evidence it rests on.** `analysis/lane_256_payload_period.py`, `analysis/audit-register.jsonl`

## 15. Ask the segmentation as a declared model with K regions and an amplitude, and score it against plants that put a boundary in

**What it buys.** The rate channels are closed (`K-STAT-79`) and so are the marginal channels (`K-STAT-80`), but the timing of the repairs is not uniform (`K-STAT-62`, `K-STAT-81`: ac(1) 0.5069 in the first half against 0.1933 in the second). Scanning for an edge cannot use that, because a scan has no model and 86 events give it no resolution down to a few hundred runes. The discriminating question is a likelihood ratio between two declared models - one constant s, and s piecewise constant over K regions at a stated amplitude - with the boundaries estimated, the ratio calibrated on plants that really do have a boundary, and the three candidate causes (episodic s, far structure in the keystream steps, transcription) entered as separate predictions about where the boundaries should fall. It is cheap because the events are 85 numbers.

**Cost.** 2.0 h — one lane: 85 event positions, a two-model likelihood with unknown boundaries, 2 000 calibrated draws, three plants

**The probe that decides it** (pending). fit K = 2 with the boundary free and report the profile likelihood over positions 500..12 456, against the same profile on 200 null streams. If the corpus curve is inside the null's envelope everywhere, the anomaly is not a boundary and the three causes shrink to transcription. 40 minutes.

**How it gets cheaper.**
- reuse lane_868's filtered-iid generator and its plant builder, which already produce the four amplitudes
- score with the empirical null of the likelihood ratio rather than a theoretical quantile, since 85 events are far from asymptotic
- state the predicted boundary locations for each of the three causes before looking at the fitted ones

**Evidence it rests on.** `analysis/lane_868_doublet_boundary_scan.py`, `analysis/lane_874_gap_robust.py`, `analysis/lane_869_mechanism_edges.py`, `analysis/lane_867_segment_boundaries.json`

## 16. Score candidates by the words they produce: the book's 3316 word slots are physical, so a decryption has to fill them with dictionary words

**What it buys.** open-liber-primus states the thesis this tree has never implemented: the Liber Primus preserves its word boundaries through encryption, so a solver may not choose where words fall, and a valid plaintext must put dictionary words into the slots the ciphertext already has. Under every codebook in this ledger the plaintext's word-length sequence is *forced*: the ciphertext's word slots are between 1 and 15 runes long and there are 3316 of them, so a candidate key can be scored by the fraction of the words it produces that are dictionary words in Gematria transliteration. That is a discriminator of a different kind from the monogram or bigram scores: it is nearly free of language model, it fails hard on the wrong key, and it would have caught a solution that reads as letters but not as words - the exact failure the thesis is aimed at.

**Cost.** 3.0 h — build the rune dictionary from data/words_english.txt through the corpus's own transliteration, measure the discriminative power on plants (enciphered English through the repair codebook) and on the null, then attach it as a second score to the decoders that already exist

**The probe that decides it** (pending). measure the dictionary rate of the words a *random* key produces against a planted English key on 600 runes; if the two overlap, the metric is dead before any lane is written. 30 minutes.

**How it gets cheaper.**
- the dictionary must be built in rune space with the same digraph handling the corpus uses, or the rate is measured against the wrong alphabet - half the earlier word work died on this
- calibrate on plants at three lengths, because a word-legality rate on a 20-rune block is a coin flip
- do not use it to raise a negative: a key that produces few dictionary words is evidence only where the plant shows the metric separates

**Evidence it rests on.** `analysis/lane_882_word_sum_keys.py`, `analysis/corpus_canonical.py`, `analysis/reference-audit.json`

## 17. C5b, second instrument: a smoothed-rate scan at the session scale instead of fixed blocks

**What it buys.** `A12-02` measured the first instrument and it is too weak: block dispersion reaches power 0.55 at 48 blocks and 0.35 at 16 against a bar of 0.80, with the finer scale the better of the two. That gradient is the useful part - it says the session contrast is there but is being averaged away, so the instrument should look at the *maximum* contrast over candidate boundaries rather than at a global variance. The candidates worth one run each: a boxcar-smoothed rate with a scan-max over split points, a BIC-selected piecewise-constant rate with the number of pieces as the statistic, and a variance-components ratio at the 16-session scale. Three statistics, each cheap, scored on the challenge's own generator with its thresholds.

**Cost.** 2.0 h — three statistics against an existing checker at 20 streams per class; each run is two minutes once the statistic is written

**The probe that decides it** (pending). run the scan-max statistic at 20 streams per class; if its power is above 0.7 without a threshold choice, the remaining work is calibration, and if it is below 0.5 the block approach is dead and the answer is the bound direction with ten statistics.

**How it gets cheaper.**
- keep the block scale as a free parameter and report the power curve, because the first instrument's failure was scale-driven
- if all three fail, that is five statistics and not the challenge's 'bound' direction - say so rather than claiming it

**Evidence it rests on.** `analysis/c5b_dispersion_stat.py`, `analysis/c5b_run_seed3301.txt`

## 18. The two families lane_861 refused: Java's 48-bit LCG with String.hashCode, and the self-referential seed pack

**What it buys.** The third audit names both and neither is a small addition to an existing lane: the LCG needs the exact three-way combination Java uses and the string hash needs a seed pack assembled from the book's own text, gematria sums, the onion address, the PGP fingerprint and the koan phrases. Recording them as priced work rather than as a half-built sweep is the discipline two audits were spent learning.

**Cost.** 3.0 h — one lane for the LCG family, one for the seed pack, both through the certified decoder

**The probe that decides it** (pending). run the LCG family alone (three constants, no string hash) through lane_859's decoder with its own plant. 30 min.

**How it gets cheaper.**
- build the seed pack from SOLVED-PAGES.json and the published transcripts
- price it after P19, because a labelled derivation behind a decoder with no power is what got us here

**Evidence it rests on.** `analysis/lane_861_new_families.py`, `analysis/audit-register.jsonl`

## 19. Clear the generators whose whole seed space is 2^15 or a few million: bash $RANDOM, TeX's LCG, Perl 5.14, and the small string-seeded residues

**What it buys.** The audit reports byte-exact engines for bash $RANDOM, Perl 5.14 and the TeX LCG with **zero coverage** in its own tree, and this tree's generator family (`K-STAT-73`, 72 variants across 18 families) did not include them either. bash $RANDOM is 32 768 seeds - a minute of work at the sieve - and the audit's own note says so. That is the cheapest remaining closed-form space in the file: whole, small, and named.

**Cost.** 3.0 h — three seed spaces of 2^15 to 2^32 with the existing sieve; only the Perl port needs an engine written in C-like style

**The probe that decides it** (pending). sweep bash $RANDOM's 32 768 seeds through the alphabet-correct sieve and report the best of them against a same-size null. If the best is inside the null the space is closed for the price of a compile. 25 minutes.

**How it gets cheaper.**
- run the sieve first and the full read only on survivors, as K-STAT-72 requires
- reuse lane_861's family harness so each generator carries plant, null and read length automatically
- for Perl 5.14 use its documented drand48, not a reimplementation of rand()

**Evidence it rests on.** `analysis/lane_861_new_families.py`, `analysis/lane_876_anend_convention.json`, `analysis/audit-register.jsonl`

## 20. Diff our coverage against njloof's algebra, RiskAverseTech's eight negatives and gahitchi's periodic-97 sweep

**What it buys.** Three laboratories have swept overlapping ground with pre-registered, calibrated methods, and this tree has never compared the lists. The paste that prompted this pass advertised white spots that are not white (the transcription diff, the steganography route) and counts that are wrong (74.5M alignments presented as 391M, eight negatives presented as 46 of 75 lanes), which is exactly what a coverage diff would have caught. What it protects against is symmetric: duplicating a sweep that already exists, and claiming a band is uncovered when a neighbour has closed it. Concretely, njloof's 26 multiplicative scalings must be intersected with our 812 affine pi keys, RiskAverseTech's eight negatives with our K-COR and K-STAT negatives, and gahitchi's periods to 97 with the lag sweep that covers 2..6000.

**Cost.** 3.0 h — read three repositories' published lists, transcribe each into a machine-readable coverage table, and compute the union, the intersection and the differences against our ledger; no new computation

**The probe that decides it** (pending). transcribe njloof's 26 multiplicative scalings and check how many are already inside our affine family; if all 26 are, the diff is one page of paperwork and the item shrinks. 40 minutes.

**How it gets cheaper.**
- their lists are text and tables, not code, so the transcription is the work and it should be checked by one of us reading the diff
- record disagreements as questions, not as their errors: a lab that reports a different number may be measuring a different object
- the output is a table in docs/, generated from a JSON so it cannot drift from the ledger

**Evidence it rests on.** `analysis/reference-audit.json`, `docs/REFERENCE-AUDIT.md`, `analysis/audit-register.jsonl`

## 21. Is T7 a suppression rate that varies along the book, or a fluctuation? A pre-registered piecewise-constant s(i) against a constant

**What it buys.** `K-STAT-91` removes the transition models from the field: no single-shot, recursive, skip-two or rewrite filter produces the corpus's +0.3795 gap autocorrelation, and 160 plants put the ceiling at +0.27. What survives is one hypothesis with a testable shape - the encoder's suppression rate varying along the book, on a scale of hundreds of runes rather than pages - against the alternative that T7 is a fluctuation that survived one multiplicity correction by a hair. The test is a likelihood ratio between a piecewise-constant s(i) and a constant s, with the number of pieces chosen by BIC so the extra parameters are paid for, on the doublet positions only: 86 events, so it is a small-model problem, not a search. Two outcomes and both are worth having: a piecewise structure with a defensible number of breaks gives the encoder an episodic property that any key schedule must reproduce, and a flat answer demotes the last live structure in the corpus to noise and lets the ledger say so.

**Cost.** 3.0 h — fit a piecewise-constant Bernoulli rate to 86 doublet positions with 12 955 draws, BIC over the number of pieces, and a parametric-bootstrap null; no key work

**The probe that decides it** (pending). fit a two-piece model with the break at the best of 12 000 candidate positions and report the gain in log-likelihood against its bootstrap distribution under a constant rate. 40 minutes, and it decides whether three hours are owed.

**How it gets cheaper.**
- work on the event indicator, not on the gap list, so the likelihood is exact rather than a gap approximation
- fix the minimum segment length before seeing the fit, or the breaks can be placed anywhere
- bootstrap the null from the fitted constant model, because the doublets are 86 events and the asymptotics do not apply

**Evidence it rests on.** `analysis/lane_887_filter_semantics_gap.json`, `analysis/lane_880_lag5_echo.py`, `analysis/reference-audit.json`

## 22. Re-read the five whole-book families whose negatives came from a decoder that could not see the alphabet

**What it buys.** K-STAT-68 shows the clock, quagmire, alphabet-integer and hash screens (and the keytext screen, already re-read and still empty) measured a decoder that returns -inf on its own true key. Their negatives are therefore not negatives. The repair exists and is certified (lane_859: plant rank 1 of 61), so what is owed is compute: the same families through lane_859.score_batch with plants rebuilt from solved-page runes rather than from letters().

**Cost.** 5.0 h — the keytext family took 2.5 min for 194 keystreams plus controls; the clock space is 1.34M keystreams and its full read now runs the whole block instead of dying at position 10, so it is priced at 6-10 h alone

**The probe that decides it** (pending). re-read the quagmire family (98 alphabets x 104 keys) with the repaired decoder and its own plant; if the plant certifies and nothing reads, the family is closed honestly. 25 min.

**How it gets cheaper.**
- screen on 1500 runes at drift 60 before any full read
- reuse lane_859.score_batch unchanged - it is the certified decoder
- build every plant from SOLVED-PAGES.json, never from letters()

**Evidence it rests on.** `analysis/lane_858_alphabet_power.json`, `analysis/lane_859_repaired_read.json`, `analysis/audit-register.jsonl`

## 23. Test the full alphabet-permutation composition c = pi(p + k) with a difference-chain objective inside an MCMC over pi

**What it buys.** Every additive negative in this tree - and in the other project - is conditional on the encoder not permuting the output alphabet, and nothing in either ledger has ever tested that conditional (`K-INST-403`). The affine subfamily is already dead externally, so what remains is a 29! space where the objective cannot be 'score the decode' (a wrong pi gives a wrong plaintext, so the score is uninformative until pi is nearly right): it has to be a difference-chain statistic that is informative at 12 of 29 correct symbols, inside a search over pi, with the plaintext re-voted between steps. That is an instrument, and it is the only route to a conditional that governs hundreds of negatives.

**Cost.** 6.0 h — one differencing objective (653 candidates/s by the audit's own measure), an MCMC wrapper over pi, and an EM step that re-votes pi from the decodes; plus plants at 12, 16 and 20 correct symbols to prove the gradient exists

**The probe that decides it** (pending). run the audit's own positive control here: sweep the 812 affine pi over one numeric stream at offset 0 and check that the true pi is recovered. If this tree cannot reproduce that, the instrument is not ready and the 6 hours start with the objective. 30 minutes.

**How it gets cheaper.**
- start the MCMC from the affine family, which is already excluded, so the first question is whether anything beats it
- score with the difference-chain DP this tree already has for the chain reading (`K-INST-364`'s verifier), not with a language model
- re-vote pi from p_hat - sign*K only after the decode is above the funnel's gradient threshold
- plant first: a known pi at 12, 16 and 20 correct symbols, and the affine truth, which the audit reports recovering (a=17, b=5)

**Evidence it rests on.** `analysis/audit-register.jsonl`, `analysis/lane_880_lag5_echo.json`, `analysis/lane_859_repaired_read.py`

## 24. Adjudicate the 17 flag lists the new register says are owed, largest first, against the null of the maximum at three lengths

**What it buys.** `A8-13` and `K-INST-406` make the accounting mechanical but not the judgement: 17 lists are registered as owed, and one of them - the V-DELETE residue - holds 3 228 position-sets, with 89 of them above a stricter gate. None has been re-scored under the current instrument at more than one length, which is the exact test that turned the 114 GPU flags into null samples. The work is uniform and cheap per list: score the listed seeds at n = 240/600/1200 against a null measured in the same process, ask whether z grows, and record the answer in the register. Two of the lists are smoke-test residue and will close in a minute; the clock family shares one null and should be done in one pass; the V-DELETE lists are the ones that can actually change a verdict, because a surviving position-set would be a deletion schedule rather than a key.

**Cost.** 4.0 h — one re-scoring pass over 17 lists with the instrument already built for P27; the V-DELETE pair needs its own null of the maximum, which is the only part that is not a copy of the same three-length screen

**The probe that decides it** (pending). re-score the 89 entries of gl_vdelete_hi.json at n = 240 and 1200 and report whether any z grows; if none does, the parent list of 3 228 is a null of the maximum and the item shrinks to paperwork.

**How it gets cheaper.**
- reuse lane_flags_readjudicate.py wholesale: the only per-list change is the loader of seeds and the length triple
- score the six clock lists in one pass, since they share a null and differ only in the generator
- close the two smoke-test lists by inspection and record why, rather than spending a screen on them

**Evidence it rests on.** `analysis/check_flag_lists.py`, `analysis/flag-lists.json`, `analysis/lane_flags_readjudicate.py`, `analysis/gl_vdelete.json`

## 25. Test whether T7 and lag-5 are typesetting artefacts, using issue #33's three artwork measurements

**What it buys.** `T7` (doublet-gap autocorrelation 0.3795) and the lag-5 echo are the only two structures this project holds that survive their own nulls, and both live in the *text as printed*: their gaps and lags are counted in runes and words, which means a layout that resets, breaks or justifies lines could produce them. Issue #33 supplies three measurements of the artwork layer that the literature does not have - 33 of 36 marks identical on the cicada page, 13 dots in columns 4/5/4 - and issue #518 proposes a DCT and marker audit of the original JPEGs. The question worth asking is narrow and falsifiable: do the doublet gaps and the lag-5 echo align with line and page boundaries more often than a layout-neutral simulation predicts?

**Cost.** 5.0 h — needs the page images, which this tree does not hold; then the measurement is a boundary-alignment test against a shuffled layout null, of the same shape as lane_880

**The probe that decides it** (not_applicable). blocked: this tree holds no LP2 page images, so there is nothing to measure yet. The probe becomes available the moment the JPEGs are in `data/`.

**How it gets cheaper.**
- blocked on input: obtain the original 58 JPEGs before spending any of these hours
- the null must shuffle line breaks while holding word lengths, or it measures the wrong thing
- if it lands, it demotes both structures at once; that is the reason to run it rather than to avoid it

**Evidence it rests on.** `analysis/lane_880_lag5_echo.py`, `analysis/reference-audit.json`, `docs/REFERENCE-AUDIT.md`

## 26. Independently verify upstream's C17 sealed-seed result (issue #31)

**What it buys.** Collaboration credit and a check on someone else's positive result, which is the one thing an isolated fork cannot do for itself.

**Cost.** 3.0 h — estimate: rebuild their commit, re-run the stated check, report

**The probe that decides it** (pending). Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min.

**How it gets cheaper.**
- reuse the oracle and the panel pin rather than re-deriving the instrument

**Evidence it rests on.** `analysis/map-ledger.jsonl`

## 27. Write the two SYNTHESIS documents that carry negatives (round19 first)

**What it buys.** Reader access to the rounds that other lanes lean on. The index now exists (docs/ROUNDS.md); what is missing is the prose that says what each round closed.

**Cost.** 2.0 h — estimate: two documents from artifacts that already exist

**The probe that decides it** (pending). Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min.

**How it gets cheaper.**
- generate the skeleton from the round's artifacts, then write only the 'what it closed' paragraph

**Evidence it rests on.** `liber-primus/docs/ROUNDS.md`

## 28. A GPU pass over the keystream spaces, if a device is ever attached

**What it buys.** The same offsets in an hour that this CPU delivers in a day, and only for the dense screen: the literature puts the ceiling at memory bandwidth and reports 94.4 M keys/s for 3DES and 1.37 Tbps for ARIA on consumer cards, all with hand-written CUDA C, unified S-box tables and on-the-fly key expansion. The beam and the language model do not move; they are not bandwidth-bound. Re-priced 2026-12-15: the key screen it was written for is no longer a reason - on the CPU it is 0.78 h on twelve threads (EXP-729). What remains on the device is the beam and the language model. Re-priced 2026-12-15: the key screen it was written for is no longer a reason - on the CPU it is 0.78 h on twelve threads (EXP-729). What remains on the device is the beam and the language model.

**Cost.** 12.0 h — estimate from the measured split: the keystream port already works (RTX 3070, bit-exact 200/200, 3.05M-13.9M seeds/s) and buys 1.09x the task, so the hours go to the decode port, which carries 90.7% of the work and is projected at 20-50x. A narrow beam per thread is affordable (width 16 costs 4 candidates of 135) and V1 64/64 must pass before it replaces anything

**The probe that decides it** (pending). Re-price: the screen this row was priced for now runs in 0.78 h on the CPU (EXP-729, K-INST-367), so the device case is the language-model beam and not the key screen. Measure the beam's share of a sweep before renting anything. 15 min.

**How it gets cheaper.**
- bit-slice the prefilter so 32 offsets are tested per word instead of one per byte
- build the keystream on the device and stream only survivors back: the bus, not the arithmetic, is the ceiling
- write the inner loop in CUDA C if throughput is the point; the published comparisons put CuPy and other wrappers below hand-written kernels on exactly this workload
- give each thread a batch of offsets so no synchronisation sits inside the text loop
- keep the prefilter lossless on the device: a false negative there is worse than a slow kernel, because it is invisible

**Evidence it rests on.** `analysis/round18/L6-offset-marsaglia/scripts/sweep_marsaglia.py`, `analysis/opt-cookbook.json`

## 29. Publish the method and the formal core (Zenodo capsule plus a methods note)

**What it buys.** An external, citable artifact independent of whether LP2 ever reads: the plant-and-recover discipline, the sealed C20 benchmark, the Lean exclusions, and the audit register. This is the part other people can actually use.

**Cost.** 6.0 h — estimate: assemble from existing generated docs, one methods note, DOI deposit

**The probe that decides it** (pending). Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min.

**How it gets cheaper.**
- build the capsule from the generated docs (MAP-STATE, POSITIVE, ELIMINATED, AUDIT-FINDINGS, REPRODUCE) instead of writing prose
- deposit once, then cite the DOI everywhere

**Evidence it rests on.** `liber-primus/docs/AUDIT-FINDINGS.md`, `liber-primus/docs/REPRODUCE.md`, `lean/lp2/AXIOMS.txt`

## Why this order, in one paragraph

The project's own history decides the order more than any theory does: every new fact in the last three audits came from auditing a closure, an instrument or a front door, and no sweep produced one. So the top item is not the cheapest one - it is the one whose failure mode is blindness rather than emptiness, because a blind decoder makes every negative above it uninterpretable and every sweep below it pointless. The sweeps that remain are kept because a named exception that is never closed is a hole a reader cannot see the shape of, but they are ranked below the instrument work they depend on.

