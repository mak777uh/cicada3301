#!/usr/bin/env python3
"""docs/AUDIT-FINDINGS.md: the register of everything the audits found, generated so it cannot drift.

The rule the operator set is that a future audit enters this register before it is considered read: the finding, a status, and evidence.
Generating the reader's view from analysis/audit-findings.jsonl keeps the two from diverging, which is the failure this project already
wrote a lesson about.

    python3 analysis/build_audit_findings.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "docs", "AUDIT-FINDINGS.md")
sys.path.insert(0, HERE)
from check_audit_findings import load, problems  # noqa: E402

ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "strategic": 4}


def main():
    recs = load()
    bad = problems(recs)
    lines = ["# Audit findings: every one, with a status", "",
             "Generated from `analysis/audit-findings.jsonl` by `analysis/build_audit_findings.py`. Do not edit by hand.", "",
             "The rule: **an audit is finished when each of its findings is a row here with a status and checkable evidence**, not when it "
             "has been read. `analysis/check_audit_findings.py` runs in preflight and refuses a `fixed` row whose evidence does not resolve, "
             "an `open` row with no next step or cost, and a `rejected` row with no reason.", ""]
    counts = {}
    for r in recs:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    lines.append("| status | n |")
    lines.append("|---|---|")
    for k in ("fixed", "open", "rejected", "by-policy"):
        lines.append("| %s | %d |" % (k, counts.get(k, 0)))
    lines.append("")
    audits = []
    for r in recs:
        if r["audit"] not in audits:
            audits.append(r["audit"])
    for audit in audits:
        lines.append("## %s" % audit)
        lines.append("")
        lines.append("| id | severity | finding | status |")
        lines.append("|---|---|---|---|")
        rows = [r for r in recs if r["audit"] == audit]
        rows.sort(key=lambda r: (ORDER.get(r["severity"], 9), r["id"]))
        for r in rows:
            finding = r["finding"].replace("|", "/")
            if len(finding) > 220:
                finding = finding[:217] + "..."
            lines.append("| `%s` | %s | %s | **%s** |" % (r["id"], r["severity"], finding, r["status"]))
        lines.append("")
    lines.append("## What is still open, as a plan")
    lines.append("")
    open_recs = [r for r in recs if r["status"] == "open"]
    if not open_recs:
        lines.append("Nothing.")
    for r in sorted(open_recs, key=lambda r: (ORDER.get(r["severity"], 9), r["id"])):
        lines.append("### `%s` — %s" % (r["id"], r["severity"]))
        lines.append("")
        lines.append("**Next step.** %s" % r["next_step"])
        lines.append("")
        lines.append("**Cost.** %s" % r["cost"])
        lines.append("")
        lines.append("**Why it is still open.** %s" % r["resolution"])
        lines.append("")
    open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("wrote docs/AUDIT-FINDINGS.md: %d findings, %d open, %d problems"
          % (len(recs), len(open_recs), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
