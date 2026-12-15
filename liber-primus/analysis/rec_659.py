"""K-INST-377: the clock sweep's plant gate fired, and it was right - the cap, not the plant, was wrong.

The sweep finished and refused to be read: two of three plants failed the screen. Diagnosis (lane 822) is exact
rather than statistical - a drift DP that allows two fires at a position has no transition for a position that
fired three times, so the plant's own path is unrepresentable from that position on and every prefix covering it
dies.  The plants' fire patterns:

    mt      372 fires, multiplicity {0: 12598, 1: 344, 2: 14}         no position above 2
    sha256  383 fires, multiplicity {0: 12580, 1: 370, 2: 5, 3: 1}     one at position 14  -> prefix 64 dies
    drand48 360 fires, multiplicity {0: 12607, 1: 339, 2: 9, 3: 1}     one at position 7288 -> only the full decode dies

and the shape is the chain law that K-INST-376 proves: each extra fire needs the rejected draw to print the
previous symbol, so multiplicity falls by 29 per step - 344/29 = 11.9 against 14 measured, 14/29 = 0.48 against 1.
So a uniform keystream puts a three-fire position in one plant in two, which is a property of the construction and
not of these three seeds, and a cap of two was too tight for the instrument to read its own plants.

The rerun at cap 3 passes all three plants at every stage, and that is the readable sweep.  Cost is unchanged
(1.4 ms per seed, because a wrong candidate dies by rune 20 whatever the cap).
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP1 = dict(id="EXP-745-PLANT-MULTIPLICITY-DIAGNOSIS", lane="822",
            question="Why did the sha256 and drand48 plants fail the repair-aware clock screen when the mt plant passed?",
            method="analysis/lane_822_plant_diagnosis.py: replay each family's plant through lane 819's own encoder (seed 5, suppression 0.807), record the number of fires at every position, compare with the multiplicity the drift DP allows (cap 2), and screen prefixes 64, 256, 1024 and the full length with the plant's own keystream.",
            result="The plants are not broken; the cap is. mt fires 372 times with multiplicity {0: 12598, 1: 344, 2: 14} and no position above two, so it survives every stage. sha256 fires 383 times with one three-fire position at 14, drand48 360 with one at 7288, and a cap-2 DP cannot represent those paths, so sha256 dies from prefix 64 onward and drand48 only at full length. The counts follow the chain law of K-INST-376 (344/29 = 11.9 against 14 two-fire positions, 14/29 = 0.48 against 1 three-fire).",
            verdict="pass", artifact="analysis/lane_822_plant_diagnosis.py")

CLAIM = dict(id="K-INST-377", section=INST, lane="822", epistemic="established",
             text="The repair-aware screen's two-fire cap was too tight to read its own plants, and the reason is the chain law rather than a bug: a position fires k times only if k rejected draws each printed the previous symbol, so the multiplicity of a uniform keystream falls by 29 per step (measured 344 / 14 / 1 at multiplicities 1 / 2 / 3 in a 372-fire plant, against 344 / 11.9 / 0.48 predicted). A cap of two therefore cannot represent about one plant in two, and the first clock sweep - 1 337 014 timestamps, 0 survivors past 256 runes - was correctly refused by its own gate. At cap 3 all three plants survive every stage and the sweep becomes readable.",
             detail="Why established: the diagnosis is a replay of the plant through the encoder that built it, so there is nothing to argue about - the failing plants each contain exactly one position with three fires, the passing one contains none, and the prefix that dies is the prefix that covers the three-fire position (sha256 at 14 kills the 64-rune stage, drand48 at 7288 leaves the prefix stages alive and kills the full-length one). What this corrects in our own record: the cap was inherited from K-INST-368's bound of three fires per position, which is a bound on what a key *can* do, and it was silently used as a bound on what a keystream *will* do. The two are different, and the plant gate is the instrument that caught the difference. What is not settled here: whether the corpus itself has positions that fire three times - ~359 fires over 12 956 positions predicts 12.4 positions at multiplicity 2 and 0.4 at 3 for a uniform keystream, so the corpus is likely to contain one three-fire position too, which is why the cap is an instrument setting rather than a corpus fact.",
             evidence=["analysis/lane_822_plant_diagnosis.py", "analysis/lane_819_clock_repair.py"],
             exp="EXP-745-PLANT-MULTIPLICITY-DIAGNOSIS")

ROW = {"id": "E40", "date": "2026-12-15", "lane": "822", "claims": ["K-INST-377"],
       "experiments": ["EXP-745-PLANT-MULTIPLICITY-DIAGNOSIS"],
       "statistic": "the multiplicity of fires at a position in a plant built from a uniform keystream, against the cap the drift DP allows",
       "value": "mt {1: 344, 2: 14, 3: 0}; sha256 {1: 370, 2: 5, 3: 1 at position 14}; drand48 {1: 339, 2: 9, 3: 1 at position 7288}; ratios 344/29 = 11.9 and 14/29 = 0.48",
       "null": "the chain law of K-INST-376, which predicts the multiplicity ratio of 29 per step rather than supplying a threshold",
       "argument": "instrument",
       "excludes": ["the reading that the failing plants were wrong: the plants were right and the cap was two, so the first clock sweep's negative was unreadable rather than wrong"],
       "leaves": "the readable clock negative, which the cap-3 rerun carries, and the corpus's own multiplicity profile, which no screen has yet measured - a uniform keystream predicts ~12 positions at multiplicity 2 and ~0.4 at 3 for the corpus's ~359 fires",
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey", "OTP-class"],
       "next": "measure the corpus's fire multiplicity directly: if a decode exists at all, the positions that fire twice must be where the key repeats, and the count of them is fixed by the deficit at ~12 - which is a constraint the screens can use before any language model is consulted"}


def main():
    for e in (EXP1,):
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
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
        subprocess.run([sys.executable, lane], check=True)


if __name__ == "__main__":
    main()
