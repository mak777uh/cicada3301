# Doublet gap ordering: reproduced, then narrowed (2026-12)

The December impact note reported that the gaps between LP2's doublets are serially autocorrelated and concluded that a constant
global rejection coin is excluded as a complete mechanism, that the signal leans towards key structure rather than an output filter,
and that the decisive next step is change-point segmentation with plant-calibrated power.

All three parts were recomputed here from this tree's corpus (`nc.unsolved()`, 12 956 runes, 86 doublets, 85 gaps). The headline
reproduces exactly. The two inferences do not survive.

## What reproduces

| statistic | corpus | null | result |
|---|---|---|---|
| ac1 Pearson | +0.384 | global coin −0.014 ± 0.100 | **z = +3.97**, 0/300 chains reach, p = 0.0033 |
| ac1 Spearman | +0.270 | global coin −0.011 ± 0.108 | z = +2.71, 2/400 reach |
| gap mean / var | 150.8 / 20 291 | 150.6 / 22 738 | in range |
| doublet-rune uniformity | χ² 23.0 / 28 df | 28.4 ± 7.5 | in range |
| triples | 0 | 0.6 [0, 3] | in range |
| doublets straddling a page boundary | 0 of 54 | — | concatenation clean |

The note's +3.86 with 0/600 is the same measurement; the difference is Monte-Carlo noise. The doublet-rune χ² is 23.0 here against the
note's 26.0 — same conclusion, different expected-count convention (uniform 86/29 here), recorded so the two numbers are not mistaken
for a conflict.

## What is not new

That a *single global* coin cannot be the whole mechanism is already on record: `K-INST-142` measured per-block doublet rates from
0.232 % to 1.004 % with χ² = 301 on 9 df. The note's headline is a second statistic on an established fact. What is genuinely new is
the **ordering** of the gaps — and that is where the measurement thins out.

## What does not survive

Four controls, each adding freedom the note's null does not have (`analysis/lane_751`, `lane_752`):

| control | Pearson z | Spearman z |
|---|---|---|
| A — one global coin (the note's null) | +3.97 | +2.71 |
| B — one coin per 10-block section (fitted) | +2.50 | +1.94 |
| C — one coin per page, 57 pages (fitted) | +3.14 | +1.81 |
| A, gaps winsorised at 95th pct (400 runes) | +3.11 | — |
| A, gaps capped at 300 runes | +2.69 | — |
| C, gaps capped at 300 runes | +1.94 | — |
| D — 20 000 in-place permutations | +3.80, p = 0.00035 | — |

Two further facts point the same way:

- **A model-free ordinal test is not significant.** Counting consecutive gap pairs that land on the same side of the median gives
  49 of 84 against 41.5 expected, permutation p = 0.063. This test needs no generative model at all.
- **The excess is not book-wide.** First half ac1 +0.514 (z = +3.82 global, +2.85 page-fitted); second half +0.173 (z = +1.36, +0.99).
  One dense region, not a regime.

So the ordering residue is 1.9–3.1 σ depending on which null and which statistic is chosen, disappears under the combination of honest
page heterogeneity and capping, and has a first-half concentration. That is **suggestive, not established** — filed as `K-INST-305`
(bounded), not as a foothold.

The note's inference that this "leans towards key structure rather than an output filter" is not supported by anything measured: a
page-level rate difference is equally consistent with pages carrying different content.

## The proposed decisive test cannot decide

The note's own discipline — plant-calibrated power before believing a boundary — is what closes its proposal (`analysis/lane_750`,
`lane_753`). Poisson binary segmentation, bar at the 95th percentile of the largest LLR on constant-rate chains:

| stream length | doublets | bar | power (4 implanted boundaries) | boundaries invented / chain |
|---|---|---|---|---|
| 12 956 (LP2) | 86 | 5.3 | **0.32** | 1.8 |
| 25 912 | 172 | 5.3 | 0.62 | 3.4 |
| 51 824 | 344 | 5.2 | 0.94 | 4.4 |
| 103 648 | 688 | 4.4 | 1.00 | 5.4 |

Planted contrast 0.06 / 0.34 / 0.10 / 0.40 / 0.16 rejection strength across five sections. At LP2's event count the detector misses
two-thirds of even that contrast and invents nearly two boundaries per constant-rate chain — so the corpus result (0 boundaries at the
same bar) carries no information, and neither would a positive one. Eighty percent power needs about 344 doublets, i.e. roughly
51 800 runes. LP2 holds 87; the whole book including the solved pages holds about 98.

Filed as `K-INST-306` (established, as a property of the instrument). Regime segmentation by doublet density is **closed for this
corpus**, not queued.

## The one-degree-of-freedom test, run

A fixed predictor costs one degree of freedom instead of many, and 86 events can pay for one. The predictor worth paying for is the
F-rune — the plaintext's word boundary: if the suppression is driven by key or text structure rather than one global coin, dense-F
regions are where the rate should move, and that prediction is fixed before the data speak.

Poisson score statistic, 51 windows of 250 runes, doublet count against standardised F density of the same window, bar from constant-rate
chains (`analysis/lane_754`):

| chain | mean z | detection at the 5 % bar |
|---|---|---|
| corpus | **+0.39** (p = 0.348) | — |
| plant, strong (F weight 6.0 / 2.0 %, p_keep 0.34 / 0.10) | +4.73 | **1.00** |
| plant, medium (4.5 / 2.8 %, 0.24 / 0.15) | +1.15 | 0.28 |
| plant, weak (4.0 / 3.2 %, 0.20 / 0.17) | +0.26 | 0.04 |

The plant is one latent section label driving both the F weight and the rejection strength — exactly the alternative the test is aimed at.
A first version coupled the rate to an independent reference chain's F density and produced zero response even at k = 20, because the
covariate in the generated chain was then independent of the plant by construction; that version is discarded and the reason recorded.

So a **strong** co-modulation of word-boundary density and repeat tolerance is excluded at power 1.00, and the medium and weak versions
are below this corpus's resolution. Filed as `K-INST-307` (bounded). This is the honest shape of the answer: not "no structure", but
"no structure of this kind stronger than the medium contrast".

## What would reopen it

1. A longer stream of the same statistics (about 51 800 runes). Nothing in this tree provides it.
2. A **predictor other than F density** — page position, section labels, plaintext-derived features of the solved pages — under the same
   plant-calibrated bar. One predictor at a time; a free-form search pays the cost measured in `lane_753`.
3. Key or plaintext structure that *predicts* density in advance, not density that is fitted after the fact.

Reproduce: `python3 analysis/lane_751_doublet_ordering_controls.py`, `lane_752_doublet_ordering_robustness.py`,
`lane_750_doublet_change_points.py`, `lane_753_change_point_power_curve.py` (7.7 s after the exact O(1) rejection transition replaced
the inner rejection loop).
