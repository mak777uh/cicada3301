#!/usr/bin/env python3
"""Intake: a new audit finding or a new task enters the register and the plan through one command, or not at all.

The rule from the operator is that the impact-first plan must keep working for audits and tasks that do not exist yet. A rule that lives in
prose works until somebody is busy, so the funnel is mechanical: one command writes both rows, and the gates refuse the states that are
really deferrals.

    # a finding from a new audit
    python3 analysis/intake.py finding --id A4-F1 --audit "pass 4 - code (2026-12-15)" --severity high \
        --finding "what was found, in one sentence" --resolution "what it means" \
        --next-step "what to do" --cost "2 h" --plan-id P10-WHATEVER

    # a task with no finding behind it
    python3 analysis/intake.py task --id P10-WHATEVER --title "short imperative title" \
        --buys "what becomes possible, measurably" --weight 2 --hours 3 --hours-basis "estimate: ..." \
        --optimization "how it gets cheaper" --optimization "and how again" --evidence analysis/some_artifact.json

What the gates then demand, so that intake cannot become a dumping ground:

  * an `open` finding must carry `plan_id` naming a row that exists in the plan (check_audit_findings.py);
  * a plan row must have a weight from the fixed scale, a non-empty optimisation list, and evidence that resolves (build_plan.py);
  * a plan row with no hours is allowed only if its basis starts with "blocked" - anything else is an unscored item, and an unscored item
    fails preflight. That is deliberate: "we have not got round to costing it" is the state this machinery exists to make impossible.

Both files are append-only in practice; intake refuses an id that already exists rather than editing history.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(HERE, "audit-findings.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
STATUSES = {"fixed", "open", "rejected", "by-policy"}
SEVERITIES = {"critical", "high", "medium", "low", "strategic"}
WEIGHTS = {"3", "2", "1", "0.5"}


def ids(path):
    if not os.path.exists(path):
        return set()
    out = set()
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.add(json.loads(line)["id"])
    return out


def append(path, row):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def do_finding(a):
    if a.id in ids(REG):
        raise SystemExit("finding %s already exists; intake never edits history" % a.id)
    if a.severity not in SEVERITIES:
        raise SystemExit("severity must be one of %s" % sorted(SEVERITIES))
    if a.status not in STATUSES:
        raise SystemExit("status must be one of %s" % sorted(STATUSES))
    row = {"id": a.id, "audit": a.audit, "severity": a.severity, "finding": a.finding,
           "status": a.status, "resolution": a.resolution}
    if a.status == "open":
        row["next_step"] = a.next_step or "unwritten: name the next step"
        row["cost"] = a.cost or "unknown"
        if not a.plan_id:
            raise SystemExit("an open finding needs --plan-id: a finding with no scheduled row is the state this exists to prevent")
        row["plan_id"] = a.plan_id
    if a.evidence:
        row["evidence"] = a.evidence
    if a.closed_on:
        row["closed_on"] = a.closed_on
    append(REG, row)
    print("appended finding %s (%s)" % (row["id"], row["status"]))
    if a.status == "open" and a.plan_id and a.plan_id not in ids(PLAN):
        # the plan row must exist; create an UNSCORED skeleton so the gate names what is missing rather than silently accepting
        append(PLAN, {"id": a.plan_id, "title": a.title or ("(from finding %s)" % a.id), "buys": a.finding,
                      "yields_reading": a.yields_reading or "no", "weight": 1, "hours": None,
                      "hours_basis": "unscored: fill weight and hours before this can be scheduled",
                      "optimization": ["fill in: how does this get cheaper than the naive run?"],
                      "evidence": ["analysis/plan-by-impact.jsonl"], "register": a.id})
        print("created UNSCORED plan row %s - preflight will stay red until its weight and hours are filled" % a.plan_id)


def do_task(a):
    if a.id in ids(PLAN):
        raise SystemExit("plan row %s already exists" % a.id)
    if str(a.weight) not in WEIGHTS:
        raise SystemExit("weight must be one of %s" % sorted(WEIGHTS))
    if not a.optimization:
        raise SystemExit("a task needs at least one --optimization: how does it get cheaper than the naive run?")
    row = {"id": a.id, "title": a.title, "buys": a.buys, "yields_reading": a.yields_reading,
           "weight": float(a.weight), "hours": a.hours if a.hours else None,
           "hours_basis": a.hours_basis or "unscored: state whether these hours are measured or estimated",
           "optimization": a.optimization, "evidence": a.evidence}
    if a.register:
        row["register"] = a.register
    append(PLAN, row)
    print("appended plan row %s (weight %s, hours %s)" % (row["id"], row["weight"], row["hours"]))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("finding")
    f.add_argument("--id", required=True)
    f.add_argument("--audit", required=True)
    f.add_argument("--severity", required=True)
    f.add_argument("--finding", required=True)
    f.add_argument("--resolution", required=True)
    f.add_argument("--status", default="open")
    f.add_argument("--next-step")
    f.add_argument("--cost")
    f.add_argument("--plan-id")
    f.add_argument("--title")
    f.add_argument("--yields-reading", default="no")
    f.add_argument("--evidence", action="append")
    f.add_argument("--closed-on")

    t = sub.add_parser("task")
    t.add_argument("--id", required=True)
    t.add_argument("--title", required=True)
    t.add_argument("--buys", required=True)
    t.add_argument("--weight", required=True)
    t.add_argument("--hours", type=float)
    t.add_argument("--hours-basis")
    t.add_argument("--yields-reading", default="no")
    t.add_argument("--optimization", action="append", required=True)
    t.add_argument("--evidence", action="append", required=True)
    t.add_argument("--register")

    a = ap.parse_args()
    if a.cmd == "finding":
        do_finding(a)
    else:
        do_task(a)
    print("now run: python3 analysis/check_audit_findings.py && python3 analysis/build_plan.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
