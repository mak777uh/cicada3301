# Fork divergence — mak777uh/cicada3301

Dated notice, as `PROVENANCE.md` §1 asks of a fork that has diverged. Every number below was measured on 2026-12-14 with
`git rev-list --left-right --count upstream/master...HEAD` and `git log`, not remembered.

| | |
|---|---|
| Base | `Dukotah/cicada3301` @ `f08b20b` — "Provenance: re-pin trust surface for v2026.10.7", 2026-10-07 |
| Diverged | 2026-10-07 (first commit not in `upstream/master`) |
| Ahead | **547** commits |
| Behind | **35** commits; latest upstream is `a571a66` "C17: rev2 stage at sealed seeds handed to independent verification (#31)", 2026-12-13 |
| Branch pushed | `master`, mirrored to `vibe/lp-audit-2026-12` |

## What this fork adds

1. **C20 tier 1 solved**, `analysis/c20/` — 1 881 runes, sha256 `132773a4…a8eecdd`, 19 of 19 committed blocks, key `MARIGOLD`
   with 51 duplications in the key stream. The upstream checker accepts it (`exit 0`); `analysis/c20/read_tier1.py` rebuilds it
   from the printed runes and a published spec, with none of this fork's analysis code.
2. **A formal core in Lean 4**, `lean/lp2/` — `strict_keyskip_cannot_print_corpus` (strict filter excluded combinatorially) and
   `any_plaintext_fits_corpus` (any plaintext is compatible under a free key), both kernel-checked. Corpus facts via
   `native_decide`, declared as such.
3. **A knowledge ledger**, `analysis/map-ledger.jsonl` — 958 records (533 claims, 425 experiments), append-only, each claim with
   an epistemic status, an experiment id and a pinned artifact; `docs/POSITIVE.md`, `docs/ELIMINATED.md` and `docs/MAP-STATE.md`
   are generated from it.
4. **Instrument discipline**, `analysis/preflight.sh` — 12 checks, including nine planted defects against the ledger validator,
   the inherited rig's solved pages, the oracle self-test, the plant-and-recover gates, and a check that the runtime rule is still
   in the tree. `NOT-CLAIMED.md`, `LESSONS.md`, `PROTOCOL.md`, `AGENTS.md`.
5. **A screened key sweep for the withheld C20 tiers** — calibrated on the solved tier (the true keyword ranks first by 1.7 nats at
   full width, 5.1 nats at sweep speed), forked over cores: 312 976 words a tier in four minutes. Both withheld tiers come back
   empty at the top of the impostor band (`K-INST-293`).

## Running

Nothing long-lived is running as of 2026-12-14 20:00 UTC: the two-stage keyword sweeps for C20 tiers 2 and 3 finished, and their
logs are `analysis/lane_735_tier{2,3}.log`.

## Stale upstream front doors — read this before believing them

`README.md`, `PROBLEM.json` and `KNOWLEDGE.json` are inherited from `v2026.10.7` and have **not** been regenerated. Concretely:
`KNOWLEDGE.json` still states that no from-scratch independent re-read exists, and `PROBLEM.json` still lists items this fork's
ledger has closed. The authoritative state of this fork is `docs/MAP-STATE.md` (generated) and `docs/POSITIVE.md`; the inherited
front doors are kept for provenance, not for guidance. A banner at the top of `README.md` says the same thing in one line.

## Credit

The negative map, the oracle's framing, the sealed C20 benchmark and the provenance discipline are upstream's. The instruments
above, the formal core and the tier-1 solve are this fork's; `hall of fame` credit for the instrument fixes upstream accepted is
recorded in `analysis/`.
