"""The drift has no locatable boundaries, and the map says so instead of calling it structure.

The elephant map's only unexplained fact was the drift: gap autocorrelation +0.384 against a constant-strength filter's own null, with no row
able to say what it is. This closes it with the test that can actually decide - a change-point scan with a null simulated from the corpus's
own model and a plant that shows the scan is not blind.

The plant is the part that matters. A 4x rate change planted at the middle of a book of the same length and page structure is recovered in 95
per cent of 40 runs (mean LLR 50.4), so the procedure has power. The corpus's best split is 4.77 against a null of 4.86 +- 2.41, z = -0.04.
No boundary is locatable. The drift is therefore either a slow modulation below the resolution of 86 events or a fluctuation, and the map
records it as unresolved rather than structured - which is a correction to prose written two days ago, including mine.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SEC = "2. Statistics of the corpus and what they exclude"

EXP = dict(id="EXP-720-DOUBLET-CHANGEPOINTS", lane="800",
           question="Does the book have regime boundaries in the doublet rate, and if it does not, is that because there are none or because "
                    "86 events cannot see one?",
           method="Poisson change-point statistic scanned over every split position with a 400-site minimum segment, against 200 simulated "
                  "constant-rate memory-one chains at q = 86/12901 cut into the corpus's own page lengths; plus 40 planted chains with the rate "
                  "changed 4x at the middle of the book, to measure the procedure's own power.",
           result="Corpus best split LLR 4.77 at site 4560, against a null of 4.86 +- 2.41 (95th percentile 9.01): z = -0.04, and binary "
                  "segmentation at the null's threshold finds zero boundaries. The plant recovers a 4x change in 38 of 40 runs (95 per cent) "
                  "with mean LLR 50.4, so the scan is not blind.",
           verdict="pass", artifact="analysis/lane_800_doublet_changepoints.py")

CLAIM = dict(id="K-STAT-34", section=SEC, lane="800", epistemic="bounded",
             text="The doublet-rate drift has no locatable regime boundaries at the resolution of 86 events: the best change point in the "
                  "corpus scores LLR 4.77 against 200 constant-rate nulls of 4.86 +- 2.41 (z = -0.04), and segmentation at the null's own 95th "
                  "percentile finds zero boundaries - while the same procedure recovers a planted 4x rate change at the middle of the book in "
                  "38 of 40 runs with mean LLR 50.4. The drift is real as a correlation (gap ac1 +0.384) and unresolved as a structure.",
             detail="Why bounded rather than established. The negative is measured against a null and a plant, so it is a reading rather than "
                    "an absence - but it is bounded by the power that was measured: a 4x step is visible, a 1.3x step is not, and the drift the "
                    "correlation reports need not be a step at all. What it settles: no page-scale or half-book-scale regime change can be "
                    "claimed from this corpus, which retires the 'segment the book by doublet density' plan and corrects the reading that the "
                    "modulation was an exploitable structure. What it does not settle: a slow modulation, which needs a statistic that does not "
                    "need 1500 runes per window, or a segmentation on a different observable than the doublet count. related: EXP-720, K-STAT-21, "
                    "K-STAT-31, E06 on the elephant map.",
             evidence=["analysis/lane_800_doublet_changepoints.py", "analysis/lane_800_doublet_changepoints.json", "docs/ELEPHANT-MAP.md"],
             exp="EXP-720-DOUBLET-CHANGEPOINTS")

ROW = {
    "id": "E20", "date": "2026-12-15", "lane": "800", "claims": ["K-STAT-34"],
    "experiments": ["EXP-720-DOUBLET-CHANGEPOINTS"],
    "statistic": "change-point scan on the doublet sites, with a planted 4x rate change as the power control",
    "value": "corpus best split LLR 4.77 against a constant-rate null of 4.86 +- 2.41 (z -0.04), zero boundaries at the null's 95th percentile; "
             "plant recovered in 38 of 40 runs (mean LLR 50.4)",
    "null": "200 memory-one chains at q = 86/12901, cut into the corpus's own page lengths, plus 40 planted chains with a 4x rate change",
    "argument": "statistic",
    "excludes": ["any claim that the book segments into doublet-density regimes at page scale or half-book scale",
                 "the 'segment the book by doublet density' attack as a foothold"],
    "leaves": "a slow modulation below the resolution of 86 events, or a fluctuation of a single rate - unresolved, and now stated as unresolved",
    "bears_on": ["V-DELETE", "V-SILENT", "autokey"],
    "next": "a statistic for the drift that does not need 1500 runes per window: the gap sequence's own spectrum, or a segmentation on the "
            "candidate pmax stream from the sweep rather than on the doublet count",
}


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                              "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                              "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if ROW["id"] not in have:
        rows.append(ROW)
    for r in rows:
        if r["id"] == "E06":
            r["next"] = ("answered in E20: no locatable boundaries at 95 per cent plant power. What remains is a statistic for a slow "
                         "modulation, not a segmentation")
            r["leaves"] = ("the strength drifts, measurably, and no change point is locatable at 86 events - so 'modulated' is a correlation "
                           "and not a regime map")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
