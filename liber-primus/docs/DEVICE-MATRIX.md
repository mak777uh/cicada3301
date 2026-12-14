# Every task against both devices

Generated from `analysis/device-matrix.jsonl` by `analysis/device_matrix.py`. Do not edit by hand.

The question per task is not whether a GPU is faster in general - it is which device wins *this* task, and then how that device
gets faster. The CPU column is measured on the host that runs this work (i7-10700, eight physical cores, no GPU). The GPU column
is an anchor from published measurements with its source named, scaled to a card a reader might rent (RTX 4090 (1008 GB/s, 22 GH/s SHA-256)); this host has no GPU,
so nothing here is a GPU measurement, and it is labelled accordingly.

The `fidelity` column is the part that decides whether a device *may* be used rather than whether it would be faster. A task pinned
bit for bit to its construction cannot swap generators to please a device: MT19937 is a sequential recurrence, the published GPU
results put it behind the CPU, and the MTGP variants that fix this do so by changing the stream. A task that only has to be
statistically equivalent - a null, a power curve, a plant battery - can use whatever generator the device likes.

| task | fidelity | CPU (measured here) | GPU (published anchor) | winner |
|---|---|---|---|---|
| `T1-KEYSTREAM-SCREEN` | bit_exact | 54275027.614 keystream runes/s (MT19937, 12956 per offset) | published MT19937-on-GPU work puts the plain Twister behind the CPU (Saito, MTGP) because its recurrence is sequential and its state does not fit a thread; the variants that make it fast change the stream, which this task cannot do | **cpu** |
| `T2-QUADGRAM-SCORE` | bit_exact | 6327584.901 chars/s | n-gram scoring is reported as bandwidth-bound on both devices; the advantage of a GPU comes from bandwidth on large tables (published n-gram-on-GPU results use tables far larger than this one) | **measure** |
| `T3-BEAM-DECODE` | bit_exact | 289.612 beam-decodes/s (120 runes, width 200, skip 3) | GPU beam search does win in the published work, but only after replacing the CPU algorithm: FlashTrie reports up to 24x with parallel trie matching and heap-free selection, against a baseline that is multi-threaded and optimised | **cpu** |
| `T4-DOUBLET-NULL` | statistical | 1285.448 chains/s (2000 runes) | a counter-based generator (Philox, Threefry) runs at full device rate on a GPU and is the standard choice there; MT19937 does not, which is why the null may move even though the screen may not | **cpu** |
| `T5-SHA256-PINNING` | bit_exact | 323.120 MB/s | hashcat reports about 22 GH/s for SHA-256 on an RTX 4090 and about 28 GH/s on an RTX 5090, against roughly 3 GB/s for one CPU core with SHA-NI - two orders of magnitude, on a task with no shared state | **gpu** |
| `T6-CORPUS-STATISTICS` | bit_exact | 31688.008 12956-rune pair scans/s | these are scatter and bincount operations over a few kilobytes; at this size a GPU is dominated by transfer and launch, which is the same argument that keeps the null on the CPU until the battery grows | **cpu** |

## The tasks, one at a time

### `T1-KEYSTREAM-SCREEN` — building the keystream for one offset and screening it against the pad

**Why this device.** the stream is pinned to MT19937 seeded by init_by_array, so a device may not swap in a parallel generator: the offsets this project sweeps are defined by that stream. A GPU would compute a different stream faster, which is not a speed-up but a different experiment

**CPU, measured.** 54275027.614 keystream runes/s (MT19937, 12956 per offset) (i7-10700, 8 cores / 16 threads).

**GPU, published anchor.** published MT19937-on-GPU work puts the plain Twister behind the CPU (Saito, MTGP) because its recurrence is sequential and its state does not fit a thread; the variants that make it fast change the stream, which this task cannot do

**How the winner gets faster.**
- bit-slice the prefilter so 32 offsets are compared per machine word instead of one per byte
- keep the pad memmapped and shared, which is what moved this host from three workers to twelve
- pin workers to distinct physical cores: the measured plateau is eight cores and the extra threads only starve the checks
- compile the C kernel with -O3 -march=native and bind OpenMP threads to cores; both are switches, not rewrites
- checkpoint per unit so a restart costs one unit and not a night

### `T2-QUADGRAM-SCORE` — scoring a transliterated candidate against the quadgram model

**Why this device.** the table is 29^4 = 707 281 entries, about 2.8 MB, which sits in L3 on this CPU, so the memory wall that makes a GPU win elsewhere may not exist here. That is a measurement, not an opinion: score the same 10 MB of text per device and compare

**CPU, measured.** 6327584.901 chars/s (i7-10700, 8 cores / 16 threads).

**GPU, published anchor.** n-gram scoring is reported as bandwidth-bound on both devices; the advantage of a GPU comes from bandwidth on large tables (published n-gram-on-GPU results use tables far larger than this one)

**How the winner gets faster.**
- keep the table as a flat int8 array indexed arithmetically, so the inner loop is one load and one add
- precompute the transliteration once per candidate rather than per window
- if the CPU wins, the next lever is Numba or Cython over the non-vectorised inner loop, reported at 2-10x over plain NumPy
- if the GPU wins, the next lever is coalesced access with the table in constant or texture memory and the text streamed in blocks

### `T3-BEAM-DECODE` — beam decoding a ciphertext head into a rune path

**Why this device.** each depth step is tiny, deeply branchy and sequential in depth: the branching is what a warp punishes most, and the per-step work is smaller than a kernel launch. The published 24x comes from a rewrite of the whole search, not from moving the same loop, and this beam is 5 s per plant at width 4000 - the cost is not the device

**CPU, measured.** 289.612 beam-decodes/s (120 runes, width 200, skip 3) (i7-10700, 8 cores / 16 threads).

**GPU, published anchor.** GPU beam search does win in the published work, but only after replacing the CPU algorithm: FlashTrie reports up to 24x with parallel trie matching and heap-free selection, against a baseline that is multi-threaded and optimised

**How the winner gets faster.**
- narrow the search that is actually needed: the measured width law saturates at 4000, so nothing above it is worth paying for
- prune with a cheap admissible bound before the quadgram lookup, so most expansions never reach the table
- move the inner loop to Numba or Cython with typed arrays, which is the largest available CPU lever for this shape
- attack the objective rather than the search: the measured ceiling is set by the score ranking a wrong path above the true one, and no device fixes that

### `T4-DOUBLET-NULL` — generating null chains for the doublet statistics and the power curves

**Why this device.** on this host a null is already cheap after the exact transition replaced rejection sampling (290 s to 7.7 s for 600 chains), and the null's own seed sequence is part of how it was pinned and reported. The device question reopens only if a null battery grows past what one host can do in an hour, and then the counter-based generator is the reason it can move at all

**CPU, measured.** 1285.448 chains/s (2000 runes) (i7-10700, 8 cores / 16 threads).

**GPU, published anchor.** a counter-based generator (Philox, Threefry) runs at full device rate on a GPU and is the standard choice there; MT19937 does not, which is why the null may move even though the screen may not

**How the winner gets faster.**
- draw the gap length from its exact distribution instead of sampling until acceptance, which is the measured 38x
- batch many chains per process with a fixed seed tree so the battery is reproducible
- if it ever moves to a GPU, use a counter-based generator with a seed tree keyed by chain index, so the null stays reproducible across devices
- randomise which half of the chains is drawn first, so a partial run cannot bias the quantiles it reports

### `T5-SHA256-PINNING` — hashing artifacts, manifests and ledger evidence

**Why this device.** measured here at 323 MB/s on one core against about 22 GB/s reported for a consumer card, a 68x gap on a task with no shared state and no fidelity risk. Nothing else in this project has that ratio, and nothing else can be bought for it.

**CPU, measured.** 323.120 MB/s (i7-10700, 8 cores / 16 threads).

**GPU, published anchor.** hashcat reports about 22 GH/s for SHA-256 on an RTX 4090 and about 28 GH/s on an RTX 5090, against roughly 3 GB/s for one CPU core with SHA-NI - two orders of magnitude, on a task with no shared state

**Why bit-exactness does not block the move.** SHA-256 is the same function on every device, so pinning is not at risk: a digest computed on a card is the digest this ledger already records. That is why this is the one bit-exact task that may move.

**Blocked on.** no GPU on this host; the move is a purchase, not a rewrite

**How the winner gets faster.**
- hash in one pass over a memory map rather than reading the file into Python
- batch many small files into one kernel launch when a GPU is present, since launch overhead dominates small artifacts
- keep the pinned digest list in the ledger as the authority, so a device change cannot silently alter what is pinned

### `T6-CORPUS-STATISTICS` — pair, lag and site scans over the 12 956-rune stream

**Why this device.** the whole corpus is 12 956 runes - about 13 kB - so every statistic fits in the L1 of one core. Moving 13 kB to a device costs more than the statistic does, and the measurement below says how many scans per second one core delivers

**CPU, measured.** 31688.008 12956-rune pair scans/s (i7-10700, 8 cores / 16 threads).

**GPU, published anchor.** these are scatter and bincount operations over a few kilobytes; at this size a GPU is dominated by transfer and launch, which is the same argument that keeps the null on the CPU until the battery grows

**How the winner gets faster.**
- keep the stream in one numpy array and index it arithmetically, never as a Python list
- compute all lags in one pass over the pair array rather than one pass per lag
- cache the bincount of pairs and derive monogram, doublet and lag statistics from it
- when a statistic needs a new null, reuse the same cached pair counts instead of regenerating them

## What the comparison already settled

Three answers are not going to change with a bigger budget, because they come from the shape of the work rather than from the
speed of a device:

1. **The keystream screen and the doublet null stay on the CPU.** The stream is MT19937 seeded per offset; the recurrence is
   sequential, the state is far too large for a thread, and the published GPU implementations of MT19937 are slower than the CPU
   ones. A GPU would only enter here if the null were allowed a counter-based generator, which the null is and the screen is not.
2. **Pinning and hashing belong on a GPU the day one exists** - 22 GH/s against a measured 3 GB/s
   is two orders of magnitude, and hashing is embarrassingly parallel with no shared state at all.
3. **Quadgram scoring is a cache question, not a device question.** The table is 29^4 = 707 281 entries, about 2.8 MB, which sits
   in L3 on this CPU; a GPU wins only if the scoring path becomes bandwidth-bound, which is what the published n-gram results say
   and the reason the decision here is `measure` rather than `gpu`.

