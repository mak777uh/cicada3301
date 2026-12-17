# Preflight: what "this tree is in an auditable state" means, and what has actually been run

A reviewer's point, taken as a requirement: *reproducibility is the law, and nobody checks the mathematics while the ledger reports problems.* This
page is the gate, its current status, and - the part that matters - the things in it that have **not** been verified.

## The command

```bash
python analysis/preflight.py           # every gate that needs no Lean toolchain
python analysis/preflight.py --fast    # corpus, fingerprint, ledger only
python analysis/preflight.py --lean    # adds `lake build` over lean/lp2 (minutes, needs a toolchain)
```

Exit code 0 only on `PREFLIGHT_GREEN`. The result is also written to `analysis/preflight.json` with one line per gate.

## The gates

| gate | what it asserts | how it fails |
|---|---|---|
| `corpus` | `analysis/corpus_canonical.py` loads 12 956 runes in 55 pages with 86 doublets | a changed transcription, a truncated page, a different alphabet |
| `fingerprint` | the filter strength recomputed from the corpus is 0.81288 at those counts | any corpus change that moves the adjacent-repeat count |
| `ledger` | `map_ledger.py check` reports **zero** problems, evidence pins included | a broken pin, a bad status, a claim citing something it superseded |
| `scorer` | the certified instrument still separates: English plant −2.965, uniform −3.995, raw ciphertext −4.004 | a scorer or loader regression, which would silently invalidate every negative |
| `dossier` | `docs/MATH.md` regenerates: monogram χ², lag-1 z, the Lean theorem inventory | a number in the mathematics drifting away from its artifact |
| `control` | the instrument still reads a real plaintext and calls the corpus noise: the front matter's mirror page scores ≥ −3.30, the same runes straight ≤ −3.80, the corpus ≤ −3.90 | a broken scorer, a swapped alphabet or a corrupted transcription, which would silently weaken every negative in the tree |
| `lean` | `lake build` over `lean/lp2` succeeds | a proof breaking; needs a Lean toolchain, so it is opt-in |

## Status on the development host (2026-12-17)

```
  corpus      pass canonical: 12956 runes in 55 pages, 86 doublets
  fingerprint pass 12956 runes, 86 doublets, filter s = 0.81288
  ledger      pass checked 1425 records (783 claims, 642 experiments)
  scorer      pass references: english -2.965  uniform -3.995  raw ciphertext -4.004
  dossier     pass monogram chi2 26.4 p 0.553; lag1 0.00664 z -17.4; lean theorems 84
  control     pass positive control: mirror -3.073 (>= -3.30), straight -3.973 (<= -3.80), corpus -4.004 (<= -3.90)
PREFLIGHT_GREEN  (6 gates, 0 failed, 0 skipped; the Lean gate was not requested (--lean))
```

The ledger gate used to report problems, and the earlier note - "6 problems, all Windows path artefacts" - was a workaround rather than a fix. Both
causes are now gone, and `analysis/lane_940_ledger_paths.py` records what was done:

- three evidence entries were absolute `/mnt/c/...` paths; they are repository-relative now, with the sha256 pins untouched (the files never moved);
- sixteen evidence entries pointed at **generated** documents - `docs/ELEPHANT-MAP.md`, `docs/MAP-STATE.md`, `docs/CLOSURE-MAP.md`,
  `analysis/lane_791_closure_map.json` - which change on every rebuild, so their pins read as drift every cycle. They now point at the program that
  produces them, which is what the ledger's own `attach` docstring asks for.

## What has not been verified

1. **The Lean gate.** No Lean toolchain was installed on the host that ran the green line above, and the WSL mount this project used earlier is
   broken. `lake build` has therefore not been re-run this cycle, and no document here claims it has. The proofs themselves are in `lean/lp2` with
   their footprints in `lean/lp2/AXIOMS.txt`; `--lean` is how to check them.
2. **The container.** `Dockerfile` and `docker-compose.yml` exist and are written from the repository's requirements, but **no Docker was available**,
   so the image has never been built. They are marked untested in the file itself. Until someone runs `docker build -t lp2-audit .`, the container is a
   proposal, not a guarantee.

Both are stated here rather than discovered by an auditor, which is the point of the page.
