# Round 27 — resolution: the S2 flag on seed 35563892 is genuine, and the counter is structurally zero

**Date:** 2026-12-14 · **Resolves:** `handoff/PARKED-SWEEPS.md` §"Those two files cannot both be right"
**Status:** closed by measurement, not by argument. One seed re-scored under the exact relation; numbers below.

## What was open

Two artifacts in `P1-engine/run/` disagreed, and the project recorded the condition for closing it - *"re-screen seed 35563892
under the exact relation and compare against the stored pmax before resuming the grind"* - and never ran it.

| file | says |
|---|---|
| `HIT-CANDIDATE.json` | lane `S2`, `claim_bar` 7.6341931878728095, hits `[{35563892, 7.6707232992600876}]` |
| `STATUS.json` | `"n_claim_bar_hits": 0`, while its own aggregate `best_pmax` is the same 7.6707232992600876 |

Both files were read for this resolution; the numbers above are copied from them, and the aggregate block of `STATUS.json` is
internally contradictory on its face: a best above the claim bar with a hit count of zero.

## What was measured

`analysis/lane_742_round27_rescore.py` runs the reference pipeline the oracle used (`pyref`, which imports round 25's `runner`
verbatim) on that one seed, three times: with the pairing relation's skip budget (8), with the exact relation's (3), and with no
skips at all.

| decode | pmax | delta vs stored | skips taken | firing register |
|---|---|---|---|---|
| reference preset (`pair`, max_skip 8) | 7.6707232992600876 | **0.00e+00** | 0 | LP1_REAL |
| exact relation (max_skip 3) | 7.6707232992600876 | **0.00e+00** | **0** | LP1_REAL |
| no skips (max_skip 0) | 7.6707232992600876 | **0.00e+00** | 0 | LP1_REAL |

Reading: the C screen's stored number is reproduced to the last digit by the Python reference, so the lane's parity holds and the
stored value is not a transcription error. The optimal decode **takes no skips**, and the relation lives only in the skip budget -
so the decode is relation-invariant *by construction, not by coincidence*, and the head it produces is the same string in all three
runs. The S2 flag is therefore a genuine re-score of that seed, exactly as `HIT-CANDIDATE.json` claims.

## Why `STATUS.json` says zero, structurally

`grind27.c` keeps the hit count in `G_NHITS` (line 724), resets it when a lane starts (`G_NTOP = 0; G_NHITS = 0;`, line 919), and
writes it into `STATUS.json` from that same counter - so within one process the two artifacts cannot disagree.

`load_lane_state()` restores, from `STATUS.json`, the band cursors, `seeds_done`, `n_candidates`, **`best_pmax` and `best_word`**
(lines 871-874) - and nothing else. The hit list is not restored. Now the arithmetic: the hit sits at seed 35 563 892, and worker
0's cursor is 319 436 286, i.e. the seed is **283.9 million seeds behind** the resumed cursor in its own band. A resumed process
never re-examines it, so `G_NHITS` can never become non-zero again, and every subsequent checkpoint writes zero while `best_pmax`
survives through the resume path. The contradiction is what the instrument *must* produce after any restart; it is not evidence
that S2 did not flag the seed.

Minimum restarts needed for this state: one, between the flag and the last checkpoint (2026-09-15 22:24 UTC) - consistent with
`MONITORING.md`, which documents interruptions and resumes as normal operation.

## Consequences

1. **S2 at 44.14 % coverage has no live candidate.** Its only claim-bar crosser is the seed above, whose decode is bit-identical to
   the one the oracle adjudicated **NOISE-CROSSER** on 2026-09-07 (`ORACLE-35563892.md`: stage-A pmax 7.6707, hitfn20 clause 1 FAIL
   at L=240, 4.964 against a 7.384 bar, -2.42σ - the canonical noise signature of a fluctuation that a longer window kills).
2. **Resuming S2 carries no adjudication debt.** There is nothing to adjudicate before the grind restarts.
3. **The counter is the defect, not the flag.** `analysis/lane_743_hits_persistence.py` is the patch that removes the class:
   per-lane append-only `hits_<lane>.jsonl`, written with `fflush`+`fsync` next to the candidate, and `n_claim_bar_hits` in
   `STATUS.json` derived from that file instead of from memory - plus a resume that recomputes `G_NHITS` from it. Compiles clean
   under `gcc -fsyntax-only`; it cannot be *run* here without the engine's data paths, which is stated rather than glossed.

## Reproduce

```bash
wsl -e bash -lc "cd <repo>/liber-primus && python3 analysis/lane_742_round27_rescore.py"
```

The three deltas print as `0.00e+00`, the skip counts as `0`, and `exact_relation_reproduces_flag` as `True` in
`analysis/lane_742_round27_rescore.json`.
