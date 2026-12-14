#!/usr/bin/env python3
"""Every audit finding must have a status, and that status must be checkable.

Three audit passes and two strategy notes landed in December 2026. Their findings were handled one at a time, in prose, in whatever lane
was open - which is how F1 could sit unfixed for weeks while commit messages said PREFLIGHT_GREEN. The rule this file enforces is the one
the operator asked for: an audit is not finished when it is read, it is finished when each of its findings has a row here with a status
and a check.

Statuses, and what each demands:

    fixed       at least one evidence path, every one of which exists in the tree; plus a resolution saying what was done
    open        a named next step and a cost estimate - an open finding is a plan item, not a shrug
    rejected    a resolution saying why the finding is not a defect; the reason is the deliverable
    by-policy   a resolution naming the policy, for classes that are correct as they stand

The gate also refuses a duplicate id and a severity outside the fixed scale, so the register cannot quietly grow two parallel rows for one
finding. Anything an audit finds that is *not* entered here is, by this project's own rule, not addressed.

    python3 analysis/check_audit_findings.py            # check
    python3 analysis/build_audit_findings.py            # regenerate docs/AUDIT-FINDINGS.md
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
REG = os.path.join(HERE, "audit-findings.jsonl")
STATUSES = {"fixed", "open", "rejected", "by-policy"}
SEVERITIES = {"critical", "high", "medium", "low", "strategic"}


def resolve(path):
    for cand in (os.path.join(ROOT, path), os.path.join(REPO, path), os.path.join(HERE, path)):
        if os.path.exists(cand):
            return cand
    return None


def load():
    out = []
    with open(REG, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit("  RED  audit-findings.jsonl line %d is not JSON: %s" % (n, exc))
    return out


def plan_ids():
    """the ids in the impact plan, so an open finding can be required to have a row there"""
    path = os.path.join(HERE, "plan-by-impact.jsonl")
    if not os.path.exists(path):
        return set()
    out = set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.add(json.loads(line)["id"])
    return out


def problems(recs, plan=None):
    bad = []
    seen = set()
    known_plan = plan_ids() if plan is None else plan
    for r in recs:
        rid = r.get("id")
        if not rid:
            bad.append("a record has no id")
            continue
        if rid in seen:
            bad.append("%s: duplicate id" % rid)
        seen.add(rid)
        if r.get("status") not in STATUSES:
            bad.append("%s: status %r not in %s" % (rid, r.get("status"), sorted(STATUSES)))
            continue
        if r.get("severity") not in SEVERITIES:
            bad.append("%s: severity %r not in %s" % (rid, r.get("severity"), sorted(SEVERITIES)))
        if not r.get("resolution"):
            bad.append("%s: no resolution" % rid)
        if r["status"] == "fixed":
            ev = r.get("evidence") or []
            if not ev:
                bad.append("%s: fixed without evidence" % rid)
            for e in ev:
                if not resolve(e):
                    bad.append("%s: evidence does not resolve: %s" % (rid, e))
        if r["status"] == "open":
            for k in ("next_step", "cost"):
                if not r.get(k):
                    bad.append("%s: open without %s" % (rid, k))
            # an open finding that is not in the impact plan is a finding nobody has scheduled, which is the failure this
            # whole register exists to prevent - so the link is required, not encouraged
            pid = r.get("plan_id")
            if not pid:
                bad.append("%s: open but not scheduled (no plan_id)" % rid)
            elif known_plan and pid not in known_plan:
                bad.append("%s: plan_id %r is not a row in plan-by-impact.jsonl" % (rid, pid))
    return bad


def main():
    recs = load()
    bad = problems(recs)
    for b in bad:
        print("  RED  %s" % b)
    counts = {}
    for r in recs:
        counts[r.get("status")] = counts.get(r.get("status"), 0) + 1
    print("%d findings: %s" % (len(recs), ", ".join("%s %d" % (k, counts.get(k, 0)) for k in sorted(STATUSES))))
    if bad:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
