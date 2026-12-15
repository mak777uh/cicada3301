"""Preflight check: no long run may bypass the launch gate, and the gate's own decisions must be consistent.

The gate in `analysis/launch.py` only helps if it cannot be stepped around, and the way it gets stepped around is a script that calls the engine
directly. So this check does two things and both are mechanical:

  1. **bypass scan** - any script under `analysis/` that invokes `grind27 --plan` (the sweep path, i.e. the multi-hour one) must be either
     `launch.py` itself or a file that mentions the gate in the same script. A new launcher that forgets the gate fails here rather than
     eight hours later.
  2. **decision audit** - `analysis/run-plan.jsonl` must exist, its newest record must parse, and every record must carry a projected wall time
     and, when that time exceeds the budget, a slice length. A record that says "ran it anyway" without the arithmetic is what this check is
     for.

Not checked: how long a human decides to wait. The gate's job is to make the cost visible and the slicing automatic, not to choose the
operator's patience.

    python3 analysis/check_launch_gate.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG = os.path.join(HERE, "run-plan.jsonl")
GATE = os.path.join(HERE, "launch.py")

SWEEP_CALL = re.compile(r"grind27[^\n]*(--plan|--mode\s+sweep)")
ALLOWED = {"launch.py"}


def scan(where=None):
    offenders = []
    for base, _dirs, files in os.walk(where or HERE):
        if "/round" in base.replace(os.sep, "/") and "round27" not in base:
            continue
        for fn in files:
            if not fn.endswith((".py", ".sh")):
                continue
            path = os.path.join(base, fn)
            if fn in ALLOWED:
                continue
            try:
                with open(path, encoding="utf-8", errors="ignore") as fh:
                    text = fh.read()
            except OSError:
                continue
            if not SWEEP_CALL.search(text):
                continue
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
            if "launch.py" in text or "run-plan.jsonl" in text:
                continue
            offenders.append(rel)
    return offenders


def audit():
    if not os.path.exists(LOG):
        return ["analysis/run-plan.jsonl is missing: no run has ever been through the gate"]
    problems = []
    n = 0
    with open(LOG, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                problems.append("unparseable record in run-plan.jsonl")
                continue
            n += 1
            if "projected_s" not in rec or "budget" not in rec:
                problems.append("record without a projection: %s" % str(rec)[:80])
            elif rec["projected_s"] > rec["budget"] and not rec.get("slice_s"):
                problems.append("record over budget with no slice: projected %.0fs budget %.0fs"
                                % (rec["projected_s"], rec["budget"]))
    if n == 0:
        problems.append("run-plan.jsonl is empty")
    return problems


def main():
    offenders = scan()
    problems = audit()
    for o in offenders:
        print("BYPASS: %s invokes the sweep without the launch gate" % o)
    for p in problems:
        print("GATE: %s" % p)
    if offenders or problems:
        print("LAUNCH GATE: FAIL (%d bypass, %d audit problem(s))" % (len(offenders), len(problems)))
        return 1
    print("LAUNCH GATE: PASS - no bypass found, every logged decision carries its arithmetic and its slice")
    return 0


if __name__ == "__main__":
    sys.exit(main())
