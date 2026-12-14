# Audit findings: every one, with a status

Generated from `analysis/audit-findings.jsonl` by `analysis/build_audit_findings.py`. Do not edit by hand.

The rule: **an audit is finished when each of its findings is a row here with a status and checkable evidence**, not when it has been read. `analysis/check_audit_findings.py` runs in preflight and refuses a `fixed` row whose evidence does not resolve, an `open` row with no next step or cost, and a `rejected` row with no reason.

| status | n |
|---|---|
| fixed | 18 |
| open | 5 |
| rejected | 1 |
| by-policy | 1 |

## pass 1 — code audit (2026-12-14)

| id | severity | finding | status |
|---|---|---|---|
| `A1-F1` | critical | analysis/gate_probes.py carried a foreign function from another project with unimported names, so it raised NameError at import: the preflight section could never be green at HEAD while commit messages said PREFLIGHT_... | **fixed** |
| `A1-F2` | high | benchmark/null.py threshold_for accepted segment_len and ignored it, so bars for segments other than 120 runes were systematically wrong. | **fixed** |
| `A1-F3` | high | The oracle took the best of four draws per page for a candidate, while its shuffle null measured one draw: the candidate had four chances against a null with one. | **fixed** |
| `A1-F4` | high | The oracle executed a submitted key module inside its own process via exec_module, which turns every submission into a remote-code-execution request. | **fixed** |
| `A1-F5` | medium | Preflight certified the fork's own ledger and tier-1 reader but not the inherited rig, so a green fork preflight did not mean the inherited decoders and oracle were green. | **fixed** |
| `A1-F6` | medium | Generated front doors were stale (README/PROBLEM/KNOWLEDGE byte-identical to upstream) and the fork declared no dated divergence, against its own PROVENANCE rule. | **fixed** |
| `A1-F7` | low | beam_decode ranks paths by cumulative quadgram sum over a transliteration of variable length (7 symbol runes are digraphs), so at equal cipher depth a digraph-rich path is penalised. | **open** |
| `A1-F8a` | low | score.py advertised '~ -2.2 per quadgram = solid English', a folklore constant that is 1.9 nats away from what this model actually produces, and it said nothing about the scale the project's decoders actually run on (... | **fixed** |
| `A1-F8b` | low | gematria.indices_to_runes wrote `i % N`, so an out-of-range index from a decoder printed a plausible rune and the bug showed up only as a strange score. | **fixed** |
| `A1-F8c` | low | keyword_to_indices parses digraphs greedily, so alternative parses of the same keyword are not covered. | **rejected** |
| `A1-F8d` | low | check_doc_numbers raised a bare KeyError when lane_707_step_rule.json existed but lacked a field, instead of reporting a clean problem. | **fixed** |

## pass 2 — artifact audit (2026-12-14)

| id | severity | finding | status |
|---|---|---|---|
| `A2-PANEL` | high | The 9-register instrument panel was not reproducible on a fresh host (the Welsh corpus was lost), which blocked resuming round 27 on any other machine. | **fixed** |
| `A2-R27` | high | Round 27's HIT-CANDIDATE.json flagged seed 35563892 while STATUS.json reported n_claim_bar_hits: 0; the project had parked the contradiction as unresolved. | **fixed** |
| `A2-BADGE` | medium | The root README's CI badge pointed at the upstream repository's workflow, so the fork displayed someone else's build status while its own argument is 'do not trust, check'. | **fixed** |
| `A2-GNHITS` | medium | The hit counter can diverge from the hits file across a restart, so the same contradiction will reappear the next time the lane is resumed. | **open** |
| `A2-LEDGER` | medium | README's 'start with these four files' sent a newcomer to liber-primus/LEDGER.json, a 172-record snapshot the project's own AGENTS.md calls stale. | **fixed** |
| `A2-SCRIPTS` | medium | 46.7 % of the tree's 1 973 Python files (922) are named nowhere else, so no reader can find them and no gate notices them. | **open** |
| `A2-STATUS` | medium | llms.txt and AGENTS.md said nothing was running with an October date while AUDIT-PLAN called the corpus reads 'running'; one of the two was wrong and nothing could tell which. | **fixed** |
| `A2-SYNTH` | medium | Six round directories carry no SYNTHESIS.md (round10b, 12, 13, 14, 15, 19), including round19 which holds carrying negatives, so a reader cannot enter those rounds. | **open** |

## pass 3 — impact note (2026-12-14)

| id | severity | finding | status |
|---|---|---|---|
| `A3-DANGLING` | high | Evidence was pinned to paths a clone cannot resolve: six globs, one prose phrase, one log never committed, six artifacts the lane never writes, and two rows pinning the string '.'. | **fixed** |
| `A3-DEBT` | high | The note's seven process counts (unmentioned scripts, rounds without a synthesis, front-door lag, reproduce-command coverage, dangling evidence, contradictory rows, state outside the tree) framed the project's real bo... | **fixed** |
| `A3-ORDER` | strategic | The note reported that doublet gaps are serially autocorrelated (z = +3.86 versus a constant rejection coin), concluded that a constant global coin is excluded as a complete mechanism, and proposed change-point segmen... | **fixed** |

## pass 3 — big-picture note (2026-12-14)

| id | severity | finding | status |
|---|---|---|---|
| `A3-LEAN` | medium | The formal core was described as 'kernel-checked, no sorry, minimum axioms' while nothing in the tree rebuilt it, so the project's strongest claim was prose. | **fixed** |
| `A3-MARS` | medium | The Marsaglia lane's 8.73 % coverage rested on per-unit checkpoints living in a gitignored directory, so a fresh clone could not verify that those units were run; the note also recommended finishing it in 19.5 CPU-hours. | **open** |
| `A3-23CLAIMS` | low | Some registry claims carry no evidence pin. | **by-policy** |

## What is still open, as a plan

### `A2-GNHITS` — medium

**Next step.** Apply the patch at the next S2 resume and assert, in the same run, that STATUS's counter equals the line count of the hits file before and after a deliberate restart.

**Cost.** under 1 h at resume

**Why it is still open.** A patch exists (analysis/lane_743_hits_persistence.py) that makes hits append-only per lane and derives the counter from the file; it compiles, and preflight proves that much. It is not applied to the engine, because the engine's data paths are not in this image and a patch that has never run is not a fix.

### `A2-SCRIPTS` — medium

**Next step.** Generate docs/SCRIPTS.md from the tree and the ledger: path, first docstring line, and which claims or experiments cite it - an index, not a summary - and add the file to REPRODUCE.md's header so the reader path is continuous.

**Cost.** 1 h

**Why it is still open.** Measured: analysis/lane_755_integration_debt.py. The proportion grew as lanes accumulated rather than because anything was deleted.

### `A2-SYNTH` — medium

**Next step.** Generate docs/ROUNDS.md as an index (round, files, artifacts, the claims it carries) and write the two SYNTHESIS files that actually carry negatives (round19 first). An auto-generated index is not a synthesis and must say so.

**Cost.** 2-3 h

**Why it is still open.** Measured, not estimated: analysis/lane_755_integration_debt.py counts them from the tree on every run.

### `A3-MARS` — medium

**Next step.** On completion, commit out/ckpt_M as a sha256 manifest with per-(pad, builder, byte-order) completion flags, assemble the results, and replace the 8.73 % coverage claim with the measured final number or the finding.

**Cost.** minutes after the sweep finishes

**Why it is still open.** Partly closed while being measured. The pad itself is now in place and verified (ISO 634 124 288 B, md5 and sha1 matching archive.org, 110/110 inner files matching the CDROM's published SHA-256s, 63 pads hash-verified), the budget is confirmed from the lane's own artifact (19.16 CPU-hours remaining, 21.33 from scratch), and the loader was switched to a byte-invisible memmap so the sweep runs at nproc 12 instead of a memory-capped 3. The sweep is running and checkpoints are being produced; the coverage statement stays open until a manifest of those checkpoints is committed.

### `A1-F7` — low

**Next step.** Measure it: rank plants by cumulative score versus per-quadgram average at three tail lengths, and report which one recovers more true heads at equal power. Change the ranking only if the measurement says so, because every pinned beam artifact would have to be re-derived in the same commit.

**Cost.** 2-3 h, one lane plus re-pinning

**Why it is still open.** Scoped, not dismissed: the audit's own estimate puts the penalty about an order of magnitude below the true-versus-wrong gap in strong-signal regimes, so no gate is at risk - but the magnitude was estimated, not measured, and short or marginal heads are exactly where the project spends its time.

