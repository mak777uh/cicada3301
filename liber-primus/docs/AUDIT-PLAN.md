# Audit plan: one queue, re-ranked after every audit

This file is the single place where incoming audits land. Every audit is decomposed into items, each item is checked
against the ledger before it is accepted, and the queue is re-sorted by impact after each new audit. The ledger stays the
source of truth for *what is established*; this file holds *what to do next, and why that order*.

## How the file is maintained

1. An audit arrives. It gets a dated entry in the log at the bottom.
2. Each finding becomes an item with a disposition: `accepted`, `already closed — id`, `rejected — with the measurement
   that rejects it`, or `accepted, needs a measurement first`.
   A figure has to carry its claim id. A number without an id is `unverified` by default, and the audit carries the id,
   not the reader.
3. Accepted items enter the queue with an impact class, a cost and the id they would produce.
4. The queue is re-sorted by impact, then by cost. The log records the move.
5. Nothing is deleted. A rejected finding stays with the number that rejects it, because the same finding arrives again
   from the next reader.

## Impact classes

| class | meaning |
|---|---|
| **I1 decrypt** | could yield body plaintext or a named key. Nothing outranks this. |
| **I2 reach** | opens a space that has never been read: a length, a mechanism, an alphabet. |
| **I3 instrument** | changes what existing negatives are worth: calibration, null, decoder exactness, power. |
| **I4 legibility** | makes the state reproducible for a reader or an outside auditor. |

## Status block (the audit's open questions, answered from the checkpoints)

| question | answer at 23:05Z |
|---|---|
| Corpus reads in flight | sixteen 38/54, seventeen 43/54, eighteen queued behind seventeen — all on the batched climb at 1024 restarts, per block, resumable |
| Library door | **closed, both conventions**: 54/54 pages skip-aware (`K-INST-237`, 0 hits, closest 1.6566 nats short of a plant of its own kind, median 2.1467) and every block as-is re-read (`K-INST-226`, no window above the screen threshold) |
| Long periods beyond the climb's ceiling | **reached by a different instrument**, and the instrument is measured: a lag-coincidence screen over lags 2 to 400 has power 1.00 up to period 40 with the retry filter in place, 0.40 at 80 and 0.00 from 160, because the filter shifts the cursor at 2.8 % of positions (`K-INST-240`); on the body it reads nothing — largest statistic 3.919 at lag 365 against a within-block shuffle maximum of 3.741 ± 0.388, p = 0.25 (`K-INST-241`). The 3.919 was first reported as a spike by three tests that all ignored clustering, and the correct null moved the threshold 0.72 of a z (`K-INST-242`) |
| Periodic ladder after the convention re-read | measured and null at 6, 8, 10, 11, 12 (`K-INST-236`), 13, 14, 15 (`K-INST-238`, 130 cells, closest 1.2135), 19 and 20 on the long blocks only (`K-INST-239`, closest 1.5545). **Unmeasured, not null**: 16, 17, 18 (162 cells), 21 and 22 (108 cells) — in each case no bucket bar certifies at the lane's 128-restart budget, so the map's "no periodic key of length six to eighteen" is, at that budget, a statement about 6 to 15 plus 19-20 on 31 blocks. Lane 581 measured the ceiling that causes it: at 19 the climb certifies a 233-rune block at 512 restarts and a 175-rune one at 2048, and at 22 it needs 2048 for 233 and fails at 175. A 2048-restart pass is running for 16-20: length 19's bars now certify three buckets (150-200, 200-250, 250-300), i.e. **49 of its 54 blocks** — the buckets hold 4, 14 and 31 blocks and the five under 150 runes never certify — while 16-18 reach only 0.983-0.996 of a plant and stay unmeasured |
| Generator grid | **648 cells — complete**: 54 blocks x 6 families x 2 stream variants. drand48's missing 25 cells were read this turn (all null), which closes the count that had been reported as 410, then 515, then 623 in three commits while describing three different sets (`K-INST-187`). The closest cell over the whole grid is 31/java/redraw, 1.9905 nats below its own plant; the plant-recovery band is 0.9587 to 1.0000, and six cells sit under the lane's own 0.99 refuse rule (page 48's redraw column in five families at 0.9587, page 22's mt19937 redraw at 0.9898) |
| Is index 0 the right slice under a continuous stream | the power half is settled (`K-INST-179`): 12 of 12 plants at offsets 0–28 recover at ≥ 0.9958, so an index-0 plant does certify its decoder. The coverage half is settled for three blocks and two families (`K-INST-180`): offset freedom gains +0.0141 to +0.1855 while a known-wrong stream gains +0.0556 to +0.1410 over the same offsets. Extending it to the whole branch is row 1 |
| Are the 86 doublets 86 key equations | no (`K-INST-181`): at a surviving doublet the key runes are equal at 0 of 5, 0 of 7, 1 of 54 and 0 of 1 plants, because the cursor advances per written rune. No cheap screen exists at the doublets, which is why the public-pad branch has to be enumerated (row 7) |
| Phantom citation | `lane_520` justified its per-page read with `K-INST-215`, which does not exist (the highest `K-INST` is 178), and paraphrased it as the opposite of `K-STAT-19`. Corrected in place (`K-INST-183`); an absent cited id is now an intake defect and gets a lint (row 9) |

| V-NULL read on the corpus | **run and null**: 648 cells (54 blocks x 6 families x seeds 0-5 x 2 signs), best score -6.4037 against a pooled plant bar of -4.84, median gap 2.1338, minimum 1.5650, and the reader's own null branch firing in six cells at 3-11 nulls (`K-INST-190`). Bounded rather than established because the plant bar is pooled while the closest cells are the five shortest blocks — the per-block plant column is row 5. The class this turned out to cover is narrower than four intakes assumed: the reader's filter ties every null to the repeat condition, so free-skip insertion is outside its model and measures 0.04-0.45 recovery on its own plants (`K-INST-188`) || `519b` versus `519d` | settled this turn and it was a stale artifact, not an ambiguity: regenerated on the current decoder, the diagnostic recovers 1.0000 on all four fixtures with the planted repair sets, no wrong position, and found-score equal to true-score (`K-INST-186`). The stored 0.9917/0.9292/0.9780/0.9708 and the wrong run at 181-186 belong to the decoder revision before the two fixes of `K-INST-147`/`K-INST-148` |

| Continuous offset read | **run and null** (`K-INST-192`): cumulative offsets 0, 262, 528, 729, 946 … 12 899, four families, seeds 0-5, two modes, 432 cells, every one null. Page mode's minimum gap 2.1672 against continuous mode's 2.2099, so continuity is not merely unread — it is indistinguishable from the per-page reading, which removes the argument that a per-page search is structurally blind to it |
| Retention power | **measured, and it bounds the coin claim** (`K-INST-191`): on the book's own 56 block sizes, detection of page-to-page scatter is 0.8 % at 0.05, 13.3 % at 0.10, 60.1 % at 0.15. `K-STAT-23` is therefore demoted to **bounded** — one global *mean* stands, page-invariance is not supported by these counts || Noise ceilings 16–18 | landed: page 65 block/shuffle −11.7281/−11.5584, −11.6025/−11.6259, −11.4333/−11.4028; page 48 −12.5487/−12.4806, −12.4771/−12.3119, −12.4589/−12.4309 |

| Corpus seed list | **built and read** (`K-INST-193`, `K-INST-196`): 89 corpus-evidenced seeds (55 PGP signature timestamps in unix seconds, 34 file sha256 prefixes) plus 3 explicitly labelled priors, each entry carrying provenance, evidence class and reading assumption. First read null: 3960 cells over all six families and both variants on six blocks, closest 19/py27/raw at 2.1892 nats below its plant — the same distance arbitrary seeds 0-5 gave |

| Joint cursor over the body | **readable after a decoder fix, and the earlier verdict was wrong**: the gate recovers a 12 899-rune plant at 1.0000 with 371 of 371 plants found once the backtrace packs the repair count in 24 bits instead of 8 (`K-INST-200`, `K-INST-201`). `K-INST-198` is superseded — the 'no power at body length' reading was a silent overflow, not an information-theoretic limit, and it is kept in the ledger as the shape of that mistake |
| Catalogue fully spent at six blocks | 89 corpus-evidenced seeds x 6 families x 2 variants x 6 blocks = 6408 cells, zero hits, closest 19/py27/raw at 2.1892 nats below its plant — the same cell as when only the 55 timestamps were spent, so the 34 hash prefixes added nothing (`K-INST-199`) || Six-rune space under the exact mechanism | **closed at one block, independently of the climb.** Page 16's own pool, key repeated so the key is periodic and the mechanism exact: gate recovery 1.0000 with all 8 planted repairs found, best candidate is the pool's own winner `[5, 4, 11, 0, 18, 26]` at −13.5474 against a plant of −11.3602, gap 2.1872 nats over the best 300 (`K-INST-194`) || Is the −12.0 bar used at 17/18 | no: it is retired there (`K-INST-176`), the per-block shuffle is the whole test |
| Beaufort | read 56/56, negative, and demoted to a coverage check rather than a second result (`K-INST-175`) |
| Duplicate L16 read | found and killed: the old slow driver had started alongside the cheap one, doubling a core for the same rows |
| Marsaglia CDROM | still named, still unviewed — parked, see row 12 |
| C20 tier 1 (external sealed benchmark) | **read this turn with our own periodic instrument, and the read is bounded by the instrument's own reach** — `analysis/c20/` holds the public tier files verified against their committed sha256, `lane_592` sweeps lengths 2-40 with the batched climb and checks every candidate against the published commitments (rune indices as two ASCII digits, sha256 per 100-rune block), so a hit would not depend on our bar. At 128 restarts: 39 lengths, zero of 19 blocks matched, best per-window -13.1906. At 1 024 restarts the sweep is running; at 8 192 the short lengths 2-8 are running. `K-INST-248` is why the range has to be split: at 1 800 runes this climb reads period 6 at 0.98-0.99 and period 12 at only 0.42-0.69, so only a short keyword is in reach at the tier's size |
| C17 V-PRODUCT / V-PREFIX / V-INTERVAL | **triaged and parked, with the reason**: three constructions shown not to be compositions of the four committed members, passing law, opacity, readability and hygiene at two sealed seeds (upstream #31, provisionally crossed). They are not additive, so `K-INST-220`'s floor does not touch them, and no generator is published — there is nothing here to test until one is written down, and inventing an interpretation would measure our guess rather than the class |
| C20 tiers 2 and 3 | **deliberately not attempted**: both require recovering a key deliberately outside every key source in either repository, which is the one thing this map's whole body of evidence says is not reachable without a new idea. Upstream's own blind baseline reads 0 of 3 tiers |
| Periodic ladder and the interrupter | **three of twelve lengths re-read under the book’s convention** (`K-INST-234`, `K-INST-235`). The ladder recovers a book-style plant at 0.0730/0.0687/0.0687 for lengths 6/8/12 against 1.0000/1.0000/0.9958 consuming, so its nulls were conditional. The strip-and-decode recipe recovers plants at 0.9914–0.9957, and the re-read gives 162 cells with zero hits: gaps 1.4590 at length 6, 1.2111 at 8, 0.9377 at 12, against a bar of −11.4476 per window which is the true plaintext’s own score. **Lengths 10, 11 and 13–18 remain read only in the consuming convention** and must be labelled so until re-read by the same recipe |
| Keystream reuse | **page-wide reuse excluded with power, pairwise reuse below reach** (`K-INST-229`, `K-INST-230`). K-STAT-17 concluded from the absence of repeated 8-grams that the key is not reused anywhere; that inference does not hold, because repeated ciphertext requires a repeated plaintext as well, so reuse between pages with different text leaves no gram at all. Built the test instead: the pooled chi-square over all 1 275 page pairs reads 35 720.5 against a null of 35 710.9 ± 255.5 (z = +0.04) while the same statistic with one stream over every page reads z = +76, so the page-wide hypothesis is dead by 76 sigma. The pairwise version needs ~492 runes of overlap for a single 3σ test and ~1 170 to clear the scan's own 21 675-comparison bar, against pages of 85–277, so its power at this book's page length is 0.000 and its best pair (74.1, pages 28/42) is the 91st percentile of its own null |
| Additive space | **closed by arithmetic, not by budget** (`K-INST-220`): the ciphertext doublet rate of `c = p + k` is `sum_v q(v) r(-v)`, a weighted average of the plaintext's difference distribution, so it cannot fall below that distribution's smallest bin. Over 21.4 M runes of the prose this map already uses as keys that bin is 1.494 % (CI 1.489–1.499); over 400 windows of the body's own 11 744 pairs the smallest floor is 0.937 %. The body shows 0.698 % — 82 doubles where the floor requires at least 175. No keystream of any kind reaches it, so every additive family in the 500-odd lanes behind this point was closed by the same inequality rather than by a sweep running out |
| Mechanism form | **pinned, and it excludes determinism** (`K-INST-222`): advance-until-different predicts exactly zero doubles for any plaintext and any keystream, one retry 0.105 %, two or more ≤ 0.004 %, redraw 0.000 %, no filter 3.462 %, unconditional skip 3.474 %. The body's 0.698 % sits between the suppressing and the non-suppressing values, so the mechanism is a *probabilistic* retry: firing at 0.80 reproduces 0.792 % and at 0.85 reproduces 0.618 %. The map's own fixture encoder sits in that band at its shipped `reps=0.85`, so the decoders of lanes 513/514/519b are testing the right generator — now stated rather than assumed |
| Retention dispersion | still open (`K-INST-142`), now row 9 |

## The live queue

| rank | item | class | cost | status | id / evidence |
|---|---|---|---|---|---|
| A | **Settle the mechanism question before spending anything else on it, because it is the premise every decoder here rests on** — and the premise has just lost its only evidence. The two pages whose cipher is exactly reconstructable (03 under periodic DIVINITY, 14 under FIRFUMFERENFE, both 209/209 and 134/134 with no repair possible) carry 4 doubles in 343 pairs: retention 0.338 against the 1/29 null the branch is measured against, while the body carries 0.202, and the two rates are indistinguishable at exact one-sided p = 0.311. Page 14 alone sits at 0.216, which *is* the body's 0.1965 on a page no filter touched. So the deficit is not a fingerprint of a mechanism — it is what additive enciphering of this book's transliterated prose does. This is a rank-A item and not a footnote because it inverts the search order: an iid keystream predicts 3.44-3.49 % and is excluded by the ciphertext's own doublet count without any key, while the decoder that assumes repairs has a free parameter that can manufacture near-misses. The concrete work is (i) re-run the periodic and library reads with `max_repairs=0` and compare — a candidate that only recovers when repairs are free is not a candidate; (ii) add the doublet-rate check to `gate_decode.py` so any new family states its predicted rate beside its score | I1, premise | hours | open — **new, and it reorders the queue** | `K-INST-202`, `K-INST-203`, `EXP-545-DOUBLET-FINGERPRINT`, `K-STAT-23`  **[closed: `K-INST-220` the additive space by the floor inequality, `K-INST-222` the mechanism's form, `K-INST-223` the residue unmarked, `K-INST-224` the filter pairwise at lag 1 only]** |
| 1 | Continuity, readable again and now priced: the joint-cursor read **is exact** once the decoder's backtrace packing was widened — a 12 899-rune plant with 371 repairs returns 1.0000 with all 371 found in 126 s (`K-INST-201`, superseding `K-INST-198`, which had concluded 'no power at this length' from what turned out to be an eight-bit overflow, `K-INST-200`). So the remaining work is a pass, not a build: 126 s per family-seed cell, about two hours for six families × six seeds, then the same 29-offset question asked with one cursor instead of a fixed offset | I1 | ~2 h of CPU, resumable, one cell at a time | read: **null, complete** — six cells (five distinct: glibc seed 0 is seed 1, `K-INST-206`) at -13.8413 to -13.8495 per window with 102 to 157 repairs placed, every one 2.7786-2.7868 nats below a plant the same instrument recovers at 1.0000 with 371 of 371 repairs in 126 s (`K-INST-207`, superseding the 4-of-6 `K-INST-205`) | `K-INST-207`, `K-INST-206`, `EXP-543-READ` |
| B | **Re-read every other family with the interrupter skipped, because the convention decides the object and was never a decision**: a plant built the way the book own solved pages say - F consumes no keystream - is read at 0.178 of its enciphered positions by the instrument every lane here uses, while a skip-aware read recovers 1.0000 (`K-INST-215`). The six generator families survive the swap (54 blocks, 0 hits, closest 2.3533), but the periodic passes, the library running key at 43 of 54 pages, the autokey reads, the joint cursor and the Solitaire read are all convention-specific and none has been re-read with F skipped. Start with the library, since it is the only positive-capable one | I1, premise | the library leg is 224 s a page x 54, resumable | open - **mostly done**: prose pool, self-key pairs and deck re-read and negative under the skip convention as well (K-INST-217, closest gaps 1.2566 / 2.6407 / 2.0824), so four families now hold both ways; **the periodic ladder is now in scope and was blind** - `K-INST-234` measured it at 0.0730/0.0687/0.0687 on book-style plants for lengths 6/8/12 against 1.0000 consuming, so its nulls over 6-18 were conditional; the strip-and-decode recipe recovers those plants at 0.9914-0.9957 and the re-read of 6/8/12 is negative (`K-INST-235`: 162 cells, 0 hits, closest gaps 1.4590 / 1.2111 / 0.9377), with 10, 11 and 13-18 still to run at the same recipe; **the library leg is now read both ways and is null both ways** - `K-INST-226` as-is (not one window above the screen threshold in 56 blocks) and `K-INST-237` skip-aware (54 blocks, 0 hits, closest 1.6566 nats short of a plant of its own kind, median 2.1467, 48 repairs exercised), so no convention correction can revive it; **the ladder now runs past 18 and the run found the instrument's own ceiling** - 13, 14 and 15 are null with certified bars (`K-INST-238`: 130 measured cells, 0 hits, closest 1.2135), 16 to 18 are *unmeasured* (162 cells: no bucket bar certifies at 128 restarts), and 19-20 are null on the 31 long blocks only (`K-INST-239`: 0 hits, closest 1.5545) while 21-22 are unmeasured again. A 2048-restart pass is filling 16-20 | `K-INST-215`, `EXP-556-INTERRUPTER-SKIP`, `K-COR-73` |
| 2 | Corpus at sixteen, seventeen, eighteen, every block judged against its own searched shuffle | I1 | **stopped 2026-12-14 — this row said "running" and was wrong** | 17 and 18 both complete at 56/56 blocks and 1024 restarts, best -11.6025 and -11.4333, medians -13.0761 and -13.0580 - but 18 has no per-block shuffle column yet, so it is coverage rather than a verdict (row 27) | `lane_534_corpus_batch.py`, `K-INST-172`, `K-INST-176` |
| 3 | The library door to 54 pages: a running key is the one place a positive is possible without a new idea | I1 | **closed** | 54/54 both conventions: as-is not one window above screen (K-INST-226), skip-aware 0 hits, closest 1.6566 (K-INST-237) | `lane_529_texts_fast.py`, `lane_553_library_skip_sweep.py`, `K-INST-149` |
| 4 | Per-position sign switching: 14.jpg reads with `c = p − v(key)`, so a sign that flips at an interrupter is a shape the book already uses, and no search here has ever enumerated it — it moves up because the seed and mechanism rows have each just returned a null at a known distance | I1 | hours | open | `K-INST-175`, `K-INST-108`  **[closed: `analysis/lane_566_sign_closure.py`, `EXP-568-SIGN-CLOSURE`, `K-INST-227` — a positional sign keeps the cipher inside the additive class, so the floor covers it without a search: 1.496 % against the corpus's 0.698 %, with interrupter-adjacent pairs allowed to contribute nothing. The identity it rests on is verified to six decimals on five constant-step keystreams]** |
| 5 | The C9 residual, and it is a power question rather than a key question: the corpus read used a pooled plant bar over 120-240 runes while its six closest cells are the five shortest blocks (85-159 runes), and at 240 the reader already prefers a spurious null on a rigid plant (`K-INST-189`). A per-block, length-matched plant column would make the negative unconditional instead of bounded | I3 | hours | open | `K-INST-189`, `K-INST-190`  **[done, after three wrong diagnoses that were one bug: `analysis/lane_573_perblock_final.py`, `EXP-573-C9-PERBLOCK-FINAL`, `K-INST-231` (supersedes `K-INST-228`). The reader computes p = C + sign·K, so a sign +1 cell has to be planted as C = p − K, and every lane here planted C = p + K for both signs. Re-planted correctly, 78 of 78 previously void cells recover at exactly 1.0000 against 0 of 78 backwards, and the column is valid on 54 of 54 blocks with a minimum local gap of 1.6229 nats, median 1.9676, none within 1 nat. The negative is per-block unconditional; the pooled bar is gone]** |
| 6 | What is left of the 0.62 re-screen: the 56 blocks are already covered (`K-INST-154`, `K-INST-185`), and the hundred forty-two stored candidates cannot be re-screened because lane 507 stored verdicts without keys. Either regenerate them from lane 489 or drop the row — but do not count the row as coverage while it says neither | I2 | hours of regeneration | residual, verified | `K-INST-185`, `K-INST-154` |
| 7 | The public-pad branch, reopened under repair — and it cannot be screened: with no key constraint at the doublets (`K-INST-181`) it is enumeration of 14.5 bn offsets × a repair-aware decode. Parked until a screen exists, and named here so it is not "reopened" by wish | I2 | blocked on an instrument | parked | `K-INST-181`, `K-OPEN-01` |
| 8 | Cited-id lint: every `K-*-NNN` written in a `.py` or `.md` exists in the ledger. `K-INST-215` did work in this tree — it made a per-page search look derived from a measurement — and a one-screen grep would have caught it | I4, defect-preventing | minutes | open | `K-INST-183`  **[closed: `analysis/lint_citations.py`, `EXP-566-CITATION-LINT`, `K-INST-225` — 4 015 files, 0 unknown citations, and the one live phantom rewrote a row that also carried the discredited 1/29 reading]** |
| 9 | Fresh-clone reproducibility: `data/kjv.txt` is gitignored while fifteen scripts read it, and `fetch_sources.py` does not fetch it, so a clean checkout dies on any screen that calls `pscreen.mixture()` | I4 | minutes | open, verified | intake 4 §3.7 |
| 10 | A repair prior that differs at word-initial positions. The existing measurement excludes an *elevated* boundary retention at 6σ (6 observed against 50.3 predicted by a doubling), so the audit's 2× worry is answered in that direction; what is not excluded is a further *halving* at junctions (12.6 predicted against 6 observed, 1.9σ) | I3 | hours | open, power named | `K-COR-68` |
| 11 | Per-page construction: the solved pages are five different ciphers, so "one mechanism for 56 blocks" is an assumption the book contradicts, and page-structure doors (vision, layout, initials) outrank another stream sweep | I2 | days | open; merges with the vision pass | `K-STAT-16`, `K-COR-40`, `K-OPEN-07` |
| 12 | The rest of the catalogue over the other 48 blocks: 89 corpus seeds x 12 family-variant pairs x 48 blocks is about a day, resumable — **demoted on evidence**, because six blocks gave 2.1892 nats and the 34 hash-prefix seeds moved the closest cell not at all (`K-INST-199`). Worth finishing for completeness of the coverage matrix, not for expected decrypt value | I2 | a day of CPU | open; 6 of 54 blocks | `K-INST-193`, `K-INST-199` |
| 13 | Register-aware objective: nothing here has ever been scored by one, so a body that is not prose is invisible to every negative | I2 | hours for the first screen | open | `K-OPEN-21`, `K-INST-22` |
| 14 | Reach nineteen and beyond on the cheaper climb | I2 | hours per length | open | `K-INST-171`, `K-INST-172` |
| 15 | Regenerate `FINDINGS-FOR-SOLVERS.md` from the ledger: it still says "information-theoretically unsolvable" and "periodic 1–40 closed", which is the pre-repair frame and tells an outside solver not to look | I4 | minutes | open, verified stale | `K-EX-18` (revoked), `K-STAT-16` |
| 16 | Sealed pre-registration per running lane, `gate_decode.py --self-test` as a CI step, and `map_ledger.py check` in CI — the check is clean at 742 records, but nothing gates it, so it cannot stay clean by itself. Same row carries the rule `K-INST-186` bought: a decoder change regenerates every artifact that quotes it in the same commit, because two files telling different stories about the same fixtures look like a contradiction and are only an age gap | I3 | under an hour | open | `K-INST-159`, `ci.yml` |
| 17 | Retention homogeneity stratified by page length, which is the residue of intake 4 §3.3 after the pooled test: the pooled χ² is 61.2 on 55 (p = 0.264), so anything left has to survive stratification to count | I3 | 20 minutes | open | `K-INST-178` |
| 18 | Re-price the *enumeration* at seven runes with a faster screen — not a read, the read exists | I2 | hours to price | open | `K-OPEN-22`, `K-INST-110` |
| 19 | Transcription and OCR: automatic glyph counting does not calibrate, so any prior taken from printed doublets carries an unmeasured channel term | I3 | days | open | `K-OPEN-14`, `K-COR-86` |
| 20 | Hygiene: ~21 open lanes carry no `reopens_if`, which is not a soundness problem (unsound negatives stay at 0) but is the field a future reader needs | I4 | hours | open | `validate_ledger.py` |
| 21 | Artifacts must carry the object they judged, not only the verdict — now with three witnesses: lane 507's verdicts without keys (`K-INST-185`), lane 417's candidate indices without runes (`K-INST-195`, recovered big-endian from the artifact's own winner key in four lines), and the stale diagnostic of `K-INST-186`. Make it a rule for new lanes and a field in the coverage matrix | I4 | hours | open | `K-INST-185`, `K-INST-195`, `K-INST-186` |
| 22 | Map hygiene: `LP2-KNOWN-MAP.md` describes the narrative up to the early lanes while the ledger is at 742 records | I4 | hours | open | this file |
| 23 | Four mandatory fields on every record, so a negative states its own border: `generator_model`, `adjudicator_register` (what kind of text the check can see), `power_envelope`, and `reopens_if` (the field the 18 open lanes are still missing). `reopens_if` exists as a schema field and is simply unpopulated | I4 | hours | open | intake 5 §3.3, `validate_ledger.py` |
| 24 | `HYPOTHESES-RU.md` is hand-kept while `HYPOTHESES.md` is generated from the ledger on every run (272 KB against 12 KB), so the Russian summary drifts silently and is the file a Russian reader opens first. Either generate it or stamp it with the ledger revision it describes | I4 | hours | open, verified | intake 5 §3.2 |
| 25 | The round-27 engine accounting, one line and deliberately unapplied: `flagged_survivors` is a hard-coded empty list (`grind27.c:805`) and `n_claim_bar_hits` prints a counter that a resume zeroes (`:818`, `:919`), so a resumed lane writes a hits file with a hit beside a status file with zero - which an outside reader has now reported as two files that cannot both be right, twice. The fix belongs to the owner because the engine is pinned evidence; clearing or relabelling the hits file at lane start, and persisting the counter into STATUS, costs a line each | I4 | minutes, blocked on ownership | open, diagnosed | `K-EX-49`, `EXP-547-S2-FLAG-ADJUDICATED`, `grind27.c:805/:818/:919` |
| 26 | Twelve non-open claims carry no evidence pin, so a reader cannot tell an exclusion decided on an artifact from one merely asserted: `K-COR-04`, `K-EX-03`, `K-EX-05`, `K-EX-06`, `K-EX-08`, `K-GEN-02`, `K-GEN-08`. The other 14 of the frontier's 26 are `K-OPEN-*` questions, where having no pin is correct. Each of the twelve should name the file it was decided on, or be demoted to unverified | I4 | an hour | two of the 26 closed this turn (K-EXT-03 and K-EXT-04, both promoted from unverified against artifacts that were in the tree); ten left | `map_ledger.py frontier`, intake 10 |
| 27 | Length 18 finished 56 blocks of scores but carries no per-block searched-shuffle column, so by this map own rule (K-INST-176: above length 16 the permutation is the whole test) it is coverage, not a verdict - and at 18 the trap is live, since page 65 real -11.4333 already sat inside a best permutation of -11.4028. Either add the column at the same 1024-restart budget or keep the row labelled coverage forever | I1 | hours of CPU per block | open, verified | K-INST-214, K-INST-176, EXP-555-LENGTH18-COMPLETE |
| 28 | Build the multi-instrument coverage view: the same family read by different grids at different seeds, which is what the eleventh intake table shows and this map own generated table does not. Its run-B and aud_I columns cite analysis/aud_* artifacts that do not exist here, so the column cannot be imported - it has to be built from what exists (lane_520 grid, the seed catalogue arm, the interrupter-skipped read of K-INST-215) before a reader can see whether a family is dead once or three times | I3 | hours | open, new | K-INST-211, K-INST-215, intake 11 |

## Log

### 2026-12-13 — maintainer thread on the crossed challenges
Four instrument findings: a screen whose escalation trigger was unreachable because the score is a negative log-probability;
a lane that resolved its key stream through the English baseline and so ran on the Bible; a sieve by trial division where a
bytearray is interchangeable; and a claimed 343,896-state cycle that Brent's shows is minimal, the larger figure being a
first-collision step. All four are I3 and this tree carries the same class: `K-INST-147` (the repair decoder made exact),
`K-INST-170` (the returned path does attain its reported maximum, checked against an independently written DP and against
exhaustive enumeration), `K-INST-152`/`K-INST-153` (upstream readers re-measured here, not taken on trust). The request for
one `[result]` per claim is adopted as the shape of every ledger claim. Queue effect: none — I3 cannot outrank I1.

### 2026-12-13 — review of the campaign's own negatives (register, nulls, construction)
Five findings: the register blind spot; the null must be mechanism-matched; the deletion sweep may test a construction the
fork rejected; retention has an unmeasured channel term; T7 needs one statistic and one null declared in advance.
Disposition: the null question produced `K-INST-174`, `K-INST-176`, `K-INST-177` — the search's own ceiling rises with the
key length, a shuffle clears the registered bar at 16/17/18, and the closest block sits at the noise floor at all nine
lengths (−0.09 mean excess). Register is row 7; the retention channel term is row 13; T7 sits behind rows 1–3.

### 2026-12-13 — full session review (three days, twelve insights) — triaged item by item

| audit item | disposition |
|---|---|
| 1. Grid and library are the only lanes with non-zero decrypt probability; finish them before new ideas | **accepted**, row 1. It is already the case, and the review is right that everything else measures the instrument |
| 2. Run the C9 V-NULL reader over the 56 blocks (hours) | **accepted**, row 4. Verified: vendored, measured, never pointed at the book |
| 3. Re-screen the stored candidates with the 0.62 recognizer | **accepted**, row 5, and verified not done: `K-INST-152` reproduced the 0.621 recognizer and `K-INST-154` built the page screen at that power, but no claim re-screens the 142 stored candidates with it |
| 4. Do not record any 17/18 negative without a per-block shuffle and a length-matched ceiling | **already closed before the audit arrived** — `K-INST-176`, `K-INST-177`, and the ceilings are in the status block above. The audit was written against a commit where they were still in flight |
| 5. Length seven is uncovered and cheap now (29⁷ = 17.2 bn, old price 12.4 h a page) | **rejected as a coverage gap**: the corpus *is* read at seven and eight with the complete mechanism (`K-INST-110`: per window −13.413 to −12.741 at seven, −13.394 to −12.723 at eight, plants whole at both, shuffle excesses +0.112 to −0.034) and at nine (`K-INST-115`). What is missing is the *enumeration* of 29⁷ keys, which is a different object, and the cheaper climb does not buy enumeration — it buys reach per minute. The surviving part is a re-price of the enumeration with a faster screen, which is row 11 |
| 6. Turn the gate into a mechanism: CI step plus a no-negative-without-plant rule | **partly accepted**, row 10. `ci.yml` already gates planted-signal recovery for the front-door gates, but `gate_decode.py` itself is not a CI step, and no rule requires a plant in the same commit as a negative |
| 7. Retention dispersion: layout or generator? | **accepted**, row 9 |
| 8. Beaufort is not a second result; the real sign question is per-position switching | **accepted**, row 6, and it agrees with our own demotion (`K-INST-175`). The frame it adds is new: the book already uses per-page sign conventions on the solved pages, so a sign that flips at an interrupter is a shape to enumerate, not a curiosity |
| 9. Cross-page phase continuity: the middle case (key continues with a repair-shifted phase across some boundaries) | **accepted**, row 3, and it is the highest-value structural item on the list because the per-page search is blind to it by construction |
| 10. Vision doors are where computation has no door | **accepted**, row 12, parked as `handoff/PARKED.md` already frames it |
| 11. Sealed sha256 pre-registration per in-flight run | **accepted**, row 10. Our bar discipline exists (`K-INST-165`) but the criterion for 16–18 was sharpened after two of those runs had started; sealing the rule before opening the result is the fix |
| 12. No new corpus statistics without proving it is not a rerun of a closed one | **accepted as a rule**, and it is already the shape of the daily work: every negative carries its instrument's power |

Queue effect: rows 3, 5, 6 and 7 are new entries from this audit; 4 and 9 are new entries from the two earlier reviews.
The order changed where the audit's own argument holds — the grid and the library move to the top because they are the only
places a positive can appear, and the cross-page continuity run enters above the C9 campaign because it is I1 and the C9
campaign is I2. Item 5 of the audit would have entered at rank 2; it is rejected and replaced by the narrower enumeration
re-price at rank 11, which is where the *actual* gap sits.

### 2026-12-13 — second review, with the retention chi-square recomputed independently

This is the first audit that came with a number rather than a reading, so it was checked before it was accepted: the
chi-square was recomputed from `lane_509_doublets.json` in this tree, not taken from the review.

| audit item | disposition |
|---|---|
| §2 the retention overdispersion is an artifact of testing suppressed counts against the unsuppressed rate | **accepted, verified, fixed.** My recomputation: 301.1 on 55 dof against `pairs/29`; 61.2 on 55 against the pooled suppressed rate, p = 0.264, Poisson dispersion 1.096, 13 zero-doublet blocks against 11.6 expected. `lane_518` now computes both and reports the homogeneity figure as the test; `K-INST-178` supersedes `K-INST-142`; the pre-fix artifact is frozen beside it as `lane_518_retention_pre_nullchoice_fix.*`. The queue item "retention dispersion" is deleted, not re-ranked |
| §2 the same defect was already named at the word level (K-STAT-25) and recurred at the block level | **accepted as the real lesson.** The lint (`analysis/null_choice_lint.py`) is in the tree with a self-test — and with its precision measured: on 898 files it flags four, and on reading all four none is the defect (a docstring, a uniformity test that excludes the diagonal, a matched null, and a test that conditions on the doublet count). Precision zero, recorded in `EXP-535-LINTPRECISION`, so it is used as a prompt and not as a detector |
| §3(a) the retention number cannot distinguish advance-the-key from redraw-the-rune, and the searches bet on advance while the settled map describes redraw | **accepted**, new rank 4. This is the sharpest item in the review: our negatives survive either reading (0.04 nat), but a positive would only appear in the decoder that matches the book |
| §3(b) C9 V-NULL is the most valuable unrun instrument | **accepted**, rank 5 — it was already rank 4 last revision and moves down one place only because the redraw item is sharper |
| §3(c) the book is an anthology; "one mechanism for 56 blocks" is an assumption the solved pages contradict | **accepted**, new rank 7, merged with the vision pass: page-structure doors outrank another stream sweep |
| §3(d) marginal value of another rune-stream sweep is ~0; the open doors are not search doors | **accepted**, and it is the same conclusion our own `K-INST-174`/`K-INST-176` reached from the other side |
| §4 `FINDINGS-FOR-SOLVERS.md` is stale and tells outside solvers not to look | **accepted**, rank 11, verified: it still carries the pre-repair frame while `K-EX-18` is revoked |
| §4 ~21 open lanes without `reopens_if` | **accepted**, rank 15. Hygiene, not soundness — unsound negatives stay at 0 |
| §5 ranking | **accepted with one change**: the fix to lane 518 was done in the same session rather than first in the queue, because it took minutes |

Queue effect: one item deleted (retention dispersion — there is nothing to explain), two added (redraw, per-page
construction), one promoted (the stale solver doc, because a document that tells a solver not to look is a cost paid by
every future reader), and the order otherwise unchanged. Ranks 1–2 stay where they are: both are running and both are the
only places a positive can appear without a new idea.

### 2026-12-13 — third review (agent summary of the three days) — figures checked against the ledger one by one

This one restates numbers rather than recomputing them, so each was looked up. The rule this adds to the intake protocol,
and the reason it is being added now: **a figure with no claim id is unverified by default**, and it is the audit's job to
carry the id, not the reader's job to hunt for it.

| audit claim | disposition |
|---|---|
| retention 0.1965, 88 doubles in 12 985 pairs, repair keeps the plaintext | **correct, already recorded** — `K-STAT-23`, `K-INST-132` |
| "overdispersion in retention: per-block 0.107 to 0.691, chi-square 301.1 on 55 dof (5.47 per dof), so each block has its own fingerprint and every sweep must compare a block with its own null" | **rejected — refuted the same day** (`K-INST-178`): the 301.1 is the test's reference, not the book's. Against the pooled suppressed rate the same counts give 61.2 on 55, p = 0.264, dispersion 1.096. There is no fingerprint to exploit. This is the first regression of a correction inside the same day, which is exactly why the log keeps rejected findings instead of deleting them |
| length table: "6 closed, hit 1.00, 95 s; 8 closed, 178 s; 12 closed, 447 s" | **misattributed.** `K-INST-143` records those as the *plant recovery* times of the ladder — thirty-odd restarts on a fixture — not as closures of the corpus at those lengths. Six and eight are closed by exhaustive enumeration, twelve by the 56-block read (`K-INST-173`) |
| "rotation ambiguity: at length 12 the key comes back up to a cyclic shift, so text recovery is 0.842 for the correct key" | **unverified, and contradicted where it can be checked**: `K-INST-143` records the twelve-rune plant coming back *exactly*, hit 1.00, with no rotation qualification, and every hit in this map is measured as the best cyclic alignment (`hit_of`). No record in the tree reads 0.842 |
| clock block: "1 578 240 minutes of 2011–2015 scanned, best z = +5.17 on drand48, decaying to +0.51 with length, so closed" | **plausible but uncited.** No ledger claim carries 5.17 or 1 578 240; the authored-clock family is recorded under different wording and the per-family coverage is in `K-GEN-01`–`K-GEN-06`. Marked unverified: the conclusion (closed) agrees with the ledger, the number does not appear in it |
| C screen: "179 930 keys/s single-thread, 1 205 876 on twelve threads, 29^6 in eight minutes, 6.7×" | **plausible, uncited.** `analysis/cscreen.py` exists and its own docstring claims two orders over the Python statistic; logs contain 179 904 and 179 968 keys/s. Nothing in the ledger carries the figure, so it stays a log number until a claim pins it |
| "length scaling is linear, not cubic; 20+ needs distributed computing" | **unestablished, and the current instrument says something else.** Measured today on the batched climb at 1024 restarts, a block costs 89 s at sixteen, 95 s at seventeen, 84 s at eighteen — flat in that range because the cost lives in the restart count, not the table. What actually scales is the number of restarts needed for reach (`K-INST-162`: 256 restarts gives hit 0.19 at sixteen where 1024 gives 1.00), so the planning rule is "restarts × length", not an exponent |
| coincidence screening is dead under repair | **correct, already recorded** — `K-INST-140` |
| the `phi == v` trap | **correct, already recorded** — `K-INST-171` |
| matched null should be the baseline | **correct, already the practice** — `K-INST-141`; the motion is recorded in `K-INST-174`/`K-INST-176` |
| "library sweep outranks the generator grid because the grid is only confirmatory" | **accepted as a tie-break, not as a reordering.** It contradicts the previous audit, which put the grid first for the opposite reason. Both are running and the order between them is set by throughput, so the tie-break is: whatever is already running finishes first. Library is at 27 of 56, the grid is paused at 515 of 606 |
| ledger statistics "704 records, 405 claims, 299 experiments" | **stale by the time it was written**: 726 records, 416 claims, 310 experiments, check clean |

Queue effect: no additions, no deletions, no reordering. One item's *reason* changed — the per-block prior is closed rather
than pending — and the intake protocol gained the citation rule above.

### 2026-12-13 — fourth review (outside audit: continuity, public pad, "86 doublet equations") — triaged item by item

This one opens with a claim the other reviews did not make: that the tree contradicts itself about where a page starts
in its key stream. Three of its items were settled by measurement in this turn rather than by reading, and two of them
settled the *opposite* way to the audit.

| audit item | disposition |
|---|---|
| §2 "`PICKUP-HERE.md` still says NOTHING IS RUNNING, killed by a host reboot 2026-09-15, while lanes 417/520/529/534 have live checkpoints" | **correct and fixed this turn.** The banner describes the October state and a December reader stops at it. Replaced with a dated pointer to the live checkpoints and to this file |
| §2 "`lane_417_page16_shard*` stand at next = 594 823 321 of 594 823 321 — finished but never swept into the artifact" | **correct, and the count is exact**: 29⁶ = 594 823 321, so shard 0 covers its universe completely and carries `complete: true`. What is missing is not coverage but a re-read of its top pool with the repair decoder; folded into row 6, which now names that instrument beside C2 |
| §2 "`lane_520_families.json` carries five families where `FAMILIES` promises six — ANSI is missing; and 410 of 606 against 457 in the snapshot" | **correct, and closed this turn.** `_ansi_raw` existed and had never been written: the scan had been launched with an explicit family list. 108 cells added, all null, closest 2.1384 nats below its plant — the widest gap of the six (`K-INST-182`). The grid is at 623 cells. The same intake found that the lane's own 0.99 refuse rule voids six cells (page 48 redraw ×5 at 0.9587, page 22 mt19937 redraw at 0.9898), now recorded instead of averaged in |
| §2 "`lane_529` 18/54, `lane_534` 13/56 and 5/56, 18 not started" | **stale by the time it was written**: library 27/54, seventeen 43/54, sixteen 38/54, eighteen queued |
| §2 "K-INST-142 and K-STAT-20 are diametrically opposed; χ² against the honest binomial reference is 61.2 on 55, so homogeneity is perfect and 301.1 is the deficit" | **already closed before the audit arrived, and the audit's arithmetic agrees with ours** — `K-INST-178` supersedes `K-INST-142` with exactly those numbers (61.2 on 55, p = 0.264, dispersion 1.096). Its by-side claim that `lane_518_retention.py` is absent is wrong: the file is in the tree and now computes both references |
| §2 "`map_ledger.py check` gives 27 problems (24 changed since pinned, 3 missing), CI does not run it" | **the number does not reproduce** — `check` is clean at 735 records, and the only drift of this turn was self-inflicted (this turn's docstring edit to `lane_520_families.py`, re-pinned for `K-INST-149/150/163`). The CI half is accepted: nothing gates the check, so it cannot stay clean by itself (row 17) |
| §3.1 "under continuity the index-0 plants do not describe the page they certify; the fix is one line, `stream[offset:]`, and this is the most underrated rework in the tree" | **accepted with the diagnosis corrected, and measured this turn.** The continuous formulation is not missing: `analysis/CONTINUOUS-FORMULATION-RESULTS.md` already runs one beam pass over all 12 956 runes per family with controls at 0.9985–0.9999 and reports nulls, and it opens by stating the same tension this audit found. What was missing is *continuity × the repair decoder*, since that pass filters skip-by-two. Measured now: the instrument's power is offset-invariant, 12 of 12 plants at offsets 0–28 recovering at ≥ 0.9958 (`K-INST-179`), so the plant objection is a coverage point, not a power point; and offset freedom gains the corpus +0.0141 to +0.1855 where a known-wrong stream gains +0.0556 to +0.1410 (`K-INST-180`). Row 1, and the cost is 20 s per block per family, so the item moved up because its price collapsed, not because its value rose |
| §3.2 "re-screen the two candidate classes first, then touch large areas; the gate belongs in the closing criterion, not in AGENTS" | **accepted**, row 6 unchanged, and the second half is row 17 |
| §3.3 "one coin, no second mode is still not one coin; run a binomial LRT stratified by page length; pages 40/43/35 are short with very low IoC" | **the headline agrees with our own correction** (`K-INST-178`), so there is nothing to reject. The residue is real and cheap: a length-stratified test of the same counts, row 18. The page-level detail (40/43/35 "short and low IoC") carries no id and is unverified, and the pooled p = 0.264 leaves little room for an effect that has to survive stratification |
| §3.4 "word-initial repair prior; the 731-junction measurement has no power against a 2× difference" | **accepted, with the power computed and half of it contradicting the audit.** K-COR-68 records 6 observed against 25.17 expected at the junctions. An *elevated* boundary retention (the direction "an author avoids doubling at word joins") predicts 50.3 and is rejected at z = −6.25; a further *halving* at junctions predicts 12.6 and is only at z = −1.86, so that direction is genuinely open. Row 11, priced as a separate prior at word-initial positions |
| §3.5 "raise the priority envelope to a machine format: per-cell family/construction/instrument/power/reach/cost" | **partly already built** (the coverage matrix of `b3f6e9c`), and the remainder is legibility, not reach: folded into rows 21–22 |
| §3.6.1 "the 86 corpus doublets are 86 equations k_i = k_{i−1}, a free pre-screen that uses the mechanism, run it on the generator families, the periodic residues and the library" | **rejected by measurement** (`K-INST-181`). Against this repository's own encoder, the key runes at a surviving doublet are equal at 0 of 5, 0 of 7, 1 of 54 and 0 of 1 positions at repair probabilities 0.85/0.80/0.00/1.00 — a survivor is a collision whose repair was skipped, and the cursor still advanced one step per written rune. The screen rejects the true stream, so it can only produce false negatives. Its consequence is recorded rather than dropped: no cheap key screen exists at the doublets, which is why row 7 now says the public pad has to be enumerated |
| §3.6.2 "the conditional distribution of key differences given a repeat should have a specific shape — an axis nobody ran" | **rejected as undefined**: the axis does not exist under the encoder. The key index advances by one per written rune, so "the difference at a collision" is the ordinary stream difference at a collision, and conditioning on the collision selects positions rather than values — the same measurement as §3.6.1, with the same answer |
| §3.6.3 "repair is local and deletion shifts the phase globally; 03.jpg has 1 event in 394 and 14.jpg 0, where deletion needs ≥ 13 — test the geometry, not the frequency" | **already closed before the audit arrived** — `K-INST-129` (0–1 repairs per 394 where shuffles need 34–62), `K-INST-130` (the deficit belongs to unsolved blocks only, 0.678 % against 3.10 %, z = −17.3) and `K-INST-136` (deletion is not invertible from ciphertext and key). The geometry the audit asks for is what those three count |
| §3.6.4 "run the 6-rune full repair-Viterbi on the top-25 of `lane_417`" | **accepted**, folded into row 6 |
| §3.7 "`data/kjv.txt` is gitignored while 140+ scripts read it and `fetch_sources.py` does not fetch it, so a fresh clone dies" | **verified this turn and accepted**: fifteen files under `analysis/` and `src/` read `data/kjv.txt`, `fetch_sources.py` does not fetch it, and the `.gitignore` comment beside it explains a *different* file (`self_reliance.txt`). Row 10, minutes |
| §3.7 "`SOLVED-PAGES.json` is a second source of truth beside the corpus page pairing" and "the ledger's 'unverified' mixes 'cannot reproduce' with 'external number'" | **accepted as hygiene**, folded into row 21 |
| §3.8 "if I had one CPU-day: rewrite 518, run the off-site invariant, re-read the 6-rune pool, word-initial, ANSI + library" | **two of the five are done in this turn** (518 was already fixed; ANSI is read), the off-site invariant is row 1 and is measured, the pool re-read is row 6, word-initial is row 11 |
| §4 "reopen the public pad under repair — the 14.5 bn offsets are not closed because they searched key = offset without the repair rule" | **accepted as the correct reason, and demoted to a parked row**: with §3.6.1 void there is no screen at the doublets, so the branch costs 14.5 bn × a repair-aware decode. Row 7 names the cost instead of the hope |
| §4 "build a seed catalogue from the corpus's own 200+ artifacts — dates, names, sha1, PGP — the generator branch's bottleneck is its seed list" | **accepted**, row 8, verified absent |
| §4 "a CI script that prints the four conditions of every open row and fails when one is missing" | **accepted**, folded into rows 17 and 21 |

Queue effect: two items closed (the ANSI family, the phantom citation), one item corrected into two measured claims
(`K-INST-179`, `K-INST-180`), and six rows added (1, 7, 8, 9, 11, 18). The continuity row moved from rank 3 to rank 1
because its price fell from "days, first step a joint run on two blocks" to "2 h for the whole branch" once the slice
turned out to be a loop parameter: the ranking changed with the cost, not with the argument. The rejection worth
remembering is §3.6.1 — it is the second time in two intakes that a proposed instrument died by being checked against a
plant, and the first time it died against the tree's own encoder rather than against the ledger.

### 2026-12-13 — the redraw row closed by measurement, and the 0.62 re-screen row corrected

The two rows this file carried as its oldest I1 gap and as "verified not done" were both decided by measurement, and both
moved out of the queue.

| item | disposition |
|---|---|
| Row 4 of the previous queue: "the redraw reading — a positive would not survive the wrong decoder" | **closed, and the reasoning was wrong in the direction that matters.** Redraw keeps the key aligned, so its decode *is* the zero-repair path, and the advance decoder searches that path rather than excluding it. Measured: 36 redraw plants (240 and 400 runes, redraw at 0.8, 0.5 and 0.0, six streams) recover at 1.0000 with the chosen repair count at zero, scoring −11.5505 to −11.0371 against −12.0930 to −11.3647 for a one-rune shift; the advance control recovers 3 of 3 and finds exactly its planted repairs (13, 8, 3). So a positive would survive. What the fork still costs is authorship, not detection: under redraw about a fifth of the author's repeats are replaced runes, so a redraw page decodes to clean plaintext that differs from the manuscript in 2–3 % of positions — the hit criterion has to stay a near-plant band, and it already does (`K-INST-184`) |
| Row 6 of the previous queue: "re-screen the 142 near-miss, 56 twelve-rune and library outputs with the 0.62 recognizer — verified not done" | **half wrong, and verified this time.** The 56 blocks are already covered: `K-INST-154` screens every unsolved block both as ciphertext and decoded with the stored keys of lengths twelve, fourteen and fifteen, and reads 0.0068 worst-case window passes where genuine plaintext reads 4.4–12.4 %. What genuinely remains is the 142 rows of `lane_507_wordscreen.json`, and they cannot be re-screened at all: the artifact stores length, page and shared run, no key and no decoded text (`K-INST-185`). The row now says "regenerate from lane 489 or drop it" instead of counting as coverage |
| Row 1 of the previous queue: "the generator grid at every offset, ~2 h" | **under-specified by me, corrected.** A page's start offset under continuity is everything consumed before it, and that depends on the number of repairs before it — about 3 % of the preceding runes, so tens to hundreds — not on a 29-rune phase. The cheap sweep I ran measures a *different* hypothesis and came back empty (`K-INST-180`); the continuity test proper is one joint decode of the 12 956-rune body with the cursor tracked, and that is now what row 1 says, with its real cost |
| New row 21: artifacts must carry the object they judged | added, because `K-INST-185` is a case and not a one-off: the instrument has improved once in this campaign (0.408 → 0.621) and any verdict stored without its object is frozen at the old instrument |

Queue effect: one I1 row closed by measurement (redraw), one row demoted to a residual with its impossibility stated
(0.62 re-screen), one row rewritten because its cost model was mine and wrong (continuity). Nothing was added to the
front of the queue: the four lanes ahead of all of this are the ones already running, and the next cheapest real door is
still C9 at rank 4.

### 2026-12-13 — fifth review (outside audit: three competing models, V-NULL, and a diagnostic that disagreed with its own experiment)

This one is mostly a reading of the campaign, and its two verifiable complaints were both right about the tree and both
settled by running something. It also asks for the thing this file has been circling: stop asking which key and ask which
mechanism.

| audit item | disposition |
|---|---|
| §3.1 "`lane_519b_stream.json` reports recovery 1.0000 on four fixtures while `lane_519d_diag.json` reports 0.9917, 0.9292, 0.9792, 0.9708 with mismatched repair positions — the saved diagnostic does not agree with the final JSON" | **correct, and it was a stale artifact rather than an ambiguity, which the audit itself guessed.** Regenerated on the current decoder: recovery 1.0000 on all four, repair sets equal to the planted ones, zero wrong positions, and the found path scoring identically to the true path (−2685.7, −2802.9, −2720.5, −2797.7). The stored numbers and the wrong run at 181–186 belong to the revision before `K-INST-147`/`K-INST-148` (`K-INST-186`). The rule it buys — a decoder change regenerates the artifacts that quote it, in the same commit — is folded into row 16 |
| §1Д "coverage is not complete: five families in the JSON, ANSI absent, drand48 partial" | **half stale, half correct and ours.** ANSI was read before this intake arrived (`K-INST-182`, 108 cells); drand48's 83 of 108 was a real gap that no earlier count had isolated, and it is now read — the grid is complete at 648 cells, 54 × 6 × 2, with drand48's 25 missing cells all null (`K-INST-187`). The audit's related figure, "closest to the plant ≈ 1.99 nats, median ≈ 2.33", matches the grid exactly: 31/java/redraw at 1.9905 |
| §1А "the 301.1 on 55 dof was the wrong null; against the pooled suppressed rate it is 61.2, p = 0.264, dispersion 1.096" | **already superseded before the intake arrived** — `K-INST-178`, same numbers, same conclusion. Its "the effect is local: strong at distance 1, uniform from 2 to 200" is the shape the doublet work measures |
| §1Б "`lane_513` gates the criterion, `lane_514` checks hidden transitions, `lane_519b` moves it to a non-periodic stream" | **accurate description, no action** — and its one caveat about `519d` is the item above, now closed |
| §1В "page-level C2 screen: 0.68 % max, 0.01 % mean on the 56 blocks against 4.4–12.4 % on real text" | **correct** — `K-INST-154` records 0.0068 worst case, and the artifact's summary carries the mean. Its caveat that this is an English detector rather than a universal one is accepted as standing doctrine (`AGENTS.md`, `ARMADA-DOCTRINE.md`) and is the reason row 13 exists |
| §1Г "`lane_520b_familycheck.py` validates six generators against external references, and caught the CPython 2.7 state-array seeding bug" | **correct, and the file is in the tree with two ledger references**. The audit's framing is right: without the external check the CPython defect would have produced thousands of clean negatives about a generator that does not exist |
| §1Д "the −12.0 bar is unusable at 16–18; page 65 at length 18 scores −11.4333 where its best shuffle scores −11.4028" | **already recorded and already retired** — `K-INST-176` and `K-INST-177` carry exactly those numbers, and the per-block searched shuffle is the rule |
| §2 Insight 1 "find the exact operation on the stream, not the exact key" | **accepted as the correct framing, with one correction.** The operation is not unidentified: an advance-with-cursor-tracking encoder reproduces the measured retention, and the competing reading is not a different search space (`K-INST-184`). What remains open is narrower than the audit thinks — V-NULL is the one mechanism never read (row 4) |
| §2 Insight 2 "three competing models — advance, redraw, V-NULL — must be separated" | **two of the three are separated and measured**: advance and redraw were compared by plant, and redraw turned out to be the zero-repair path inside the advance decoder, so no decrypt opportunity is lost to the fork (`K-INST-184`). V-NULL stays open, row 4 |
| §2 Insight 3 "run C9 V-NULL on the corpus before any new seed sweep" | **accepted, and it is row 4** — the same conclusion this file reached in intake 4, from the same evidence (`K-INST-153`). Agreement between two independent readings on the same instrument raises it rather than reordering it |
| §2 Insight 4 "a two-page joint decoder with the phase marginalised may matter more than new key lengths" | **accepted as the cheap first instance of row 1**, which is the joint body decode; the two-page version is now named in that row because it is the affordable way to start |
| §2 Insight 5 "stop assuming one cipher for all 56 blocks" | **already row 11**, and `K-STAT-16` is the measurement behind it |
| §2 Insight 6 "page 66 has no runes, page 67 has 92, no numeric pages in the transcript — part of the book never reaches the rune analyser" | **verified against `lane_527_inventory.json`**: `empty_pages: [66]`, `numeric_pages: []`, `pages_with_non_rune_content: []`. So the transcription carries 73 pages, one of them empty and none of them numeric, and the code pages exist only as images. Already recorded by that lane; the vision pass is row 11 |
| §3.2 "no single current source of knowledge: `LEDGER.json` has 172 records, `HYPOTHESES-RU.md` 215 claims, `LP2-ANALYSIS-SUMMARY-2026.md` and `AGENTS.md` point at old state" | **accepted, partly already fixed.** `PICKUP-HERE.md` was re-pointed at the ledger earlier this session and says the October pair is historical; `AGENTS.md` carries the pointer to this file. New row 24 covers the remaining one: `HYPOTHESES-RU.md` is hand-kept at 12 KB while the generated register is 272 KB, so it drifts silently |
| §3.3 "every record needs `generator_model`, `adjudicator_register`, `power_envelope`, `reopens_if`" | **accepted, new row 23.** Three of the four are already in prose in most records; `reopens_if` is a schema field that 18 open lanes leave empty, which is the same defect stated twice by two intakes now |
| §4 "do not run another anonymous length sweep; do not close families on one negative; do not use an English judge as a universal criterion; do not read the absence of a periodic signature as absence of a long periodic key; do not infer page independence from local statistics" | **accepted as doctrine, all five already in force** — the length ladder was retired at 16–18 (`K-INST-176`), the C2 caveat is row 13, and the independence caveat is why row 1 exists. Its `lane_524` point ("the repair rule can destroy a periodic signature at some lengths") names a file that exists and is not re-measured here, so it stays `unverified` by this file's own rule |
| §5 priorities 1–7 | **agrees with the queue after its first item is done**: 1 is closed above, 2 is our row 4, 3 is `K-INST-184` plus row 4, 4 is row 1's cheap instance, 5 is row 5's residual, 6 is rows 2–3, 7 is row 11 |
| §6 "a finite-state formulation S_i = (i, j, c_{i−1}, m_i), with Lean for the transitions" | **accepted as a description of what already runs**, not as new work: `decode_stream2` is that automaton with `m_i` the repair count and `c_{i−1}` folded into the emission. Its Lean suggestion is noted and not scheduled — the Lean work that changes verdicts here is the identifiability boundary already proved, and formalising three transition rules would produce a theorem about our own decoder |

Queue effect: two rows added (23, 24), one row's cheapest first step named (1), one rule folded into row 16, no reordering.
The intake's ranking and this file's ranking now agree on C9 as the next unread door, which is worth recording because the
previous four intakes each disagreed with the queue about that row.

### 2026-12-13 — row 4 closed: V-NULL read on the book, and the class turned out narrower than the plan said

The last mechanism class this plan had never read was read this turn, and reading it corrected the plan's own description
of it.

| step | what it produced |
|---|---|
| The reader's model, measured before any corpus number | **conditioned, not free.** A null is admissible only where the skipped key rune would have reproduced the previous ciphertext rune, which is the repeat condition. Plants that satisfy it come back at 0.95–1.00 (7 of 8); plants with unconditioned skips come back at 0.04–0.45 with scores 0.6–1.8 nats lower (`K-INST-188`). So four intakes of "the complementary mechanism" described a channel this instrument cannot see, while the dimension it *does* add — runs of several nulls, and backwards steps — is real and was unread |
| Its own power limit | at 240 runes on a rigid plant with no nulls at all, the reader prefers its null branch, returns a wrong-length decode and recovers 0.5774, where the same plant at 120 recovers 1.0000 (`K-INST-189`). Fourth time in this campaign that a power figure turned out to depend on length |
| The corpus read | 648 cells: 54 blocks × 6 families × seeds 0–5 × 2 signs, every cell null, best −6.4037 against a pooled plant bar of −4.84, median gap 2.1338, minimum 1.5650, the reader's own null branch firing in six cells at 3–11 nulls (`K-INST-190`). Recorded **bounded**, not established, because the bar is pooled while the six closest cells are the five shortest blocks |

Queue effect, and it is the largest re-rank this file has done: rows 4–7 were rewritten. The V-NULL row is gone, replaced
by its residual (the per-block plant column, row 5). The seed catalogue moved **up from row 7 to row 4**, and the reason is
what the last two closures exposed rather than a new argument: the generator grid is complete at 648 cells and the V-NULL
read is complete at 648, and both walked seeds 0–5 of six families. Every claim this plan has about the generator branch is
therefore a claim about thirty-six arbitrary seeds. That is a width problem, not a depth problem, and a catalogue built
from the corpus's own artifacts is the cheapest way to widen it.

What is *not* claimed: the corpus is not shown to have no generator key. It is shown that six families read through a
repeat-conditioned skip decoder with multi-null runs and backsteps, at six seeds each, produce nothing, and that the free
skip channel is unreadable by that reader — which leaves the class open in the only way that matters, with a measured
statement of what would close it.

### 2026-12-13 — sixth intake (the same review, plus an addendum that claims four runs) — reproduced where it can be, marked unverified where it cannot

The report body is the fourth intake's text again, so it was triaged there and its items are not re-litigated here. What is
new is the addendum: the auditor says it ran four experiments (A–E) and left artifacts at
`liber-primus/analysis/aud_[A-E]_*.{py,json}`. **Those files do not exist in this tree** (`ls analysis/aud_*` returns
nothing), so by this file's own rule every figure in the addendum starts as `unverified` and only becomes a fact here if it
is reproduced. Two of the four were reproduced this turn, because they are rows of this queue.

| addendum item | disposition |
|---|---|
| A. retention chi-square 61.6 on 55, z = +0.45, plus a power curve (7 %/37 %/76 % at scatter 0.05/0.10/0.15) | **reproduced, and the curve is blinder than it says.** Lane 540 on the book's own 56 block sizes with the 5 % critical value 73.3 at 55 dof: detection 0.0 % at 0.025, **0.8 % at 0.05, 13.3 % at 0.10, 60.1 % at 0.15**, 90.4 % at 0.20 (`K-INST-191`). Its qualitative conclusion is right and now has our numbers: the test cannot exclude cross-page scatter below about 0.10, so `K-STAT-23` is **promoted down to bounded** — one global mean stands, page-invariance does not follow |
| B. continuous vs per-page grid, 896 cells, "minimum gap 1.44 in continuous mode, 2.04 in page mode" | **reproduced at the same cumulative offsets and with a different verdict shape.** Lane 539: cumulative offsets 0, 262, 528, 729, 946 … 12 899 (identical to the addendum's), 4 families, seeds 0-5, both modes, 432 cells, all null — and the continuous mode is **not better**: minimum gap 2.2099 against page mode's 2.1672, medians 2.4981 against 2.5026 (`K-INST-192`). The addendum reads its own numbers as "indistinguishable"; ours say the same thing more strongly, since the page mode wins by 0.04 nats |
| C. 6 640 six-rune candidates decoded by the exact repair Viterbi, zero near miss, gaps 1.97–2.38, best key BGPOEYAE at −13.5557 | **not reproduced here, and reproducible cheaply** — the recipe is in the addendum and the candidate pools are in `lane_417_page16_shard*.json`, which this tree does carry. Left `unverified` deliberately: it is a claim about closure of a key length, and a closure reproduced from someone else's summary is not a closure. Queued as row 6's sibling |
| D. C2 re-screen of 6 720 candidates, zero flags, best p65 at 3 of 9 windows | **not reproduced here**, same reason. Note the addendum's own correction inside it — the threshold must be calibrated per length on the driver's nulls, not taken as the constant 1.786 — matches this tree's screen (`K-INST-154` calibrates at 1 % FPR over 12 001 negatives) |
| E. seed catalogue: 63 authenticated stamps = 8 build-window + 55 PGP timestamps; only one closed cell (8 stamps × ±5000 s × mt19937/drand48 on page 2); 152 open cells | **the material is verified present, the coverage table is not.** `corpus/A-primary-artifacts/SIGNATURE-TIMELINE.json` carries 56 distinct signatures, 139 rows and 55 inter-signature gaps, so the stamps exist in this tree. What does not exist here is the coverage cross-tab. This is now row 4's job, and the addendum's two principles are adopted into it: a numeric seed (3301, 1033, YYYYMMDD) is a **prior**, not a corpus-evidenced seed, and each cell must record which reading it assumes (page-restart versus continuous) instead of mixing them |
| Its §4 "public pad must be reopened under repair", §4 "seed catalogue is the branch's bottleneck" | **both already in the queue and both re-ranked by measurement**: the public pad is row 7 and parked because no screen exists (`K-INST-181`), and the seed catalogue is row 4, moved there two commits ago for the same reason the addendum gives |

Queue effect: row 1 rewritten into its residual (the joint body decode, where continuity is forbidden inside the search
rather than by choosing an offset), because both affordable forms of it are now measured empty. Two status rows added. One
ledger claim demoted. No new rows: the addendum's items are either reproduced, adopted into an existing row, or queued with
its recipe and left unverified until this tree runs them.

### 2026-12-13 — row 4 executed: a seed list the corpus actually wrote, and the six-rune space re-read exactly

| step | what it produced |
|---|---|
| The catalogue | built from `corpus/A-primary-artifacts/SIGNATURE-TIMELINE.json`: **89 corpus-evidenced seeds** — 55 distinct PGP signature-creation timestamps in unix seconds and 34 file sha256 prefixes behind those packets — plus the 3 priors the branch has been using by habit, each labelled `prior` rather than mixed in. Every entry carries its provenance and whether it assumes a page restart or a continuous stream, so a later scan cannot quietly conflate the two (`K-INST-193`) |
| The first read | 55 timestamps × 6 families × 2 variants × 6 blocks = **3960 cells, zero hits**, closest 19/py27/raw at 2.1892 nats below its plant — the same distance arbitrary seeds 0-5 produced (`K-INST-196`). Bounded: 6 of 54 blocks, 55 of 89 seeds. Finishing it is a day of ordinary compute, not a research question, so the row now says scheduling instead of thinking |
| The addendum's item C, reproduced | page 16's own pool re-read with the key *repeated*, so the key is periodic and the mechanism is the exact repair decoder — the combination `K-EX-41`'s climb never tested. Gate: the artifact's own winner key recovers a repair plant at **1.0000 with all 8 planted repairs found**. Best of the pool's top 300 is the pool's own winner `[5, 4, 11, 0, 18, 26]` at −13.5474 against a plant of −11.3602, **gap 2.1872 nats** (`K-INST-194`). So the six-rune closure was not an artefact of climbing a distorted landscape: with the mechanism exact the space reads further from plaintext, not closer |
| A defect, with its recipe | `lane_417` stores each candidate as `[index, score]` and no key, so the pool could not be re-read by a better instrument until the index convention was recovered — big-endian, confirmed because the artifact's own winner key maps to index 105 653 696 and lands in the stored pool where the little-endian reading does not (`K-INST-195`). Third instance of the class, so row 21 now carries three witnesses |
| One process failure, fixed at the root | the first run of the catalogue read was killed mid-write and left its own checkpoint unparseable, because the lane wrote the whole file after every cell *and* kept the catalogue in the same file it was rewriting. Both are now fixed structurally: catalogue and results are separate files, and writes go through a sibling-then-rename, so a killed writer cannot truncate a checkpoint. The lesson was already in this campaign's notes; it took a self-inflicted break to apply it here |

Queue effect: row 4 rewritten from "build the catalogue" to "spend it", and it stays at rank 4 because it is now bounded
work with a known price rather than an open design question. Row 21 gained its third witness. Nothing outranks the rows
above it: two corpus reads finished this session (sixteen and seventeen, 56/56 blocks each), the library door is at 31
pages, and the joint-cursor continuity decode is the only open row that needs building rather than running.

### 2026-12-13 — the joint cursor is built and void, the catalogue is spent, and two lanes counted the wrong thing

| step | what it produced |
|---|---|
| Joint cursor over the body | lane 543 runs `decode_stream2` once over the concatenated 12 899-rune body with one family stream, so a page boundary is just another position and a restart at it is not allowed rather than merely not chosen. The gate is what fails: a plant with **371 planted repairs decodes to 0.3386 with only 116 found**, where the same instrument is exact at 120–400 runes (`K-INST-198`). So continuity's last open form has **no power yet** — and the row changes character: it is now "fix the decoder", not "run the search" |
| Where that leaves row 1 | the three cheapest routes are named in the record so nobody re-derives them: a windowed decode that carries the found repair count across page joins and re-checks each join; a beam over (position, repairs) with a reserved backtrack budget; or the vendored C9 reader's backstep beam, which already carries a cursor through a whole page. All three are cheaper than the failed monolith and none needs new evidence |
| The catalogue, fully spent | 89 corpus-evidenced seeds × 6 families × 2 variants × 6 blocks = **6408 cells, zero hits**, closest 19/py27/raw at 2.1892 nats below its plant — the *same* cell as when only the 55 timestamps were spent, so the 34 hash-prefix seeds (2448 cells) moved nothing (`K-INST-199`). Row 4 therefore moves off the top: the hypothesis it was built to test, "the branch failed because the seeds were arbitrary", is now answered in the negative at this width |
| Row 4 replaced by | per-position sign switching (`K-INST-175`): 14.jpg reads with `c = p − v(key)`, so a sign that flips at an interrupter is a shape the book already uses and no search here has ever enumerated it. Everything above it has just returned a null at a known distance, so this is the cheapest untested *shape* left |
| Two lanes that printed the wrong count | the joint gate printed "body 12899, recovery 1.0000" while gating a 1 096-rune plant (this map's cleartext source is only that long and was silently truncated), and the catalogue run announced "89 seeds" then finished in seconds because its seed list filtered on one seed kind and skipped 34 (`K-INST-197`). Both were caught by checking a number against what it claimed — a gate taking 154 s where 1 s was expected, and a run announcing thousands of cells and returning at once. The rule they buy is now explicit: a lane asserts its plant length, its seed count and its cell count, and fails loudly when they disagree |

Queue effect: row 1 rewritten as a decoder job with three named routes; row 4 exchanged with row 12, so sign switching rises
to 4 and the catalogue's remaining 48 blocks drop to 12 with its demotion justified by measurement rather than taste. Two
status rows added. Nothing was added to the front: the two corpus reads and the library door are still running, and the
only open row that needs building is now the decoder above.

### 2026-12-13 — the joint cursor is built and void, the catalogue is spent, and two lanes counted the wrong thing

| step | what it produced |
|---|---|
| Joint cursor over the body | lane 543 runs `decode_stream2` once over the concatenated 12 899-rune body with one family stream, so a page boundary is just another position and a restart at it is not allowed rather than merely not chosen. The gate is what fails: a plant with **371 planted repairs decodes to 0.3386 with only 116 found**, where the same instrument is exact at 120–400 runes (`K-INST-198`). So continuity's last open form has **no power yet** — and the row changes character: it is now "fix the decoder", not "run the search" |
| Where that leaves row 1 | the three cheapest routes are named in the record so nobody re-derives them: a windowed decode that carries the found repair count across page joins and re-checks each join; a beam over (position, repairs) with a reserved backtrack budget; or the vendored C9 reader's backstep beam, which already carries a cursor through a whole page. All three are cheaper than the failed monolith and none needs new evidence |
| The catalogue, fully spent | 89 corpus-evidenced seeds × 6 families × 2 variants × 6 blocks = **6408 cells, zero hits**, closest 19/py27/raw at 2.1892 nats below its plant — the *same* cell as when only the 55 timestamps were spent, so the 34 hash-prefix seeds (2448 cells) moved nothing (`K-INST-199`). Row 4 therefore moves off the top: the hypothesis it was built to test, "the branch failed because the seeds were arbitrary", is now answered in the negative at this width |
| Row 4 replaced by | per-position sign switching (`K-INST-175`): 14.jpg reads with `c = p − v(key)`, so a sign that flips at an interrupter is a shape the book already uses and no search here has ever enumerated it. Everything above it has just returned a null at a known distance, so this is the cheapest untested *shape* left |
| Two lanes that printed the wrong count | the joint gate printed "body 12899, recovery 1.0000" while gating a 1 096-rune plant (this map's cleartext source is only that long and was silently truncated), and the catalogue run announced "89 seeds" then finished in seconds because its seed list filtered on one seed kind and skipped 34 (`K-INST-197`). Both were caught by checking a number against what it claimed — a gate taking 154 s where 1 s was expected, and a run announcing thousands of cells and returning at once. The rule they buy is now explicit: a lane asserts its plant length, its seed count and its cell count, and fails loudly when they disagree |

Queue effect: row 1 rewritten as a decoder job with three named routes; row 4 exchanged with row 12, so sign switching rises
to 4 and the catalogue's remaining 48 blocks drop to 12 with its demotion justified by measurement rather than taste. Two
status rows added. Nothing was added to the front: the two corpus reads and the library door are still running, and the
only open row that needs building is now the decoder above.

### 2026-12-13 — intake 7 (the same review plus an archaeology of the six-rune closure), and a decoder bug that decided a verdict

The report body and addendum I repeat intake 6 and are triaged there. What is new is **addendum II**, an archaeology of how
six-rune keys were closed, and it arrives at the opposite conclusion to its own opening hypothesis: rather than proving
that the climb closed a distorted landscape, it measures that climb recovers 40 of 40 plants with the true key at repair
probabilities 0/0.5/0.83/1.0, because a six-rune repair shifts the phase by exactly one rune and the screen maximises over
phases inside each window.

| item | disposition |
|---|---|
| Addendum II: "climb's six-rune closure is valid — 40/40 plants found, envelope 21 of 22 cells, the only failure at key length 10 where the repo already stopped using climb" | **accepted as independent support, unverified as figures.** `analysis/aud_*` still does not exist in this tree, so the numbers stay `unverified`; but the conclusion agrees with our own `K-INST-194`, reached the other way round — page 16's pool re-read with the key repeated under the exact repair decoder puts the best candidate 2.1872 nats below its plant. Two instruments, one verdict, and the closure now rests on both. The L=10 boundary is consistent with `K-EX-40`, which moved lengths above nine to the exact DP |
| Its process note: "I nearly published a provenance claim that −16.532 was page 16, checked the chronicle, found it was page 67, deleted the block before it went out" | **recorded as the same class this map logged twice today**: `K-INST-185` (a verdict stored without its object) and `K-INST-195` (candidate indices without runes). An audit of a closure is the only source of new findings *and* of new false findings, and the check that saves it is the same one: read the primary record before writing the citation |
| Addendum I (A–E), the earlier duplicate | already triaged as intake 6: A and B reproduced here (`K-INST-191`, `K-INST-192`), C reproduced at one block (`K-INST-194`), D and E left unverified with their recipes |

And then the turn's own finding, which belongs beside the intake because the intake's item C is what led to it: **the exact
stream decoder was exact only for inputs shorter than about 2 833 runes.** Its backtrace packed the repair count into eight
bits, so any decode whose window passed 255 repairs returned a corrupted path silently — no error, no diagnostic, just
gibberish that reads as an ambiguous objective (`K-INST-200`). Widened to 24 bits, all four 240-rune fixtures reproduce
byte-identically, so no per-block negative in this map moves: the largest block is 277 runes.

The consequence is that this session's own `K-INST-198` — "the joint cursor has no power at body length" — was an artefact of
that bug, and it is **superseded** by `K-INST-201`: after the fix the same 12 899-rune plant recovers at 1.0000 with all 371
repairs found in 126 s. Row 1 therefore changes a second time in two turns, from "blocked on the decoder" back to "a pass
that costs about two hours", and the ledger keeps the wrong verdict on purpose, because "a long decode that returns
gibberish looks exactly like an ambiguous objective" is the reusable lesson.

### 2026-12-13 — intake 8 (addendum III: "the branch's hygiene, 27 problems closed, R28-L3 filed")

The body repeats intakes 4-7 and is triaged there. What is new is an addendum that reports two pieces of work done
*elsewhere*: that `map_ledger.py check` stood at 27 problems (24 "changed since pinned", 3 "missing") and is now zero,
and that R28-L3's missing row was filed.

| item | disposition |
|---|---|
| "`map_ledger.py check` gives 27 problems right now: 24 changed-since-pinned plus 3 missing" | **does not reproduce in this tree**: the check is clean at 770 records. What reproduces is the *class*, and it is worse than a count: twelve of the 517 pinned sources resolve through a glob or point at a wrong root, so a fresh clone or a re-run manufactures exactly the drift the check then calls a changed proof. The rule this map already wrote down from `K-INST-186` — a live artifact is pinned to a frozen snapshot, and a decoder change regenerates every artifact that quotes it in the same commit — is the fix; `lane_543_gate_snapshot.json` is the third such snapshot and exists for this reason |
| "R28-L3 has a `RESULTS.md` and no ledger row" | **correct, and it was this map's omission.** Filed this turn from committed artifacts only, no new run: `EXP-544-R28L3-VERDICT`, pass — best pmax 6.3148 against frozen bars 7.3835/7.6342, hash gate 1500/1500 bit-exact against python 2.7, dictionary 1 201 672, zero oracle flags (`K-EX-48`). Note the addendum's own identifier is `EXP-538-R28L3-VERDICT`; this tree's sequence is at 544 and `EXP-538-*` is the V-NULL plant, so the two numbers cannot both name the same record — a fourth witness for row 21 |
| "CI runs `validate`, `pytest`, `benchmark` but not the mechanism decoders or the ledger check, and `MAP-STATE.md` is generated yet never rebuilt in CI" | already row 16, unchanged. It is the same defect as the twelve glob pins: the evidence exists, the gate over it does not |
| §3.3 "still not one coin" | no new measurement, and the two that exist stand: `K-INST-178` (pooled χ² 61.2/55, p = 0.264) and `K-INST-191` (power 0.8 % / 13.3 % / 60.1 % at scatter 0.05 / 0.10 / 0.15 — the claim is bounded, not refuted) |

Re-ranking: the top four do not move, because the addendum's two real items are hygiene rows 16 and 21 and neither
buys a read. Row 21 rises ahead of row 8, though, on a fourth witness — an artifact that cites the record it should
carry by a numbering that belongs to a different tree.

The queue has since moved on measurement, not on this intake: **row 1's first cell landed** — mt19937/0 scores
−13.8413 per window with 118 repairs found, 2.7786 nats below the 12 899-rune plant's bar — and **row 2's length 17
is complete at 56/56** while length 18 stands at 34/54; row 3's library sweep is at 37/54.

### 2026-12-13 — the deficit the whole mechanism branch explains appears on two pages no mechanism could have touched

This one was not asked for by an intake. It came out of a question the eighth intake's own framing made askable: if the
mechanism split is the project's main unknown, is there any page where the mechanism cannot have operated and the deficit
can still be measured? There are exactly two - pages 03 and 14, additive under periodic keys, reproducing rune for rune
(209/209 and 134/134), so any repair, redraw or skip would have broken the reconstruction.

| measurement | page 03 | page 14 | body |
|---|---|---|---|
| own plaintext doubles | 10 / 209 = 4.78 % | 5 / 134 = 3.73 % | unknown |
| ciphertext doubles | 3 / 209 = 1.44 % | 1 / 134 = 0.75 % | 82 / 11 744 = 0.70 % |
| retention against 1/29 | 0.416 | **0.216** | **0.202** |

Page 14's retention is the body's 0.1965 to two figures, on a page where no filter ran. Pooled control 4/343, exact
one-sided comparison with the body **p = 0.311**. The arithmetic is one line and had never been written down: a doublet
in an additive ciphertext happens exactly when the plaintext's adjacent difference equals minus the keystream's, so the
rate is a *product of two difference distributions* and equals 1/29 only if the plaintext's is uniform - which
transliterated prose with TH/NG/EO collapsed and no spaces in the stream is not. The map has compared the corpus to 1/29
for three days, which is the same defect `K-INST-142` and `K-INST-178` each caught once at other statistics.

Two consequences, filed as claims rather than left in prose:

- `K-INST-202` (established, bounded at n = 4 control events): the deficit is **not** a fingerprint of a filter, so no
  unread family should be ranked by how well it explains the deficit.
- `K-INST-203` (bounded): an iid keystream still predicts 3.44-3.49 % and is excluded by the ciphertext's own doublet
  count with no key at all - *given* no filter. That is a prior on keystream *shape* which costs one multiplication.

And the audit that keeps this from being read as "three days void": `K-INST-204` prices the decoder's repair allowance at
0.0000-0.1317 nats on eight blocks (median 0.0252) against null gaps of two nats and up, so **every existing negative
survives with the parameter switched off**, while a plant built with repairs cannot be read without it (0.3500 -> 1.0000).
The searches were shaped by the assumption; they were not inflated by it. Row A on the queue is that pairing.

### 2026-12-13 — intake 9 (the same review plus addendum IV: the unadjudicated flag)

Body and addenda I-III repeat intakes 4-8 and are triaged there. Addendum IV is new, and it is the one item AGENTS §8
calls "the only explicitly named unclosed task with a ready answer".

| item | disposition |
|---|---|
| Addendum IV: "flag 35563892 is a NOISE-CROSSER; the two files conflict because `G_NHITS` is zeroed per lane and never restored, so S1's hit is relabelled S2" | **verdict reproduced, diagnosis corrected.** The flag is a noise crosser and now for two relations at once: 7.6707232992600876 against the pair bar 7.3835202943286884, and the same double against the exact bar 7.6341931878728095, with `hitfn20` clause 1 measuring 4.9638 and missing by 2.42 (`K-EX-49`, `EXP-547-S2-FLAG-ADJUDICATED`). But the cross-paste story is falsified by the file itself: `HIT-CANDIDATE.json` carries **S2's own bar and S2's own lane field**, and seed 35 563 892 sits inside worker 0's already-swept band (cursor 319 436 286), so S2 really did score that seed. What actually disagrees is narrower and worth keeping: `flagged_survivors` is a **hard-coded empty list** in the STATUS writer (`grind27.c:805`) and has never reported anything; `n_claim_bar_hits` prints the process-global `G_NHITS` (`:818`), which `run_lane()` zeroes at lane start (`:919`) and `load_lane_state()` does not restore, while the hits file survives a resume. A resumed lane therefore writes exactly the pair of files on disk - hit present, counter zero - and that is an interruption signature, not a cross-paste |
| Its engine fix: one line, deliberately not applied "because the engine is pinned by sha256" | **accepted as a decision, not as work.** `grind27.c` is pinned evidence for every round-27 row, so the fix (clear or re-label the hits file at lane start, or persist the counter into STATUS) belongs to the owner, with the line numbers recorded so it cannot be rediscovered expensively a fourth time |
| Its hygiene note: a rebuilt panel I2 left `out_build.json` with a new `mabinogion.txt` hash, because the file had been concatenated from two armada18 volumes while upstream used another | **does not reproduce here** - `map_ledger.py check` is clean, so every pin in this tree matches its artifact. The class is rows 16 and 21, and the specific lesson is already there: a rebuild that changes a pinned input is a change to the evidence, and reverting the *file* is not enough if the *record* keeps the new hash |

No queue row is added for the flag itself because it is now closed. The engine fix joins the queue as row 25, since it is
the one item an outside reader can trip over repeatedly and it costs a line.

### 2026-12-13 — the primer dimension of autokey, closed with measured power

Autokey looked closed and was not: `K-COR-51` rules it out at every fixed lag 1-30 and `K-INST-123` at lags 1-2 in both
signs, but in all of those reads the key stream is *implied* — zeros, or plaintext from a fixed earlier position — and a
classic autokey is keyed by an unknown short primer. The ledger had no record for the word `primer` at all, and this is
the one family whose structure `K-INST-203` predicts rather than merely permits: an autokey's adjacent differences are the
plaintext's differences, so its doublet rate is `sum_v q(v) q(-v)` and not 1/29 — the same arithmetic that put pages 03
and 14 at 1.44 % and 0.75 % with no filter anywhere.

| arm | plant vs random separation | verdict |
|---|---|---|
| primer length 1, additive | +0.0185 | no power, not a null |
| primer length 2, additive | +0.0420 | no power, not a null |
| **primer length 3, additive** | **+2.4596** | **powered: 54 blocks, 0 hits, closest gap 2.1800** |
| subtractive, lengths 1-3 | +0.0426…+0.1006 | no power, not a null |

The flat arms are not an accident of the search but a property of the family: with an unknown primer, a wrong guess only
corrupts the positions congruent to the error modulo the primer length, so `(L-1)/L` of the text survives and the score
landscape is flat by construction. Only at L = 3 does enough of the text break for the maximisation to see anything.

Median corpus score in the powered arm: **−13.6549** against the random arm's **−13.6786** — the book sits on the noise
level, 2.18 nats under a bar that a real autokey plant clears with its true primer recovered. `K-INST-208` records it,
bounded by: primers above three unread, subtractive unread, window = first 240 runes of each block.

Worth writing down about the *instrument*: the first version of this lane searched 4 096 of the 24 389 primers because it
used the chunk size as the total, and it returned the wrong primer on its own plant. The pre-registered gate caught it
before a single corpus cell was written — which is the entire argument for gating a lane on its own plant rather than
trusting a null from it.

### 2026-12-13 — intake 10 (the same review plus addendum V: java and ANSI)

Body and addenda I-IV repeat intakes 4-9 and are triaged there. Addendum V's finding is a **coverage hole that this tree
had already closed before the intake arrived**, and its recommendation is the part worth taking.

| item | disposition |
|---|---|
| "`lane_520_families.py` declares six families and its 515-cell grid contains five: ANSI is zero cells and java is missing from run B" | **stale for this tree**: ANSI was added at `K-INST-182` (108 cells, closest 2.1384) and the grid closed at 648 = 6 families x 2 variants x 54 pages, after `K-INST-187` filled drand48's 25 missing cells. Its own protocol is a *different axis*, not a duplicate: 448 cells over 56 blocks x 2 families x 2 variants x 2 modes x 37 seeds, which is wider in seeds and narrower in families than ours. Not adopted - a family-level null here already rests on 108 cells with page-derived seeds, and the seed axis was itself spent at 6 408 cells in `K-INST-193/196/199` - but recorded as available if java or ANSI ever need a wider seed sweep |
| Its two family checks (java against the documented `Random(0).nextInt(100) = 60`, ANSI against seed 1 -> 1103527590 mod 29) | **already the map's own rule, and already satisfied**: `analysis/lane_520b_familycheck.json` lists all six families as verified against external authorities, java and ANSI among them. Two intakes have now proposed that check; it exists |
| "six closures scattered across six records is how a family gets re-swept - put them in one table" | **accepted and built**: `docs/GENERATOR-COVERAGE.md`, generated from the live grid by `analysis/lane_549_coverage_table.py`, 648 cells over 12 family-variant pairs with per-row cell counts, distinct seeds, gap min/median, weakest plant, owning claim and the bound each row does not cover (`K-INST-211`). Generated rather than written because the hand-kept version of this information is exactly what went stale twice this fortnight |
| "free work left: the coverage table, then `map_ledger frontier`'s 26 claims without evidence" | **the count reproduces exactly: 26.** Nothing added as a claim, but the list is worth naming precisely: 14 of the 26 are `K-OPEN-*` questions, where having no evidence pin is correct, and the remaining twelve (`K-COR-04`, `K-EX-03`, `K-EX-05`, `K-EX-06`, `K-EX-08`, `K-GEN-02`, `K-GEN-08`) are exclusions and generator rows that should carry the artifact they were decided on. Queue row 26 |

And the table immediately earned its keep by correcting one of this map's own claims: the grid's seeds are page-derived,
101 distinct over 108 glibc cells with seed 1 never appearing, so `K-INST-206`'s "the grid is 594 distinct cells" was
wrong about the grid - the glibc collapse is real but reaches only lanes that enumerate small integers explicitly
(`K-INST-212`, superseding it). A generated table catching a hand-written claim in the same turn is the argument for
generating it.

### 2026-12-13 — intake 11 (two artifacts: a generator coverage table and an archaeology of the 26 evidence-less claims)

Unlike the previous seven, this intake arrives as work products rather than as a review: a coverage table across three
grids, and a per-claim archaeology of the frontier. Both were checked against this tree instead of being accepted.

| item | disposition |
|---|---|
| `ARCHEOLOGY` §1: "K-EXT-03 is unverified only because `canon_256.bin` is absent - the file is in the tree, all 32 variants reduce to one mod-29 stream, and `_decpref` differs in 6 of 256 bytes" | **verified here, and the claim is promoted.** `analysis/pp49_51/canon_256.bin` is 256 B with sha256 `4c8dc855…`, all **32 of 32** variants reduce to exactly its mod-29 stream, and `canon_256_decpref.bin` differs in **6 bytes** with a different stream. So a claim sat `unverified` against its own repository for a fortnight. Promoted to `bounded` with the artifact attached (`EXP-558-INTAKE11-VERIFY`) |
| `ARCHEOLOGY` §1: "K-EXT-04 is unverified only because the hints list is absent" | **verified here, promoted.** `corpus/H-branch-recovery/recovered/claude_master-roadmap-libra-qk527u/sources/community/krisyotam_HINTS-NEVER-USED.md`, 228 lines, carries every item the claim enumerates - telnet 3, wisdom 2, trailing-space 2, the onion `p7amjopgric7dfdi` 2, primes 4. One figure does not reproduce: the intake reports **18** mentions of the 2012 P.S. number and the file has **4** occurrences of 2012 |
| `ARCHEOLOGY` §1: "K-EX-08 and K-EXT-06 stay open but gain partial evidence" | **accepted for K-EX-08, not for K-EXT-06.** `lane_520b_familycheck.json` is already the map's external-authority check and is now attached to K-EX-08; the intake's own 2³² sweep claim has no artifact here either, so the coverage half stays unverified exactly as it says. K-EXT-06's "channel is cryptographically checkable" is a proposal, not a measurement, and gets no evidence |
| `COVERAGE-GENERATORS`: a per-family table across three grids (lane_520, "run B", "aud_I") with each grid's closest cell and plant | **structure taken, third column not reproducible.** The artifacts it cites - `aud_K_coverage_table.json`, `aud_B_continuous.json`, `aud_I_gen_gap.json` - do not exist in this tree, which is the same `analysis/aud_*` absence five intakes have now been unable to supply. So the run-B and aud_I columns are unverified here, while its lane_520 column agrees with this map's generated table (`docs/GENERATOR-COVERAGE.md`, 648 cells): java 1.9905 redraw p31, mt19937 2.006, glibc 2.061, py27 2.006, drand48 2.039. What was missing from our table and is worth adding is the *multi-instrument* view - the same family read by different grids at different seeds - so row 28 records it as a build, not as a fact |

Nothing in this intake moves the queue's top: rows A and B are premise-level and untouched by it. What it does is close
two of row 26's twelve with artifacts that were underfoot, which is the argument for doing that row at all rather than
declaring the twelve acceptable.

### 2026-12-13 — the click family, and the first verdict this map reached by arithmetic before measuring

`k_i = (a*i + b) mod 29` is a period-29 key whose period is the alphabet itself: not a keyword (periods 1-18 are closed), not
a PRNG, not a text, and never recorded here - `progressive` and `period 29` both returned zero hits. All 841 streams over
both signs and both interrupter conventions give 54 blocks, zero hits, closest gaps 2.3096 raw and 2.3409 F-stripped against
a progression plant at -11.2178 (`K-INST-219`).

What makes it worth its own paragraph is the order of events. For a progression the keystream's adjacent-difference
distribution is one value, so the doublet identity of lanes 544/545 gives every step's predicted corpus rate in advance:
the 29 steps run from 1.584 % to 5.4 % and the body sits at 0.698 %, below all of them. The family was excluded by
arithmetic before a decode was run, and the decode agreed. That is the first time in this map a null has been predicted
rather than discovered, and it is what `K-INST-203` was filed to enable.

Filed with it: the first version of the lane used the maximum screen score *over the corpus* as its bar, which made page 72
a hit at 0.0294 by construction. A cell cannot be close to a bar made of the cells. The plant replaced it, the hit vanished,
and this is the third self-referential reference value this fortnight - after the doublet null of `K-INST-142` and the
mechanism bar of row A. It is now the first thing to check when a lane reports success.

| Continuity for generator streams | **measurable one boundary at a time, and now being measured** (`lane_591`). K-STAT-19 says the stream runs continuously across the body, so every block's slice should start where the stream has arrived, not at index 0, and the whole-body version is out of reach: the repair-aware climb does not separate its own plant at 12 441 runes from period 4 upward (`K-INST-244`, 0.11 nats where period 2 gives 2.83). At one boundary it is in reach, and the instrument is calibrated: a 501-rune pair built continuously reads -11.6713 with the index carried and -12.6669 with both halves restarted at 0, so carrying the index is worth **1.00 nat** when continuity is real and -0.08 nats when it is not (best of 6 families x seeds 0 x 2 signs x 53 pairs). A corpus gain near 1.0 would be a hit; it is **-0.0750** over seeds 0-24 (best of 300 cells, mt19937/6/-1), and the best carried read sits 2.196 nats short of the plant (`K-INST-245`) |

### 2026-12-13 — the sealed tier-1 plaintext is a real book, and that is the whole result

The user named the source of the `lane_592` read: H. G. Wells, *The Time Machine*, chapter I. The book was fetched
(Gutenberg #35, sha256 `ea5bf4eb`) and transliterated with the repo's own greedy rules, and the naming holds up under
measurement — **1 666 of 1 810 decode runes (92.0 %) are identical to the book in 153 blocks, the longest 68 runes**
(`K-INST-250`). A wrong key gives 1/29 agreement, so a 68-rune exact run settles it: the first foreign ciphertext this
project has ever read has been identified against a public source, and the recovered key stream is confirmed in substance
by something other than a quadgram.

The tempting consequence — hash the book, take the tier — is closed, and closed by measurement rather than by argument:
**no 1 889-rune or 1 810-rune window of the 133 699 transliterated runes reproduces the committed plaintext hash or any of
its 19 real block hashes**, at whole-text, 100-rune block or 89-rune tail level, against all three tiers' slot sets, with
the interrupters kept or stripped (`K-INST-251`). The checker's own docstring says why: the plaintexts are "plaintext you
cannot find". So the 92 % is a ceiling of resemblance, not a step on the way — the commitment counts every rune.

Filed open with it (`K-INST-252`): the missing 8 % is a mechanism gap, not a key gap, and the evidence is that the first
properly gated instrument in this map says so. The exact-fit DP (a monotone alignment of ciphertext onto book under a
period-8 key with key-skips) recovers **800 of 800 planted runes and exactly 21 of 21 planted skips** — and then explains
only 15-17 % of the real tier, because the decode sits progressively *behind* the book: drift 0 at the start, +87 runes by
rune 800, +234 by the end. The printed F runes are not the plaintext's own F letters (1 of 79 lands on one; chance 1.9),
so the interrupter reading survives unchanged. Two readings remain and the book cannot separate them: the plaintext carries
the benchmark's own edits, or the construction moves the plaintext cursor in a way the repair model does not express.

| C20 tiers 2-3 | **not attempted, and now for a measured reason.** Tier 1's plaintext is a public book with unknown private edits, so the tier cannot be crossed by recognition, only by exact recovery — and exact recovery of the 92 %-readable tier 1 is the open item `K-INST-252` measures. Attacking tiers 2 and 3 before that mechanism gap is closed would produce three readable texts and three misses |

### 2026-12-13 — all three tiers under one instrument, and two variants closed

The sealed book has three tiers and this map had only ever run the first. All three now ran under one instrument, one
budget and one prior (`lane_618`, lengths 2–10, 1 024 restarts, power arm off so the numbers compare):

| tier | printed | interrupters | doublets | best cell | blocks |
|---|---|---|---|---|---|
| 1 | 1 889 | 79 | 22 (1.22 %) | **−11.5835 at length 8** | 0/19 |
| 2 | 1 897 | 49 | 11 (0.60 %) | −13.5799 at length 9 | 0/19 |
| 3 | 1 555 | 65 | 7 (0.47 %) | −13.5870 at length 9 | 0/19 |

Two nats per window separate tier 1 from the other two, and the benchmark's own tier list says why: tier 1 is the one built
from a published family (periodic-keyword Vigenère through their doublet filter), tiers 2–3 are not. An instrument that
lights up on one of three identically shaped files and nowhere else has to explain itself, and the explanation is the
construction, not luck (`K-INST-254`). What it also means is that our readable tier-1 text is not a general "C20 is weak"
result: it is exactly the family they warned us about, and the other two carry no key we can reach by climbing.

Two variants died this turn, both worth the record:

**The strict filter** (`K-INST-255`, `EXP-595`). If the doublet filter were deterministic — advance the key while the
candidate output would repeat the previous output — then decryption would have no free choices: the ciphertext itself says
where every skip happened, and the plaintext follows. It decodes at −6.95 `score_norm`, noise against a −4.0 English, at
all eight rotations and both signs, and it is self-inconsistent at the corpus's own doublets: a deterministic rule would
have to fire at every doublet, and it fires at a minority. The filter is random with a secret probability, which is why no
path-fitting can recover the plaintext exactly.

**The book as an oracle** (`K-INST-256`). Using Wells to choose the path looked like the strongest instrument available,
and it was a trap: "ciphertext − book is one of the eight key runes" is true by chance at 28 % of positions, so a cursor-free
alignment reaches 84.6 % explained on the real passage against 18–27 % on nulls — and only **3 of its 36 long runs follow
the key's cyclic order**. An explained fraction is evidence of a plaintext only if the cycle is followed inside the runs.
This is the fifth self-referential reference value in this map, and the first where the null was measured and the number
still misled.

### 2026-12-13 — partial credit on the sealed book: fifteen of nineteen blocks

The sealed C20 tier 1 is now **partially crossed**. A reading of 1 882 runes reproduces **15 of the 19 committed 100-rune
block hashes** (blocks 0, 1, 3, 5, 6, 7, 8, 10–17). The whole-plaintext hash still misses, so this is the checker's exit 2,
not a crossing — but it is the first credit this project has taken against an external benchmark, and by their own rules
partial blocks are credited.

What unlocked it was not compute. The tier had been read as 1 810 runes with all 79 printed F runes stripped as interrupters.
Decoding the **1 889 printed** runes and letting the model decide which F runes are nulls changes that to **7 nulls and 72
real runes**, and the text stops garbling:

```
before  WAS EXPOUNDING A RPONITE MATTER TO US GREY SHONE EES AND TWINCLED AND HLISUALLY PALE FACE WAS FLUSHED
after   WAS EXPOUNDING A RECONDITE MATTER TO US GREY EYES SHONE AND TWINCLED AND HIS USUALLY PALE FACE WAS FLUSHED
```

The key never moved (`[20, 23, 19, 24, 4, 10, 6, 3]`). A convention error is invisible to a quadgram score — the misread text
already scored at English level, −4.49 — and only the block hash could see it (`K-INST-257`, `K-INST-258`).

The four blocks that survive (2, 4, 9, 18) are the honest frontier (`K-INST-259`). Four others were repaired by canceling
phase pairs — a skip sitting one to three runes from where the decoder put it — and those four resist every member of the same
family: no canceling pair up to two key steps, no single or paired interrupter flip, no polish round. So the repair family is
right for half the errors and wrong for the other half, and what is left is a wrong key value at a phase, a transcription
artefact, or a three-shift pattern.

Verification is deliberately cheap for a stranger: the plaintext is written out as runes
(`analysis/c20/tier1_read_lane631.txt`), and the block hashes are recomputed from that file alone, with no model and no
phase path.

### 2026-12-13 — the four blocks that will not move, and six families that tried

Fifteen of nineteen committed blocks match; blocks 2, 4, 9 and 18 do not, and six independent attacks have now failed on all
four (`K-INST-260`, `EXP-597`):

| attack | result |
|---|---|
| canceling phase pairs inside the block, shifts up to two key steps | fixed four *other* blocks, nothing here |
| single and paired interrupter flips | no block count change |
| interrupter transpositions in a block (one F back to a rune, another to a null) | no change |
| key steps 1–8, beam of 12 000 quadgram paths | nothing hashes |
| phase restart at each of the seven page breaks | best 13 of 15, i.e. a loss |
| phase read off the book, all paths within two disagreements of the best (96–98 of 100) | nothing hashes |

The last one is the informative failure. The book forces the phase at 82–87 of every failing block's 100 positions, a
monotone path satisfies 96–98 of them, and none of the 300–480 near-optimal paths is the plaintext. So the residual is *not*
"the benchmark's light edits" — those would be absorbed by the path search. Reading the blocks settles why the book cannot
point at the error: they are fluent English

```
block 2  IN OUR GLASSES OUR CHAIRS BEING HIS PATENTS EMBRACED AND CARESSED US RATHER THAN SUBMITTED TO BE SAT UPON
book     ... IN OUR GLASSES OUR CHAIRS BEING HIS PATENTS EMBRACED AND CARESSED US RATHER THAN SUBMITTED TO BE SAT UPON ...
```

while sharing 5–8 runes of 100 with the book at a fixed offset, because the reading's own drift has moved it out of
correspondence — block 0, which hashes, shares 36. A handful of runes per block are wrong, the book is too displaced to name
them, and a hash cannot be inverted.

That is the honest frontier: a block-level oracle that says *whether* a reading is right and never *where* it is wrong.

### 2026-12-13 — the exhaustive exclusion, and what the residue must be

The four unmatched blocks are now excluded for every class a decoder can enumerate (`K-INST-262`, `EXP-598`), and the counts
are the point:

| class | coverage | result |
|---|---|---|
| phase paths, key steps 0–3, word-trie beam 30 000 paths, all hashed | 4 blocks | nothing |
| the same with the **zero key step** (key standing still — the family the F runes belong to) | 320 000 paths | nothing |
| single-rune value errors | 2 900 per block, 11 600 | all excluded |
| two-rune value errors | 3 880 800 in block 2 (7 s) | excluded |
| interrupter flips, transpositions, page restarts | already filed | nothing |
| word-level book alignment (phase forced at 81 % of positions, path agrees at **99 of 100**) + every single/pair value at the disagreement positions | 1.5 M hash tests | nothing |

The last row is the one to sit with. A phase path that reproduces the book at 99 of 100 runes exists inside *every* failing
block, and neither it nor its near-optimal relatives hashes even after correcting one or two of the positions where it cannot
agree with the book. Two language models and the source text all call that reading right; the hash says otherwise.

So the residue is not an error in the text — it is a **convention**: how the plaintext is written down at the interrupters,
what happens at the two doublets inside those spans, or a rune whose transcription is not the value the generator used.
Those are the benchmark's hidden choices, and 15 of 19 blocks is where a decoder that does not know them stops.

## Sixteen of nineteen: the repair is a one-position key skip

The book-guided sweep changed the picture. Aligning the whole reading to the book rune by rune — a full DP, not word-level
difflib — placed 1 859 of 1 882 runes at 15.9 % disagreement and named eleven positions inside block 2, seven inside block 4.
Enumerating substitutions at exactly those positions broke **block 9** on a pair: offsets 12 and 46, values 1 → 24 and
23 → 6.

Those two deltas are the whole story. The key is `[20, 23, 19, 24, 4, 10, 6, 3]`, so one step of the cycle changes the
plaintext by `-(k[j+1] - k[j])`. Offset 12 needs `-6`, which is `-(10 - 4)`. Offset 46 needs `+12`, which is
`-(20 - 3)` mod 29. Both repairs are **single key steps**: at that position the generator used the next key value and then
carried on as if nothing had happened. That is a *self-correcting* repair — it never propagates — which is exactly what a
corpus with sixteen good blocks and three bad ones requires.

The search that follows from the rule is deterministic: per position there are two alternatives, not twenty-eight, so
subsets of skips can be hashed. Run first as a control on block 9, it returns the same two positions in **2 311 hashes**.
The rule is not a description invented after the fact.

| sweep | scope | result |
|---|---|---|
| up to four key skips, both signs to k = 3 | blocks 2, 4, 18 | nothing |
| every rotation of a span (the general move/adjacent-segment swap) | 166 650 per block | nothing |
| every single and paired adjacent transposition | blocks 2, 4, 18 | nothing |
| every two-jump phase profile, offsets −3…+3 | 568 818 hashes | nothing |
| every tail/padding convention for the last block | 15 combinations | nothing |
| triples at the book's disagreement positions | block 2, 4 070 759 hashes | nothing |
| quadruples at the book's disagreement positions | block 4, 25 626 314 hashes | nothing |
| triples at segmentation wildcards | blocks 2, 4, 487 780 hashes | nothing |

One family is closed by counting rather than by search: block 2 carries four printed interrupters and no nulls, block 4 six
and none, block 18 two and none. Treating one of those as a decoy while keeping the block 100 runes long would have to be
balanced inside the same block, and no committed hash allows it. So a different interrupter bookkeeping cannot be the answer
for these three — they need five or more isolated skips, or a repair that **redraws** a rune from the key instead of the
ciphertext, which is what an advance-versus-redraw distinction would look like in the hash.

The reproducible artifact is `analysis/c20/tier1_read_lane652.txt`: the 1 882-rune reading behind sixteen matched blocks,
and the two key skips that turned the fifteenth into the sixteenth.
