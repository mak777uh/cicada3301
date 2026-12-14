"""The impact plan is now fed by a funnel, not by memory: a new finding cannot exist unscheduled.

The operator's requirement was that the impact-first ordering keep working for audits and tasks that do not exist yet. Prose cannot do that;
a gate can. So two rules became mechanical and both were seen red before they were trusted:

  * an `open` finding must carry a `plan_id` that names a real row in analysis/plan-by-impact.jsonl - checked by
    analysis/check_audit_findings.py, which was shown failing on a finding appended without one;
  * a plan row must have a weight on the fixed scale, at least one optimisation, evidence that resolves, and either hours or a basis that
    literally starts with "blocked" - so "we have not got round to costing it" is an unscored item that fails preflight, demonstrated by
    appending exactly that row and watching the gate fire.

analysis/intake.py is the single door: `intake.py finding` writes a register row and, when the finding is open, an intentionally unscored
plan skeleton so the next green run names what is missing; `intake.py task` writes a scored plan row and refuses a row with no optimisation
or no evidence. Intake refuses an id that already exists, because the files are append-only in practice and history is not edited.

The four open findings are now linked to their rows: the beam length confound to P3-BEAM, the round-27 counter patch to the new P9-GNHITS,
the round19 synthesis to P7-ROUNDS, and the Marsaglia coverage statement to the running P2-MARSAGLIA. With the patch costed at 0.75 h it
lands at the top of the queue at 2.67 per hour - which is the ranking doing its job: a two-line change that removes a class of defect
outranks an eight-hour decoder, and the tie-break paragraph explains why the decoder still leads the sweeps below it.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-665-PLAN-FUNNEL", lane="759",
        question="Does the impact-first ordering survive contact with a finding or a task that did not exist when the plan was written - or"
                 " does it degrade into the order things happened to be noticed in?",
        method="Two mechanical rules were added and each was exercised on a deliberately bad row before being trusted: an open finding with no"
               " plan_id, and a plan row with no hours whose basis does not say blocked. Both were appended to the real files, the gates run,"
               " and the rows removed afterwards. analysis/intake.py was then written as the single entry point for either kind of item and"
               " exercised the same way, creating a finding and its unscored plan skeleton, confirming the plan gate fired, and rolling back.",
        result="Both rules fire and both were seen failing. A finding appended with status open and no plan_id produces 'open but not scheduled"
               " (no plan_id)'; a plan row with hours null and an 'unscored' basis produces 'unscored (no hours, and the basis does not say"
               " blocked)'. Intake creates the pair with one command, and the second row is deliberately unscored so the next run names the"
               " gap instead of accepting the item. After rollback both gates are green again. The four open findings are linked to rows, and"
               " the newly costed round-27 counter patch (0.75 h) enters at the top of the queue at 2.67 per hour.",
        verdict="pass", artifact="analysis/intake.py"),
]

CLAIMS = [
    dict(
        id="K-INST-313", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="759",
        epistemic="established",
        text="Scheduling is enforced, not remembered: an open audit finding must name a plan_id that exists in analysis/plan-by-impact.jsonl,"
             " and a plan row must carry a weight on the fixed scale, at least one optimisation, resolving evidence, and either hours or a"
             " basis beginning 'blocked'. Both rules were seen red on deliberately malformed rows, and analysis/intake.py is the single door"
             " that writes either kind.",
        detail="Why this shape. The failure being prevented is not dishonesty but drift: an audit arrives as prose, its findings are worked in"
               " whichever order they are remembered in, and a finding that nobody costed never gets scheduled - which is exactly what happened"
               " to the critical import bug (A1-F1) while commit messages reported green. Making the link a foreign key means a new finding"
               " cannot exist unscheduled, and making 'unscored' a failing state means a deferral has to be written as one. What this does not"
               " do: it cannot judge whether a weight or an hours figure is honest, only that one is present and on the scale; the weights are"
               " therefore printed in the generated page so a reader can re-rank by re-weighting the file. Not covered: tasks that never enter"
               " intake at all - the funnel binds what passes through it, and nothing can bind what is never written down.",
        evidence=["analysis/intake.py", "analysis/check_audit_findings.py", "analysis/build_plan.py",
                  "analysis/audit-findings.jsonl", "analysis/plan-by-impact.jsonl", "docs/PLAN-BY-IMPACT.md"],
        exp="EXP-665-PLAN-FUNNEL"),
]


def main():
    for e in EXPS:
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_reproduce.py"], check=True)
    subprocess.run(["python3", "analysis/build_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/build_plan.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(["python3", "analysis/check_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
