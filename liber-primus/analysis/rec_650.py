"""The doublet deficit is not only the one anomaly in the corpus - it is the instrument that excludes the structural family.

The project has summarised LP2 as flat everywhere and treated that flatness as the evidence against structural hypotheses: folds, strides, dot masks,
columnar reads. The flatness cannot carry that. A permutation maps an iid-uniform stream to an iid-uniform stream, so no lag statistic has power against
one, and the measurement says so: a width-5 columnar read leaves max |z| at 1.82 over lags 1 to 40 and a stride-3 walk at 2.17.

What does carry it is the deficit, because suppression of adjacent equalities is a *local* property. Destroy the adjacency and the suppression stops
applying, so the doublet rate climbs back towards 3.45 per cent - and it climbs at 35 to 41 sigma:

    columnar width 5   0.667 % -> 3.605 %   41.1 sigma
    stride 3           0.667 % -> 3.173 %   35.0 sigma
    full shuffle       0.667 % -> 3.389 %   38.1 sigma

The dose-response gives the number a structural hypothesis has to fit: permuting the order in blocks of size k destroys a fraction 1/k of the adjacencies,
and the corpus tolerates a rate no higher than 0.882 per cent at 3 sigma, which allows at most about 12 per cent of adjacencies destroyed. A dot mask at a
fixed phase, a columnar read and a stride walk all destroy essentially all of them.

So the elephant gets a sentence it did not have: the one broken symmetry is doing two jobs - it is the only thing in the corpus that carries information,
and it is the only statistic with power over the class of constructions that the flatness cannot see.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"

EXP = dict(id="EXP-735-STRUCTURE-POWER", lane="814",
           question="Which statistic has power against position-selecting and position-permuting constructions - flatness or the doublet deficit?",
           method="A generator carrying the corpus's suppression (0.807, redraw on an adjacent repeat), 12 956 runes. Measured the lag profile (lags 1, 2, "
                  "3, 4, 5, 8, 12, 20, 40) and the doublet rate for a width-5 columnar read, a stride-3 walk, and a block-permutation dose-response over "
                  "block sizes 1 to 12 956, which destroys a fraction 1/k of the original adjacencies. The corpus's own 3-sigma upper bound on the doublet "
                  "rate (0.667 per cent over 12 955 pairs) is the acceptance line.",
           result="Lag profile blind: max |z| 1.82 (columnar) and 2.17 (stride). Doublet rate decisive: 3.605 per cent (41.1 sigma) and 3.173 per cent "
                  "(35.0 sigma), against a corpus rate of 0.667 per cent and a 3-sigma ceiling of 0.882 per cent. Dose-response crosses the ceiling between "
                  "75 and 90 per cent of adjacencies kept, so the tolerable loss is about 12 per cent.",
           verdict="pass", artifact="analysis/lane_814_structure_power.py")

CLAIM = dict(id="K-STAT-42", section=STAT, lane="814", epistemic="established",
             text="LP2's doublet deficit, not its flatness, is what excludes every position-selecting or position-permuting construction. On a stream carrying "
                  "the same suppression, a width-5 columnar read raises the doublet rate from 0.667 to 3.605 per cent (41.1 sigma over 12 955 pairs) and a "
                  "stride-3 walk to 3.173 per cent (35.0 sigma), while the lag profile stays at noise (max |z| 1.82 and 2.17 over lags 1 to 40). The "
                  "block-permutation dose-response puts the tolerable loss of adjacency at about 12 per cent: past that the rate exceeds the corpus's "
                  "0.882 per cent ceiling at 3 sigma.",
             detail="Why established. The dose-response is monotone and measured on the same generator, the two named transforms are measured in the same file, "
                    "and the statistic that carries the power is identified rather than assumed - the reason is structural, since suppression is a property of "
                    "adjacency and a permutation destroys adjacency. What it changes. The project's summary was that the corpus is flat everywhere and that "
                    "this flatness is the evidence against structural hypotheses; the flatness has no power here, and the deficit excludes the family at 35 to "
                    "41 sigma. So the one broken symmetry does two jobs: it is the only carrier of information and the only instrument with power over the "
                    "structural class. Not covered: disorder that preserves most adjacencies (below ~12 per cent loss), which this bound cannot see; whether the "
                    "corpus's own per-page structure is consistent with the bound; and other generators for the same dose-response.",
             evidence=["analysis/lane_814_structure_power.py", "analysis/lane_814_structure_power.json"],
             exp="EXP-735-STRUCTURE-POWER")

ROW = {"id": "E31", "date": "2026-12-15", "lane": "814", "claims": ["K-STAT-42"], "experiments": ["EXP-735-STRUCTURE-POWER"],
       "statistic": "power of the lag profile against the doublet rate over selection and permutation constructions",
       "value": "lag max |z| 1.82 and 2.17; doublet rate 3.605 % (41 sigma) and 3.173 % (35 sigma) against the corpus's 0.667 %; tolerable adjacency loss ~12 %",
       "null": "the same generator without the transform, which is the corpus-like stream itself",
       "argument": "instrument",
       "excludes": ["the reading that the flat lag profile is the evidence against masks, strides and columnar reads: it has no power there",
                    "any construction that destroys more than about 12 per cent of adjacent pairs, at 3 sigma on the doublet rate"],
       "leaves": "disorder that keeps adjacencies (a reorder smaller than 12 per cent), and any construction whose suppression is not local",
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER"],
       "next": "test the bound on the corpus per page, since page-level reordering would destroy adjacency inside a page and the deficit is measured whole-book"}


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"], "--result", EXP["result"],
                              "--verdict", EXP["verdict"], "--artifact", EXP["artifact"], "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"], "--epistemic", CLAIM["epistemic"],
                 "--text", CLAIM["text"], "--detail", CLAIM["detail"], "--experiment", CLAIM["exp"]]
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
