# Optimization cookbook — what is fast here, what is a trap, and how each answer was obtained

Every entry is a measurement on this host or the arithmetic of one. The record the check reads is
[`analysis/opt-cookbook.json`](../analysis/opt-cookbook.json); this page is its reading form, and `analysis/check_opt_cookbook.py`
fails preflight if the two drift apart or if an entry claims a measurement without a before, an after and a path.

Host: i7-10700 (8 physical / 16 logical), RTX 3070 Laptop 8.6 GB, CUDA 13.5, CuPy 14.2, WSL2.

## The rule that came out of the numbers

**Price the task before running it.** Split it into stages, measure each stage on each device, compose the result by Amdahl, then
choose — which is what [`analysis/launch.py`](../analysis/launch.py) now does automatically, and what
[`analysis/round27/P1-engine/stage_cost.sh`](../analysis/round27/P1-engine/stage_cost.sh) does for the one task big enough to matter.

The trap this rule exists for is exact: the stage that *looks* expensive here is the nine-register panel gather, and it is **0.1%** of a
seed. Porting it — or vectorising it, or buying a GPU for it — would have produced a beautiful result worth nothing.

## The table

| id | lever | device | measured effect | verdict |
|---|---|---|---|---|
| OPT-01 | nine-register panel gather, 118 trigrams × 9 per seed | cpu | 11 140 → 11 151 seeds/s with it compiled out, i.e. 0.1% of the work | rejected |
| OPT-02 | thread count, taken by re-partitioning the lane's worker bands | cpu | six workers 77 870–86 627/s → twelve 124 190/s sustained (1.5×), coverage preserved to the seed: 8.0 h became 5.2 h | adopt |
| OPT-03 | GPU keystream (MT19937 + mod 29), CuPy RawKernel | gpu | 183 965/s on one core → 3.05M–13.9M/s on the GPU, bit-exact 200/200: **1.09× the task** | rejected |
| OPT-04 | compiler flags `-flto -fno-plt -mtune=native` | cpu | 91 000 → 91 000 seeds/s | rejected |
| OPT-05 | remove the per-step beam `memcpy` (double buffer instead) | cpu | 83 622/117 843 → 81 357/115 655 seeds/s at 6/16 threads | rejected |
| OPT-09 | beam width, the decoder's own search budget | cpu | 64: 135 candidates @ 74 995/s → 32: 133 @ 99 178/s (1.32×) → 16: 131 @ 135 896/s (1.81×); best pmax identical at every width | candidate |
| OPT-07 | port the beam decode itself (90.7% of the work) to the GPU | gpu | projected 20–50× aggregate from the measured 65 µs per seed; no kernel written | candidate |
| OPT-08 | the frame: measure → compose → project → slice → log | both | a sweep can no longer start unmeasured | adopt |
| OPT-10 | the DP state: drop the coordinates the constraint determines | cpu | 4.692 s/key (drift + last symbol) → 0.870 s/key (drift mod the period only), identical plaintext and score | adopt |
| OPT-11 | batch independent candidates into one array, advance them together | cpu | 0.870 s/key at K = 1 → 0.02506 s/key at K = 1 024 (34.7×), true key still ranked first | adopt |
| OPT-12 | compute a search's constraint rows lazily, as the search reaches them | cpu | 220 ms → 16.8 ms per candidate keytext (13.1x): a rejected candidate dies by rune 20 and never needs the other 12 936 rows | adopt |

## What each answer means in wall time

The remaining S2 lane is 2.35 × 10⁹ seeds.

| how | seeds/s | wall time |
|---|---|---|
| six threads, before the re-partition | 77 870–86 627 | 7.8–8.3 h |
| twelve threads, taken (OPT-02) | 124 190 | 5.2 h |
| sixteen threads (OPT-02, needs a re-partition) | 104 000–121 800 | 5.4–6.3 h |
| GPU beam port at 20× aggregate (OPT-07) | ~1.6M | ~24 min |
| GPU beam port at 50× aggregate (OPT-07) | ~4.0M | ~10 min |

So "six hours instead of thirty minutes" is **not** a matter of finding the right flag: it is the difference between a CPU dynamic
programme and a GPU one. What is measured today is that everything cheap has been tried and priced — flags, the panel, the copy, the
keystream — and none of them is where the six hours live. OPT-07 is the only lever with the right order of magnitude, and it is a rewrite
with a pass/fail gate already defined: the GPU path must reproduce V1 64/64 vector-exact before it may replace anything.

## Why OPT-02 is blocked rather than adopted

The screen's worker bands are a function of the thread count, and the engine refuses to resume a lane across a different count after a
resume at four threads silently dropped the tail bands and reported 0.2956 coverage against a true 0.4414 (K-INST-339). Taking the 1.42×
therefore needs a re-partition tool that splits each band at its cursor *and* rewrites the per-worker histogram rows and candidate
attribution with it. That is worth doing before the next full-lane run, and is not worth corrupting a 45%-complete lane for in the middle
of one.

## What has never paid here (do not repeat)

- Moving a stage to the GPU without measuring its share first: OPT-03 buys 1.09× while working perfectly.
- Compiler work in place of algorithmic work: OPT-04 and OPT-05 both measured zero.
- Optimising a gather that is already in cache: OPT-01.
- Changing the thread count of a lane that is already running: it re-partitions the bands (OPT-02, K-INST-339).
