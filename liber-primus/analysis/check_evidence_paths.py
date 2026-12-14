#!/usr/bin/env python3
"""Every path the registry pins must be a literal file that exists in this tree.

The 2026-12 big-picture note named the risk precisely: evidence is pinned to paths that a fresh clone cannot resolve, and the class is
invisible until someone tries. Measured in this tree on 2026-12-14, fifteen pinned paths resolved to nothing - six of them glob patterns
(`analysis/lane_191_*`), one a prose description, one a log that was never committed, and six artifacts that the lane script does not
produce. A claim pinned to a glob is a claim pinned to whatever happens to sit there later, and a claim pinned to a missing file cannot
be checked at all.

This gate closes the class instead of cleaning up after it:

  1. no path may contain a glob, a space-separated prose phrase, or a directory;
  2. every path must resolve against the liber-primus root or the repository root, since the ledger has recorded both conventions;
  3. every experiment must pin at least one artifact - an experiment with no artifact is a story, not a run.

    python3 analysis/check_evidence_paths.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")


def src_of(x):
    if isinstance(x, dict):
        return x.get("source") or x.get("path") or ""
    return x or ""


def resolve(path):
    if not path:
        return None
    for cand in (os.path.join(ROOT, path), os.path.join(REPO, path), os.path.join(HERE, path)):
        if os.path.exists(cand):
            return cand
    return None


def main():
    records = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    problems = []
    checked = 0
    no_artifact = []
    for r in records:
        paths = []
        for ev in r.get("evidence") or []:
            paths.append(src_of(ev))
        arts = r.get("artifacts")
        if isinstance(arts, dict):
            arts = [arts]
        for a in arts or []:
            paths.append(src_of(a))
        if r.get("artifact"):
            paths.append(src_of(r["artifact"]))
        paths = [p for p in paths if p]
        if r.get("kind") == "experiment" and not paths:
            no_artifact.append(r["id"])
        for p in paths:
            checked += 1
            if "*" in p or "?" in p:
                problems.append((r["id"], p, "glob, not a file"))
                continue
            if " " in p:
                problems.append((r["id"], p, "prose, not a path"))
                continue
            target = resolve(p)
            if target is None:
                problems.append((r["id"], p, "missing"))
            elif os.path.isdir(target):
                problems.append((r["id"], p, "directory, not an artifact"))
    for rid, p, why in problems:
        print("  RED  %-46s %-52s %s" % (rid, p, why))
    for rid in no_artifact:
        print("  RED  %-46s %s" % (rid, "experiment pins no artifact"))
    total_bad = len(problems) + len(no_artifact)
    print("%d paths checked across %d records; %d problems" % (checked, len(records), total_bad))
    sys.exit(1 if total_bad else 0)


if __name__ == "__main__":
    main()
