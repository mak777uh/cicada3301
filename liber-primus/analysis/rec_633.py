"""Record the closure map, the exclusion it derived, and the block it found reopened.

Three things are written down, in increasing order of how much they change the schedule.

 1. The map itself: eleven excluded classes, each carrying the kind of argument that excludes it, because a theorem and a negative from an
    instrument that could not have seen the target are not the same statement and were being stored side by side as if they were.
 2. A new exclusion, derived rather than measured: monoalphabetic substitution is out at any key, by a kernel-checked theorem, because an
    injective relabelling preserves the number of adjacent equal pairs exactly. That is the kind of step the audit was asked for - what can we
    drop without sweeping - and it is free.
 3. The reopened block: sixty-six live claims state a keystream-family negative without the repair model, and K-EX-18 - the general argument
    behind most of them - is bounded because K-OPEN-18 showed the statistic belongs to the filter once a repair exists.
"""
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
HERE = os.path.dirname(os.path.abspath(__file__))

EXPS = [
    dict(id="EXP-710-CLOSURE-MAP", lane="791",
         question="Read as a structure rather than one at a time, what do the exclusions imply about what can be dropped next and what is most "
                  "likely to be the answer?",
         method="Sorted every excluded class by the kind of argument that excludes it - theorem, full coverage, statistic, or unreadable "
                "instrument - with each row citing ledger ids and Lean theorem names that a checker resolves. Then counted, mechanically, the live "
                "claims that state a keystream-family negative without the repair model, and derived what follows from the invariants the corpus "
                "is already known to satisfy.",
         result="Eleven excluded classes across four argument types, five surviving classes ranked by prior, and two findings. Derived: "
                "monoalphabetic substitution is excluded at any key by adjCount_map_of_injective, so no key search over that family should be run. "
                "Found reopened: 66 live claims carry a keystream-family negative without the repair model, and the general argument behind them "
                "(K-EX-18) is bounded, so that block is a candidate for re-examination rather than a closed door.",
         verdict="pass", artifact="analysis/lane_791_closure_map.py"),
]

CLAIMS = [
    dict(id="K-INST-353", section=SEC, lane="791", epistemic="established",
         text="Monoalphabetic substitution is excluded as LP2's construction at any key, by proof rather than by sweep: an injective relabelling "
              "preserves the number of adjacent equal pairs exactly (adjCount_map_of_injective, kernel-checked, no axioms beyond propext), while "
              "the corpus carries 86 doublets against the ~445 an English text of its length carries under any relabelling. Reordering alone is "
              "excluded separately and statistically: a transposition preserves the rune multiset, hence the expected doublet count of about "
              "3.5%, against 0.66% observed - a factor of 5.2.",
         detail="Why established. The substitution half is a theorem and the two multipliers are measured, so nothing in the statement is a "
                "judgement. What it settles: two whole classical families leave the search space without any compute, which is the answer to 'what "
                "else can we drop'. What it does not settle: compositions - a substitution followed by a deletion, or by anything that changes the "
                "multiset - are untouched, and the transposition statement is statistical rather than exact, so a transposition composed with an "
                "operation that changes frequencies is still open. related: EXP-710, K-STAT-20, K-INST-335, K-EX-18.",
         evidence=["analysis/lane_791_closure_map.py", "analysis/lane_791_closure_map.json", "lean/lp2/LP2/Deletion.lean",
                   "docs/CLOSURE-MAP.md"],
         exp="EXP-710-CLOSURE-MAP"),

    dict(id="K-INST-354", section=SEC, lane="791", epistemic="bounded",
         text="Sixty-six live claims state a keystream-family negative without the repair model, and the general argument behind most of them "
              "(K-EX-18: every plaintext-independent keystream is excluded by the doublet rate) is bounded, not established, because K-OPEN-18 "
              "shows that under a re-draw the statistic belongs to the filter. Only eight authenticated timestamps across three families have been "
              "re-scanned under the repair model, and the rest of that clock window is priced at 1 742 hours.",
         detail="Why bounded. The count is mechanical - claims whose text names a keystream and does not mention a repair - so it is a population, "
                "not a verdict: each of the 66 needs its own decision, and some are unaffected because their exclusion never rested on pointwise "
                "alignment. What it settles: the map has an open column, and the reopened block is large enough to matter for the schedule. What it "
                "does not settle: which of the 66 actually lose their force. That is a per-claim reading job, and its cheapest form is a "
                "pre-registered re-scan of the families that are cheap to re-run, priced before they start. related: EXP-710, K-EX-18, K-OPEN-18, "
                "K-COR-60, K-INST-352.",
         evidence=["analysis/lane_791_closure_map.py", "analysis/lane_791_closure_map.json", "docs/CLOSURE-MAP.md"],
         exp="EXP-710-CLOSURE-MAP"),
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
    subprocess.run(["python3", "analysis/build_plan.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/detach_live_evidence.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
