# Optimisations: what was measured here, and what the literature says

Every run in this repository that was projected to cost more than a quarter of an hour has to be made cheaper before it is started
(`AGENTS.md` §0, `PROTOCOL.md` §1a, LESSONS 11). The reason is not thrift. It is that a cheaper run can be *repeated*, and a run that can be
repeated can be read; a run that costs a day is usually accepted once and never questioned.

This page keeps the two kinds of claim apart, because in this project the difference matters more than the numbers:

- **measured here** — a number produced on this host, with the command that produces it again;
- **literature** — a technique reported elsewhere, not yet exercised on this corpus. It is a hypothesis about our own speed, not a fact.

Adding an entry: a measured entry needs a script that reproduces the number; a literature entry stays in the second table until someone runs it
and moves it up with a measurement attached.

## Measured on this host (i7-10700, 8 physical cores / 16 threads, 7.9 GB RAM, no GPU)

| What was slow | What was done | Measured gain | Reproduce |
|---|---|---|---|
| Null chains by rejection sampling: draw a rune, if it repeats the previous one and the coin says suppress, draw again | Replaced the loop with its exact transition probability — one draw decides the gap length, so the cost stops depending on how often the sampler rejects | 290 s → 7.7 s for the same 600-chain null, same seeds, same result set | `python3 analysis/lane_752_doublet_ordering_robustness.py` |
| A 634 MB Marsaglia pad copied per worker: memory ran out at three workers | `memmap` on the pad, one shared read-only mapping for all workers | `nproc` 3 → 12, and the equivalence was checked before it was trusted: identical hits on eight 8 MiB slices and on a whole unit, best score equal to the digit (`-6.875352943741529`) | `analysis/round18/L6-offset-marsaglia/check_load_equivalence.py` |
| More workers stopped helping, and there was a temptation to keep raising the number | Measured the plateau instead of assuming it: 0.099 units/s at `nproc` 12 and 0.100 at 15 (15 units in 150 s) | The sweep is bound by eight physical cores, not by the process count; the honest budget is 12 workers and the extra workers buy nothing but starvation for the preflight | `analysis/round19/C2/MARSAGLIA-STATE.md` |
| The 63 pad units were extracted with a tool that was not installed and could not be installed here | Standard-library ISO9660 reader (`scripts/iso_extract.py`), no 7z, no root | Unblocked the lane; 18.5 s for the image, and all 110 inner files matched the published SHA-256 | `python3 analysis/round18/L6-offset-marsaglia/scripts/iso_extract.py --verify` |
| A sweep that dies takes its work with it | Per-unit checkpoints and a resume path; the current run restarted mid-lane and continued from unit 373 without recomputing one | Restart cost went from "the whole night" to "the current unit"; this is why the sweep can be paused for a preflight at all | `analysis/round18/L6-offset-marsaglia/scripts/sweep_marsaglia.py --budget` |
| An "optimisation" that might have changed the answer invisibly | Every speed change is paired with a byte-level or bit-level equivalence check before it is used for a negative | This is the gate that makes the rest of this page safe: an optimisation that cannot be shown lossless is a new bug with a faster run time | `analysis/round18/L6-offset-marsaglia/scripts/check_load_equivalence.py`, `benchmark/` |

Two of these are worth generalising, because they are the pattern rather than an anecdote:

1. **Replace the loop with its distribution.** Rejection sampling is the classic case, and this corpus is full of them: the doublet filter, the
   skip model, and the interrupter process are all "draw until something is accepted". Each has an exact transition whose cost does not depend
   on the acceptance rate. Looking for that transition before optimising the loop is the highest-yield habit in this file.
2. **Find the bound before raising the number.** Workers, threads, and batch sizes all have a plateau, and the plateau is where the machine
   stops being the variable. Measuring it takes minutes; not measuring it wastes days and looks like progress.

## Literature, not yet measured here

### CPU

| Technique | Why it should help | Status |
|---|---|---|
| Pin workers to distinct **physical** cores (not threads) | Sibling hyperthreads share the L1/L2 and the vector units, so two siblings deliver far less than two cores on this kind of integer work; the observed `nproc` plateau is consistent with it | **partly confirmed** by the measured plateau; explicit pinning (`taskset`/`psutil`) not yet exercised — likely a few per cent, not a doubling |
| Keep each worker's counters on its own cache line | Eight workers incrementing adjacent globals serialise on the same line no matter how many cores there are; the fix is padding, and the symptom is scaling that flattens earlier than the core count predicts | not measured |
| `madvise(MADV_SEQUENTIAL)` / `readahead` on the pad, and sequential rather than strided access | The kernel prefetches what it can predict; a random offset per worker throws that away. The pad is 10 MB, so readahead matters less than for the ISO image | not measured; the pad may already fit in cache |
| Huge pages (2 MB) for the pad and the transition tables | Fewer TLB misses per rune; cheap to try via `mmap` flags, no kernel change needed | not measured |
| `-O3 -march=native -flto` for the C kernel, and `OMP_PROC_BIND=close`, `OMP_PLACES=cores` | Both are switches, not rewrites; binding alone is usually worth more than another 100 lines of C | not measured (`coarse_kernel.c` builds with default flags today) |
| Profile before touching anything (`perf stat`, `perf record`) | Every guess in the table above is a guess; `perf` turns them into one measurement of where the cycles actually go | not done; this is the entry that should come first |
| Numba / Cython for genuinely non-vectorised inner loops | Reported 2–10× over plain NumPy, but **only** for loops that cannot be vectorised; applying it to already-vectorised code buys nothing and costs a dependency | not measured; the doublet null is the obvious candidate |
| Bit-slice the prefilter (32 offsets per machine word) | The dense screen compares a candidate against many offsets with the same code; packing them into words removes most of the memory traffic | not measured; supersedes the current per-offset loop only if the screen ever becomes the bottleneck again |

### GPU

The one thing the literature is clear about, and the reason `P10-GPU` is recorded as *blocked on input* rather than as a plan item: keystream
search on a GPU is bound by memory bandwidth, not by arithmetic. The published figures for hand-written CUDA C on consumer cards are 94.4 M
keys/s for 3DES and 1.37 Tbps for ARIA, and both come from kernels that keep the key schedule on the device, expand keys on the fly, and use
unified S-box tables. Wrapper libraries are consistently below hand-written kernels on this workload, because the abstraction costs bandwidth
utilisation.

| Technique | Why it matters here | Status |
|---|---|---|
| Hand-written CUDA C for the dense screen, not CuPy | The screen is the only part of this project that is bandwidth-shaped; the beam and the language model are not, so a GPU would not speed up the part that decides | literature; needs a device to price |
| Build the keystream on the device, return only survivors | The bus is the ceiling; a round trip per candidate eats the gain | literature |
| Batch candidates per thread, one thread per offset group | No synchronisation inside the text loop, and the coalesced access the memory system wants | literature |
| Pinned host memory and asynchronous copies | Halves the effective transfer cost of the survivor stream | literature |
| Bit-slicing on the device as well | Same argument as on the CPU, with 32 lanes per word instead of one | literature |
| Do not move the beam to the GPU | Beam search is sequential in depth and rewrite-bound; the published speedups for this shape are small and the engineering is large | reasoning, not a measurement — worth a probe before any work |

### Video and image lanes

`P8-MEDIA` is blocked on input here (no `ffmpeg`, no `opencv` in this WSL image), so these are recorded rather than adopted:

| Technique | Why | Status |
|---|---|---|
| `ffmpeg -hwaccel` for decode, and `ffprobe` timestamps instead of full decode | Frames are only needed at transcription boundaries; decoding a whole file to reach one frame is the common waste | blocked on input |
| Scene detection on the encoded stream (histogram difference over keyframes) rather than per-frame analysis | One to two orders of magnitude fewer frames to look at, and the boundaries it finds are exactly the ones a transcription cares about | blocked on input |
| OCR once per distinct page image, with the result cached by image hash | The same page is re-transcribed across sources; hashing the image makes the repeat a dict lookup | blocked on input |
| Downscale to the transcription resolution before OCR | OCR cost is superlinear in pixels and the rune glyphs are large; this is the largest single lever if the lane ever opens | blocked on input |

## The bound that is not a technique

The measurement that has saved the most time in this repository is not on any list above: **it is cheaper to decide whether a run is worth
doing than to do it**. Three lanes were retired in minutes by a probe that answered the question the hours were going to answer — the beam
ranking (two minutes, twenty-four plants, identical recovery on both rankings), the loader rewrite (one unit through both loaders), and the
folklore score bar (two nats off, measured in an afternoon). `analysis/plan-by-impact.jsonl` therefore requires a `probe` on every row, and
`analysis/build_plan.py` refuses a row without one. The probes are listed in `docs/PLAN-BY-IMPACT.md` under *The first hour*.

The same rule applies to the two entries above that are still literature: before renting a card, price it against the CPU rate this
repository has already measured; before rewriting the kernel in C, run `perf` and see whether the kernel is where the time goes. Optimise the
thing that is measured to be the bottleneck, and measure whether the item is worth optimising at all — in that order.
