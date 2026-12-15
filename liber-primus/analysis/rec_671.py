"""K-INST-382: the k-fold deletion bound, proved - and the incidence floor it turns into arithmetic.

`docs/LEAN-LOOP.md` opened its queue with `adjCount_delete_bound_iter`, and its own comment said why the lemma had never
been written: with the prefix fixed outside the induction, `adjCount (a :: l')` and `adjCount (a :: l)` can differ by one
even when the tails are identical and the same elements were removed, because the pair straddling the junction is decided
by the head. So `LP2/DeletionIter.lean` changes the definition instead: `adjCountFrom prev l` counts the junction to a
prefix inside the counted object, the shared-head case then has the same junction on both sides and cancels, and the bound
goes through by induction on the `Sublist` itself.

  adjCountFrom_sublist_bound : adjCountFrom prev l + 2 * l'.length ≤ adjCountFrom prev l' + 2 * l.length   (l' ⊑ l)
  adjCount_delete_iter       : adjCount l + 2 * l'.length ≤ adjCount l' + 2 * l.length
  delete_iter_incidence      : adjCount l = 389 → adjCount l' = 86 → 152 ≤ l.length - l'.length

Footprint: propext, Quot.sound - no Classical.choice, no native_decide. The bound is stated additively because a statement
about Nat subtraction costs more arithmetic than it explains.

What it buys is the number the queue promised: at most two repeats destroyed per deleted position, so reaching the
corpus's 86 from the 389 that English of its length carries needs at least 152 touched positions - 1.17 per cent of
12 956 - where the one-deletion bound gave 303 (2.34 per cent). Against the fits this record actually holds, the floor is
passed with room: the repair model's fire rate is 0.807/29 = 2.78 per cent of positions, some 360 of them, 2.4 times the
floor. So the class survives, and a fit below 1.17 per cent is now excluded by arithmetic rather than by taste.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "4. Mechanism recovery"
EID = "EXP-758-DELETE-ITER"


def main():
    need = 389 - 86
    floor = -(-need // 2)              # ceil(303 / 2) = 152
    inc = round(floor / 12956.0 * 100, 2)
    inc_one = round(need / 12956.0 * 100, 2)
    fires = round(0.807 / 29.0 * 100, 3)
    fires_positions = round(0.807 / 29.0 * 12956)

    result = (
        "`LP2/DeletionIter.lean` proves the queue's first lemma, and the proof needs a new definition rather than a longer "
        "induction: `adjCountFrom prev l` counts the junction to a prefix inside the counted object, so the shared-head case of "
        "a `Sublist` induction has the same junction on both sides and that term cancels. Theorems: "
        "adjCountFrom_sublist_bound (adjCountFrom prev l + 2 * l'.length ≤ adjCountFrom prev l' + 2 * l.length for l' a "
        "sublist of l), adjCount_delete_iter (the same for the plain count), delete_iter_incidence (adjCount l = 389 and "
        "adjCount l' = 86 force l.length - l'.length ≥ 152). Footprints: propext and Quot.sound for all three, no "
        "Classical.choice and no native_decide - the core now pins 64 theorems, 121 axioms in total. The arithmetic it "
        "produces: 303 repeats must be destroyed and a chain of d deletions destroys at most 2d, so the incidence floor is "
        "152 positions, %s per cent of 12 956, against 303 positions and %s per cent from the one-deletion bound. The "
        "record's live fit passes it with room - the repair model's fire rate is %s per cent of positions, about %d of them, "
        "%.1f times the floor - so the class is not excluded, and a fit below %s per cent is." %
        (inc, inc_one, fires, fires_positions, (0.807 / 29.0 * 12956) / floor, inc))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Can the local deletion bound be lifted to a chain of deletions, so that the "
                                            "incidence the corpus implies becomes a constraint a construction has to pass "
                                            "rather than a remark about one position?",
                              "--method", "lean/lp2/LP2/DeletionIter.lean: the count of adjacent equal pairs recomputed as "
                                          "`adjCountFrom`, which makes the junction to a prefix part of the counted object, and "
                                          "the k-fold bound proved by induction on the `List.Sublist` relation itself; checked by "
                                          "the kernel, footprint read out of `#print axioms` and pinned in `AXIOMS.txt`.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "lean/lp2/LP2/DeletionIter.lean",
                              "--artifact", "lean/lp2/AXIOMS.txt",
                              "--artifact", "docs/LEAN-LOOP.md", "--lane", "832-lean"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The k-fold deletion bound is proved: a chain of d deletions moves the number of adjacent equal pairs by at most 2d. "
        "With the corpus at 86 doublets and English of its length at 389, a deletion or silence mechanism must destroy 303 "
        "of them, so it must touch at least 152 of the 12 956 positions - an incidence floor of 1.17 per cent, half of what "
        "the one-deletion bound allowed. The proof needs a new definition rather than a longer induction: counting the "
        "junction to a prefix inside the count (`adjCountFrom`) makes the shared-head case of the `Sublist` induction "
        "cancel, which is the obstruction `Deletion.lean` recorded. Footprint: propext and Quot.sound, kernel-only.")
    detail = (
        "Why the definition changed, because it is the reusable part: with a fixed prefix outside the induction, "
        "`adjCount (a :: l')` and `adjCount (a :: l)` can differ by one even when the tails are identical and the same "
        "elements were removed, since the pair straddling the junction is decided by the head - so a `Sublist` induction "
        "cannot assume the prefix away, and the file said so instead of guessing. Carrying the junction inside "
        "`adjCountFrom` removes the obstruction: in the shared-head case both sides begin with the same symbol and the "
        "junction term is literally the same number, and in the skipped-head case the junction and the head slack cost two, "
        "which is exactly what the excess element is allowed. The bound is stated additively "
        "(`c l + 2 * l'.length ≤ c l' + 2 * l.length`) because Nat subtraction costs more arithmetic than it explains. "
        "What it changes downstream: `docs/LEAN-LOOP.md` now carries both rows, the one-position floor at 303 positions "
        "(2.34 per cent) and the chain floor at 152 (1.17-1.29 per cent depending on the English text used), and the live "
        "V-DELETE/repair fit at 2.78 per cent of positions passes the floor by a factor 2.4 - so the class is constrained, "
        "not excluded, and a fit below 1.17 per cent would be excluded by arithmetic. What it does not do: it bounds how "
        "much a chain *can* destroy, not how much a given rule *does* destroy, so the floor stays a floor until someone "
        "proves the matching lower bound for a specific rule.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-382", "--section", STAT, "--lane", "832-lean",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "lean/lp2/LP2/DeletionIter.lean",
                              "--evidence", "lean/lp2/AXIOMS.txt",
                              "--evidence", "docs/LEAN-LOOP.md"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-382")

    row = {
        "id": "E50", "date": "2026-12-16", "lane": "832-lean", "claims": ["K-INST-382"], "experiments": [EID],
        "statistic": "the number of adjacent equal pairs after a chain of deletions, with the junction to a prefix counted "
                     "inside the object, and the k-fold bound proved by induction on `List.Sublist`",
        "value": ("adjCount l + 2 * l'.length ≤ adjCount l' + 2 * l.length for l' a sublist of l; with 389 → 86 that forces "
                  "at least 152 touched positions, %s per cent of 12 956, against 303 positions and %s per cent from the "
                  "one-deletion bound; live repair fit %s per cent of positions passes the floor by %.1fx" %
                  (inc, inc_one, fires, (0.807 / 29.0 * 12956) / floor)),
        "null": "not a measurement: a kernel-checked inequality, footprint pinned at propext and Quot.sound",
        "argument": "theorem",
        "excludes": [
            "any deletion or silence construction whose fitted rate is below 1.17 per cent of positions: it cannot destroy "
            "the 303 repeats that separate English from the corpus, whatever its decoder does",
            "the reading that a chain of deletions can be as destructive per position as an adversarial choice - the bound "
            "is two per position, not unbounded"],
        "leaves": ["the matching lower bound for a specific rule: how much a chain actually destroys, which would turn the "
                   "floor into an estimate",
                   "the silence form of the same lemma, which is the next entry in the queue (`silentPrint_join_bound`)"],
        "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER"],
        "next": "the queue's next entry, `silentPrint_join_bound`: a hidden join prints a doublet exactly when its neighbours "
                "agree, so the count version bounds how much of the deficit a threshold can explain - the same shape of "
                "argument that closed substitution, and the only remaining class with a proved local fact and no count version",
    }

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    for r in rows:
        if r["id"] == "E45" and "E50" not in (r.get("next") or ""):
            r["next"] = ("the count version of the silent bound is the queue's next entry; the deletion half is closed in E50 "
                         "(adjCount_delete_iter, floor 1.17 per cent)")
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
