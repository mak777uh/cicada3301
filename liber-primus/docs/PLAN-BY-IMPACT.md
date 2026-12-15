# The plan, ranked by impact per hour

Generated from `analysis/plan-by-impact.jsonl` by `analysis/build_plan.py`. Do not edit by hand.

`score = weight / hours`, with the weights printed below so the ranking can be argued with by re-weighting the file rather than by re-writing the prose. `hours` says **measured** where a measurement exists (with its source) and **estimate** otherwise, and the difference is not smoothed over.

| # | item | hours | score | can it read? | hours measured? |
|---|---|---|---|---|---|
| 1 | `P11-LEAN` | 0.5 | 4.00 | maybe | measured |
| 2 | `P12-STEPPING` | 2.0 | 1.50 | maybe | estimate |
| 3 | `P1-DECODER` | 8.0 | 0.38 | maybe | estimate |
| 4 | `P6-C17` | 3.0 | 0.33 | no | estimate |
| 5 | `P7-ROUNDS` | 2.0 | 0.25 | no | estimate |
| 6 | `P10-GPU` | 12.0 | 0.17 | maybe | estimate |
| 7 | `P5-PUBLISH` | 6.0 | 0.17 | no | estimate |

Weights: **3** — can yield a reading; **2** — removes an exception or lifts every decoder; **1** — external artifact or external check; **0.5** — reader access only

## Completed, kept as record

- `P2-MARSAGLIA` — done 2026-12-15: the sweep had already finished - 756/756 units, 17 639 963 712 offsets = 100% of the pad space, best -6.738686 vs binding bar -5.3844, zero units above it; closed from the checkpoints with a sha256 manifest rather than re-run (K-INST-351) _Finish the Marsaglia public-pad sweep: 679 of 756 units were never run_
- `P9-GNHITS` — done 2026-12-15: counts distinct seeds, reports raw lines beside it, skips a re-scored seed, re-renders HIT-CANDIDATE.json from the log at lane start; three tests through the real restart path (K-INST-350) _Make the round-27 hit counter persistent, so a resume cannot manufacture a contradiction_

## The same list, restricted to items that could produce a reading

Cost-efficiency and strategy disagree, and the disagreement is the useful part: the cheapest item overall is a closure that is
 nearly finished, while the cheapest item that could put plaintext on the page is not the cheapest item overall.

| item | hours | score |
|---|---|---|
| `P11-LEAN` | 0.5 | 4.00 |
| `P12-STEPPING` | 2.0 | 1.50 |
| `P1-DECODER` | 8.0 | 0.38 |
| `P10-GPU` | 12.0 | 0.17 |

**The tie-break is interpretability, not cost.** A clock-space or pad sweep returns a negative that only means something if 
the decoder can see the construction it swept; today it cannot - the drift decoders recover 2 % and 4 % of a plant 
(EXP-614). So `P1-DECODER` is worked before the sweeps below it, even though it costs more hours per point of weight: it is the 
item that makes the others' negatives readable. Everything else keeps the cost order above.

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
| `P11-LEAN` | 0.5 h | Add the next lemma in the queue (d deletions move the count by at most 2d) and see whether it closes in one sitting. If it does, the incidence law becomes a test rather than an estimate; if it does not, the queue is wrong about the cost and should be re-ordered. 30 min. |
| `P12-STEPPING` | 2.0 h | Generate a plant at s=0.807 with a period-24 stepping key and a 6-rune crib, and ask whether phase consistency ranks the true phase above random at 3 sigma. 30 min. |
| `P7-ROUNDS` | 2.0 h | Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min. |
| `P6-C17` | 3.0 h | Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min. |
| `P5-PUBLISH` | 6.0 h | Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min. |
| `P10-GPU` | 12.0 h | Price one card: take the CPU offsets/s measured in this repository, scale by the published bandwidth-bound rate on the same prefilter, and compare the rental cost of that wall clock with the cost of waiting on the CPU. 15 min once a device can be priced. |

Record the outcome with `python3 analysis/probe.py --id <row> --outcome needed|retired --note "<what it measured>"`.
`retired` removes the row from this file: an item whose probe made it unnecessary is not pending work, it is done.

## Recorded but blocked on input

- `P4-CLOCK` — A named bounded space that has never been read end to end with the current instrument; either a hit or a closure with measured power. **Cost basis.** blocked on instrument: probe measured 1 336 959 keys at 0.0782 s per key-page = 1 742 h on this host (analysis/lane_790_clock_probe.json), and EXP-614's 2-4% plant recovery means a null here would be unreadable. Unblocks when P1-DECODER lands or a sound cheap screen exists
- `P8-MEDIA` — Nothing yet, because there is no video: measured on 2026-12-15, this tree and the operator's download folder hold no LP source video, and the host has neither ffmpeg nor OpenCV. Recorded as a conditional item so the idea is not lost and so nobody re-proposes it as if it were ready. **Cost basis.** blocked on input: needs the video's path and its properties (duration, fps, resolution), which decide whether frame extraction is a 20-minute job or a 12-hour one

## 1. Poll Lean every cycle and give each surviving construction the lemma it needs

**What it buys.** The only one of the three kinds of research that removes a class without searching it, and the only one whose marginal cost is seconds: the core builds without Mathlib. Two classes left the space this way (substitution, strict keyskip) and a third constraint came out with a number attached (152 positions). analysis/lane_794_lean_loop.py refuses a class labelled 'proved' that no theorem carries, so the loop cannot quietly become a folder.

**Cost.** 0.5 h — measured: the core builds in seconds and the loop regenerates docs/LEAN-LOOP.md in under a second

**The probe that decides it** (pending). Add the next lemma in the queue (d deletions move the count by at most 2d) and see whether it closes in one sitting. If it does, the incidence law becomes a test rather than an estimate; if it does not, the queue is wrong about the cost and should be re-ordered. 30 min.

**How it gets cheaper.**
- write the lemma the surviving class needs, not a lemma that is easy: the queue is in docs/LEAN-LOOP.md and is ordered by which class it unblocks
- keep the core Mathlib-free: the periodic-key question is the one row that needs it, and 3 h of build for 10 GB is a different purchase than seconds
- state every new theorem with its footprint printed in Main.lean, so a reader sees kernel-only against native_decide
- when a theorem and a measurement combine into a number, compute the number in a lane rather than in prose

**Evidence it rests on.** `lean/lp2/AXIOMS.txt`, `docs/LEAN-LOOP.md`, `analysis/lane_794_lean_loop.py`

## 2. Test whether a stepping key is recoverable by phase consistency, before the clock space is priced again

**What it buys.** If it works, the clock space - 1 742 hours of full decode - is reopened at the price of a constraint problem over phases, which is the kind of space a laptop finishes. If it fails, the repair is a lock with no handle and the OTP-class reading gains a measured argument rather than an intuition.

**Cost.** 2.0 h — estimate: one plant with a known stepping key and a known crib, one phase-consistency statistic, one null battery

**The probe that decides it** (pending). Generate a plant at s=0.807 with a period-24 stepping key and a 6-rune crib, and ask whether phase consistency ranks the true phase above random at 3 sigma. 30 min.

**How it gets cheaper.**
- plant first: the screen this replaces looked exact and died at -76 sigma on its own plant, so the plant is the deliverable
- use the corpus's own fire budget (359 +- 19) as the first filter, since it costs one pass and no existing adjudicator uses it
- keep the statistic local to a crib, so a candidate dies in a few positions rather than after a full decode
- reuse the pinned panel and the quadgram table instead of building a new scorer

**Evidence it rests on.** `docs/ELEPHANT.md`, `analysis/lane_798_repair_screen.json`, `analysis/lane_797_memory_one.json`

## 3. Decoder power under the constructions the Lean core leaves standing (V-DELETE / V-SILENT / V-TWOLAYER)

**What it buys.** The only item here whose failure mode is 'our instrument cannot see it' rather than 'the space is empty'. strict-keyskip is excluded by theorem, so the answer lives in these constructions or in no construction; the drift decoders built for them recover 2 % and 4 % of a plant while scoring at or above real English (EXP-614), which is a blind instrument, not a negative result.

**Cost.** 8.0 h — estimate: scaffold from the existing beam plus drift DP, plant lane at three planted deletion rates, one adjudication; no from-scratch work

**The probe that decides it** (done). Run the shipped beam on a V-DELETE plant at three deletion rates and read the recovery. If recovery is at chance, the decoder is the entire problem and the lane is worth its hours; if it recovers, the reason the sweeps came back null is elsewhere. 15 min.

**How it gets cheaper.**
- plant first: build the plant at the exact skip pattern and measure recovery before any corpus reading, so the lane cannot end in an uninterpretable number
- do not write a decoder from scratch - the beam decoder, the repair Viterbi and the drift DP already exist; the missing piece is a calibrated ranking, which is a scorer change plus a plant
- screen with the C/OpenMP kernel (1.2M keys/s) and decode only survivors in Python
- share the trigram model per process and parallelise over plants, not inside a plant
- cache the plant corpus once and reuse across rates

**Evidence it rests on.** `analysis/lane_748_solved_control.json`, `lean/lp2/AXIOMS.txt`

## 4. Independently verify upstream's C17 sealed-seed result (issue #31)

**What it buys.** Collaboration credit and a check on someone else's positive result, which is the one thing an isolated fork cannot do for itself.

**Cost.** 3.0 h — estimate: rebuild their commit, re-run the stated check, report

**The probe that decides it** (pending). Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min.

**How it gets cheaper.**
- reuse the oracle and the panel pin rather than re-deriving the instrument

**Evidence it rests on.** `analysis/map-ledger.jsonl`

## 5. Write the two SYNTHESIS documents that carry negatives (round19 first)

**What it buys.** Reader access to the rounds that other lanes lean on. The index now exists (docs/ROUNDS.md); what is missing is the prose that says what each round closed.

**Cost.** 2.0 h — estimate: two documents from artifacts that already exist

**The probe that decides it** (pending). Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min.

**How it gets cheaper.**
- generate the skeleton from the round's artifacts, then write only the 'what it closed' paragraph

**Evidence it rests on.** `liber-primus/docs/ROUNDS.md`

## 6. A GPU pass over the keystream spaces, if a device is ever attached

**What it buys.** The same offsets in an hour that this CPU delivers in a day, and only for the dense screen: the literature puts the ceiling at memory bandwidth and reports 94.4 M keys/s for 3DES and 1.37 Tbps for ARIA on consumer cards, all with hand-written CUDA C, unified S-box tables and on-the-fly key expansion. The beam and the language model do not move; they are not bandwidth-bound.

**Cost.** 12.0 h — estimate from the measured split: the keystream port already works (RTX 3070, bit-exact 200/200, 3.05M-13.9M seeds/s) and buys 1.09x the task, so the hours go to the decode port, which carries 90.7% of the work and is projected at 20-50x. A narrow beam per thread is affordable (width 16 costs 4 candidates of 135) and V1 64/64 must pass before it replaces anything

**The probe that decides it** (pending). Price one card: take the CPU offsets/s measured in this repository, scale by the published bandwidth-bound rate on the same prefilter, and compare the rental cost of that wall clock with the cost of waiting on the CPU. 15 min once a device can be priced.

**How it gets cheaper.**
- bit-slice the prefilter so 32 offsets are tested per word instead of one per byte
- build the keystream on the device and stream only survivors back: the bus, not the arithmetic, is the ceiling
- write the inner loop in CUDA C if throughput is the point; the published comparisons put CuPy and other wrappers below hand-written kernels on exactly this workload
- give each thread a batch of offsets so no synchronisation sits inside the text loop
- keep the prefilter lossless on the device: a false negative there is worse than a slow kernel, because it is invisible

**Evidence it rests on.** `analysis/round18/L6-offset-marsaglia/scripts/sweep_marsaglia.py`, `analysis/opt-cookbook.json`

## 7. Publish the method and the formal core (Zenodo capsule plus a methods note)

**What it buys.** An external, citable artifact independent of whether LP2 ever reads: the plant-and-recover discipline, the sealed C20 benchmark, the Lean exclusions, and the audit register. This is the part other people can actually use.

**Cost.** 6.0 h — estimate: assemble from existing generated docs, one methods note, DOI deposit

**The probe that decides it** (pending). Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min.

**How it gets cheaper.**
- build the capsule from the generated docs (MAP-STATE, POSITIVE, ELIMINATED, AUDIT-FINDINGS, REPRODUCE) instead of writing prose
- deposit once, then cite the DOI everywhere

**Evidence it rests on.** `liber-primus/docs/AUDIT-FINDINGS.md`, `liber-primus/docs/REPRODUCE.md`, `lean/lp2/AXIOMS.txt`

## Why this order, in one paragraph

The project's own history decides the order more than any theory does: every new fact in the last three audits came from auditing a closure, an instrument or a front door, and no sweep produced one. So the top item is not the cheapest one - it is the one whose failure mode is blindness rather than emptiness, because a blind decoder makes every negative above it uninterpretable and every sweep below it pointless. The sweeps that remain are kept because a named exception that is never closed is a hole a reader cannot see the shape of, but they are ranked below the instrument work they depend on.

