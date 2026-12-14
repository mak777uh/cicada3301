"""Two things made mechanical: the probe before the work, and the catalogue of optimisations.

The audits in this repository converged on one habit without ever enforcing it. The beam-ranking probe took two minutes and retired a
three-hour lane; the loader-equivalence probe retired a rewrite of the sweep and made it trustworthy at the same time; the score-anchor
measurement retired a folklore bar that was two nats off. Three for three, and all three were what a careful reader did before starting
rather than a step in any plan.

A habit that pays three times out of three should not stay a habit. So `analysis/plan-by-impact.jsonl` now requires a `probe` on every row -
the smallest measurement whose outcome decides whether the row deserves its budget - and `analysis/build_plan.py` refuses a row without one,
with `tests/test_probe_gate.py` checking the refusal in both directions. `analysis/probe.py` runs the accounting: `--outcome retired` removes
the row, because an item whose probe made it unnecessary is not pending work, it is done.

The second half of the same request was what the literature offers for the CPU and GPU work here. That became `docs/OPTIMIZATIONS.md`, split
deliberately into what was measured on this host and what is only reported elsewhere, because in this project the difference between a
measurement and a technique is the difference between a number a reader can check and a claim they have to take on faith. The measured side
keeps the four wins that actually paid: the exact transition in place of rejection sampling (290 s to 7.7 s), memmap in place of a per-worker
pad copy (nproc 3 to 12, with a byte-level equivalence check before it was trusted), the honest throughput plateau (0.099 units/s at 12
workers, 0.100 at 15 - the ceiling is eight physical cores, so raising the number buys only starvation), and a standard-library ISO9660 reader
where the usual tool was absent. The literature side states plainly that it is unpriced, and the GPU row sits in the plan as blocked on input
rather than as work, because a GPU would accelerate the dense screen and not the part that decides.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-667-PROBE-GATE", lane="758",
        question="Can the cheap measurement that decides whether an expensive item is worth starting be made a gate that fails closed,"
                 " rather than a habit that depends on whoever is working?",
        method="Every row of analysis/plan-by-impact.jsonl was given a `probe` (the smallest measurement whose outcome decides the row's"
               " budget) and a `probe_status` in {pending, done, not_applicable}. analysis/build_plan.py refuses a row whose probe is"
               " missing or too short, whose status is outside the set, which claims `done` without an entry in analysis/probe-log.jsonl,"
               " or which claims `not_applicable` without naming what it is blocked on. analysis/probe.py records outcomes and, on"
               " `--outcome retired`, removes the row. tests/test_probe_gate.py asserts all five behaviours: the clean plan passes and the"
               " four bad plans are refused.",
        result="Five tests pass in 0.311 s: the shipped plan validates clean, and a row with no probe, a row claiming `done` with no log"
               " entry, a row claiming `not_applicable` with no blocked reason, and a row with an unknown status are each refused with a"
               " named error. Nine rows now carry probes and the seven still owed are printed by `analysis/probe.py --list` ahead of any"
               " work. The one probe already decided is Marsaglia's loader check, backfilled from the artifacts that produced it.",
        verdict="pass", artifact="tests/test_probe_gate.py"),
    dict(
        id="EXP-668-OPTIMIZATION-CATALOGUE", lane="758",
        question="Which speed-ups have actually paid on this host, and which reported techniques are still unpriced hypotheses about our"
                 " own runs?",
        method="The measured entries were collected from the runs that produced them, each with the command that reproduces the number:"
               " the exact transition replacing rejection sampling, memmap in place of a per-worker pad copy, the measured worker plateau,"
               " the standard-library ISO9660 extractor, checkpoint-and-resume, and the byte-level equivalence check that makes an"
               " optimisation admissible at all. The literature entries were collected from published accounts of the same workload"
               " shapes (integer prefilter scanning, keystream search on consumer GPUs) and left unmeasured, because a reported speed-up"
               " on someone else's kernel is not a number about this one.",
        result="docs/OPTIMIZATIONS.md separates the two kinds of claim in two tables. Measured: 290 s to 7.7 s for the 600-chain doublet"
               " null by replacing the rejection loop with its exact transition; nproc 3 to 12 by memmapping a 634 MB pad, with identical"
               " hits and an identical best score before it was used; 0.099 units/s at twelve workers against 0.100 at fifteen, which"
               " settles that the ceiling is eight physical cores; 18.5 s to extract an ISO and verify 110/110 inner hashes without 7z."
               " Unpriced: physical-core pinning, cache-line padding of per-worker counters, huge pages, -O3 -march=native and OMP binding"
               " for the C kernel, Numba for genuinely non-vectorised loops, bit-sliced prefilters, and on the GPU side hand-written CUDA C"
               " over wrappers, device-side keystream construction, batched candidates per thread and pinned transfers.",
        verdict="pass", artifact="docs/OPTIMIZATIONS.md"),
]

CLAIMS = [
    dict(
        id="K-INST-315", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="758",
        epistemic="established",
        text="The plan now fails closed on its own cheapest rule: no row of analysis/plan-by-impact.jsonl can be loaded without a probe - the"
             " measurement of minutes that decides whether the row's hours are worth spending - and a probe outcome of `retired` deletes the"
             " row, so unnecessary work leaves the plan instead of ageing in it. Provenance of a `done` status is a line in"
             " analysis/probe-log.jsonl, not a claim in prose, and the refusals are covered by five passing assertions in"
             " tests/test_probe_gate.py.",
        detail="Why established. The gate is code, it has been run in both directions (clean plan green, four bad plans red with named"
               " errors), and the tests are in the tree rather than in this sentence. What it encodes is the only habit in this repository"
               " with a three-for-three record of paying: the beam ranking probe (two minutes against three estimated hours), the loader"
               " equivalence probe (retired a rewrite and made the sweep readable), and the score anchors (a folklore bar two nats off)."
               " What it does not establish is that a probe is always cheap or always right - a probe can itself be expensive enough to"
               " need probing, which is why the field asks for minutes and the row still carries its hours. related: "
               "EXP-667-PROBE-GATE, EXP-668-OPTIMIZATION-CATALOGUE, K-INST-314.",
        evidence=["analysis/probe.py", "analysis/build_plan.py", "analysis/plan-by-impact.jsonl", "analysis/probe-log.jsonl",
                  "tests/test_probe_gate.py", "docs/PLAN-BY-IMPACT.md", "docs/OPTIMIZATIONS.md"],
        exp="EXP-667-PROBE-GATE"),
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
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(["python3", "analysis/check_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
