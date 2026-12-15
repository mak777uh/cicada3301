# This cycle

Generated from `analysis/plan-by-impact.jsonl`, the sweep's checkpoint, `docs/LEAN-LOOP.md` and the gh inbox cursor by `analysis/three_lanes.py`. Do not edit by hand.

Three kinds of research, three currencies, one decision. The program that writes this page reads each lane's state from the artifacts the lane already writes, then scores every pending row the way the impact plan does - weight over hours - and prints the single highest one. A row whose probe has not run is not priced, because an unmeasured row is a wish; a row with no hours is blocked, and blocked rows cannot win either.

## The decision

**`P1-DECODER`** - HARDWARE lane, 0.38 per hour, 8.0 h.

> Run the shipped beam on a V-DELETE plant at three deletion rates and read the recovery. If recovery is at chance, the decoder is the entire problem and the lane is worth its hours; if it recovers, the

The cheapest way to unpriced the board is `P11-LEAN` (0.5 h, LEAN lane): Add the next lemma in the queue (d deletions move the count by at most 2d) and see whether it closes in one sitting. If it does, the incidence law becomes a test rather than an estimate; if it does no

## The three lanes, as the artifacts report them

| lane | currency | state |
|---|---|---|
| WEB | network attention | cursor none recorded, unread: unknown |
| HARDWARE | machine time | a sweep is running (lane S2, exact); its live coverage, rate and candidate counts are in `analysis/cycle-state.json`, which is regenerated every cycle rather than checked |
| LEAN | seconds | 4 excluded classes rest on a theorem, 50 theorems and lemmas, 50 with a pinned footprint |

## What the hardware lane is telling the theorem lane

A candidate file exists, and the numbers move every checkpoint, so they are written to `analysis/cycle-state.json` instead of into this checked page. The reading is unchanged: a construction's near-misses cluster in a statistic, so that stream is the material for a signature test, but only with a calibrated null on the same statistic, which does not exist yet. Recorded, not interpreted.

## Every row, by state

| row | lane | score | hours | state |
|---|---|---|---|---|
| `P11-LEAN` | LEAN | 4.00 | 0.5 | probe pending |
| `P12-STEPPING` | HARDWARE | 1.50 | 2.0 | probe pending |
| `P1-DECODER` | HARDWARE | 0.38 | 8.0 | priced |
| `P6-C17` | WEB | 0.33 | 3.0 | probe pending |
| `P7-ROUNDS` | WEB | 0.25 | 2.0 | probe pending |
| `P10-GPU` | HARDWARE | 0.17 | 12.0 | probe pending |
| `P5-PUBLISH` | WEB | 0.17 | 6.0 | probe pending |
| `P4-CLOCK` | HARDWARE | - | - | blocked: blocked on instrument: probe measured 1 336 959 keys at 0.0782 s per key-page = 1 742 h on this host (analysis/lane_790_clock_probe.json), and EXP-614 |
| `P8-MEDIA` | UNASSIGNED | - | - | blocked: blocked on input: needs the video's path and its properties (duration, fps, resolution), which decide whether frame extraction is a 20-minute job or a |
| `P2-MARSAGLIA` | HARDWARE | - | - | done: done 2026-12-15: the sweep had already finished - 756/756 units, 17 639 963 712 offsets =  |
| `P9-GNHITS` | HARDWARE | - | - | done: done 2026-12-15: counts distinct seeds, reports raw lines beside it, skips a re-scored see |

Live state, regenerated and not checked: `analysis/cycle-state.json`.

Ledger at this reading: 368 established, 138 bounded, 34 open, 55 superseded.

