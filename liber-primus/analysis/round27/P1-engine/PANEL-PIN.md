# Panel pin — the panel is in the tree, and its export verifies bit-exactly

**Date:** 2026-12-14 · **Resolves:** variant (a) of `P1-engine/PANEL-RECOVERY-2026-12-11.md` · **Supersedes nothing**

The December crisis was recorded as "the panel cannot be reproduced on a fresh host", with 8 of 9 registers rebuilt and the Welsh
corpus (CY, 524 561 B, sha256 `4b3fd926…`) lost, which blocks rebuilding by construction because the 9×9 whitening matrix needs all
nine.

That is a statement about **rebuilding**. It is not a statement about **using**, and the difference decides whether R27-S2 can be
resumed here. Measured today, in this tree:

| artifact | bytes | sha256 |
|---|---|---|
| `analysis/round19/I2/models/panel.npz` | 542 922 | `8eaee66ed27f4e88ba2857124deba0b44bcea5fa4617eb94c43a7ac87f41cdf2` |
| `analysis/round27/P1-engine/panel_lm.f32` | 1 756 008 | `1281d840ca2848d5ab032c38428252aca494298229d39e2ccdaf3c574df0ae82` |

And the two are not independent: `pyref.expected_lm_sha256()` recomputes the sha256 of the 9×24389 LE float32 export **from
`panel.npz` itself**, and it equals the sha256 of the committed `panel_lm.f32` to the byte:

```
expected from panel.npz: 1281d840ca2848d5ab032c38428252aca494298229d39e2ccdaf3c574df0ae82
export panel_lm.f32    : 1281d840ca2848d5ab032c38428252aca494298229d39e2ccdaf3c574df0ae82
PIN CONSISTENT: True
```

The panel also loads and carries all nine registers - `EN_MODERN, EN_KJV, LP1_REAL, LATIN, OE, DE, CY, EN_HALFVOWEL, EN_NOVOWEL` -
so the `AD.panel()` path the oracle adjudicates through works on this host today, and the round-27 re-score in
`ROUND27-S2-FLAG-RESOLUTION.md` ran through it.

## What the pin means

* **Variant (a) is now in force.** `panel.npz` and `panel_lm.f32` are the instrument of record. Any host with this tree can run the
  pipeline the oracle uses; no corpus is required. Rebuilding from corpora remains blocked on CY and is a separate task with a
  separate owner - if the Welsh file surfaces, variant (b) reopens, and every Gumbel bar in `sweep_plan.json` would have to be
  re-derived, which is why (b) is not a casual option.
* **Verification is one command**, and it fails loudly if the pin drifts:

  ```bash
  wsl -e bash -lc "cd <repo>/liber-primus && python3 analysis/lane_744_panel_pin.py"
  ```

  It prints both digests, asserts they agree, asserts nine registers load, and exits non-zero otherwise. `analysis/preflight.sh`
  runs it, so a tree in which the panel no longer reproduces cannot be green.
* **What is *not* claimed.** The pin does not restore reproducibility of the *corpora*, and it does not certify that the panel was
  built from the same files as the original if the original's CY differed - it certifies that the artifact we hold is internally
  consistent and is the one the bars were computed against. The 8-of-9 rebuild is recorded as achieved in
  `PANEL-RECOVERY-2026-12-11.md`; the ninth register in the pinned file is whatever the pinned file contains.

## Measured follow-up: one register is still on the pre-pin calibration (2026-12-15)

The pin above settles the **language models**. It does not settle the **calibration**, and the difference is measurable. `engine.dat` takes
its `MU`/`SD` from `vectors.json`'s `constants.panel_mu_n120`, which was written when the vectors were made — before the December rebuild, and
therefore with the *original* Welsh pair. `panel.npz`'s own `cal(120)` now returns the rebuilt one. Eight registers agree to the last digit:

| register | panel `cal(120)` mu | engine mu | delta |
|---|---|---|---|
| eight of nine | identical | identical | 0.00e+00 |
| CY | −1.998041147 | −1.986412658 | +1.16e−02 |

with `sd` 0.060896 against 0.063620. This is the residue of the December crisis, and it is what the nine remaining V1 failures are: the
decode path is bit-exact (`dbeam` 0.000e+00, identical plaintext, pointer, skips and character count) and only `pmax` moves, on exactly the
seeds whose argmax lands on the Welsh register. The stored 64 vectors were made with the pre-pin calibration, so the engine reproduces *them*
and disagrees with the panel — the vectors and `engine.dat` are on one side, the pin on the other.

The operational size of it, measured with `./grind27 --cydiag 200000` (a diagnostic added for this question: it scores every decode under both
Welsh pairs and reports both candidate counts):

```
engine CY (pre-pin):      16 candidates >= 5.0 per 200 000 seeds
alternate CY (the pin):   19 candidates >= 5.0 per 200 000 seeds
decodes whose pmax changes: 26 754 (13.38 %), worst |delta| 0.416, the pinned pair higher on every one
```

The Gumbel prediction is 6.95e−5/seed, i.e. 13.9 per 200 000, so both counts sit inside the K2 band and the null is not in danger. But a
candidate selected at the bar by the engine can score below it when the oracle re-scores through the panel, and that is a violation of "one
instrument" that a resumption's RESULTS must not inherit silently.

Two consistent resolutions, and the choice is a decision rather than a detail:

* **(i) Export the pin into the engine** — regenerate `constants.panel_mu_n120` from `panel.npz::cal(120)` and the 64 reference `pmax` values
  with `pyref`, then rebuild. Engine and oracle become one instrument and V1 goes green by construction. Cost: one export, one `pyref` pass,
  one rebuild. Consequence: the stored vectors change, so their file stops being a historical record and becomes a generated artifact.
* **(ii) Keep the pre-pin CY on both sides** — restore that pair into `panel.npz`'s grid so `cal(120)` returns it again. Cheaper on the engine,
  but it edits the instrument of record and no other length's CY row survives, so the panel would be half-original and half-rebuilt.

Neither is applied here. The measurement is; the decision belongs to the operator.
