"""K-INST-384: composition in the right variable - and it buys a two-layer construction nothing.

`docs/LEAN-LOOP.md` called composition "the one place where the proved pieces do not yet combine: substitution is exactly
neutral, deletion is bounded, and two applications of a bounded map is a bounded map only if the bound is stated in the
right variable". This file states it in that variable.

  adjCount_comp_injective   adjCount l + 2 * l'.length ≤ adjCount (l'.map f) + 2 * l.length   (l' ⊑ l, f injective)
  adjCount_silent_then_map  the threshold and the substitution together cost what the threshold costs alone
  adjCount_comp_two_sublists  two deletions in series are one sublist: two per position removed, not two per layer
  two_layer_incidence       389 → 86 forces 152 ≤ l.length - l'.length for the composed map as well

So V-TWOLAYER inherits the 152-position floor (1.17 per cent of 12 956) that E50 and E51 put on deletion and silence: a
two-layer fit below it is excluded by arithmetic, and composition does not let a construction hide a cheaper deficit
behind a neutral relabelling. Footprints: propext and Quot.sound, kernel-only.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "4. Mechanism recovery"
EID = "EXP-760-TWO-LAYER"


def main():
    result = (
        "`LP2/TwoLayer.lean` closes the composition gap the queue named. `adjCount_comp_injective` proves that a sublist "
        "followed by an injective relabelling carries at most two more adjacent equal pairs per element in excess, by "
        "rewriting with `adjCount_map_of_injective` (the relabelling contributes exactly zero) and then applying E50's "
        "k-fold sublist bound. `adjCount_silent_then_map` is the same for a threshold followed by a relabelling, "
        "`adjCount_comp_two_sublists` shows two deletions in series cost two per removed position rather than two per layer, "
        "and `two_layer_incidence` puts the composed map on the same floor: with the corpus at 86 doublets and English of "
        "its length at 389, at least 152 positions must be removed or silenced, 1.17 per cent of 12 956 - whatever sits on "
        "top of them. Footprints: propext and Quot.sound for all four, kernel-only, no Classical.choice and no "
        "native_decide. The core now pins 77 theorems in 16 modules, 145 axioms in total.")

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Does a construction that composes an injective relabelling with deletions or "
                                            "silences inherit the same incidence floor, or can a second layer hide a "
                                            "cheaper deficit?",
                              "--method", "lean/lp2/LP2/TwoLayer.lean: composition stated in the variable a construction is "
                                          "priced in - positions removed - by rewriting the relabelling away with "
                                          "`adjCount_map_of_injective` and applying the k-fold sublist bound of "
                                          "`DeletionIter` (E50); checked by the kernel, footprint pinned in `AXIOMS.txt`.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "lean/lp2/LP2/TwoLayer.lean",
                              "--artifact", "lean/lp2/AXIOMS.txt",
                              "--artifact", "docs/LEAN-LOOP.md", "--lane", "832-lean"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "Composition buys a construction nothing. A sublist followed by an injective relabelling carries at most two more "
        "adjacent equal pairs per element in excess, so V-TWOLAYER inherits the same floor as the single-layer families: "
        "reaching the corpus's 86 doublets from the 389 English of its length carries needs at least 152 positions removed "
        "or silenced - 1.17 per cent of 12 956 - whatever layer sits on top. Two deletions in series are one sublist, so a "
        "second layer does not double the price; an injective substitution costs exactly zero.")
    detail = (
        "Why this was the missing piece rather than another bound. The record had three count facts proved separately and "
        "no statement about their composition: substitution is exactly neutral (`adjCount_map_of_injective`), deletion is "
        "bounded by two per removed position (`adjCount_delete_iter`), and silence is a filter, hence a sublist, hence the "
        "same bound (`silentPrint_join_bound`). A construction is allowed to use more than one of them, and until the bound "
        "was stated in the right variable - positions removed, not layers applied - there was no theorem to point at when a "
        "two-layer fit was proposed. Now there is, and the arithmetic is unchanged: 389 → 86 needs 152 positions. What it "
        "does not do: it is a bound on what a construction can destroy, not a discriminator that says which layer is which, "
        "so V-TWOLAYER remains a class that is constrained but not excluded - the remaining question is a statistic, not a "
        "count. It also does not cover a layer that is neither an injective relabelling nor a deletion: a nonlinear mixing, "
        "a transposition, or a keystream consumed with skips are outside this family by construction.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-384", "--section", STAT, "--lane", "832-lean",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "lean/lp2/LP2/TwoLayer.lean",
                              "--evidence", "lean/lp2/AXIOMS.txt"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-384")

    row = {
        "id": "E52", "date": "2026-12-16", "lane": "832-lean", "claims": ["K-INST-384"], "experiments": [EID],
        "statistic": "the count of adjacent equal pairs after composing a sublist with an injective relabelling, with the "
                     "bound stated in the number of positions removed",
        "value": ("adjCount l + 2 * l'.length ≤ adjCount (l'.map f) + 2 * l.length for l' a sublist of l and f injective; "
                  "with 389 → 86 that forces at least 152 removed or silenced positions, 1.17 per cent of 12 956, whatever "
                  "layer sits on top; two deletions in series cost two per position, not two per layer"),
        "null": "not a measurement: kernel-checked inequalities, footprints pinned at propext and Quot.sound",
        "argument": "theorem",
        "excludes": [
            "any two-layer construction - substitution over deletion, substitution over a threshold, deletion over "
            "deletion - whose fitted rate is below 1.17 per cent of positions: composition cannot reach the corpus's count "
            "from English's",
            "the reading that a neutral relabelling could hide a deficit, or that a second layer doubles the allowance"],
        "leaves": ["a discriminator: nothing in the count says which layer is which, so identifying the layers is a "
                   "statistic's job and stays open",
                   "layers that are neither injective relabelling nor deletion - nonlinear mixing, transposition, a "
                   "keystream consumed with skips"],
        "bears_on": ["V-TWOLAYER", "V-DELETE", "V-SILENT", "autokey"],
        "next": "the count side of the deletion family is now closed at one number for every layer combination; the queue's "
                "remaining entries are the plaintext-dependent feedback family (`adjCount_feedback_injective`) and the "
                "run-based sharpening of the silent bound, both of which are discriminators rather than bounds",
    }

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    for r in rows:
        if r["id"] == "E50" and "E52" not in (r.get("next") or ""):
            r["next"] = ("composition is closed in E52: an injective relabelling costs zero and two deletions in series are "
                         "one sublist, so the 1.17 per cent floor covers every layer combination")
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
