"""The machine froze twice under our own sweeps: the budget was measured against throughput and not against usability.

Twelve workers on eight physical cores was the right answer to the question the project asked - "how many workers give the most
throughput" - and the wrong answer to the question it never asked. Next to another project's compiler it saturated the desktop. Throughput is
not the only cost of a run, and this is the first time the difference has bitten hard enough to be recorded as a rule.

So the rule is now a number with an enforcer: `--nproc` is capped at 4 on this host (`LP2_CPU_BUDGET`), long runs go under `nice -n 10`, and
`analysis/check_cpu_budget.py` refuses a launch that would exceed the budget, either because a second run of ours is already inside it or
because the machine's load average is above the ceiling. It never kills anything - stopping a run is a decision, and a gate that kills work
would be a worse failure than the one it prevents.

What this corrects, stated plainly: the plateau measurement (0.099 units/s at twelve workers, 0.100 at fifteen) remains true and is not
withdrawn. It was a measurement of throughput, and it said nothing about whether taking the machine is acceptable. Two numbers, two questions;
the project had only the first and treated it as the second.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-676-CPU-BUDGET-GATE", lane="765",
        question="Can a ceiling on this project's own CPU use be enforced before a launch, rather than discovered when the desktop freezes?",
        method="The budget is an environment variable with a default of four workers and a load-average ceiling of ten. A gate reads"
               " /proc for known heavy scripts of this project, extracts the --nproc each declares, sums them against the budget, compares"
               " the machine's load average with the ceiling, and exits non-zero with a printed reason instead of launching. It is run by"
               " hand before a sweep and by the preflight as a standing check. It never terminates a process.",
        result="Three behaviours verified on the day it was written: with nothing of ours running and load 3.76 it allows up to four"
               " workers; --nproc 12 is refused with the budget and the remedy named; --nproc 2 is allowed. The twelve-worker setting that"
               " the throughput plateau recommended is no longer reachable by accident, which is the point - the plateau measurement stands"
               " as a measurement of throughput and is not withdrawn, but it never spoke to whether taking the machine is acceptable.",
        verdict="pass", artifact="analysis/check_cpu_budget.py"),
]

CLAIMS = [
    dict(
        id="K-INST-323", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="765",
        epistemic="established",
        text="This project now caps its own CPU use at four workers (LP2_CPU_BUDGET) with long runs under nice -n 10, and "
             "analysis/check_cpu_budget.py refuses a launch that would exceed the cap or that starts on a machine whose load average is "
             "already above ten. The previous twelve-worker setting is withdrawn as a default on usability grounds, while the throughput "
             "plateau it was derived from (0.099 units/s at twelve, 0.100 at fifteen) stands as a measurement.",
        detail="Why established. The behaviour is code with three verified cases - allow four, refuse twelve, allow two - and it runs in the "
               "preflight as a standing check rather than as advice in a document. What it corrects is a category error this project made "
               "twice in one day: a throughput measurement was treated as a permission. What it does not do: it cannot stop a run that is "
               "already inside the budget from being heavy, and it deliberately never kills a process, because stopping work is a decision "
               "rather than a check. related: EXP-676, docs/DEVICE-MATRIX.md (the same lesson applied per device).",
        evidence=["analysis/check_cpu_budget.py", "AGENTS.md", "analysis/preflight.sh"],
        exp="EXP-676-CPU-BUDGET-GATE"),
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
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
