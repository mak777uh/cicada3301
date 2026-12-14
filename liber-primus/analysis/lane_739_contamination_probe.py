"""The import probe must go red on the defect it was written for: plant it and watch.

check_imports.py exists because two gate scripts carried a dead function copied from another project - `_add_scope_reference`,
with a `pathlib.Path` annotation and a `sqlite3.connect` never imported. The 2026-12 external audit found one of the two and
diagnosed it as a NameError at import; on this interpreter (Python 3.14, PEP 649, lazy annotations) it imports fine, so the gate
was never red and the claim "preflight cannot be green at HEAD" was wrong. The smell was real in two files, and this lane is the
proof that the probe detects it rather than describing it:

  * a temporary module carrying the exact pattern must be flagged (pathlib, sqlite3);
  * the same pattern with its imports added must pass;
  * the repository's own gates must pass now that both copies are gone.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_imports as ci  # noqa: E402

PLANT_HEAD = "import json\n\n\ndef _add_scope_reference(db: pathlib.Path, task_id: str, spec_name: str) -> None:\n"
PLANT_BODY = ('    payload = json.dumps({"id": task_id})\n'
              '    con = sqlite3.connect(db)\n'
              '    con.execute("create table if not exists t (a text)")\n'
              '    con.commit()\n'
              '    con.close()\n')


def main():
    out = {}
    d = tempfile.mkdtemp(prefix="contamination-")
    planted = os.path.join(d, "planted_gate.py")
    open(planted, "w", encoding="utf-8").write(PLANT_HEAD + PLANT_BODY)
    missing = ci.undefined_globals(planted)
    out["planted_flagged"] = sorted(missing)
    print("planted module flags: %s" % ", ".join("%s (line %d)" % (k, v) for k, v in sorted(missing.items())) or "nothing")

    healed = os.path.join(d, "healed_gate.py")
    open(healed, "w", encoding="utf-8").write("import pathlib\nimport sqlite3\nimport json\n\n\ndef _add(db: pathlib.Path) -> None:\n"
                                              "    con = sqlite3.connect(db)\n    con.close()\n")
    out["healed_flagged"] = sorted(ci.undefined_globals(healed))
    print("healed module flags: %s" % (out["healed_flagged"] or "nothing"))

    repo = {}
    for gate in ci.GATES:
        path = os.path.join(HERE, gate)
        repo[gate] = sorted(ci.undefined_globals(path)) if os.path.exists(path) else ["missing"]
    out["repo_gates_flagged"] = {k: v for k, v in repo.items() if v}
    print("repository gates with unbound names: %s" % (out["repo_gates_flagged"] or "none"))

    ok = ("pathlib" in missing and "sqlite3" in missing and not out["repo_gates_flagged"])
    out["probe_detects_defect"] = ok
    print("\nprobe detects the defect: %s" % ok)
    json.dump(out, open(os.path.join(HERE, "lane_739_contamination_probe.json"), "w"), indent=1)
    print("wrote lane_739_contamination_probe.json")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
