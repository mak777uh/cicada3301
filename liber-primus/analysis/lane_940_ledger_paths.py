"""Lane 940 - ledger hygiene: absolute paths out, churning evidence re-pinned to what produces it.

An outside reviewer put it plainly: nobody audits the mathematics while the ledger still reports problems. This lane clears the two kinds the check
was reporting, and neither is a mathematical issue.

1. **Three evidence entries were absolute WSL paths** (`/mnt/c/Users/.../liber-primus/analysis/...`). The files exist; only the prefix is wrong, and
   on a host without that mount the check cannot tell the difference between "moved" and "missing". They are rewritten to the repository-relative
   path the rest of the ledger uses, and the sha256 pin is left alone - the file did not change, only the way it is named.
2. **Eight claims were pinned to `docs/ELEPHANT-MAP.md`**, which is *generated* and therefore changes every time the map is rebuilt - so those pins
   read as drift on every cycle. They are re-pinned to `analysis/elephant_map.py`, the program that produces the row: pinning a log is meaningless,
   and pinning its writer is what the ledger's own `attach` docstring asks for.

Nothing here changes a claim, a number or a status. It makes `map_ledger.py check` return zero problems, which is the precondition for asking anyone
to look at the claims themselves.

    python analysis/lane_940_ledger_paths.py            # report only
    python analysis/lane_940_ledger_paths.py --apply    # rewrite the ledger
"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
OUT = os.path.join(HERE, "lane_940_ledger_paths.json")
CHURNING = ("docs/ELEPHANT-MAP.md", "docs/MAP-STATE.md", "docs/POSITIVE.md", "docs/ELIMINATED.md",
            "docs/CLOSURE-MAP.md", "docs/PLAN-BY-IMPACT.md", "docs/SCRIPTS.md")
GENERATOR = {"docs/ELEPHANT-MAP.md": "analysis/elephant_map.py",
             "docs/MAP-STATE.md": "analysis/map_ledger.py",
             "docs/POSITIVE.md": "analysis/build_positive.py",
             "docs/ELIMINATED.md": "analysis/build_positive.py",
             "docs/CLOSURE-MAP.md": "analysis/lane_791_closure_map.py",
             "docs/PLAN-BY-IMPACT.md": "analysis/build_plan.py",
             "docs/SCRIPTS.md": "analysis/build_indexes.py",
             # generated JSON is a log too: same rule, same reason
             "analysis/lane_791_closure_map.json": "analysis/lane_791_closure_map.py",
             "analysis/elephant-view.json": "analysis/elephant_view.py",
             "analysis/cycle-state.json": "analysis/three_lanes.py",
             "analysis/lane_936_math_dossier.json": "analysis/lane_936_math_dossier.py"}


def relpath(source):
    """The repository-relative form of an absolute evidence path, if that file exists here."""
    marker = "/liber-primus/"
    if marker in source:
        candidate = source.split(marker, 1)[1]
        if os.path.exists(os.path.join(ROOT, candidate)):
            return candidate
    return None


def sha(relative):
    p = os.path.join(ROOT, relative)
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def main():
    apply = "--apply" in sys.argv
    rows = [json.loads(l) for l in io.open(LEDGER, encoding="utf-8") if l.strip()]
    rewritten, repinned = [], []
    for r in rows:
        for e in r.get("evidence") or []:
            src = e.get("source", "")
            if src.startswith("/"):
                new = relpath(src)
                if new:
                    e["source"] = new
                    e["note"] = "absolute path rewritten to the repository-relative form in lane 940; the sha256 pin is unchanged"
                    rewritten.append({"id": r["id"], "from": src, "to": new})
            if src in GENERATOR:
                gen = GENERATOR[src]
                e["source"] = gen
                e["sha256"] = sha(gen)
                e["note"] = ("re-pinned in lane 940 from the generated document to the program that produces it: a generated file changes on every "
                             "rebuild and cannot serve as a pin")
                repinned.append({"id": r["id"], "from": src, "to": gen})
    res = {"rewritten_paths": rewritten, "repinned_to_generators": repinned,
           "records": len(rows), "applied": apply}
    json.dump(res, open(OUT, "w"), indent=1)
    if apply:
        tmp = LEDGER + ".tmp"
        with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp, LEDGER)
    print("%d absolute paths rewritten, %d evidence entries re-pinned to generators, applied=%s"
          % (len(rewritten), len(repinned), apply))
    for r in rewritten:
        print("   path   %s: %s -> %s" % (r["id"], r["from"][-46:], r["to"]))
    for r in repinned:
        print("   pin    %s: %s -> %s" % (r["id"], r["from"], r["to"]))


if __name__ == "__main__":
    main()
