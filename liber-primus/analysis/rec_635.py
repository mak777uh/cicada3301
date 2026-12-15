"""Record the Lean increment: a bound with a size, the constraint it derives, and the loop that keeps polling.

Three things land here. The theorem, because a bound with a size is what turns "deletion does not explain the deficit" into "a deletion
mechanism has to touch at least this many positions". The derived prediction, labelled bounded because the d-fold version is argued from
the local bound rather than proved by induction yet. And the loop, because the point of the cycle is that the next theorem should not
depend on somebody remembering to look.
"""
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
PLAN = "analysis/plan-by-impact.jsonl"

EXPS = [
    dict(id="EXP-712-DELETION-BOUND", lane="794",
         question="How much can one deleted symbol move the number of adjacent equal pairs, and what does that force on a "
                  "deletion construction given the corpus's deficit?",
         method="Stated the two-sided bound on adjCount under a single interior deletion as a theorem (adjCount_delete_bounds: at most "
                "two repeats destroyed, at most one created) and proved it from the deletion identity and the pair expansion, in Lean 4 "
                "core with no Mathlib. Then combined it with the measured English rate (K-INST-355, two texts in the tree) and the "
                "corpus's 86 repeats to compute the minimum number of positions any deletion or silence must touch.",
         result="adjCount_delete_bounds: adjCount (a::b::c::t) <= adjCount (a::c::t) + 2 and adjCount (a::c::t) <= adjCount "
                "(a::b::c::t) + 1, footprint propext and Quot.sound only. Combined with English at 389-420 repeats per 12 901 pairs, "
                "the corpus's 86 forces at least 152-167 positions to be destroyed, an incidence of 1.17-1.29 per cent of 12 956.",
         verdict="pass", artifact="lean/lp2/LP2/Deletion.lean"),

    dict(id="EXP-713-LEAN-LOOP", lane="794",
         question="Can the theorem work be polled every cycle the way a sweep is polled, and can a class labelled 'proved' be refused "
                  "when no theorem carries it?",
         method="Wrote analysis/lane_794_lean_loop.py: it resolves every excluded class the closure map labels T to a theorem that exists "
                "in the tree and has a pinned footprint, refuses otherwise, computes the constraints that follow from a theorem plus a "
                "measurement instead of restating them, and lists the lemma each surviving class still needs. It generates "
                "docs/LEAN-LOOP.md and is a preflight section, so the page cannot drift from the tree.",
         result="Four T-classes resolve to four theorems with pinned footprints (two kernel-only plus propext, one native_decide and "
                "labelled as such). The derived table carries the substitution factor and the deletion incidence without either being "
                "typed by hand. The unproved carriers list is empty; the unpinned-footprint list went from one entry to none once "
                "lane 756 re-pinned. Lean is now a loop with a contract rather than a directory with theorems in it.",
         verdict="pass", artifact="analysis/lane_794_lean_loop.py"),
]

CLAIMS = [
    dict(id="K-INST-356", section=SEC, lane="794", epistemic="established",
         text="One deleted symbol moves the number of adjacent equal pairs by at most two in the destructive direction and at most one "
              "in the creative direction: adjCount (a::b::c::t) <= adjCount (a::c::t) + 2 and adjCount (a::c::t) <= adjCount "
              "(a::b::c::t) + 1, proved in Lean 4 core (adjCount_delete_bounds) with a footprint of propext and Quot.sound and no "
              "compiled computation. The asymmetry is the constraint: a deletion is a machine for talking a stream out of repeats, not "
              "into them.",
         detail="Why established. It is a kernel-checked theorem about lists, with no plant, no fitted rate and no corpus in it, so it "
                "cannot be invalidated by a better plant. What it settles: the size of what a deletion can do, where before only the "
                "sign was known (deletion_delta). What it does not settle: the count after many deletions at unknown positions, which is "
                "an induction over subsequences and is the next lemma (K-INST-357 states the consequence as bounded for that reason). "
                "related: EXP-712, K-INST-355, deletion_delta, K-STAT-20.",
         evidence=["lean/lp2/LP2/Deletion.lean", "lean/lp2/AXIOMS.txt", "docs/LEAN-LOOP.md"],
         exp="EXP-712-DELETION-BOUND"),

    dict(id="K-INST-357", section=SEC, lane="794", epistemic="bounded",
         text="Any construction that reaches the corpus's 86 adjacent repeats from an English plaintext by destroying repeats has to "
              "touch at least 152 positions (1.17 per cent of 12 956) if English carries 389, and at least 167 (1.29 per cent) if it "
              "carries 420 - because one destroyed position removes at most two, which is a theorem, and the English counts are "
              "measured on two texts in this tree.",
         detail="Why bounded rather than established: the d-fold statement (d deletions move the count by at most 2d) is argued from "
                "the local bound and is not yet proved by induction over subsequences, so a construction that deletes with structure - "
                "runs, blocks, a threshold rather than isolated positions - is not yet covered by the theorem, only by the arithmetic. "
                "What it settles: a number a V-DELETE or V-SILENT fit has to respect, which is testable against the plants this project "
                "already runs, and which no sweep can produce. What it does not settle: whether the answer is a deletion at all - the "
                "bound constrains the family it applies to and says nothing about filters that act before the print. related: EXP-712, "
                "K-INST-356, K-INST-355, K-INST-353.",
         evidence=["lean/lp2/LP2/Deletion.lean", "analysis/lane_792_english_doublets.json", "docs/LEAN-LOOP.md"],
         exp="EXP-712-DELETION-BOUND"),
]

PLAN_ROW = {
    "id": "P11-LEAN",
    "title": "Poll Lean every cycle and give each surviving construction the lemma it needs",
    "buys": "The only one of the three kinds of research that removes a class without searching it, and the only one whose marginal cost "
            "is seconds: the core builds without Mathlib. Two classes left the space this way (substitution, strict keyskip) and a third "
            "constraint came out with a number attached (152 positions). analysis/lane_794_lean_loop.py refuses a class labelled "
            "'proved' that no theorem carries, so the loop cannot quietly become a folder.",
    "yields_reading": "maybe",
    "weight": 2,
    "hours": 0.5,
    "hours_basis": "measured: the core builds in seconds and the loop regenerates docs/LEAN-LOOP.md in under a second",
    "optimization": [
        "write the lemma the surviving class needs, not a lemma that is easy: the queue is in docs/LEAN-LOOP.md and is ordered by which "
        "class it unblocks",
        "keep the core Mathlib-free: the periodic-key question is the one row that needs it, and 3 h of build for 10 GB is a different "
        "purchase than seconds",
        "state every new theorem with its footprint printed in Main.lean, so a reader sees kernel-only against native_decide",
        "when a theorem and a measurement combine into a number, compute the number in a lane rather than in prose",
    ],
    "evidence": ["lean/lp2/AXIOMS.txt", "docs/LEAN-LOOP.md", "analysis/lane_794_lean_loop.py"],
    "probe": "Add the next lemma in the queue (d deletions move the count by at most 2d) and see whether it closes in one sitting. If it "
             "does, the incidence law becomes a test rather than an estimate; if it does not, the queue is wrong about the cost and "
             "should be re-ordered. 30 min.",
    "probe_status": "pending",
    "probe_outcome": "",
}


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

    rows = [json.loads(l) for l in open(PLAN, encoding="utf-8") if l.strip()]
    if not any(r["id"] == PLAN_ROW["id"] for r in rows):
        rows.append(PLAN_ROW)
        with open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print("plan: added %s" % PLAN_ROW["id"])

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_794_lean_loop.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
