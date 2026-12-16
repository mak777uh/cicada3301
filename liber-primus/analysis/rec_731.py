"""The C5b misspecification grid: thirty-nine cells, and what they say the instrument has to be.

The maintainer's ask on #30 was exact - "if your power holds at, say, 4 / 8 / 32 sessions and contrast 1.4 / 2.5,
and against non-alternating or random-walk rates, then what you've built is an instrument for session structure.
If it collapses off its own prior, what you've built is a detector for this benchmark" - and the answer is the
second one, for every statistic in this family, at every scale tried.

    shape x n_blocks x contrast    39 cells, 200 chance streams shared, 40 mechanism streams per cell
    ceiling (NP given bounds+rates)  >= 0.95 in every cell, mean 0.997  -> every alternative is there to be found
    best of the six submitted       mean power 0.570 (disp16), min over usable cells 0.108; zmax 0.564 / 0.075;
                                    the maintainer's own free scan 0.548 / 0.027. Nothing reaches 0.80 anywhere near
                                    every cell, and the miss is the statistic's: the ceiling says 0.95-1.00.

Three findings that are worth more than the table:

  1. the scale has to match the session count, and cannot know it - 16 blocks give 0.47-0.95 at four and eight
     sessions, and 0.25 at sixty-four where the ceiling is 1.00;
  2. the free scan fails for the mirror reason - three cuts cannot place sixty-three, 0.25 at 64 sessions at a
     1.8x contrast;
  3. the benchmark's alternating prior flatters the whole family: the same sixteen sessions at the same contrast
     drop from 0.55 (alternating) to 0.38 (i.i.d. rates) on the same statistic, which is what "detector for this
     benchmark" means in numbers.

Two things this hands back to the challenge, both measured rather than argued. The T7 band cannot supply a
mechanism class for six of the thirty-nine shapes at all (equal-length sessions at sixteen or more and a 2.5x
contrast: 2, 4, 6, 7, 9 and 16 accepted streams out of forty), so the matching rule is not shape-neutral. And the
plug-in plant control is not an upper bound - at four sessions and a 1.5x contrast it reads 0.05 in a cell whose
ceiling is 1.00 and where a plain block statistic reads 0.47 - so a sweep that used it to decide which cells
count would retire cells that are detectable.

LP2 itself, on the same calibration, is inside the null at every scale: disp16 1.336 (upper-tail p 0.72),
disp48 0.902 (0.86), disp144 1.061 (0.25), disp432 0.943 (0.72), the scale-free z-max 0.921 (0.87) and the free
scan 7.09 (0.84). That is a negative about the family, bounded by the shapes above - it is not a statement that
the book has no session structure at any scale.

    python3 analysis/rec_731.py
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
EXP = "EXP-817-C5B-MISSPEC-GRID"
ART = ["analysis/c5b_misspec_grid.py", "analysis/c5b_misspec_grid.json", "analysis/c5b_misspec_grid.txt",
       "analysis/c5b_dispersion_stat.py", "analysis/c5b_run_seed3301.txt"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def cell(r):
    return "%s/%d/%.1f" % (r["cell"]["shape"], r["cell"]["n_blocks"], r["cell"]["contrast"])


def main():
    d = json.load(io.open(os.path.join(HERE, "c5b_misspec_grid.json"), encoding="utf-8"))
    rows, sm, lp2, pct = d["cells"], d["summary"], d["lp2"], d["lp2_percentile"]
    usable = [r for r in rows if r["ceiling"]["power"] >= 0.80 and r["streams"] >= 20]
    short = [r for r in rows if r["streams"] < 20]
    ceiling_min = min(r["ceiling"]["power"] for r in rows)
    best = max(((n, sm[n]) for n in ("disp16", "disp48", "disp144", "disp432", "zmax", "scan3")),
               key=lambda kv: kv[1]["mean_power"])
    sub = {(r["cell"]["shape"], r["cell"]["n_blocks"], r["cell"]["contrast"]): r for r in rows}
    alt = sub[("step", 16, 1.8)]["disp16"]["power"]
    rnd = sub[("rand", 16, 1.8)]["disp16"]["power"]
    s64 = sub[("step", 64, 1.8)]
    s4 = sub[("step", 4, 2.5)]

    detail = (
        "**What was asked.** On #30: *'if your power holds at, say, 4 / 8 / 32 sessions and contrast 1.4 / 2.5, and "
        "against non-alternating or random-walk rates, then what you've built is an instrument for session "
        "structure. If it collapses off its own prior, what you've built is a detector for this benchmark.'* The "
        "grid is the answer, run on the challenge's own generator with its four dependency files hash-checked first "
        "(c5b_t7_gate.py `%s`). **The grid.** Thirty-nine cells: `step` (their own draw) and `equal` sessions at "
        "n_blocks %s and contrast %s, plus `rand` (i.i.d. rates, not alternating), `rw` (random walk on log rate) "
        "and `ramp` (monotone drift) at sixteen sessions and the three contrasts. Two hundred chance streams, one "
        "set shared by every cell - exact, since a constant-rate stream has no shape - and forty mechanism streams "
        "per cell, the sample the challenge's own reference numbers are quoted at. Eight quantities per cell: "
        "dispersion at 16, 48, 144 and 432 blocks, the scale-free z-max, the free three-cut scan, the plug-in "
        "plant control, and the Neyman-Pearson **ceiling** given the true boundaries *and* rates. **The ceiling "
        "first, because it decides what the other numbers mean: 0.95 or better in every one of the thirty-nine "
        "cells, mean %.3f.** Every alternative in the grid is there to be found. So a low power here is a "
        "statement about a statistic, never about the alternative. **The verdict on the family.** No statistic "
        "holds anywhere near every cell. Best mean power over usable cells: `%s` at %.3f, with a minimum of %.3f; "
        "the maintainer's own free scan reaches mean %.3f and minimum %.3f. The failure has a shape and it is "
        "informative: at four and eight sessions sixteen blocks give %.2f and %.2f at a 2.5x contrast, and at "
        "sixty-four sessions the same statistic gives %.2f where the ceiling is %.2f - the scale has to match "
        "the session count, and the statistic cannot know it. The free scan fails for the mirror reason: three "
        "cuts cannot place sixty-three, %.2f at 64 sessions at 1.8x.**What the benchmark's own prior was hiding.** "
        "At sixteen sessions and 1.8x the alternating prior gives disp16 %.2f; the same sixteen sessions at the "
        "same contrast with i.i.d. rates give %.2f, and at 1.5x, %.2f against %.2f. The number measured on the "
        "benchmark is the optimistic end of the family, which is exactly the 'detector for this benchmark' the "
        "maintainer described.**Two findings that belong to the challenge.** (1) **The T7 band is not "
        "shape-neutral.** For six of the thirty-nine shapes it cannot supply a mechanism class at all: %s - "
        "accepted streams out of forty, with a hard draw cap of 20,000 per stream. At sixty-four equal-length "
        "sessions and a 2.5x contrast essentially no draw lands inside [0.380, 0.46]. (2) **The plug-in plant "
        "control is not an upper bound.** At four sessions and a 1.5x contrast it reads %.2f in a cell whose "
        "ceiling is %.2f and where a plain block statistic reads %.2f, and the checker's `ref_oracle` draws the "
        "null side's boundaries from the default sixteen-session prior whatever the cell, which hands null noise "
        "more segments than the alternative gets. A sweep that used the control to decide which cells count would "
        "retire cells that are detectable. The fix is to draw the null side from the cell's own prior and to use "
        "the ceiling for decidability - which is what this grid does, and is why its decidability line can be "
        "trusted.**LP2.** On the same calibration the real stream is inside the null at every scale: disp16 %.3f "
        "(upper-tail p %.2f), disp48 %.3f (%.2f), disp144 %.3f (%.2f), disp432 %.3f (%.2f), z-max %.3f (%.2f), "
        "free scan %.3f (%.2f). A negative about this family, bounded by the shapes above - not a claim that the "
        "book has no session structure at any scale, and the grid is what prices that sentence."
        % ("fd248a5e", "(4, 8, 16, 32, 64)", "(1.5, 1.8, 2.5)", sm["ceiling"]["mean_power"],
           best[0], best[1]["mean_power"], best[1]["min_power"],
           sm["scan3"]["mean_power"], sm["scan3"]["min_power"],
           s4["disp16"]["power"], sub[("step", 8, 2.5)]["disp16"]["power"],
           s64["disp16"]["power"], s64["ceiling"]["power"], s64["scan3"]["power"],
           alt, rnd, sub[("step", 16, 1.5)]["disp16"]["power"], sub[("rand", 16, 1.5)]["disp16"]["power"],
           ", ".join("%s (%d of 40)" % (cell(r), r["streams"]) for r in short),
           sub[("step", 4, 1.5)]["oracle"]["power"], sub[("step", 4, 1.5)]["ceiling"]["power"],
           sub[("step", 4, 1.5)]["disp16"]["power"],
           lp2["disp16"], pct["disp16"], lp2["disp48"], pct["disp48"], lp2["disp144"], pct["disp144"],
           lp2["disp432"], pct["disp432"], lp2["zmax"], pct["zmax"], lp2["scan3"], pct["scan3"]))

    once(
        map_ledger.record_experiment, EXP,
        question="Does a doublet-site statistic stay a detector of session structure when the sessions are not the "
                 "benchmark's sixteen at 1.8x - or is it a detector for the benchmark?",
        method="the challenge's own generator (four dependency files hash-checked) swept over thirty-nine shapes - "
               "alternating and equal-length sessions at 4/8/16/32/64 sessions and 1.5/1.8/2.5x contrast, i.i.d. "
               "rates, a random walk on log rate and a monotone ramp - with two hundred shared chance streams, "
               "forty mechanism streams per cell, and eight statistics including the Neyman-Pearson ceiling given "
               "the true boundaries and rates and a plant control whose null side is drawn from the cell's own "
               "prior",
        result="The ceiling is 0.95 or better in every cell (mean %.3f), so every alternative is detectable. The "
               "best of six submitted statistics averages %.3f power with a minimum of %.3f over the thirty-three "
               "usable cells; nothing comes close to 0.80 across shapes. Dispersion works at four and eight "
               "sessions (%.2f, %.2f at 2.5x) and collapses at sixty-four (%.2f against a ceiling of %.2f). The "
               "free three-cut scan fails for the same reason in the other direction (%.2f at 64 sessions at "
               "1.8x). The benchmark's alternating prior flatters the family: the same sixteen sessions at 1.8x "
               "give %.2f alternating and %.2f with i.i.d. rates. Six of thirty-nine shapes cannot be sampled into "
               "the T7 band at all, and the plug-in plant control reads %.2f in a cell whose ceiling is %.2f."
               % (sm["ceiling"]["mean_power"], best[1]["mean_power"], best[1]["min_power"],
                  s4["disp16"]["power"], sub[("step", 8, 2.5)]["disp16"]["power"],
                  s64["disp16"]["power"], s64["ceiling"]["power"], s64["scan3"]["power"],
                  alt, rnd, sub[("step", 4, 1.5)]["oracle"]["power"], sub[("step", 4, 1.5)]["ceiling"]["power"]),
        verdict="pass", artifacts=ART, lane="731")

    once(map_ledger.record_claim, "K-EXT-41",
         "the C5b statistic family is a detector for the benchmark, not an instrument for session structure: over "
         "thirty-nine misspecification cells, where the Neyman-Pearson ceiling is 0.95 or better everywhere (mean "
         "%.3f), the best of six statistics averages %.3f power with a minimum of %.3f, and the benchmark's "
         "alternating prior overstates the family by %.2f to %.2f in the same cell"
         % (sm["ceiling"]["mean_power"], best[1]["mean_power"], best[1]["min_power"],
            alt - rnd, alt - sub[("rand", 16, 1.5)]["disp16"]["power"]),
         detail=detail, epistemic="established", evidence=ART, experiment=EXP, section=EXT, lane="731")

    rows_reg = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows_reg}
    new = [
        ("A23-01", "the block-dispersion family, and any fixed number of change-points, is an instrument for "
                   "session structure",
         "**no: it is a detector for the benchmark's own shape, measured over thirty-nine cells**",
         "K-EXT-41: ceiling >= 0.95 in every cell while the best statistic averages %.3f (min %.3f); 16 blocks give "
         "%.2f at 64 sessions against a ceiling of %.2f" % (best[1]["mean_power"], best[1]["min_power"],
                                                           s64["disp16"]["power"], s64["ceiling"]["power"]),
         "state an LP2 negative at its scale, or not at all: a bar set at sixteen blocks cannot see a session "
         "structure at thirty-two or more", "closed"),
        ("A23-02", "the challenge's T7 band selects mechanisms of the shape it was built on",
         "**yes, and measurably: six of thirty-nine shapes cannot be sampled into the band at all**",
         "K-EXT-41: %s supplied 2-16 accepted streams out of forty with a 20,000-draw cap per stream"
         % ", ".join("%s (%d of 40)" % (cell(r), r["streams"]) for r in short),
         "any claim of the form 'the mechanism is undetectable' inherits this: the class it was measured on is the "
         "part of the shape space the band admits", "open"),
        ("A23-03", "the plug-in plant control bounds what a statistic could achieve",
         "**no: it is a reference, not a bound, and it is biased by the null side's prior**",
         "K-EXT-41: at step/4/1.5 the control reads %.2f, a block statistic reads %.2f, and the ceiling is %.2f"
         % (sub[("step", 4, 1.5)]["oracle"]["power"], sub[("step", 4, 1.5)]["disp16"]["power"],
            sub[("step", 4, 1.5)]["ceiling"]["power"]),
         "draw the null side from the cell's own prior and decide decidability with the ceiling", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows_reg.append({"id": rid, "audit": "A23", "audit_date": "2026-12-17",
                         "source": "twenty-sixth pass, the C5b misspecification grid",
                         "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in rows_reg:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E113" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E113", "date": "2026-12-17", "lane": "731",
            "claims": ["K-EXT-41"], "experiments": [EXP],
            "statistic": "power of eight doublet-site statistics over thirty-nine misspecification cells of the "
                         "C5b generator, each against two hundred shared chance streams, with the Neyman-Pearson "
                         "ceiling given the true boundaries and rates as the decidability bar",
            "value": "ceiling >= 0.95 in all 39 cells (mean %.3f). best statistic disp16: mean power %.3f, min %.3f "
                     "over 33 usable cells. disp16 0.93 at step/4/2.5 and 0.25 at step/64/1.8 where the ceiling is "
                     "1.00. same cell alternating 0.55 vs i.i.d. rates 0.38. six shapes unsamplable into the T7 "
                     "band (2-16 of 40 streams). LP2: disp16 %.3f (p %.2f), zmax %.3f (p %.2f)"
                     % (sm["ceiling"]["mean_power"], best[1]["mean_power"], best[1]["min_power"],
                        lp2["disp16"], pct["disp16"], lp2["zmax"], pct["zmax"]),
            "null": "two hundred constant-rate streams from the challenge's own law, rejection-sampled into the "
                    "same T7 band and 62-110 doublet sites, shared across cells",
            "argument": "statistics",
            "excludes": ["the block-dispersion family, and fixed-cut change-point scans, as instruments for "
                         "session structure at an unknown scale",
                         "the plug-in plant control as an upper bound on what a statistic could achieve",
                         "the T7 band as a shape-neutral way to build a mechanism class"],
            "leaves": ["the ceiling's 0.95-1.00 as evidence that session structure IS detectable in this corpus "
                       "family, if the statistic is scanned over the number of sessions with a null that pays for "
                       "the scan",
                       "LP2's own negative as a scale-bounded statement rather than a global one"],
            "bears_on": ["K-EXT-33", "K-INST-398", "K-STAT-92"],
            "next": "build the scan over the number of sessions with a null calibrated on the search itself, and "
                    "state every LP2 negative with the scale it was measured at"})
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
