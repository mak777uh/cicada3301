"""Record the impact gate: a long run must now answer to the queue that already existed.

The failure this closes happened today, in this session, and it was not a bug. An inherited lane was made 35% faster - measured, sliced, logged,
verified bit-exact - and only afterwards did the question "is this the work worth spending hours on" get asked, with the answer being no: the
lane serves no plan row, the repo's own ranking puts the persistent hit counter first at 2.67 per hour, and the sweep's best find so far is a
seed the oracle already adjudicated as noise. Optimising the wrong run is the most expensive mistake available here, because it is invisible:
every number comes back green.

The queue that answers the question was already in the tree (analysis/plan-by-impact.jsonl, score = weight / hours, rendered into
docs/PLAN-BY-IMPACT.md). What was missing is that nothing consulted it at the moment of decision. Now analysis/launch.py does.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-704-IMPACT-GATE", lane="786",
         question="Can 'is this the most valuable work available right now' be enforced at the moment a long run starts, instead of being a "
                  "resolution made afterwards?",
         method="The launch gate now reads analysis/plan-by-impact.jsonl, ranks it by weight over hours exactly as docs/PLAN-BY-IMPACT.md does, "
                "and requires every run projected beyond the budget to name the plan row it serves. If the row is not the top of the queue the "
                "gate prints what outranks it and refuses unless the deviation is written down with --justify; a run serving no row at all needs "
                "a justification for that. The decision, the rank, the score and the justification are recorded in analysis/run-plan.jsonl with "
                "the arithmetic. Twenty-three tests cover the gate, nine of them this check.",
         result="Enforced, and it immediately named the truth about today's own work: run against the live queue, the resumed sweep is refused "
                "without a citation because it serves no plan row, and the printed ranking puts P9-GNHITS first at 2.67/h, then P2-MARSAGLIA at "
                "1.00/h, then P4-CLOCK at 0.40/h. The sweep now runs with --serves none --justify recorded beside it, so a reader can see it was a "
                "conscious exception rather than the main line.",
         verdict="pass", artifact="analysis/launch.py"),
]

CLAIMS = [
    dict(id="K-INST-347", section=SEC, lane="786", epistemic="established",
         text="No run projected beyond the launch budget can start without citing the plan row it serves: analysis/launch.py ranks "
              "analysis/plan-by-impact.jsonl by weight over hours, prints the rank and what outranks the cited row, refuses an uncited or "
              "outranked run unless the deviation is written down, and records rank, score and justification in analysis/run-plan.jsonl.",
         detail="Why established. The check is exercised in both directions by nine tests plus a command-line test that asserts exit 5, and it "
                "fired on the first real use: the resumed S2 sweep serves no plan row, the queue's own top is P9-GNHITS at 2.67/h, and the run "
                "now carries that as an explicit exception. What it settles: the ordering question is asked before the hours are spent, which is "
                "where it is cheap, rather than after, which is where this session spent its effort today. What it does not settle: whether the "
                "weights in the queue are right - the gate enforces the ranking, it does not validate it, and the ranking is meant to be argued "
                "with by editing the file, which is why the score is a ratio of two numbers a reader can see. related: EXP-704, K-INST-344, "
                "K-INST-346, OPT-08.",
         evidence=["analysis/launch.py", "tests/test_launch_gate.py", "analysis/plan-by-impact.jsonl"],
         exp="EXP-704-IMPACT-GATE"),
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
    subprocess.run(["python3", "analysis/detach_live_evidence.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
