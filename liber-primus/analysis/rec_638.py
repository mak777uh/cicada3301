"""The bound was one, not two, and the prediction doubles with it.

Last cycle recorded a two-sided bound on the adjacent-repeat count under one deletion and derived from it that a deletion mechanism has to
touch at least 152 positions. The identity behind it gives a sharper answer: the difference is in {-1, 0, 1}, because the case that looks
like a loss of two is a = b = c, where the surviving pair is itself a repeat. So one deleted position destroys at most ONE repeat, and the
requirement doubles to at least 303 positions, 2.34 per cent of 12 956.

This record does three things: adds the sharp theorem and its two corollaries to the Lean core, supersedes K-INST-357 whose number came from
the loose bound, and states the sharp prediction as its own claim so the figure cannot be quoted from the superseded one.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-718-DELETION-SHARP", lane="794",
           question="Is one deleted symbol able to destroy two adjacent repeats, or only one - and what does the sharp answer force on a "
                    "deletion construction?",
           method="Split the deletion identity on the three equalities it contains. The only configuration that could lose two repeats is "
                  "a = b = c, and there the surviving pair a c is itself a repeat, so the net change collapses to minus one. Proved as "
                  "adjCount_delete_bounds (tight: +1 and -1) and adjCount_delete_abs_le_one in Lean 4 core, then combined with the measured "
                  "English repeat count (K-INST-355) and the corpus's 86.",
           result="One deleted position moves adjCount by at most one in either direction, footprint propext and Quot.sound. Destroying the "
                  "303 repeats that separate English (389 at LD2's pair count) from the corpus (86) therefore needs at least 303 positions, "
                  "an incidence of 2.34 per cent of 12 956 - double the previous figure, which came from the loose bound.",
           verdict="pass", artifact="lean/lp2/LP2/Deletion.lean")

CLAIMS = [
    dict(id="K-INST-362", section=SEC, lane="794", epistemic="established",
         text="One deleted symbol moves the number of adjacent equal pairs by at most one in either direction: |adjCount (a::c::t) - "
              "adjCount (a::b::c::t)| <= 1, proved in Lean 4 core (adjCount_delete_bounds tight, plus adjCount_delete_abs_le_one) with a "
              "footprint of propext and Quot.sound. The case that looks like a loss of two is a = b = c, where the surviving pair is itself "
              "a repeat, which is why the bound is one and not two.",
         detail="Why established. Kernel-checked, no plant, no corpus, no fitted rate. What it settles: the size of what a deletion can do, "
                "sharply, and therefore the incidence a deletion construction must have - destroying the 303 repeats between English and the "
                "corpus needs at least 303 of 12 956 positions, 2.34 per cent (K-INST-363). What it does not settle: the k-fold statement for d "
                "deletions at unknown positions, which is an induction over subsequences and is documented as unwritten, with its obstruction "
                "(the head junction) named in the Lean file. related: EXP-718, K-INST-357 (superseded), K-INST-355, deletion_delta.",
         evidence=["lean/lp2/LP2/Deletion.lean", "lean/lp2/AXIOMS.txt", "docs/LEAN-LOOP.md"],
         exp="EXP-718-DELETION-SHARP"),

    dict(id="K-INST-363", section=SEC, lane="794", epistemic="bounded",
         text="Any construction that reaches the corpus's 86 adjacent repeats from an English plaintext by deleting positions has to touch at "
              "least 303 of the 12 956 positions - an incidence of 2.34 per cent - because one deleted position destroys at most one repeat "
              "(K-INST-362) and English carries 389 where the corpus carries 86 (K-INST-355). A V-DELETE fit whose rate sits below 2.34 per "
              "cent cannot produce the corpus's count at all.",
         detail="Why bounded. The per-position bound is a theorem and the English count is measured, but the composition needs the d-fold "
                "induction that is not written: this is arithmetic on a proved local bound, not a proof about constructions. What it settles: "
                "a number a V-DELETE or V-SILENT fit has to respect, checkable against the plants this project already runs, and no sweep can "
                "produce it. What it does not settle: whether the mechanism is a deletion at all, and whether a construction that converts "
                "repeats rather than removing them (a silent print, a threshold) is covered by the same arithmetic - it is not, and that is "
                "the next lemma in the queue. related: EXP-718, K-INST-362, K-INST-355, K-INST-357.",
         evidence=["lean/lp2/LP2/Deletion.lean", "analysis/lane_792_english_doublets.json", "docs/LEAN-LOOP.md"],
         exp="EXP-718-DELETION-SHARP"),
]


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                              "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                              "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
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
    subprocess.run(LED + ["promote", "--id", "K-INST-357", "--to", "superseded",
                          "--reason", "its 152-position figure came from the loose two-sided bound (+2); the sharp theorem "
                                      "adjCount_delete_bounds gives +/-1 and the requirement is 303 positions, 2.34 per cent "
                                      "(K-INST-363)", "--evidence", "lean/lp2/LP2/Deletion.lean"], check=False)
    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/three_lanes.py",
                 "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
