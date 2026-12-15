"""K-INST-383: silence is a filter, so V-SILENT inherits the deletion bound - the queue's second entry closed as a corollary.

The queue in `docs/LEAN-LOOP.md` asked for `silentPrint_join_bound`: a hidden join prints a doublet exactly when its
neighbours agree, and the count version would bound how much of the corpus's deficit a threshold can explain. It did not
need a second induction. `silentPrint_eq_filter` shows the printed stream is exactly `l.filter (fun x => val x < θ)`,
`List.filter_sublist` makes that a sublist of the input, and E50's `adjCount_delete_iter` already says what a sublist
costs. Four theorems, all kernel-only plus propext (one with Quot.sound):

  silentPrint_eq_filter     (silentPrint θ v l).1 = l.filter (fun x => val x < θ)                    [propext]
  adjCount_silent_upper     adjCount l + 2 * (l.filter p).length ≤ adjCount (l.filter p) + 2 * l.length
  silentPrint_join_bound    the same about silentPrint rather than about a filter
  silent_incidence          adjCount l = 389 → adjCount printed = 86 → 152 ≤ hidden

So silence pays the same price as deletion: to lose the 303 adjacent repeats that separate English from the corpus it must
hide at least 152 positions - 1.17 per cent of 12 956 - and it is not a cheaper route to the deficit than V-DELETE. The
sharper bookkeeping on the other side (printed doublets at most one per hidden *run*) needs positions and stays queued.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "4. Mechanism recovery"
EID = "EXP-759-SILENT-JOIN"


def main():
    result = (
        "`LP2/SilentJoin.lean` closes the queue's second entry without a second induction. `silentPrint_eq_filter` proves the "
        "printed stream of a silent mechanism is `l.filter (fun x => val x < threshold)`, `List.filter_sublist` makes it a "
        "sublist of the input, and E50's k-fold deletion bound then applies: adjCount l + 2 * (l.filter p).length ≤ "
        "adjCount (l.filter p) + 2 * l.length, restated about silentPrint as `silentPrint_join_bound`. With the corpus at 86 "
        "adjacent repeats and English of its length at 389, `silent_incidence` forces at least 152 hidden positions - 1.17 "
        "per cent of 12 956 - the same floor as a deletion chain. Footprints: propext for the filter identity, propext and "
        "Quot.sound for the three that use Nat arithmetic; no Classical.choice, no native_decide. The core now pins 73 "
        "theorems in 15 modules, 137 axioms in total. Consequence for the map: silence is not a cheaper route to the deficit "
        "than deletion, so the two branches of the deletion family share one arithmetic test rather than two.")

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "How much of the corpus's deficit can a threshold that hides symbols explain, "
                                            "i.e. how many positions must a silent mechanism swallow to move English's "
                                            "389 adjacent repeats down to the corpus's 86?",
                              "--method", "lean/lp2/LP2/SilentJoin.lean: the printed stream of `silentPrint` is proved equal "
                                          "to the filtered stream, so silence is a filter; `List.filter_sublist` makes the "
                                          "printed stream a sublist of the input; the k-fold deletion bound of "
                                          "`DeletionIter` (E50) then bounds what a sublist can cost, and the incidence "
                                          "corollary is arithmetic on the two measured counts.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "lean/lp2/LP2/SilentJoin.lean",
                              "--artifact", "lean/lp2/AXIOMS.txt",
                              "--artifact", "docs/LEAN-LOOP.md", "--lane", "832-lean"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "Silence is not a cheaper route to the deficit than deletion: hiding d symbols moves the number of adjacent equal "
        "pairs by at most 2d, so reaching the corpus's 86 doublets from the 389 English of its length carries needs at "
        "least 152 hidden positions - 1.17 per cent of 12 956 - the same floor a deletion chain faces. The proof is a "
        "corollary rather than a second induction: the printed stream of a silent mechanism is the filtered stream, a "
        "filter is a sublist, and the k-fold deletion bound already says what a sublist costs.")
    detail = (
        "Why this is a corollary and not the lemma the queue named. The queue asked for a count version of the join rule - "
        "'a hidden join prints a doublet exactly when its neighbours agree' - because the local theorem could not be lifted "
        "by a fold. It does not have to be: `silentPrint_eq_filter` identifies the mechanism with `List.filter`, which is "
        "the general fact the local theorem was approximating, and `List.filter_sublist` hands the question to E50's bound. "
        "Four theorems, footprints propext (the identity) and propext plus Quot.sound (the three with Nat arithmetic). What "
        "it changes: the map's V-SILENT and V-DELETE rows now share one arithmetic test at 152 positions instead of two "
        "loose bounds, and any silent fit below 1.17 per cent of positions is excluded by arithmetic. What it does not do: "
        "the bound is on what silence can *destroy*; the other direction - printed doublets are at most one per hidden run, "
        "not one per hidden symbol - is the sharper bookkeeping that needs positions, and it stays in the queue rather than "
        "being claimed here.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-383", "--section", STAT, "--lane", "832-lean",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "lean/lp2/LP2/SilentJoin.lean",
                              "--evidence", "lean/lp2/AXIOMS.txt"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-383")

    row = {
        "id": "E51", "date": "2026-12-16", "lane": "832-lean", "claims": ["K-INST-383"], "experiments": [EID],
        "statistic": "the count of adjacent equal pairs before and after a silent mechanism, via the identity that the "
                     "printed stream is the filtered stream and the k-fold deletion bound",
        "value": ("adjCount l + 2 * (l.filter p).length ≤ adjCount (l.filter p) + 2 * l.length, restated for silentPrint; "
                  "with 389 → 86 that forces at least 152 hidden positions, 1.17 per cent of 12 956 - the same floor as a "
                  "deletion chain"),
        "null": "not a measurement: kernel-checked inequalities, footprints pinned at propext and Quot.sound",
        "argument": "theorem",
        "excludes": [
            "any silent construction that hides fewer than 1.17 per cent of positions: it cannot destroy the 303 repeats "
            "that separate English from the corpus",
            "the reading that silence is a cheaper route to the deficit than deletion - the two pay the same price, 2d"],
        "leaves": ["the sharper bookkeeping on the creation side: printed doublets at most one per hidden run, which needs "
                   "positions rather than the count",
                   "a threshold rule's specific frequency profile, which would let the hidden count be predicted from "
                   "English rather than bounded"],
        "bears_on": ["V-SILENT", "V-DELETE", "V-TWOLAYER"],
        "next": "the queue's third entry, `adjCount_comp`: composition is the one place where the proved pieces do not "
                "combine - substitution is exactly neutral, deletion is bounded, and two bounded maps compose only if the "
                "bound is stated in the right variable, which is what V-TWOLAYER needs to be excluded or kept honestly",
    }

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    for r in rows:
        if r["id"] == "E45" and "E51" not in (r.get("next") or ""):
            r["next"] = ("the count version is closed in E51: silence is a filter, so it inherits the deletion bound and the "
                         "same 152-position floor (silent_incidence)")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
