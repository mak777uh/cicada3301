"""The gate that makes the 114-flag case impossible to repeat: every flag list must be registered, with a status.

`K-INST-406` says a candidate list is a to-do item, not a result. A rule in a claim is still only a rule, and this tree has already watched one such
list sit unread for months; so the accounting is now mechanical. `analysis/check_flag_lists.py` scans `analysis/` for any JSON with a non-empty
top-level `flags` array and fails preflight for one that is not in `analysis/flag-lists.json`, or that claims `adjudicated` against a claim id the
ledger does not hold. Registration is deliberately manual: adding a flag list to the tree must force a decision about it.

State of the tree when the gate went in: **18 lists**, one adjudicated (`gpu_block_py27.json`, the 114, `K-STAT-88`) and **17 owed**. The largest owed
list is the V-DELETE residue at 3 228 position-sets, which is priced as P31 - not because 3 228 flags are hopeful, but because that count is exactly the
shape that has been mistaken for a result before.

    python3 analysis/rec_714.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"


def main():
    reg = json.load(io.open(os.path.join(HERE, "flag-lists.json"), encoding="utf-8"))
    adjudicated = [f for f, e in reg.items() if e["status"] == "adjudicated"]
    owed = {f: e for f, e in reg.items() if e["status"] == "owed"}
    biggest = max(owed, key=lambda f: owed[f].get("n_flags") or 0)

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "A8-13" not in have:
        rows.append({
            "id": "A8-13", "audit": "A8", "audit_date": "2026-12-17",
            "source": "tenth pass, the flag-list accounting made mechanical",
            "claim": "a JSON artifact whose shape is a candidate list can outlive the instrument that produced it and be read by nobody; one such list "
                     "sat in this tree for months",
            "verdict": "confirmed, and now gated",
            "evidence": "analysis/check_flag_lists.py fails preflight for a flag list missing from analysis/flag-lists.json, or one claiming "
                        "adjudication against a claim the ledger does not hold. State at entry: %d lists, %d adjudicated (%s, K-STAT-88), %d owed; the "
                        "largest owed list is %s with %d entries" % (len(reg), len(adjudicated), adjudicated[0], len(owed), biggest,
                                                                      owed[biggest]["n_flags"]),
            "action": "owed lists are priced as P31; the register is the only place a list's status lives, so it cannot drift from the artifacts",
            "state": "closed"})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if "P31-FLAG-LISTS" not in {r["id"] for r in prows}:
        prows.append({
            "id": "P31-FLAG-LISTS",
            "title": "Adjudicate the 17 flag lists the new register says are owed, largest first, against the null of the maximum at three lengths",
            "buys": "`A8-13` and `K-INST-406` make the accounting mechanical but not the judgement: 17 lists are registered as owed, and one of them - "
                    "the V-DELETE residue - holds 3 228 position-sets, with 89 of them above a stricter gate. None has been re-scored under the current "
                    "instrument at more than one length, which is the exact test that turned the 114 GPU flags into null samples. The work is uniform "
                    "and cheap per list: score the listed seeds at n = 240/600/1200 against a null measured in the same process, ask whether z grows, "
                    "and record the answer in the register. Two of the lists are smoke-test residue and will close in a minute; the clock family shares "
                    "one null and should be done in one pass; the V-DELETE lists are the ones that can actually change a verdict, because a surviving "
                    "position-set would be a deletion schedule rather than a key.",
            "yields_reading": "maybe",
            "weight": 2,
            "hours": 4.0,
            "hours_basis": "one re-scoring pass over 17 lists with the instrument already built for P27; the V-DELETE pair needs its own null of the "
                           "maximum, which is the only part that is not a copy of the same three-length screen",
            "optimization": [
                "reuse lane_flags_readjudicate.py wholesale: the only per-list change is the loader of seeds and the length triple",
                "score the six clock lists in one pass, since they share a null and differ only in the generator",
                "close the two smoke-test lists by inspection and record why, rather than spending a screen on them",
            ],
            "evidence": ["analysis/check_flag_lists.py", "analysis/flag-lists.json", "analysis/lane_flags_readjudicate.py",
                         "analysis/gl_vdelete.json"],
            "probe": "re-score the 89 entries of gl_vdelete_hi.json at n = 240 and 1200 and report whether any z grows; if none does, the parent list of "
                     "3 228 is a null of the maximum and the item shrinks to paperwork.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
