"""Our ledger check finally has probes, and they found two holes on the first run.

Adopted from marfagenez's `gate_probes`: a check nobody has seen red is a printed sentence. Nine planted defects were applied to a
copy of the real ledger, one per rule the validator claims to enforce, and the first run produced two holes rather than nine
greens - which is the whole argument for having probes.

Hole one: a malformed evidence entry (the old bare-string shape) did not become a problem, it crashed the validator with
AttributeError from inside frontier(), so a bad record looked like an outage and no other record got checked. Fixed: a non-dict
entry is now reported as "malformed, not a {source, sha256} entry" and the rest of the ledger still gets validated.

Hole two: `check` returned exit 0 whatever it found - it only failed under `--strict` - so every routine run in this project,
including the ones recorded in rec_575 through rec_583, printed "check clean" and exited 0 no matter what. Those runs did print
no problems, so their conclusions stand; but the gate could not have caught one. Fixed: strict is now the default and `--lax`
restores the old behaviour.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-623-LEDGER-GATE-PROBES", lane="apparatus",
    question="The ledger validator is quoted in almost every record as 'check clean'. Has it ever been seen to fail? A check "
             "that has never failed is not evidence that the ledger is sound.",
    method="Nine defects were planted one at a time in a copy of analysis/map-ledger.jsonl and the validator was run on each with "
           "strict semantics: duplicate id; an invalid epistemic level; an established claim with its evidence emptied; an invalid "
           "verdict; an unknown record kind; an evidence source that does not exist; a pinned sha256 that no longer matches its "
           "file; a claim citing a superseded claim through a non-supersede relation; and an evidence entry in the old bare-string "
           "shape. The unmutated ledger is the baseline, and the exit code of a routine (non-strict) run on a broken ledger was "
           "measured separately.",
    result="The first run caught six of nine and crashed on the seventh: a bare-string evidence entry raised AttributeError inside "
           "frontier() instead of being reported, so a malformed record aborted the whole check. It also confirmed that a routine "
           "run exits 0 on a broken ledger - only --strict failed. Both holes were fixed (non-dict evidence is now a reported "
           "problem; strict is the default, --lax restores the old behaviour) and the suite now catches 9 of 9 with zero holes. "
           "The baseline unmutated ledger passes, and the real ledger is never touched: every probe runs on a temporary copy.",
    verdict="pass", artifact="analysis/gate_probes.json")

CLAIM = dict(
    id="K-INST-283", section="6. Instruments and apparatus", lane="apparatus", epistemic="established",
    text="The ledger validator now has planted-defect probes and catches 9 of 9 of them. Its first run found two holes that had "
         "been invisible in every 'check clean' quoted in this project: a malformed evidence entry crashed the validator instead "
         "of being reported, and a routine (non-strict) run exited 0 on a broken ledger. Both are fixed - non-dict evidence is "
         "reported as a problem, and strict exit semantics are now the default with --lax for the old behaviour.",
    detail="Why the earlier 'check clean' lines still mean what they say, and what they never meant. The runs of rec_575 to "
           "rec_583 printed no problem lines, so the ledger was in fact clean at those moments; the second hole only means the "
           "gate could not have told us otherwise. The first hole mattered more: a single malformed record would have aborted "
           "validation of all 930, and the abort would have looked like a tooling accident rather than a bad record. What this "
           "does not cover: the probes test the rules the validator claims, not the rules it should claim - there is still no "
           "check that a negative experiment has a control (analysis/control_gate.py reports that, but does not enforce it), and "
           "no check that a claim's wording matches its evidence. Reopens if: a defect class outside the nine is found in the "
           "ledger and the check stays green.",
    evidence=["analysis/gate_probes.py", "analysis/gate_probes.json", "analysis/map_ledger.py", "analysis/control_gate.py"],
    exp="EXP-623-LEDGER-GATE-PROBES")


def main():
    subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                          "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                          "--lane", EXP["lane"]], check=True)
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
