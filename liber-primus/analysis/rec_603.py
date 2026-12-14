"""The queue, ranked by what an hour buys - and the two indexes that made a third of the tree findable.

The audits left five open findings and the registry carries a handful of open lanes. Working them in the order they were written down is
working them in the order of the audits, which is not the order of value. So the plan became a file instead of a paragraph:
analysis/plan-by-impact.jsonl holds seven ranked items plus one recorded-but-blocked, each with what it buys, its hours (measured where a
measurement exists, an estimate with its basis where not), the evidence it rests on, and how it gets cheaper.

The ranking is printed twice on purpose, because cost-efficiency and strategy disagree. By pure score (weight/hours) the top item is the
Marsaglia sweep at 1.00 per hour - it is nearly finished, and its hours are measured rather than guessed (19.16 CPU-hours divided by twelve
workers). Restricted to items that could put plaintext on the page, the order is Marsaglia, the clock space, then the decoder. The
disagreement is resolved by a stated rule rather than by taste: a sweep's negative only means something if the decoder can see the
construction it swept, and today it cannot - the drift decoders recover 2 % and 4 % of a plant (EXP-614). So the decoder work leads the
sweeps below it despite costing more per point of weight, and everything else keeps the cost order.

The optimisation column is not advice, it is what this repository has already executed: the rejection sampler's inner loop replaced by its
exact O(1) transition (the doublet power curve went from over 290 s to 7.7 s), memmap instead of a per-worker 634 MB pad copy (nproc 3 to
12, verified byte-invisible), and a standard-library ISO9660 reader where 7z was absent and unstallable (18.5 s for the whole CDROM).

Two indexes came out of the same measurement. docs/SCRIPTS.md lists every Python file with the first line of its docstring and the number
of registry rows that cite it: 1 984 scripts, 1 557 of them cited by no row, which is no longer a count of invisible files. docs/ROUNDS.md
indexes all 22 round directories with file counts, artifacts, whether the round has an entry document, and which registry rows pin
artifacts inside it - six rounds still have no SYNTHESIS.md, and that half of the finding stays open with round19 first, because other lanes
lean on its negatives.

Both are generated and both are gated: preflight fails when either is stale, so the reader's door cannot drift from the tree it describes.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-663-PLAN-BY-IMPACT", lane="758",
        question="In what order should the remaining work be done so that a unit of time buys the most, and can that order be stated in a"
                 " form that can be re-ranked rather than argued with?",
        method="Seven candidate items were written as rows with what each buys, whether it can yield a reading, a weight, hours, the basis of"
               " those hours, the evidence each rests on, and the optimisations already executed or available. The generator computes"
               " score = weight/hours, prints the ranking twice (all items, and only those that could produce a reading), labels every hours"
               " figure as measured or estimated, and fails preflight when the committed page is stale. An eighth item - a media lane over a"
               " source video - was recorded as blocked rather than ranked, after measuring that no such video exists in the tree or in the"
               " download folder and that the host has neither ffmpeg nor OpenCV.",
        result="The ranking separates two questions that were being answered together. By cost-efficiency the top item is the running"
               " Marsaglia sweep at 1.00 per hour, because its remaining hours are measured (19.16 CPU-hours / 12 workers) rather than"
               " guessed. Restricted to items that can produce a reading, the order is Marsaglia 1.00, clock space 0.40, decoder 0.38 - and"
               " the tie-break that overrides cost is interpretability: a clock-space or pad negative is only readable if the decoder can see"
               " the construction, which by EXP-614 it cannot (2 % and 4 % recovery on plants). Optimisations are the ones already run in this"
               " repository, each with its measured effect: 290 s to 7.7 s for the exact O(1) rejection transition, nproc 3 to 12 for memmap,"
               " 7z-absent to 18.5 s for the stdlib ISO9660 reader.",
        verdict="pass", artifact="analysis/plan-by-impact.jsonl"),
    dict(
        id="EXP-664-TREE-INDEXES", lane="758",
        question="Can a reader find the 1 557 scripts that no registry row cites and the six rounds that have no SYNTHESIS.md, without"
                 " reading the tree directory by directory?",
        method="analysis/build_indexes.py walks the tree and the ledger and generates two pages: docs/SCRIPTS.md (every Python file, the first"
               " line of its docstring, and the number of registry rows citing it, from pinned paths and from row text) and docs/ROUNDS.md"
               "(every round directory with file and artifact counts, whether an entry document exists, and how many registry rows pin"
               " artifacts inside it). Both are checked for staleness in preflight.",
        result="The tree is now enumerable: 1 984 scripts with their stated purpose, 1 557 of them cited by no row - a countable property of"
               " an archive rather than an invisible third of it - and 22 round directories of which six lack an entry document (round10b, 12,"
               " 13, 14, 15, 19). The index also shows which rounds the registry still leans on through pinned artifacts, which is the input"
               " for writing the missing SYNTHESIS documents in priority order rather than alphabetically.",
        verdict="pass", artifact="docs/ROUNDS.md"),
]

CLAIMS = [
    dict(
        id="K-INST-312", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="758",
        epistemic="bounded",
        text="The remaining work is ranked by impact per hour in analysis/plan-by-impact.jsonl: seven items with a weight, a duration labelled"
             " measured or estimated, and the optimisation that makes each cheaper. By cost-efficiency the leader is the running Marsaglia"
             " sweep (1.00 per hour, hours measured); by the interpretability tie-break the decoder for the surviving constructions leads the"
             " sweeps, because a sweep's negative only means something if the decoder can see what it swept.",
        detail="Why bounded and not established. The ranking is exact arithmetic on the weights and hours it is given, and the hours are"
               " measured for exactly one item (Marsaglia: 19.16 CPU-hours over twelve workers); the others are estimates whose basis is"
               " printed beside them. The weights are a judgement, stated in the file so a reader can re-weight and re-rank rather than"
               " argue with the prose - which is the only honest form for a priority list. The substantive claim that survives is narrower:"
               " decoder power is upstream of every sweep, and the measurement that says so (2 % and 4 % plant recovery, EXP-614) is ours."
               " Not covered: whether any of these items can actually read LP2 - none of them is expected to by itself, and the plan says so"
               " rather than promising a result.",
        evidence=["analysis/plan-by-impact.jsonl", "analysis/build_plan.py", "docs/PLAN-BY-IMPACT.md", "docs/ROUNDS.md", "docs/SCRIPTS.md"],
        exp="EXP-663-PLAN-BY-IMPACT"),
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
