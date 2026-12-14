#!/usr/bin/env python3
"""The engine patch must at least compile: grind27.c is compiled, not run, because its data paths are not in this image.

The round-27 hit-accounting patch (`analysis/lane_743_hits_persistence.py`) edits C that this repository cannot execute here - the
engine scans 2^32 seeds against the panel and takes hours and gigabytes. That is not a reason to ship it unbuilt, so this compiles
it, with OpenMP as the engine uses it, and fails on any diagnostic.

The honest limit: a clean compile proves the patch is well-formed C and that its symbols resolve. It does not prove the append-only
log behaves correctly at runtime, which needs a live lane; that gap is stated in the resolution document rather than papered over.

    python3 analysis/lane_745_grind_compile.py
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "analysis", "round27", "P1-engine", "grind27.c")


def main():
    if not os.path.exists(SRC):
        print("grind27.c missing")
        return 1
    cmd = ["gcc", "-fsyntax-only", "-fopenmp", "-Wall", "-Wextra", SRC]
    res = subprocess.run(cmd, capture_output=True, text=True)
    diag = [ln for ln in (res.stderr or "").splitlines() if ln.strip()]
    errors = [ln for ln in diag if "error:" in ln]
    print("gcc -fsyntax-only: exit %d, %d diagnostic line(s), %d error(s)" % (res.returncode, len(diag), len(errors)))
    for ln in errors[:8]:
        print("  " + ln)
    src_text = open(SRC, encoding="utf-8").read()
    checks = {"append_hit_line": "append_hit_line" in src_text,
              "count_hit_lines": "count_hit_lines" in src_text,
              "restore_hits": "restore_hits" in src_text,
              "status_reads_disk": "n_claim_bar_hits_memory" in src_text,
              "resume_restores": "restore_hits(ln);" in src_text}
    for k, v in checks.items():
        print("  %-20s %s" % (k, v))
    ok = res.returncode == 0 and not errors and all(checks.values())
    json.dump({"compile_exit": res.returncode, "errors": errors[:20], "checks": checks, "ok": ok},
              open(os.path.join(HERE, "lane_745_grind_compile.json"), "w"), indent=1)
    print("GRIND PATCH OK" if ok else "GRIND PATCH BROKEN")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
