# Verification debt: evidence this tree cannot check

The registry's rule is that a claim is admissible only if its evidence is a file a reader can open. Two audits in December 2026 named the
same risk in two ways — pinned paths that a fresh clone cannot resolve, and the 692 KB of lane state living outside version control — and
the class is invisible until someone tries to resolve every pin. This file lists what does not resolve, what it would cost to close, and
what is now enforced so the class cannot grow back.

Measured 2026-12-14 (`analysis/lane_755_integration_debt.py`, `analysis/lane_755_integration_debt.json`): **15 pinned paths in 14 rows**
resolved to nothing. Two further classes surfaced in the same pass: six rows pinned a **glob** (`analysis/lane_191_*`), which is a pin to
whatever happens to sit there later, and two rows pinned the string `.`.

## Closed on the day (nothing owed)

| row | what was wrong | what it is now |
|---|---|---|
| `K-COR-01`, `K-COR-05`, `K-COR-08`, `K-COR-09`, `K-COR-10`, `K-STAT-02`, `K-STAT-10` | glob pins, no artifact | the lane script plus its **captured stdout** (`analysis/lane_*_*.out.txt`), produced by running it — three lanes, seconds each |
| `K-COR-06`, `K-COR-07` | `.` pinned as evidence | dropped; the real artifacts remain |
| `K-EX-16` | pinned a `.log` never committed | the lane script, which is the reproduction recipe |
| `K-EXT-11` | pinned a prose phrase | `analysis/lane_239.json` and a committed crop |
| `K-INST-265`, `K-INST-267`, `K-INST-270` | one or two JSONs the lane never writes | the lane `.py`, with the rest of the row's artifacts intact |
| `K-EX-41` | `lane_439_deep55.json` absent | the lane script plus the corpus climb it is applied to |

The three lanes whose output was captured print to stdout rather than writing JSON, which is why the pin could not resolve: the script
was there, the file was never produced. Capturing the output costs seconds and turns a dead pin into a checkable one.

## Owed: output that does not exist and cannot be regenerated cheaply

| row | lane | why the artifact is absent | cost to close |
|---|---|---|---|
| `K-EX-35` | `lane_415_cribdrag.py` | output never committed | crib drag over every unsolved block, minutes to an hour |
| `K-EX-41` | `lane_439_deep55.py` | 8 000 restarts × 10 sweeps × 5 shuffles on one block | hours |
| `K-INST-265` | `lane_663_tail_words.py` | tail segmentation by the 4 603-word trie, four substitutions | tens of minutes |
| `K-INST-267` | `lane_667_tail_prefix.py` | hashes every tail prefix, four substitutions at the wildcards | tens of minutes |
| `K-INST-270` | `lane_677_tail_cluster_triples.py` | 71 million hashes over the two damaged clusters | hours |
| `K-EX-16` (bounded) | `lane_gpu_twooffset.py` | GPU DP, output not committed | GPU time |

`K-EX-35` is **demoted to unverified**: the missing artifact was that row's only evidence. The others keep their epistemic status because
the missing file is one of several, and each now carries the lane script so a reader can re-run it — but the honest reading of those rows
is "the script exists, the output does not, and the number in the text is the author's report of a run nobody can re-open".

## Now enforced, so this cannot recur silently

`analysis/check_evidence_paths.py`, run in `analysis/preflight.sh`, fails when any pinned path is a glob, a prose phrase, a directory, or
does not resolve against the liber-primus root or the repository root — and when an experiment pins no artifact at all. That is the same
move the project made for imports (`check_imports.py`), generated numbers (`check_doc_numbers.py`) and status prose
(`check_status_consistency.py`): a rule that is cheap to obey and impossible to violate by accident.

## The remaining, unclosable part

Command coverage, measured two ways because the two readings differ by twelve points: **160 of 444 experiment rows (36 %)** name an
existing script in their text, and **51 more pin a script among their artifacts**, so **48 %** carry a runnable command — which is what
the December note's "49 %" was measuring — and 233 rows carry neither. Editing those rows by hand would be rewriting history to look
tidy, so the gap is closed from the reading side instead: `docs/REPRODUCE.md` is generated from the ledger and lists every experiment
with its artifacts, their sha256 and the command that re-pins them. A reader can verify any pin without a command having been written
into the row that made the claim.
