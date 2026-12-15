# Marsaglia lane — state, arithmetic, and the one thing that is not reproducible

## Closed 2026-12-15: the sweep had already finished, and the space is a null

Everything below this section describes the state in August — 63/679/756 counts, 8.73% covered, and a plan row that still said "running now". The
checkpoints in this clone say otherwise, and they are what counts: **756 of 756 declared units** (63 pads × 6 builders × 2 byte orders), **17 639 963
712 offsets = 100.0000%** of the pad space, best `score_norm` **−6.738686** (BITS.22 / mod29), which is **1.3543 below** the binding bar −5.3844 with
**zero** units above it. Recomputed by `analysis/lane_789_marsaglia_close.py` → `analysis/lane_789_marsaglia_close.json`; recorded as
**K-INST-351**; the bounded claim about unverifiable coverage (K-INST-304) is promoted to established on the strength of the manifest.

The consequence for the object: the *outer* member of the OTP-class dilemma — a published random stream as the key — is now excluded at full
coverage rather than at an eighth of it, so the live branch is the derived-key one. Nineteen CPU-hours were not spent to learn what the
checkpoints already contained.

**Audited 2026-12-14** in response to the third audit's I-2 (the paragraph below is that audit's reading, kept as written). Three counts circulate for this lane (679, 756, 63) and two statuses
("partially-run" in the lane's own ledger, "never-run" in one row of the upstream registry). They are not in fact contradictory, and
this page is the reconciliation, with the residual risk named.

## The three numbers are one count and two parts of it

| number | what it is | source |
|---|---|---|
| **63** | verified Marsaglia pads (63 × 10 MB = 630 MB) | `C2/out_marsaglia_space.json` → `verified_pads` |
| **756** | sweep **units** over the pad grid: (pad × builder × byte order × sign) | same file → `units_pads` |
| **679** | units **not yet run** — 756 − 77 checkpointed = 679 | `C2/ledger.json` row `R19-C2-MARSAGLIA-GATE`, quoted as "the 679 unrun units" |

The arithmetic closes exactly: 756 − 77 = 679. A reader who sees "679" next to "756" is seeing remaining against total, not two
disagreements.

## Coverage and cost, from the lane's own artifact

From `C2/out_marsaglia_space.json` (generated 2026-08-26, recomputed from the hash-verified manifest):

* offsets in the pad space: **17 639 963 712**; with the ISO image as one pad: 35 395 443 200
* done: **1 539 996 304 offsets = 8.7302 %**, 77 units of 756
* measured cost: **101.6 CPU-s per unit** → 21.33 CPU-hours for the pads, 42.8 with the ISO
* **remaining: ≈ 19.5 CPU-hours** on the pads — not 21 from a cold start, because the checkpoints exist

Resume command, verbatim from the artifact:

```
cd liber-primus/analysis/round18/L6-offset-marsaglia/scripts
python3 sweep_marsaglia.py --nproc 6 --budget <seconds>
```

## What is not reproducible from this clone — and why it is filed as bounded

The 8.73 % rests on per-unit checkpoints in `out/ckpt_M`, and **that directory is not in the tree** (the lane's artifacts keep the
summaries `out_*.json`, not the checkpoint blobs). So the honest statement is:

> the *coverage claim* is documented and its arithmetic is recomputable from the committed summaries; the *state that proves it* is
> not in the clone, and a fresh clone cannot verify that those 77 units were run rather than asserted.

This is the same failure class as the deleted Vercel project `skyfling` that took the R42/S1 bulk outputs with it — the third audit
was right to raise it. It is filed as `K-INST-304` (**bounded**, not established) rather than as a defect to argue about: either the
checkpoints are committed (692 KB by the audit's measurement) or the coverage stays a claim about a directory that no reader has.

## What would close it

1. `git add -f` the 77 checkpoint files, or commit a sha256 manifest of them plus the per-`(pad, builder, byte-order)` completion
   flags — either makes the 8.73 % checkable.
2. Point every row that describes this lane at this page, so the 679/756/63 reading cannot recur.
3. The 19.5 CPU-hours themselves are a separate, ordinary decision: the lane is the cheapest open one in the registry, and nothing
   about the bookkeeping changes its cost.

## Runtime budget and the constraint that is not CPU

Measured from the lane's own summary (`out_marsaglia_space.json`), not estimated here: `observed_wall_s_per_unit` 33.86 at
`observed_nproc` 3, so `cpu_s_per_unit` 101.58, and `est_cpu_hours_pads_only` 21.33 for the 756 pad units. The remaining 679 units are
therefore **19.16 CPU-hours** — the December note's "19.5" is the same arithmetic and is right. Finishing from a clone with no
checkpoints means recomputing the 77 done units too: **21.33 CPU-hours**.

Wall clock is not set by cores. The sweep loads each 634 MB pad whole (`np.fromfile` in `_unit`), so every worker holds its own copy: at
`--nproc 12` that is 7.6 GB against a host with 7 GB total and about 3 GB free, which swaps or dies. The honest ceiling on this box is
`--nproc 3` (about 6.4 h wall), or `--nproc 4` if nothing else is resident.

The optimisation that lifts it is one line, not a rewrite: load through `np.memmap(..., mode='r')` instead of `np.fromfile`, so the pages
of one pad are shared through the page cache across processes rather than copied per worker. The scan path treats the array read-only, so
a memmap is a drop-in — but it must be verified against the current loader on one unit before it is trusted, because the lane's nulls
depend on the scan seeing identical bytes. Until that verification exists, the lane runs at `--nproc 3`.

## What the run actually cost, and the two configuration changes it forced

The memmap was verified byte-invisible before it was used (`scripts/check_load_equivalence.py`: identical hit lists on 8 MiB slices for two
builders and both signs, and an identical whole unit — same 19 999 952 offsets, same best score −6.875352943741529). That lifted the worker
count from a memory-capped three to twelve, and later to fifteen.

Two inefficiencies were then measured rather than assumed, and both were fixed mid-flight:

- **The worker count, corrected twice.** Twelve workers on what `nproc` reports as sixteen CPUs left memory at ~4.3 GB available, so the
  count was raised to fifteen — and that was wrong for a reason worth recording: the host is an i7-10700 with **eight physical cores and
  sixteen threads**, not sixteen cores. Measured throughput settles it: 0.099–0.100 units per second at twelve workers and 0.100 at fifteen
  (15 units in 150 s) — no gain, because the ceiling is the eight physical cores. Twelve is therefore the right setting: same throughput, and
  three threads stay free, which is what lets the gates and the next lane run while the sweep runs instead of pausing it. Per-unit cost is
  ~126 CPU-seconds, measured from the log (10 units in 101 s, 29 in 290 s, 79 in 926 s at twelve workers), so the remaining 430 pad units are
  about 1.2 h of wall clock.
- **The ISO tail.** The twelve image units cost about 1.8 CPU-hours each (the lane's own estimate: 42.8 CPU-hours with the image against
  21.33 for the pads alone), so four of them — 7.2 CPU-hours — outweighed two thirds of the remaining pad work and would have delayed the
  clean statement "63 pads × 6 builders × 2 byte-orders complete" by a third of the run. They are now a separate pass, started with the
  restart using `--no-iso`; the primary space finishes first and the image is swept afterwards as its own line.

Neither change touches the arithmetic of coverage: the unit set is unchanged, only the order and the parallelism. The cost of each restart
is at most one unit per worker, which is about two minutes of wall clock.

