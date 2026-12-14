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

## 1a. Fifteen minutes is the budget, and the run is the problem

Measure throughput on a hundred items before launching a sweep. If the projection is over **fifteen minutes**, stop and make it
faster first: the work here is parallel and vectorisable, the machine has sixteen cores, and hours spent waiting buy nothing.

In order of what usually pays:

1. **Fork across cores.** Build the read-only state (the trie, the quadgram table, the ciphertext) in the parent, then
   `mp.get_context("fork").Pool(...)` so children share it copy-on-write. Use `analysis/parallel.py` rather than hand-rolling a
   pool: `parallel_map(fn, items)`.
2. **Vectorise.** One numpy operation over a batch beats a Python loop over the batch; a Python beam with width 4 costs
   microseconds per state, which is the whole cost of a sweep.
3. **Shrink the statistic, not the search.** A cheaper setting is only acceptable if its separation was measured first - see
   EXP-636, where width 4 over 300 runes kept the true keyword first by 5.1 nats at a hundredth of the cost.
4. **Make it resumable**, so an interrupted run is still a result.

Measured once, on this repository's own sweep: single process 244 candidates per second, twenty-one minutes a tier; forked over
twelve cores 1 400 per second, four minutes a tier. The same code, the same statistic, the same answer.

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

## 4a. An audit is finished when its findings are rows, not when it is read

Every finding from an external or internal audit goes into `analysis/audit-findings.jsonl` with a status, and the status decides what it
owes:

| status | what it must carry |
|---|---|
| `fixed` | at least one evidence path that resolves, and a resolution saying what was done |
| `open` | a named next step **and** a cost - an open finding is a plan item, not a shrug |
| `rejected` | the reason it is not a defect; the reason is the deliverable |
| `by-policy` | the policy that makes it correct as it stands |

`analysis/check_audit_findings.py` runs in preflight, and `docs/AUDIT-FINDINGS.md` is generated from the register so the reader's view
cannot drift. The reason this is a rule rather than good manners: a critical finding sat unfixed for weeks while commit messages said
PREFLIGHT_GREEN, because nobody was reading the audit - and a finding that is only in a chat message is a finding nobody owns.

## 5. Publishing

Anything that goes to an external repository is first committed here, with the published text kept under `analysis/` so the
external claim lives beside its evidence. No claim is published that `NOT-CLAIMED.md` contradicts, and a weak null is
explicitly withheld rather than dressed as a result.

## 6. Committing

One increment, one commit, one push to both branches. The commit message states what changed, what was measured, and what
remains open - not a list of files. Records go in with the artifact they cite, so the ledger's pinned hashes stay true.
