# REPRODUCE — one command, one pin

Pin: `f81bd63` (the commit before this file; the next commit only adds this document). Everything below was run at that pin
from a clean tree, and the numbers quoted are command output, not a summary.

## What you need

| | version | check |
|---|---|---|
| WSL, any recent Ubuntu | — | `wsl -e bash -lc "uname -a"` |
| Python | 3.14.x | `wsl -e bash -lc "python3 -V"` |
| numpy | installed in that interpreter | `wsl -e bash -lc "python3 -c 'import numpy; print(numpy.__version__)'"` |
| git | any | `wsl -e bash -lc "git --version"` |

Do **not** run these on the Windows side: the host interpreter on this machine is broken, and a result from a different
interpreter is a result about a different program.

## One command

```bash
wsl -e bash -lc "cd <repo>/liber-primus && bash analysis/preflight.sh"
```

Expected last line:

```
PREFLIGHT_GREEN: 6 checks
```

Sections, each an instrument that names what did not agree:

| section | what it proves |
|---|---|
| `ledger check (strict)` | 932 records, unique ids, valid levels and verdicts, every pinned evidence hash still true, no claim citing a superseded one |
| `ledger gate probes` | nine planted defects, one per rule the validator claims, all caught - a check that cannot fail is not a check |
| `control gate report` | how many negatives in the ledger show control evidence and which do not |
| `citation lint` | no unknown citation anywhere in the tree |
| `tier 1 reader` | the 1 881-rune plaintext hashes to the committed value, 19 of 19 blocks |
| `documented numbers` | the numbers written in the prose equal numbers recomputed from the artifacts |

## What this gate proves

That the tree is internally consistent: the records match their evidence, the checks can fail, the tier-1 reading still hashes,
and the prose does not quote numbers the artifacts do not produce.

## What it does not prove

That the conclusions are right. The gate is bookkeeping. It says nothing about whether a claim's wording matches its evidence,
nothing about whether a family of ciphers was covered, and nothing about the real LP2 pages, which remain unread. Those
questions live in `NOT-CLAIMED.md` and are answered - or not - in the ledger entries themselves.

## Regenerating the readable faces

```bash
wsl -e bash -lc "cd <repo>/liber-primus && python3 analysis/map_ledger.py build && python3 analysis/build_positive.py"
```

writes `docs/MAP-STATE.md`, `docs/HYPOTHESES.md`, `docs/POSITIVE.md` and `docs/ELIMINATED.md` from the ledger. Never edit those
by hand; they are views.
