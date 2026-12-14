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
