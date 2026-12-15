# AGENTS — standing orders for this repository

Read this first, then `PROTOCOL.md`, then `PICKUP-HERE.md`. Everything below is a rule that a previous session learned the
expensive way; they are not suggestions.

## 0. The rule that changes every run: fifteen minutes is the budget

Before launching a sweep, sample a hundred items and measure throughput. If the projection is longer than **fifteen minutes**,
do not launch it: optimise first. This machine has sixteen cores, the work here is parallel, and waiting is the one cost that buys
nothing.

- Fork across cores with `analysis/parallel.py::parallel_map`, after building the read-only state (trie, quadgram table,
  ciphertext) in the parent so children share it copy-on-write.
- Vectorise with numpy before hand-writing a loop over candidates.
- A cheaper statistic is allowed only if its separation was measured first (`EXP-636`: width 4 over 300 runes keeps the true
  keyword first by 5.1 nats at a hundredth of the cost).
- Make sweeps resumable: an interrupted run must still be a result.

And the hard limit, which outranks the fifteen-minute budget: **this machine is shared, and it freezes when it is saturated.**

- Never take the whole CPU. On this host `--nproc` is capped at **4** (env `LP2_CPU_BUDGET`, default 4) and every long run goes under
  `nice -n 10`, so the checks and the person at the keyboard keep their cores.
- Check before launching: `python3 analysis/check_cpu_budget.py` reads the load average and the `--nproc` of anything already running,
  and refuses a launch that would exceed the budget.
- The old ceiling of twelve workers was measured against throughput and it was wrong about the machine's usability: twelve workers on
  eight physical cores, next to another project's compiler, is what froze the desktop. Throughput is not the only cost.

Measured: 244 candidates/s single-process (21 min a tier) became 1 400/s forked (4 min a tier), same code, same answer.

## 1. Environment

Everything runs in WSL; the Windows interpreter is broken. One command checks the instruments:

```bash
wsl -e bash -lc "cd <repo>/liber-primus && bash analysis/preflight.sh"
```

It must end `PREFLIGHT_GREEN: 6 checks`. Never quote a result produced outside this environment.

## 2. Every experiment is filed before it is believed

`analysis/map_ledger.py` holds claims and experiments; a claim without an experiment id, an artifact path and an epistemic status
(`established`, `bounded`, `open`, `superseded`, `unverified`) does not exist. A negative without a passing control is `bounded`,
never `established`.

## 3. Validate an instrument on the solved case first

Tier 1 of the sealed C20 book is solved and hash-verified. Any new instrument is run against it before its silence elsewhere is
quoted: an instrument that cannot reproduce what is known is measuring itself.

## 4. Measure the separation of a reward before building a search on it

Score the true answer and a perturbed one with the reward the search will optimise, and report the gap. `LESSONS.md` 9: a
within-word bigram separated at AUC 0.5, and two decoders were built on that coin before anyone measured it.

## 5. A move that consumes no input is not a step

Assert the count: letters out plus interrupters equals printed runes in. `LESSONS.md` 10: a word boundary charged as a
ciphertext step deleted 442 of 1 889 runes while *raising* the score.

## 6. Commit and push every increment

`git push origin HEAD:master HEAD:vibe/lp-audit-2026-12` after each filed increment, with the commit message in
`analysis/COMMIT-MSG-NNN.txt`. Never push a tree where `analysis/preflight.sh` is red.

## 7. What is not claimed

`NOT-CLAIMED.md` is as important as the results. Do not let a null, an instrument fix, or a re-ranking become a decryption.
