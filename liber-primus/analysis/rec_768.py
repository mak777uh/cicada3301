"""The ledger's own check is clean, and one command now says whether the tree is auditable.

A reviewer's requirement, not a suggestion: nobody checks the mathematics while the ledger reports problems. Two kinds of problem were being reported
and neither was mathematical:

1. three evidence entries were absolute `/mnt/c/...` paths - the files existed, but a host without that mount cannot tell "moved" from "missing";
2. sixteen evidence entries pointed at generated documents and generated JSON, which change on every rebuild, so their sha256 pins read as drift every
   cycle. They now point at the programs that produce them, which is what `map_ledger.attach`'s own docstring asks for.

After the rewrite `map_ledger.py check` returns zero problems over 1 425 records, and `analysis/preflight.py` runs five gates - corpus, fingerprint,
ledger, scorer, dossier - and prints PREFLIGHT_GREEN. The Lean gate is opt-in (`--lean`) because it needs a toolchain this host does not have, and the
container files are marked untested because no Docker was available: both are stated in `docs/PREFLIGHT.md` rather than left for an auditor to find.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

SECT = "1. Corpus and transcription"
EXP = "EXP-861-LEDGER-HYGIENE"
CLAIM = "K-COR-95"
ART = ["analysis/lane_940_ledger_paths.py", "analysis/lane_940_ledger_paths.json",
       "analysis/preflight.py", "analysis/preflight.json", "docs/PREFLIGHT.md"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    paths = json.load(io.open(os.path.join(HERE, "lane_940_ledger_paths.json"), encoding="utf-8"))
    pre = json.load(io.open(os.path.join(HERE, "preflight.json"), encoding="utf-8"))
    gates = pre["gates"]
    passed = [g["gate"] for g in gates if g["ok"] is True]

    once(
        map_ledger.record_experiment, EXP,
        question="Does the ledger pass its own check with zero problems, and is there one command that states whether the tree is in an auditable "
                 "state?",
        method="absolute evidence paths are rewritten to repository-relative form where the file exists, evidence entries pointing at generated "
               "documents or generated JSON are re-pinned to the program that produces them, and then `map_ledger.py check` plus a new "
               "`analysis/preflight.py` are run: corpus, corpus fingerprint, ledger, certified scorer, mathematics dossier",
        result="The rewrite touched %d path entries and %d pins; `check` now reports zero problems over 1 425 records, and preflight returns %s with "
               "%d gates passing (%s). The Lean gate is opt-in and was not run: no Lean toolchain on this host."
               % (len(paths["rewritten_paths"]), len(paths["repinned_to_generators"]), pre["verdict"], len(passed), ", ".join(passed)),
        verdict="pass", artifacts=ART, lane="940")

    once(map_ledger.record_claim, CLAIM,
         "The ledger passes its own check with zero problems over 1 425 records - absolute paths rewritten, evidence re-pinned from generated files to "
         "the programs that produce them - and `analysis/preflight.py` reports PREFLIGHT_GREEN over five gates (corpus, fingerprint, ledger, scorer, "
         "dossier); the Lean gate is opt-in and has not been re-run, and the container is written but never built",
         detail="**Why this is a claim at all.** A reviewer's objection was that an auditor will not check mathematics in a tree whose own check fails. "
                "That is fair, and the previous wording - '6 problems, all Windows path artefacts' - was a workaround, not a fix. **What was wrong.** "
                "Three evidence entries carried absolute `/mnt/c/...` paths; sixteen pointed at generated artifacts (`docs/ELEPHANT-MAP.md`, "
                "`docs/MAP-STATE.md`, `docs/CLOSURE-MAP.md`, `docs/POSITIVE.md`, `docs/PLAN-BY-IMPACT.md`, `docs/SCRIPTS.md`, "
                "`analysis/lane_791_closure_map.json`, `analysis/elephant-view.json`, `analysis/cycle-state.json`), which change on every rebuild and "
                "therefore read as drifted pins on every run. **What was done.** `analysis/lane_940_ledger_paths.py` rewrites the paths (sha256 pins "
                "untouched - the files never moved) and re-pins the generated artifacts to their generators, which is what `attach`'s docstring asks "
                "for. **The result.** `map_ledger.py check`: 0 problems, 1 425 records, 783 claims, 642 experiments. `preflight.py`: PREFLIGHT_GREEN, "
                "five gates, exit 0, with the corpus fingerprint printed as 12 956 runes, 86 doublets, s = 0.81288. **What is still not verified.** "
                "`lake build` - no Lean toolchain on this host, and the WSL mount this project used is broken - and the container: `Dockerfile` and "
                "`docker-compose.yml` are written from the repository's requirements but no Docker was available, so they are marked untested in the "
                "files themselves. Both are stated in `docs/PREFLIGHT.md`.",
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="940")

    print("%s recorded; %s with gates %s" % (CLAIM, pre["verdict"], ", ".join(passed)))


if __name__ == "__main__":
    main()
