# PROTOCOL — how to work in this repository

What we are after is in `GOAL.md`; what we have established is `docs/POSITIVE.md`; what we tried and failed is
`docs/ELIMINATED.md`; what we do **not** claim is `NOT-CLAIMED.md`; the scars are `LESSONS.md`. This file is the working order
and it changes often. The pattern is adopted from `mak777uh/marfagenez`.

---

## 0. One environment, one command

Everything runs in WSL. Before you trust anything, run the gate:

```bash
wsl -e bash -lc "cd <repo>/liber-primus && bash analysis/preflight.sh"
```

It prints `PREFLIGHT_GREEN: N checks` or names the instrument that is red. Six instruments today: the strict ledger check, the
nine planted-defect probes, the control-gate report, the citation lint, the tier-1 reader (whole-text hash), and the
documented-numbers check.

## 1. Arithmetic before the run

Before an experiment that compares a search against a null, compute what the difference would have to be. If the answer could
not move the number - if the plant gap is smaller than the search's own noise - the experiment is insensitive by construction
and does not get run. When in doubt, run the plant first and quote its gap.

## 2. A control passes three tests

It **fires** where the effect is known present, it **stays silent** where the effect is known absent, and it is **specific** -
it separates the mechanism from anything else producing the same direction. A control that cannot fail is fake. A negative
without a passing control is filed `bounded`, never `established`.

## 3. Where an assertion lives

An assertion has exactly three fates, and no fourth:

| file | what goes there | when |
|---|---|---|
| `docs/POSITIVE.md` | the claim, its evidence paths, the command that reproduces it, and its boundary | confirmed |
| `docs/ELIMINATED.md` | what was claimed, what happened, why, what replaced it | refuted |
| `analysis/map-ledger.jsonl` | the record itself, at level `open`/`unverified` | not yet decided |

Both files are generated from the ledger (`analysis/build_positive.py`), so they cannot drift from it. A claim without a
reproduction command is level `D` and does not belong in POSITIVE. A formula without a boundary is half a record.

## 4. Every claim carries its boundary

Two fields are mandatory in the ledger for any negative: the **power envelope** (the measured gap between a plant the
instrument solves and the null it reports) and **reopens_if** (the concrete observation that would make us redo it). "We found
nothing" without those is not a result.

## 5. Publishing

Anything that goes to an external repository is first committed here, with the published text kept under `analysis/` so the
external claim lives beside its evidence. No claim is published that `NOT-CLAIMED.md` contradicts, and a weak null is
explicitly withheld rather than dressed as a result.

## 6. Committing

One increment, one commit, one push to both branches. The commit message states what changed, what was measured, and what
remains open - not a list of files. Records go in with the artifact they cite, so the ledger's pinned hashes stay true.
