#!/usr/bin/env python3
"""The status of the project must live in one machine-readable place, and the prose must agree with it.

The external audit of 2026-12 found the same class of drift the project already wrote PARKED-SWEEPS about, mirrored: `llms.txt` and
AGENTS.md said "nothing is running" with an October date, while `AUDIT-PLAN.md` row 2 called the corpus reads at 16/17/18 "running"
even though its own text records them finished at 56/56. One of the two was wrong and nothing could tell which.

`STATUS-NOW.json` is the single source of truth. This check enforces, and fails loudly:

  1. the JSON exists, parses, and has an `as_of` date;
  2. every document carrying a `STATUS-NOW:` marker carries the *same* date as the JSON;
  3. the row of AUDIT-PLAN.md that names a sweep as running may not say "running" while `running` is empty in the JSON - the exact
     contradiction that was found;
  4. `llms.txt` and AGENTS.md must mention the JSON, so a reader lands on the machine-readable file rather than a paragraph.

    python3 analysis/check_status_consistency.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                     # liber-primus
REPO = os.path.dirname(ROOT)                     # repository root
STATUS = os.path.join(REPO, "STATUS-NOW.json")
DOCS = [os.path.join(REPO, "llms.txt"), os.path.join(REPO, "AGENTS.md"), os.path.join(ROOT, "README.md")]
AUDIT_PLAN = os.path.join(ROOT, "docs", "AUDIT-PLAN.md")
RUNNING_ROW = re.compile(r"^\|\s*\d+\s*\|.*\|\s*running\s*\|", re.IGNORECASE)


def main():
    bad = []
    if not os.path.exists(STATUS):
        print("  RED STATUS-NOW.json is missing")
        return 1
    data = json.load(open(STATUS, encoding="utf-8"))
    as_of = data.get("as_of")
    if not as_of:
        bad.append("STATUS-NOW.json has no as_of date")
    running = data.get("running", [])

    markers = {}
    for path in DOCS:
        if not os.path.exists(path):
            bad.append("%s: missing" % os.path.relpath(path, REPO))
            continue
        text = open(path, encoding="utf-8").read()
        for m in re.finditer(r"STATUS-NOW:\s*(\d{4}-\d{2}-\d{2})", text):
            markers[os.path.relpath(path, REPO)] = m.group(1)
        if "STATUS-NOW.json" not in text:
            bad.append("%s: does not point at STATUS-NOW.json" % os.path.relpath(path, REPO))
    for name, date in markers.items():
        if date != as_of:
            bad.append("%s: marker date %s != STATUS-NOW as_of %s" % (name, date, as_of))

    if not running and os.path.exists(AUDIT_PLAN):
        for i, line in enumerate(open(AUDIT_PLAN, encoding="utf-8"), 1):
            if RUNNING_ROW.match(line):
                bad.append("AUDIT-PLAN.md:%d calls a lane 'running' while STATUS-NOW.running is empty: %s"
                           % (i, line.strip()[:90]))

    # the round the front doors claim must be the round the tree actually holds, and every door must say it
    rounds = []
    for name in os.listdir(os.path.join(ROOT, "analysis")):
        m = re.fullmatch(r"round(\d+)", name)
        if m:
            rounds.append(int(m.group(1)))
    latest = max(rounds) if rounds else None
    claimed = data.get("latest_round_in_tree")
    if latest is not None and claimed != latest:
        bad.append("STATUS-NOW.latest_round_in_tree is %r but the tree contains round%d" % (claimed, latest))
    if latest is not None:
        phrase = "latest round in this tree: %d" % latest
        for path in DOCS:
            if not os.path.exists(path):
                continue
            if phrase not in open(path, encoding="utf-8").read():
                bad.append("%s: does not carry %r" % (os.path.relpath(path, REPO), phrase))
        print("round check: tree holds round%d, %d round director%s" % (latest, len(rounds), "y" if len(rounds) == 1 else "ies"))

    print("as_of %s, running %d, docs pointing at it: %d" % (as_of, len(running), len(DOCS) - 0))
    if bad:
        print("status drift:")
        for b in bad:
            print("  " + b)
        return 1
    print("status consistent across STATUS-NOW.json, llms.txt, AGENTS.md, liber-primus/README.md and AUDIT-PLAN.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
