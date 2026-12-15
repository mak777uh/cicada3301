"""Correcting my own upstream claim within the hour: the 41-sigma exclusion covers disorder as the *last* operation, not the structural family.

I posted on #33 that LP2's doublet deficit excludes masks, columnar reads and strides at 35 to 41 sigma while the lag profile cannot see them at all. The
second half is right and the first half needed a condition I did not state. Measured on one generator, changing only the order:

    suppress only              0.625 %   (reference)
    suppress then permute 10   0.849 %   +2.5 sigma      <- the case my claim covers
    permute 10 then suppress   0.602 %   -0.9 sigma      <- invisible
    full shuffle then suppress 0.587 %   -1.1 sigma      <- invisible
    3-of-5 mask then suppress  0.592 %   -1.1 sigma      <- invisible

So the honest statement is narrower: the deficit excludes disorder applied *after* the thinning, and is blind to disorder applied before it. A construction
that rearranges its stream and then thins the adjacent equalities - which is what a puzzle that ends in a statistical clean-up would do - is untouched by every
statistic in this tree, and the flat lag profile is equally untouched, for the same reason: a permutation of an iid stream is an iid stream.

This is recorded as a supersede rather than an edit, because the number that was wrong is a scope, and a scope that is quietly changed cannot be audited later.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"

EXP = dict(id="EXP-736-ORDER-OF-OPERATIONS", lane="815",
           question="Does the doublet deficit see disorder that happens before the thinning, or only after it?",
           method="One generator carrying the corpus's suppression, one variable: the order of the operations. Measured the doublet rate and the lag profile for "
                  "suppress-only, suppress-then-permute (blocks of 10), permute-then-suppress (blocks of 10 and a full shuffle), and mask-then-suppress (a "
                  "3-of-5 fixed-phase mask). Reference and corpus rate as in EXP-735.",
           result="Suppress only 0.625 %; suppress-then-permute 0.849 % (+2.5 sigma); permute-10-then-suppress 0.602 % (-0.9); shuffle-then-suppress 0.587 % "
                  "(-1.1); mask-then-suppress 0.592 % (-1.1). Disorder before the thinning is indistinguishable from no disorder at all.",
           verdict="pass", artifact="analysis/lane_815_order_of_operations.py")

CLAIM = dict(id="K-STAT-43", section=STAT, lane="815", epistemic="established", supersedes="K-STAT-42",
             text="The doublet deficit excludes disorder applied after the thinning and is blind to disorder applied before it: on one generator, "
                  "suppress-then-permute gives 0.849 per cent (+2.5 sigma against the corpus), while permute-then-suppress, a full shuffle then suppress and a "
                  "fixed-phase mask then suppress all sit at 0.587 to 0.602 per cent (-0.9 to -1.1 sigma), indistinguishable from suppress-only at 0.625 per "
                  "cent. So the corpus's statistics are consistent with *any* base stream that was rearranged and then thinned, which is the family a puzzle "
                  "ending in a statistical clean-up would produce.",
             detail="This supersedes K-STAT-42, whose arithmetic was right and whose scope was not: the 35-to-41-sigma exclusion of columnar reads and strides "
                    "holds for those transforms as the last operation on the printed runes, not for the structural family in general. The reason is the same "
                    "one that made the lag profile blind in the first place - a permutation of an iid stream is an iid stream - applied to the thinning instead "
                    "of to the cipher. Consequences: (a) the pre-thinning family moves into the space that only a key or hidden-state hypothesis can test, which "
                    "is what the repair-aware decoder is for; (b) it explains why the deficit is the only anomaly: it is the trace of the last operation, and "
                    "everything before it is invisible by construction. Not covered: constructions whose disorder is applied after the thinning and is smaller "
                    "than the ~12 per cent adjacency budget (K-STAT-42's dose-response still stands for those), and any construction that is unreadable even with "
                    "its hidden state, which is C17's readability stage rather than a statistical question. related: EXP-735, EXP-736, K-STAT-41.",
             evidence=["analysis/lane_815_order_of_operations.py", "analysis/lane_815_order_of_operations.json", "analysis/lane_814_structure_power.json"],
             exp="EXP-736-ORDER-OF-OPERATIONS")

ROW = {"id": "E32", "date": "2026-12-15", "lane": "815", "claims": ["K-STAT-43"], "experiments": ["EXP-736-ORDER-OF-OPERATIONS"],
       "statistic": "doublet rate as a function of the order of permutation and thinning",
       "value": "permute-then-suppress 0.587-0.602 % (-1.1 to -0.9 sigma); suppress-then-permute 0.849 % (+2.5 sigma); suppress only 0.625 %",
       "null": "the same generator with no permutation at all",
       "argument": "instrument",
       "excludes": ["the reading that the deficit excludes the structural family in general: it excludes disorder applied after the thinning only"],
       "leaves": "every construction that rearranges and then thins - a whole family no ciphertext statistic can reach",
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey"],
       "next": "state the residual space precisely: base stream, rearrangement, thinning - three stages where only the last is observable, which is the honest "
               "statement of what a solver is up against and the right frame for C17's denominator"}


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"], "--result", EXP["result"],
                              "--verdict", EXP["verdict"], "--artifact", EXP["artifact"], "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"], "--epistemic", CLAIM["epistemic"],
                 "--text", CLAIM["text"], "--detail", CLAIM["detail"], "--supersedes", CLAIM["supersedes"], "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if ROW["id"] not in {r["id"] for r in rows}:
        rows.append(ROW)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
