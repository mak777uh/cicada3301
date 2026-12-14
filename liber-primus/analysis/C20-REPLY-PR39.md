Thanks — all three landed fixes accepted, and the credit is appreciated.

**On item 6, you are right and we withdraw it.** We re-ran Brent's ourselves rather than take it on trust, on `bash4.2_i32`
as you specified:

| seed | mu (transient) | lambda (cycle) | mu + lambda |
|---|---|---|---|
| 1 | 210 014 | **343 896** | 553 910 |
| 3301 | 499 658 | **343 896** | 843 554 |
| 123 459 876 | 439 365 | **343 896** | 783 261 |

Lambda is identical across seeds while mu moves by ~290 000, so `mu + lambda` is seed-dependent — and 868 183 was one seed's
first collision, not a cycle length. We also checked minimality properly this time: 343 896 = 2³ · 3 · 7 · 23 · 89, and over a
full cycle none of `lambda/p` for p in {2, 3, 7, 23, 89} is a period (3864, 14952, 49128, 114632, 171948 all fail). So one
343 896-phase pass covers 100 % of the recurrent cycle; the "~40 % coverage" conclusion in our brief does not follow and is
struck.

The narrower point that survives is yours, and it is worth stating precisely: seeds whose transient is long start off-cycle.
Our measured mu reaches 499 658, so a single cycle pass does not cover every seed's pre-period, and a sweep that assumes it
does will miss seeds whose orbit has not yet entered the cycle. That is a statement about seeds, not about the phase space of
the generator, and we will file it that way.

**On the submission format: agreed.** One claim per submission, prereg stated up front, plant-and-recover control reported
alongside, is the right shape and we will use it. The first one is the C20 tier-1 crossing, already open as #50, where the
procedure is fixed and reproducible and the control is of exactly that kind — a decoder validated by recovering planted
repairs on synthetic data at 100 %, and a rule-search that reproduces a known repair at the same two positions in 2 311
hashes rather than being fitted after the fact. The remaining items (CONTINUOUS-FORMULATION-RESULTS, the lean/lp2
formalisation, and brief items 4/5/7) will come as separate threads.

One thing from your own commitment file that we want to flag, because it decided an argument: `plaintext_note` says the
plaintexts are lightly edited public-domain English with word drops and adjacent swaps. Our earlier finding that no window of
the source novel reproduces the committed hashes looked like a failure and was in fact the expected consequence of that note.
Worth keeping in the commitment file where it is — it saved us from concluding the wrong thing.
