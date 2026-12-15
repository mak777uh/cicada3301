# The plan, ranked by impact per hour

Generated from `analysis/plan-by-impact.jsonl` by `analysis/build_plan.py`. Do not edit by hand.

`score = weight / hours`, with the weights printed below so the ranking can be argued with by re-weighting the file rather than by re-writing the prose. `hours` says **measured** where a measurement exists (with its source) and **estimate** otherwise, and the difference is not smoothed over.

| # | item | hours | score | can it read? | hours measured? |
|---|---|---|---|---|---|
| 1 | `P9-GNHITS` | 0.8 | 2.67 | no | estimate |
| 2 | `P2-MARSAGLIA` | 2.0 | 1.00 | maybe | measured |
| 3 | `P4-CLOCK` | 5.0 | 0.40 | maybe | estimate |
| 4 | `P1-DECODER` | 8.0 | 0.38 | maybe | estimate |
| 5 | `P6-C17` | 3.0 | 0.33 | no | estimate |
| 6 | `P7-ROUNDS` | 2.0 | 0.25 | no | estimate |
| 7 | `P10-GPU` | 12.0 | 0.17 | maybe | estimate |
| 8 | `P5-PUBLISH` | 6.0 | 0.17 | no | estimate |

Weights: **3** — can yield a reading; **2** — removes an exception or lifts every decoder; **1** — external artifact or external check; **0.5** — reader access only

## The same list, restricted to items that could produce a reading

Cost-efficiency and strategy disagree, and the disagreement is the useful part: the cheapest item overall is a closure that is
 nearly finished, while the cheapest item that could put plaintext on the page is not the cheapest item overall.

| item | hours | score |
|---|---|---|
| `P2-MARSAGLIA` | 2.0 | 1.00 |
| `P4-CLOCK` | 5.0 | 0.40 |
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
| `P9-GNHITS` | 0.8 h | Apply the patch to a copy and make the engine restart against a fixture. If the counter in STATUS equals the count in the hit file after the restart, the item is done inside an hour. 15 min. |
| `P7-ROUNDS` | 2.0 h | Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min. |
| `P6-C17` | 3.0 h | Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min. |
| `P4-CLOCK` | 5.0 h | Count how many reachable keys the current screen decides per CPU-second, then multiply by the size of the space. If the product exceeds a day of this host, the lane is a compute purchase, not a measurement, and must be priced before it is started. 15 min. |
| `P5-PUBLISH` | 6.0 h | Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min. |
| `P10-GPU` | 12.0 h | Price one card: take the CPU offsets/s measured in this repository, scale by the published bandwidth-bound rate on the same prefilter, and compare the rental cost of that wall clock with the cost of waiting on the CPU. 15 min once a device can be priced. |

Record the outcome with `python3 analysis/probe.py --id <row> --outcome needed|retired --note "<what it measured>"`.
`retired` removes the row from this file: an item whose probe made it unnecessary is not pending work, it is done.

## Recorded but blocked on input

- `P8-MEDIA` — Nothing yet, because there is no video: measured on 2026-12-15, this tree and the operator's download folder hold no LP source video, and the host has neither ffmpeg nor OpenCV. Recorded as a conditional item so the idea is not lost and so nobody re-proposes it as if it were ready. **Cost basis.** blocked on input: needs the video's path and its properties (duration, fps, resolution), which decide whether frame extraction is a 20-minute job or a 12-hour one

## 1. Make the round-27 hit counter persistent, so a resume cannot manufacture a contradiction

**What it buys.** Removes the class of defect that produced round 27's unresolved conflict: a hit file that survives a restart next to a counter that does not, so the two files on disk disagree and nobody can tell which is right. The resolution document explains the mechanism; this makes it impossible.

**Cost.** 0.8 h — estimate: the patch exists and compiles (analysis/lane_743_hits_persistence.py, proven by preflight's compile check); the work is applying it at the next resume and asserting counter equals line count before and after a deliberate restart

**The probe that decides it** (pending). Apply the patch to a copy and make the engine restart against a fixture. If the counter in STATUS equals the count in the hit file after the restart, the item is done inside an hour. 15 min.

**How it gets cheaper.**
- apply at resume rather than in a standalone run: the assertion needs a real restart to be evidence
- derive the counter from the append-only file instead of restoring memory state, which removes the class rather than the instance

**Evidence it rests on.** `analysis/lane_743_hits_persistence.py`, `analysis/lane_745_grind_compile.py`, `analysis/round27/ROUND27-S2-FLAG-RESOLUTION.md`

## 2. Finish the Marsaglia public-pad sweep (running now)

**What it buys.** Closes the last named open lane in the registry: either a plaintext or a hard, complete negative on 17.6e9 offsets of published physical randomness from 1995. Nothing else in the tree can say 'we looked everywhere in this space'.

**Cost.** 2.0 h — measured: 19.16 CPU-hours remaining at 101.58 CPU-s per unit, divided by 12 workers; 197 of 768 units were checkpointed in 40 min of wall clock

**The probe that decides it** (done). Already probed before the sweep started: one unit through both loaders compared byte for byte, and the image extracted and hash-verified against the published manifest. Done.

**How it gets cheaper.**
- memmap instead of np.fromfile: one 634 MB pad is shared through the page cache, so nproc went from a memory-capped 3 to 12 (verified byte-invisible on a slice and a whole unit)
- ISO9660 extracted with the standard library in 18.5 s because 7z is absent and cannot be installed without root
- checkpoints per (pad, builder, byte-order) mean a kill costs at most one unit per worker

**Evidence it rests on.** `analysis/round19/C2/out_marsaglia_space.json`, `analysis/round18/L6-offset-marsaglia/scripts/check_load_equivalence.py`

## 3. Sweep the remaining clock space under a repair-tolerant screen, and settle the glibc state convention (K-GEN-02)

**What it buys.** A named bounded space that has never been read end to end with the current instrument; either a hit or a closure with measured power.

**Cost.** 5.0 h — estimate: the generator families exist, so the work is the screen and the null

**The probe that decides it** (pending). Count how many reachable keys the current screen decides per CPU-second, then multiply by the size of the space. If the product exceeds a day of this host, the lane is a compute purchase, not a measurement, and must be priced before it is started. 15 min.

**How it gets cheaper.**
- C kernel for the dense screen, Python only on survivors
- one null per family, not per offset
- checkpoint per family so the lane can be stopped

**Evidence it rests on.** `analysis/map-ledger.jsonl`

## 4. Decoder power under the constructions the Lean core leaves standing (V-DELETE / V-SILENT / V-TWOLAYER)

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

## 5. Independently verify upstream's C17 sealed-seed result (issue #31)

**What it buys.** Collaboration credit and a check on someone else's positive result, which is the one thing an isolated fork cannot do for itself.

**Cost.** 3.0 h — estimate: rebuild their commit, re-run the stated check, report

**The probe that decides it** (pending). Re-run their stated check against our oracle on one published seed. If our oracle and their claim disagree, the collaboration item is a dispute to settle, not a verification to rubber-stamp. 15 min.

**How it gets cheaper.**
- reuse the oracle and the panel pin rather than re-deriving the instrument

**Evidence it rests on.** `analysis/map-ledger.jsonl`

## 6. Write the two SYNTHESIS documents that carry negatives (round19 first)

**What it buys.** Reader access to the rounds that other lanes lean on. The index now exists (docs/ROUNDS.md); what is missing is the prose that says what each round closed.

**Cost.** 2.0 h — estimate: two documents from artifacts that already exist

**The probe that decides it** (pending). Generate the skeleton from the round artifacts and read one. If the skeleton already says what the round closed, the remaining work is editing, not authoring, and the hours fall. 15 min.

**How it gets cheaper.**
- generate the skeleton from the round's artifacts, then write only the 'what it closed' paragraph

**Evidence it rests on.** `liber-primus/docs/ROUNDS.md`

## 7. A GPU pass over the keystream spaces, if a device is ever attached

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

## 8. Publish the method and the formal core (Zenodo capsule plus a methods note)

**What it buys.** An external, citable artifact independent of whether LP2 ever reads: the plant-and-recover discipline, the sealed C20 benchmark, the Lean exclusions, and the audit register. This is the part other people can actually use.

**Cost.** 6.0 h — estimate: assemble from existing generated docs, one methods note, DOI deposit

**The probe that decides it** (pending). Assemble the capsule from the generated docs only and see whether it stands without new writing. If it needs a week of prose it is not a six-hour item, and it goes behind the reads. 15 min.

**How it gets cheaper.**
- build the capsule from the generated docs (MAP-STATE, POSITIVE, ELIMINATED, AUDIT-FINDINGS, REPRODUCE) instead of writing prose
- deposit once, then cite the DOI everywhere

**Evidence it rests on.** `liber-primus/docs/AUDIT-FINDINGS.md`, `liber-primus/docs/REPRODUCE.md`, `lean/lp2/AXIOMS.txt`

## Why this order, in one paragraph

The project's own history decides the order more than any theory does: every new fact in the last three audits came from auditing a closure, an instrument or a front door, and no sweep produced one. So the top item is not the cheapest one - it is the one whose failure mode is blindness rather than emptiness, because a blind decoder makes every negative above it uninterpretable and every sweep below it pointless. The sweeps that remain are kept because a named exception that is never closed is a hole a reader cannot see the shape of, but they are ranked below the instrument work they depend on.

