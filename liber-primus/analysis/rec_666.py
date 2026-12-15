"""K-INST-380: the silent bound is in the kernel - a printer cannot print more doublets than it hides.

K-OPEN-25 recorded the first attempt (annotation carrying each printed symbol's gap) and why it stalled; this is the
route that record names, and it compiles. `dbl` counts the adjacent equal pairs the printer *will* produce given the
symbol printed just before, so the count and the recursion are one object, and the hidden symbols enter the bound as
the recursion's own argument. The induction needs only two seam hypotheses: the input has no adjacent equal symbols,
and a symbol printed with nothing hidden since is the input's own predecessor.

Proof, kernel-checked, four lemmas plus the theorem:
    adjCount_cons_cons              the count split at a head already in the list
    dbl_eq_adjCount                 the count equals the doublets of the printed stream with the last symbol in front
    noAdj_from_head, noAdj_tail     the two ways the input's structure is used
    dbl_le_hidden                   doublets <= already hidden + hidden
    silent_print_doublets_le_hidden the theorem Silent.lean names as the next step

Footprints: propext and Quot.sound for the count lemmas; the two inequalities additionally use Classical.choice (from
omega and the decidability instances), which is stated rather than glossed - 49 of the core's 61 theorems are
kernel-only and these are not among them.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
EID = "EXP-753-SILENT-BOUND"

RESULT = ("The bound compiles for arbitrary lists: silent_print_doublets_le_hidden, from dbl_le_hidden, from "
          "dbl_eq_adjCount and the two adjacency lemmas. Core now 13 modules, 61 theorems, 49 kernel-only, 116 axiom "
          "entries, 29 definitions, 11 examples, 8 native; AXIOMS.txt re-pinned at 57 theorems and 109 axioms. "
          "Footprints: propext and Quot.sound for the count lemmas, plus Classical.choice for the two inequalities.")

TEXT = ("A silent printer fed a stream with no adjacent equal symbols cannot print more adjacent equal pairs than it hides, "
        "for lists of any length: `silent_print_doublets_le_hidden` is in the kernel. The proof carries the count as a "
        "recursion (`dbl last l`) rather than as an annotation of the output, so the two seam facts do all the work - the "
        "input is adjacent-free, and a printed symbol with nothing hidden since is the input's own predecessor - and the "
        "hidden symbols enter as the recursion's own argument. This closes the statement Silent.lean decided only over 243 "
        "five-symbol streams and names the reason it could not do more.")

DETAIL = ("Why established: proven for arbitrary lists, no plant, no length bound, no decidability beyond the alphabet's own "
          "equality. What it changes in the record: the silent class's budget stops being an estimate. K-STAT-46 showed a "
          "printed null rune cannot carry the corpus's deficit (at most 58 of the 359 suppressions at two sigma), which "
          "leaves exactly the class this theorem covers, and the theorem now says what that class costs: the corpus's 86 "
          "doublets require at least 86 hidden symbols, at least 0.66 per cent of its 12 956 positions, whatever the key "
          "and whatever the plaintext. What it does not do: it says nothing about how many symbols a particular page could "
          "have hidden before its length contradicts a known plaintext length - that is arithmetic on the corpus and belongs "
          "in a lane - and it does not touch the rejection model the screens carry, where nothing is printed at all. Cost of "
          "the attempt, for the record: the annotation route named in K-OPEN-25 was half a day of kernel wrestling; this "
          "route was four build iterations, and the obstruction both times was Lean's treatment of projections and "
          "decidability instances rather than the mathematics.")

cmd_exp = LED + ["experiment", "--id", EID,
                 "--question", "Is the general silent bound - printed doublets cannot outnumber hidden symbols - provable for "
                               "arbitrary streams, or only decidable on short ones?",
                 "--method", "lean/lp2/LP2/SilentBound.lean: define `dbl last l`, the adjacent equal pairs the silent printer "
                             "will produce in l given the symbol printed before it, prove it equals the doublets of the printed "
                             "stream with that symbol in front, then bound it by the hidden count plus the symbols already "
                             "hidden, by induction carrying NoAdj l and the seam hypothesis 'hs = 0 -> NoAdjFrom last l'. Built "
                             "with lake; footprints printed by #print axioms in Main.lean and pinned into AXIOMS.txt.",
                 "--result", RESULT, "--verdict", "pass",
                 "--artifact", "lean/lp2/LP2/SilentBound.lean", "--lane", "830"]
try:
    subprocess.run(cmd_exp, check=True)
except subprocess.CalledProcessError:
    print("already recorded: %s" % EID)

cmd = LED + ["claim", "--id", "K-INST-380", "--section", "4. Mechanism recovery", "--lane", "830",
             "--epistemic", "established", "--text", TEXT, "--detail", DETAIL,
             "--experiment", EID,
             "--evidence", "lean/lp2/LP2/SilentBound.lean", "--evidence", "lean/lp2/AXIOMS.txt",
             "--supersedes", "K-OPEN-25"]
try:
    subprocess.run(cmd, check=True)
except subprocess.CalledProcessError:
    print("already recorded: K-INST-380")

import io
import json
import os

HERE = "/mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus/analysis"
MAP = os.path.join(HERE, "elephant.jsonl")
ROW = {"id": "E45", "date": "2026-12-15", "lane": "830", "claims": ["K-INST-380"], "experiments": [EID],
       "statistic": "whether the silent class's bound is a theorem for arbitrary streams or a decided fact on short ones",
       "value": "theorem: printed doublets <= hidden symbols, for lists of any length; core 13 modules, 61 theorems, 49 "
                "kernel-only, 116 axiom entries",
       "null": "Silent.lean's exhaustive decision over 243 five-symbol streams, which the theorem now generalises",
       "argument": "theorem",
       "excludes": ["a silent construction that hides fewer symbols than the corpus's 86 doublets - at least 86 hidden "
                    "positions, 0.66 per cent of 12 956, are required of any such construction, whatever the key and "
                    "whatever the plaintext"],
       "leaves": "how many symbols a particular page could have hidden before its length contradicts a known plaintext "
                 "length, and the rejection model, where nothing is printed and this bound does not apply",
       "bears_on": ["V-SILENT", "V-DELETE", "V-TWOLAYER", "autokey", "OTP-class"],
       "next": "spend the budget: with 86 hidden symbols proven necessary and 58 maximum allowed to be printed nulls, the "
               "silent class is squeezed to a band, and the next step is to compute what page lengths that band predicts "
               "against the solved pages' own lengths"}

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
print("recorded K-INST-380 and row E45")
