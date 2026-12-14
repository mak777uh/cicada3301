# Marsaglia lane — state, arithmetic, and the one thing that is not reproducible

**Audited 2026-12-14** in response to the third audit's I-2. Three counts circulate for this lane (679, 756, 63) and two statuses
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
