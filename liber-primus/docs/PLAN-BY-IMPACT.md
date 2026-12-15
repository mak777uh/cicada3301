# The plan, ranked by impact per hour

Generated from `analysis/plan-by-impact.jsonl` by `analysis/build_plan.py`. Do not edit by hand.

`score = weight / hours`, with the weights printed below so the ranking can be argued with by re-weighting the file rather than by re-writing the prose. `hours` says **measured** where a measurement exists (with its source) and **estimate** otherwise, and the difference is not smoothed over.

| # | item | hours | score | can it read? | hours measured? |
|---|---|---|---|---|---|
| 1 | `P4-CLOCK` | 0.3 | 11.11 | maybe | measured |
| 2 | `P0-CORPUS` | 0.4 | 7.50 | maybe | measured |
| 3 | `P16-ALPHABET` | 0.3 | 6.67 | maybe | measured |
| 4 | `P11-LEAN` | 0.5 | 4.00 | maybe | measured |
| 5 | `P13-KEYSEARCH` | 1.0 | 3.00 | maybe | measured |
| 6 | `P14-CHAIN` | 1.0 | 3.00 | maybe | measured |
| 7 | `P15-OLP` | 0.5 | 2.00 | maybe | estimate |
| 8 | `P6-C17` | 3.0 | 0.33 | no | estimate |
| 9 | `P7-ROUNDS` | 2.0 | 0.25 | no | estimate |
| 10 | `P10-GPU` | 12.0 | 0.17 | maybe | estimate |
| 11 | `P5-PUBLISH` | 6.0 | 0.17 | no | estimate |

Weights: **3** — can yield a reading; **2** — removes an exception or lifts every decoder; **1** — external artifact or external check; **0.5** — reader access only

## Completed, kept as record

- `P2-MARSAGLIA` — done 2026-12-15: the sweep had already finished - 756/756 units, 17 639 963 712 offsets = 100% of the pad space, best -6.738686 vs binding bar -5.3844, zero units above it; closed from the checkpoints with a sha256 manifest rather than re-run (K-INST-351) _Finish the Marsaglia public-pad sweep: 679 of 756 units were never run_
- `P9-GNHITS` — done 2026-12-15: counts distinct seeds, reports raw lines beside it, skips a re-scored seed, re-renders HIT-CANDIDATE.json from the log at lane start; three tests through the real restart path (K-INST-350) _Make the round-27 hit counter persistent, so a resume cannot manufacture a contradiction_

## The same list, restricted to items that could produce a reading

Cost-efficiency and strategy disagree, and the disagreement is the useful part: the cheapest item overall is a closure that is
 nearly finished, while the cheapest item that could put plaintext on the page is not the cheapest item overall.

| item | hours | score |
|---|---|---|
| `P4-CLOCK` | 0.3 | 11.11 |
| `P0-CORPUS` | 0.4 | 7.50 |
| `P16-ALPHABET` | 0.3 | 6.67 |
| `P11-LEAN` | 0.5 | 4.00 |
| `P13-KEYSEARCH` | 1.0 | 3.00 |
| `P14-CHAIN` | 1.0 | 3.00 |
| `P15-OLP` | 0.5 | 2.00 |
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
| `P16-ALPHABET` | 0.3 h | Score the integer-plant at a 1 200-cell axis and confirm it reads to 12 956. 5 min. |
| `P15-OLP` | 0.5 h | Fetch their facts page and diff its claim list against ours. 20 min. |
| `P7-ROUNDS` | 2.0 h | Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min. |
| `P6-C17` | 3.0 h | Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min. |
| `P5-PUBLISH` | 6.0 h | Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min. |
| `P10-GPU` | 12.0 h | Re-price: the screen this row was priced for now runs in 0.78 h on the CPU (EXP-729, K-INST-367), so the device case is the language-model beam and not the key screen. Measure the beam's share of a sweep before renting anything. 15 min. |

Record the outcome with `python3 analysis/probe.py --id <row> --outcome needed|retired --note "<what it measured>"`.
`retired` removes the row from this file: an item whose probe made it unnecessary is not pending work, it is done.

## Recorded but blocked on input

- `P8-MEDIA` — Nothing yet, because there is no video: measured on 2026-12-15, this tree and the operator's download folder hold no LP source video, and the host has neither ffmpeg nor OpenCV. Recorded as a conditional item so the idea is not lost and so nobody re-proposes it as if it were ready. **Cost basis.** blocked on input: needs the video's path and its properties (duration, fps, resolution), which decide whether frame extraction is a 20-minute job or a 12-hour one

## 1. Sweep the remaining clock space under a repair-tolerant screen, and settle the glibc state convention (K-GEN-02)

**What it buys.** A named bounded space that has never been read end to end with the current instrument; either a hit or a closure with measured power.

**Cost.** 0.3 h — measured 2026-12-16: 0.00876 s per keystream at cap 3 on the drift axis, so 1 336 959 keystreams are 3.25 h serial and 0.27 h on twelve threads (EXP-764, K-INST-387). Not the residue screen's minutes: a clock keystream does not repeat, so the state is the drift (521 cells) rather than the drift mod 40 (EXP-763). Worst case if every keystream were read whole: 1286 h. Remaining work is the stream convention - per key against per page - not the compute.

**The probe that decides it** (done). Count how many reachable keys the current screen decides per CPU-second, then multiply by the size of the space. If the product exceeds a day of this host, the lane is a compute purchase, not a measurement, and must be priced before it is started. 15 min.

**How it gets cheaper.**
- batch 256 keystreams per step: the batch axis is what removes the Python overhead
- pad the drift axis and roll the residue axis - they are different machines, and mixing them up loses the key
- cap the fires at three per position: 4 triples in 518 240 plant positions mean 0.1 expected at corpus length
- stop a batch when its last keystream dies, which is position 83 of 12 956 and why the sweep is hours not days
- generate each family's keystream inside the batch loop rather than materialising 80 million symbols
- checkpoint per family so the lane can be stopped and resumed

**Evidence it rests on.** `analysis/lane_834_fire_multiplicity.json`, `analysis/lane_835_batch_cap3.json`, `analysis/lane_836_drift_cap3.json`, `analysis/map-ledger.jsonl`

## 2. Re-run the cheap screens on the clean corpus, now that the loader is known to have been feeding them plaintext

**What it buys.** Every negative that used the contaminated loader becomes a measurement instead of an anecdote. The keytext library, the arithmetic streams and the printed integers cost seconds each; the clock space costs 3.25 h serial at cap 3. Until this is done, the tree's most-quoted rejections are statements about a stream that begins with 834 runes of solved plaintext.

**Cost.** 0.4 h — measured 2026-12-16: the loader fix is one page list (K-COR-87), the keytext library screened 86 texts in 19 s under the old loader (K-INST-371), the arithmetic and integer families are of that order, and the clock space at cap 3 is 3.25 h serial / 0.27 h on twelve threads (K-INST-387)

**The probe that decides it** (done). Load the corpus through the fixed page list, assert 12 956 runes and 86 doublets, then re-run one cheap family (the keytexts) end to end. 10 min.

**How it gets cheaper.**
- fix the page list once - pages 16..72 of rtkd_master, or krisyotam truncated at 12 956 - and load through it everywhere
- assert the corpus length and doublet count inside the loader (12 956 and 86), so a contaminated stream cannot be screened silently
- re-run in cost order: keytexts, integers, arithmetic streams, then the clock space
- keep the old artifacts and mark them as loader-contaminated rather than deleting them

**Evidence it rests on.** `analysis/lane_838b_corpus_settled.json`, `analysis/lane_839_contaminated_screen.json`

## 3. Re-run the keyed-alphabet lane at a per-key drift budget, so the integer keys stop being unreadable

**What it buys.** The new lane closes keyed alphabets for the keytext keys and leaves 784 decodes unreadable: the integer keystreams force 1 011-1 105 fires over the corpus, the drift axis holds 520, and the integer plant dies at position 727 - so those negatives are coverage, not measurement. A per-key budget turns them into measurement for a few minutes of compute, and it is the half of the class the community's own lead (primes and totient streams) sits in.

**Cost.** 0.3 h — measured: the lane's 10 192 decodes take about three minutes at cap 3 and a 520-cell axis; the integer keys are 8 per alphabet, and a 1 200-cell axis costs at most 2.3x per decode on those 784

**The probe that decides it** (pending). Score the integer-plant at a 1 200-cell axis and confirm it reads to 12 956. 5 min.

**How it gets cheaper.**
- only the 8 integer keys need the wider axis, so pass a per-key drift rather than recomputing the keytext half
- the plant measures the axis needed before the family is run (727 + 1 105 fires is the empirical floor)

**Evidence it rests on.** `analysis/lane_847_quagmire.json`, `analysis/lane_836_drift_cap3.py`

## 4. Poll Lean every cycle and give each surviving construction the lemma it needs

**What it buys.** The only one of the three kinds of research that removes a class without searching it, and the only one whose marginal cost is seconds: the core builds without Mathlib. Two classes left the space this way (substitution, strict keyskip) and a third constraint came out with a number attached (152 positions). analysis/lane_794_lean_loop.py refuses a class labelled 'proved' that no theorem carries, so the loop cannot quietly become a folder.

**Cost.** 0.5 h — measured: the core builds in seconds and the loop regenerates docs/LEAN-LOOP.md in under a second

**The probe that decides it** (done). Add the next lemma in the queue (d deletions move the count by at most 2d) and see whether it closes in one sitting. If it does, the incidence law becomes a test rather than an estimate; if it does not, the queue is wrong about the cost and should be re-ordered. 30 min.

**How it gets cheaper.**
- write the lemma the surviving class needs, not a lemma that is easy: the queue is in docs/LEAN-LOOP.md and is ordered by which class it unblocks
- keep the core Mathlib-free: the periodic-key question is the one row that needs it, and 3 h of build for 10 GB is a different purchase than seconds
- state every new theorem with its footprint printed in Main.lean, so a reader sees kernel-only against native_decide
- when a theorem and a measurement combine into a number, compute the number in a lane rather than in prose

**Evidence it rests on.** `lean/lp2/AXIOMS.txt`, `docs/LEAN-LOOP.md`, `analysis/lane_794_lean_loop.py`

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

## 8. Independently verify upstream's C17 sealed-seed result (issue #31)

**What it buys.** Collaboration credit and a check on someone else's positive result, which is the one thing an isolated fork cannot do for itself.

**Cost.** 3.0 h — estimate: rebuild their commit, re-run the stated check, report

**The probe that decides it** (pending). Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min.

**How it gets cheaper.**
- reuse the oracle and the panel pin rather than re-deriving the instrument

**Evidence it rests on.** `analysis/map-ledger.jsonl`

## 9. Write the two SYNTHESIS documents that carry negatives (round19 first)

**What it buys.** Reader access to the rounds that other lanes lean on. The index now exists (docs/ROUNDS.md); what is missing is the prose that says what each round closed.

**Cost.** 2.0 h — estimate: two documents from artifacts that already exist

**The probe that decides it** (pending). Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min.

**How it gets cheaper.**
- generate the skeleton from the round's artifacts, then write only the 'what it closed' paragraph

**Evidence it rests on.** `liber-primus/docs/ROUNDS.md`

## 10. A GPU pass over the keystream spaces, if a device is ever attached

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

## 11. Publish the method and the formal core (Zenodo capsule plus a methods note)

**What it buys.** An external, citable artifact independent of whether LP2 ever reads: the plant-and-recover discipline, the sealed C20 benchmark, the Lean exclusions, and the audit register. This is the part other people can actually use.

**Cost.** 6.0 h — estimate: assemble from existing generated docs, one methods note, DOI deposit

**The probe that decides it** (pending). Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min.

**How it gets cheaper.**
- build the capsule from the generated docs (MAP-STATE, POSITIVE, ELIMINATED, AUDIT-FINDINGS, REPRODUCE) instead of writing prose
- deposit once, then cite the DOI everywhere

**Evidence it rests on.** `liber-primus/docs/AUDIT-FINDINGS.md`, `liber-primus/docs/REPRODUCE.md`, `lean/lp2/AXIOMS.txt`

## Why this order, in one paragraph

The project's own history decides the order more than any theory does: every new fact in the last three audits came from auditing a closure, an instrument or a front door, and no sweep produced one. So the top item is not the cheapest one - it is the one whose failure mode is blindness rather than emptiness, because a blind decoder makes every negative above it uninterpretable and every sweep below it pointless. The sweeps that remain are kept because a named exception that is never closed is a hole a reader cannot see the shape of, but they are ranked below the instrument work they depend on.

