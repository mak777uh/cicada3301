# Front-door corrections — statements this archive made that its own artifacts contradict

**Started 2026-12-14.** This page exists because the project's culture is to leave a withdrawn claim in place with a date and a
reason, rather than to edit it away silently (`docs/ELIMINATED.md`, the superseded rows of `docs/AUDIT-PLAN.md`). Three audits in
December 2026 found that the *front doors* — `README.md`, `llms.txt`, `AGENTS.md` — were not keeping that discipline: they carried
claims that the analysis directories refuted, sometimes in the same file.

Each row states the claim as it was written, what contradicts it, and where the correction now lives.

| # | the claim as written | contradicted by | status now |
|---|---|---|---|
| 1 | `README.md` "The creator": the anti-repeat hardening was "applied softly enough to suggest a **human calligrapher** … **by hand**" | `analysis/round17/SYNTHESIS.md` §2: "applied by a **MACHINE, not by hand**", at ≥0.99 power — and the same README states this one page earlier | corrected in place: **measured** (machine, ≥0.99 power) is separated from **profile** (calligrapher), and the non-identifiability below is cited |
| 2 | `README.md`: authorship is "**un-attributable**, not merely unknown" | the method, not the world: 359 words is below *this* archive's attribution floor, which is what was measured | corrected in place: "below our attribution floor … a statement about the method, not about Cicada" |
| 3 | `README.md`: any further ciphertext statistic could still move the verdict | the channel's own power: pooled MDE **+30 doublets** (α=0.01, power 0.80) — measured today, `analysis/lane_747_doublet_mde.py`; a 5-page excess is invisible at power 0.04 | added as a measured block under "The creator", with upstream's sharper per-page figure (R44/C5, k≈4.3) attributed as theirs and not checked here |
| 4 | `liber-primus/README.md`, `AGENTS.md`, `llms.txt`: "nothing is running" dated to October; `AUDIT-PLAN.md` row 2: corpus reads at 16/17/18 "running" | `ps` on 2026-12-14: nothing running; `AUDIT-PLAN.md` row 2's own text records those reads finished at 56/56 | corrected: status comes from `STATUS-NOW.json`, checked by `analysis/check_status_consistency.py`; row 2 corrected in place with its date |
| 5 | front doors name round 30 / Round 44 / Round 45 / Round 48 as "current" | the tree holds `round1`–`round30` only; upstream has filed 31–49 since this fork's base, and those directories are **not here** | corrected: every front door carries "latest round in this tree: 30" generated from `STATUS-NOW.json`, and the round number is gated against the directories that exist |
| 6 | `PROVENANCE.md`: "a fork that has diverged should say so and date it" — without saying it | 547 commits ahead, 35 behind, dated 2026-12-14 | corrected: `PROVENANCE.md` §1a "Divergence of record" |

## What is deliberately *not* corrected here

* **C20 tier 1 as a solved benchmark.** It is solved, hash-verified and checker-accepted; the caveats about what it does and does not
  prove are in `NOT-CLAIMED.md` §"About tier 1 specifically", not a correction to the result.
* **The OTP-class headline.** Rounds 19–30 moved the instrument inside that class, not the class.
* **Upstream's own front doors.** This fork inherits `README.md`, `PROBLEM.json` and `KNOWLEDGE.json` from `v2026.10.7`; where a
  statement is upstream's and this fork has no measurement of its own, it is left as upstream's, with the fork banner saying so,
  rather than silently rewritten.

## How this page stays honest

Two of its rows are enforced by a gate rather than by care: the status and round rows are checked by
`analysis/check_status_consistency.py` on every preflight, and that guard was seen red before it was green — it caught
`liber-primus/README.md` missing the status pointer on its first run.
