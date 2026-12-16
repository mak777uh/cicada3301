"""The grid is posted on #30, so the tree can say that its numbers left the building.

`K-EXT-41` is the measurement; this is its provenance. What a ledger otherwise cannot record is that a claim has
been *sent* - the maintainer asked for a grid of (n_blocks x contrast) power numbers, the grid exists, and the
answer it carries is the negative one about our own statistic. Row A23-04 says what is now waiting: their reading,
because it decides whether the next instrument is worth building.

    python3 analysis/rec_732.py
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
REG = os.path.join(HERE, "audit-register.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "13. What this project is against other labs"
URL = "https://github.com/Dukotah/cicada3301/issues/30#issuecomment-7783628873"
ART = ["analysis/c5b_misspec_grid.py", "analysis/c5b_misspec_grid.json", "analysis/c5b_misspec_grid.txt"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "c5b_misspec_grid.json"), encoding="utf-8"))
    sm = d["summary"]
    once(map_ledger.record_claim, "K-EXT-42",
         "the C5b misspecification grid is posted on issue #30 with its full table, its ceiling, and the negative "
         "verdict on our own statistic (best mean power %.3f, minimum %.3f, against a ceiling of %.3f)"
         % (sm["disp16"]["mean_power"], sm["disp16"]["min_power"], sm["ceiling"]["mean_power"]),
         detail="**What was sent.** The grid the maintainer asked for on #30, as a comment at %s: 39 cells, eight "
                "statistics, the Neyman-Pearson ceiling as the decidability bar, and the three structural findings "
                "the numbers carry - scale has to match the session count (0.93 at four sessions, 0.25 at "
                "sixty-four where the ceiling is 1.00), the free scan fails symmetrically (0.25 at 64/1.8, 0.72 at "
                "64/2.5), and the benchmark's alternating prior is the optimistic end of the family (0.55 "
                "alternating against 0.38 with i.i.d. rates in the same cell). **What it hands back to the "
                "challenge.** That the T7 band cannot supply a mechanism class for six of the 39 shapes, and that "
                "`ref_oracle`'s null side is drawn from the default prior whatever the cell, which makes the "
                "plant control a biased reference rather than a bound. **What it says about LP2.** Inside the null "
                "at every scale, now with the p-values attached and with the shapes it was measured over named."
                % URL,
         epistemic="established", evidence=ART, experiment="EXP-817-C5B-MISSPEC-GRID", section=EXT, lane="732")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "A23-04" not in have:
        rows.append({"id": "A23-04", "audit": "A23", "audit_date": "2026-12-17",
                     "source": "twenty-sixth pass, the grid posted",
                     "claim": "the next instrument is the scan over the number of sessions, with a null calibrated "
                              "on the search itself",
                     "verdict": "**open: the grid is posted and their reading decides what to build**",
                     "evidence": "K-EXT-42: posted at %s; K-EXT-41: the ceiling is 0.95-1.00 everywhere, so a "
                                 "statistic that scans the number of sessions has something to find" % URL,
                     "action": "wait for their reading of the grid before spending on the scan; C18's gate is the "
                               "place to run the LP2 direction, not a bare negative",
                     "state": "open"})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in rows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for r0 in erows:
        if r0["id"] == "E113" and "K-EXT-42" not in r0["claims"]:
            r0["claims"].append("K-EXT-42")
            r0["next"] = ("posted on #30 as %s; their reading decides whether the scan over the number of sessions "
                          "is worth building, and C18 is where the LP2 direction belongs" % URL)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in erows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
