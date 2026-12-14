# The plan, ranked by impact per hour

Generated from `analysis/plan-by-impact.jsonl` by `analysis/build_plan.py`. Do not edit by hand.

`score = weight / hours`, with the weights printed below so the ranking can be argued with by re-weighting the file rather than by re-writing the prose. `hours` says **measured** where a measurement exists (with its source) and **estimate** otherwise, and the difference is not smoothed over.

| # | item | hours | score | can it read? | hours measured? |
|---|---|---|---|---|---|
| 1 | `P9-GNHITS` | 0.8 | 2.67 | no | estimate |
| 2 | `P2-MARSAGLIA` | 2.0 | 1.00 | maybe | measured |
| 3 | `P3-BEAM` | 3.0 | 0.67 | no | estimate |
| 4 | `P4-CLOCK` | 5.0 | 0.40 | maybe | estimate |
| 5 | `P1-DECODER` | 8.0 | 0.38 | maybe | estimate |
| 6 | `P6-C17` | 3.0 | 0.33 | no | estimate |
| 7 | `P7-ROUNDS` | 2.0 | 0.25 | no | estimate |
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

**The tie-break is interpretability, not cost.** A clock-space or pad sweep returns a negative that only means something if 
the decoder can see the construction it swept; today it cannot - the drift decoders recover 2 % and 4 % of a plant 
(EXP-614). So `P1-DECODER` is worked before the sweeps below it, even though it costs more hours per point of weight: it is the 
item that makes the others' negatives readable. Everything else keeps the cost order above.

## Recorded but blocked on input

- `P8-MEDIA` — Nothing yet, because there is no video: measured on 2026-12-15, this tree and the operator's download folder hold no LP source video, and the host has neither ffmpeg nor OpenCV. Recorded as a conditional item so the idea is not lost and so nobody re-proposes it as if it were ready. **Cost basis.** blocked on input: needs the video's path and its properties (duration, fps, resolution), which decide whether frame extraction is a 20-minute job or a 12-hour one

## 1. Make the round-27 hit counter persistent, so a resume cannot manufacture a contradiction

**What it buys.** Removes the class of defect that produced round 27's unresolved conflict: a hit file that survives a restart next to a counter that does not, so the two files on disk disagree and nobody can tell which is right. The resolution document explains the mechanism; this makes it impossible.

**Cost.** 0.8 h — estimate: the patch exists and compiles (analysis/lane_743_hits_persistence.py, proven by preflight's compile check); the work is applying it at the next resume and asserting counter equals line count before and after a deliberate restart

**How it gets cheaper.**
- apply at resume rather than in a standalone run: the assertion needs a real restart to be evidence
- derive the counter from the append-only file instead of restoring memory state, which removes the class rather than the instance

**Evidence it rests on.** `analysis/lane_743_hits_persistence.py`, `analysis/lane_745_grind_compile.py`, `analysis/round27/ROUND27-S2-FLAG-RESOLUTION.md`

## 2. Finish the Marsaglia public-pad sweep (running now)

**What it buys.** Closes the last named open lane in the registry: either a plaintext or a hard, complete negative on 17.6e9 offsets of published physical randomness from 1995. Nothing else in the tree can say 'we looked everywhere in this space'.

**Cost.** 2.0 h — measured: 19.16 CPU-hours remaining at 101.58 CPU-s per unit, divided by 12 workers; 197 of 768 units were checkpointed in 40 min of wall clock

**How it gets cheaper.**
- memmap instead of np.fromfile: one 634 MB pad is shared through the page cache, so nproc went from a memory-capped 3 to 12 (verified byte-invisible on a slice and a whole unit)
- ISO9660 extracted with the standard library in 18.5 s because 7z is absent and cannot be installed without root
- checkpoints per (pad, builder, byte-order) mean a kill costs at most one unit per worker

**Evidence it rests on.** `analysis/round19/C2/out_marsaglia_space.json`, `analysis/round18/L6-offset-marsaglia/scripts/check_load_equivalence.py`

## 3. Measure and fix the beam decoder's length confound (register A1-F7)

**What it buys.** Every decoder in the project ranks paths by a cumulative quadgram sum over a transliteration whose length varies with the skip pattern, so a digraph-rich path is penalised at equal cipher depth. Fixing it makes every other decoder's ranking honest, which is upstream of P1.

**Cost.** 3.0 h — estimate: one plant lane at three tail lengths, two rankings, identical seeds

**How it gets cheaper.**
- one lane, not a sweep: the comparison is cumulative versus per-quadgram average on the same plants
- reuse the existing plant generator and the same seeds, so the only difference is the ranking
- run the two rankings in the same process to share the trigram model

**Evidence it rests on.** `analysis/audit-findings.jsonl`

## 4. Sweep the remaining clock space under a repair-tolerant screen, and settle the glibc state convention (K-GEN-02)

**What it buys.** A named bounded space that has never been read end to end with the current instrument; either a hit or a closure with measured power.

**Cost.** 5.0 h — estimate: the generator families exist, so the work is the screen and the null

**How it gets cheaper.**
- C kernel for the dense screen, Python only on survivors
- one null per family, not per offset
- checkpoint per family so the lane can be stopped

**Evidence it rests on.** `analysis/map-ledger.jsonl`

## 5. Decoder power under the constructions the Lean core leaves standing (V-DELETE / V-SILENT / V-TWOLAYER)

**What it buys.** The only item here whose failure mode is 'our instrument cannot see it' rather than 'the space is empty'. strict-keyskip is excluded by theorem, so the answer lives in these constructions or in no construction; the drift decoders built for them recover 2 % and 4 % of a plant while scoring at or above real English (EXP-614), which is a blind instrument, not a negative result.

**Cost.** 8.0 h — estimate: scaffold from the existing beam plus drift DP, plant lane at three planted deletion rates, one adjudication; no from-scratch work

**How it gets cheaper.**
- plant first: build the plant at the exact skip pattern and measure recovery before any corpus reading, so the lane cannot end in an uninterpretable number
- do not write a decoder from scratch - the beam decoder, the repair Viterbi and the drift DP already exist; the missing piece is a calibrated ranking, which is a scorer change plus a plant
- screen with the C/OpenMP kernel (1.2M keys/s) and decode only survivors in Python
- share the trigram model per process and parallelise over plants, not inside a plant
- cache the plant corpus once and reuse across rates

**Evidence it rests on.** `analysis/lane_748_solved_control.json`, `lean/lp2/AXIOMS.txt`

## 6. Independently verify upstream's C17 sealed-seed result (issue #31)

**What it buys.** Collaboration credit and a check on someone else's positive result, which is the one thing an isolated fork cannot do for itself.

**Cost.** 3.0 h — estimate: rebuild their commit, re-run the stated check, report

**How it gets cheaper.**
- reuse the oracle and the panel pin rather than re-deriving the instrument

**Evidence it rests on.** `analysis/map-ledger.jsonl`

## 7. Write the two SYNTHESIS documents that carry negatives (round19 first)

**What it buys.** Reader access to the rounds that other lanes lean on. The index now exists (docs/ROUNDS.md); what is missing is the prose that says what each round closed.

**Cost.** 2.0 h — estimate: two documents from artifacts that already exist

**How it gets cheaper.**
- generate the skeleton from the round's artifacts, then write only the 'what it closed' paragraph

**Evidence it rests on.** `liber-primus/docs/ROUNDS.md`

## 8. Publish the method and the formal core (Zenodo capsule plus a methods note)

**What it buys.** An external, citable artifact independent of whether LP2 ever reads: the plant-and-recover discipline, the sealed C20 benchmark, the Lean exclusions, and the audit register. This is the part other people can actually use.

**Cost.** 6.0 h — estimate: assemble from existing generated docs, one methods note, DOI deposit

**How it gets cheaper.**
- build the capsule from the generated docs (MAP-STATE, POSITIVE, ELIMINATED, AUDIT-FINDINGS, REPRODUCE) instead of writing prose
- deposit once, then cite the DOI everywhere

**Evidence it rests on.** `liber-primus/docs/AUDIT-FINDINGS.md`, `liber-primus/docs/REPRODUCE.md`, `lean/lp2/AXIOMS.txt`

## Why this order, in one paragraph

The project's own history decides the order more than any theory does: every new fact in the last three audits came from auditing a closure, an instrument or a front door, and no sweep produced one. So the top item is not the cheapest one - it is the one whose failure mode is blindness rather than emptiness, because a blind decoder makes every negative above it uninterpretable and every sweep below it pointless. The sweeps that remain are kept because a named exception that is never closed is a hole a reader cannot see the shape of, but they are ranked below the instrument work they depend on.

