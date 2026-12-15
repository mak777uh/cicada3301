"""Record the device matrix and the launch gate: the numbers that decide where a task runs, and the check that makes the decision happen.

Two things are being written down, and they belong together because the second is worthless without the first. The measurement says where a
stage actually runs fastest on this host, and the gate says no long run may start before that is known for its own task. Before this, the answer
was folklore - the GPU is fast, a sweep is long, start it - and the folklore was wrong in the direction that costs the most: the stage everyone
wants to port is 9.2% of a unit, so porting it perfectly buys 1.09x, while the other 90.8% sits on the CPU with no port at all.

What the numbers are, and why they are trusted:

  * CPU, full pipeline, the engine's own bench: 16 886/s on one thread, 92 911/s at six, 148 720/s at twelve, 147 841/s at sixteen. Twelve and
    sixteen are inside noise of each other, so the plateau is real and it is the box, not the code.
  * MT keystream alone, the same generator with the beam and panel stripped out: 183 965/s on one thread. Against a single-thread full pipeline
    of 16 886/s, that is keystream = 9.2% of a unit and beam plus nine-register panel = 90.8%. This is the weight the gate uses, and it is
    measured rather than assumed.
  * GPU, keystream only, CuPy RawKernel emitting MT19937 words and reducing mod 29: bit-exact against the C generator on 200 of 200 seeds, at
    3.05M-13.9M seeds/s depending on how loaded the machine is. That is 17x-75x the stage, and 1.09x the task.
  * Compiler flags: -flto -fno-plt -mtune=native moved nothing (91k against 91k). Recorded so that nobody spends another afternoon on it; the
    build stays at the documented flags.

A correction is part of the record. The first pair of numbers taken today, 13 271/s and 70 112/s at six threads, were not this engine's rates:
the box was compiling a neighbouring repository and both figures were measured under that load. They were withdrawn the same day and replaced by
the clean series above. The lesson is not "remeasure" but "record the load", because a throughput number without its load is not a measurement.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-698-DEVICE-MATRIX", lane="785",
         question="For each stage of the stage-A screen, which device on this host runs it fastest, and what does moving that stage buy the "
                  "whole task?",
         method="The engine's own --bench at 1/6/12/16 threads for the full pipeline; a single-thread build of the keystream generator alone "
                "(mt_only) to split the unit into its stages by difference; a CuPy RawKernel reproducing MT19937 plus the mod-29 reduction, "
                "checked seed-for-seed against the C generator on 200 seeds and timed; and a rebuild under -flto -fno-plt -mtune=native to see "
                "whether compiler work substitutes for any of it.",
         result="The port everyone wants is the small part. CPU full pipeline: 16 886/s (1 thread), 92 911/s (6), 148 720/s (12), 147 841/s (16) "
                "- a plateau at twelve, so the box bounds it. Keystream alone is 183 965/s on one thread = 9.2% of a unit, leaving beam plus "
                "nine-register panel at 90.8%. The GPU keystream is bit-exact 200/200 at 3.05M-13.9M/s, i.e. 17-75x that stage and 1.09x the "
                "task by Amdahl. Compiler flags changed nothing (91k against 91k). The ceiling if the binding stage ran at the fastest measured "
                "rate on any device is 139x, which is what a warp-cooperative beam port would have to approach to be worth writing.",
         verdict="negative", artifact="analysis/lane_785_gpu_keystream.json"),

    dict(id="EXP-699-LAUNCH-GATE", lane="785",
         question="Can the rule 'measure the devices before starting a long run, and slice what exceeds the budget' be enforced mechanically "
                  "instead of by whoever remembers?",
         method="analysis/launch.py: measure the stages it knows on this host, compose them by Amdahl per task, print the projection and the "
                "port ceiling, slice anything over the budget into resumable --seconds runs, log the decision with its arithmetic to "
                "analysis/run-plan.jsonl. analysis/check_launch_gate.py refuses preflight when any script under analysis/ starts the sweep "
                "without the gate and when any logged decision lacks a projection or a slice. tests/test_launch_gate.py exercises the failing "
                "direction of both halves on temporary files. --resume-sweep reads the remaining seeds and the worker count from run/STATUS.json.",
         result="The rule is now enforced, in both directions. The gate on this resume projects 6.65 h for the 2.39e9 remaining seeds at six "
                "threads, reports the 139x ceiling, and slices into 27 runs of 900 s; the six threads come from the checkpoint, so the "
                "morning's regression (a resume at four threads silently dropping the tail bands) cannot be asked for. Ten tests pass, five of "
                "them asserting refusal: a direct --plan call is caught, the --mode sweep spelling is caught, a record without a projection or "
                "over budget without a slice is rejected, and an absent log fails rather than passing vacuously.",
         verdict="negative", artifact="analysis/run-plan.jsonl"),
]

CLAIMS = [
    dict(id="K-INST-341", section=SEC, lane="785", epistemic="established",
         text="On this host the stage-A screen spends 9.2% of a seed on keystream and 90.8% on the beam plus the nine-register panel, so the "
              "keystream is the one stage with a usable GPU port and porting it perfectly buys 1.09x the task: CPU 16 886/s single-thread and "
              "92 911/s at six against 183 965/s for keystream alone, and a bit-exact CuPy kernel at 3.05M-13.9M/s. The overall ceiling, if "
              "the binding stage reached the fastest measured rate anywhere, is 139x.",
         detail="Why established. Each weight is a measured rate, not an estimate: the unit is the engine's own bench and the split is the "
                "difference between that and a single-thread build of the generator with the beam and panel stripped out. The GPU figure comes "
                "from a kernel whose output is compared against the C generator element-wise on 200 seeds, so it is the same stream and not a "
                "lookalike. What it settles: where the work is, which decides what is worth writing - and it retires the assumption that a GPU "
                "port of the obvious stage would change the schedule. What it does not settle: whether the beam and panel can be ported at all. "
                "The 139x figure is a ceiling computed from the fastest measured stage, not a plan; reaching it needs a warp-cooperative beam "
                "with the panel reduction fused, which is a rewrite and is not estimated here. related: EXP-698, K-INST-339, K-INST-340.",
         evidence=["analysis/lane_785_gpu_keystream.py", "analysis/lane_785_gpu_keystream.json",
                   "analysis/device-rates.json", "analysis/launch.py"],
         exp="EXP-698-DEVICE-MATRIX"),

    dict(id="K-INST-342", section=SEC, lane="785", epistemic="established",
         text="No long run may now start unmeasured: analysis/launch.py measures the stages on this host, composes the task by Amdahl, projects "
              "the wall time and the port ceiling, slices anything over 900 s into resumable runs and logs the arithmetic to "
              "analysis/run-plan.jsonl; analysis/check_launch_gate.py fails preflight if a script starts the sweep without the gate or if a "
              "logged decision lacks a projection or a slice, and --resume-sweep takes both the remaining seeds and the worker count from "
              "run/STATUS.json.",
         detail="Why established. The gate has been run: it projects 6.65 h for the remaining 2.39e9 seeds at the checkpoint's six threads and "
                "slices into 27 runs. The check has been run in both directions - on the tree, where it passes, and on temporary files, where ten "
                "tests pass and five of them assert refusal (direct --plan call, --mode sweep spelling, record without a projection, over budget "
                "without a slice, absent log). What it settles: the failure that produced this - a sweep started before anything was measured, "
                "at a cost of hours - is now a preflight failure rather than an operator's lapse, and the thread-count trap is unreachable "
                "because the gate derives the count from the checkpoint. What it does not settle: whether every long run in the project's past "
                "would have passed it; the check governs the tree from now on and does not audit history. related: EXP-699, K-INST-339, "
                "K-INST-341.",
         evidence=["analysis/launch.py", "analysis/check_launch_gate.py", "tests/test_launch_gate.py",
                   "analysis/run-plan.jsonl", "analysis/preflight.sh"],
         exp="EXP-699-LAUNCH-GATE"),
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
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
