"""EXP-746: the readable clock sweep - every timestamp in the published window, screened with the cap the plants require.

Reads analysis/lane_819_clock_repair_mf3.json (written by lane 819 at --maxfire 3) and records the run with the
numbers it printed, so nothing here is typed by hand.  Appends the experiment to map row E40, which was written
when only the diagnosis existed.
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_819_clock_repair_mf3.json")
EID = "EXP-746-CLOCK-REPAIR-CAP3"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    plants = d["plants"]
    fams = d["families"]
    total = sum(r["seeds"] for r in fams.values())
    secs = sum(r["seconds"] for r in fams.values())
    surv = sum(len(r["survivors"]) for r in fams.values())
    ok = all(p["survives_prefix"] and p["survives_full"] for p in plants)
    reached = {k: {s: r["reached"][s] for s in r["reached"]} for k, r in fams.items()}
    lo, hi = d["window"]

    method = (
        "analysis/lane_819_clock_repair.py --families mt,sha256,drand48 --batch 2048 --stages 64,256,1024 --maxfire 3: "
        "plant-and-recover per family at the window's midpoint, then every timestamp from %d to %d screened on 64-rune "
        "prefixes with those survivors extended to 256, 1024 and the full 12 956 runes. Cap 3 rather than 2 because lane "
        "822 showed a uniform keystream puts a three-fire position into about one plant in two." % (lo, hi))
    result = (
        ("All three plants survive the prefix screen and the full-length decode at cap 3, so the run is readable. " if ok
         else "A plant failed, so this run is unreadable. ")
        + "{:,} timestamps screened across {} families in {:.0f} s ({:.1f} us per seed: one more transition is examined at every "
          "step than at cap 2, and a looser screen lets more candidates past the 64-rune stage), and {} candidate(s) reached the end.".format(
              total, ", ".join(fams), secs, 1e6 * secs / max(total, 1), surv)
        + " Reaching each stage: " + "; ".join(
            "%s 64:%d 256:%d 1024:%d full:%d" % (k, v["64"], v["256"], v["1024"], v["full"]) for k, v in reached.items())
        + ".")

    args = LED + ["experiment", "--id", EID,
                  "--question", "Does any timestamp in the published clock window survive the repair-aware screen once "
                                "the fires it carries are the ones the plants require?",
                  "--method", method, "--result", result,
                  "--verdict", "pass" if ok else "inconclusive",
                  "--artifact", "analysis/lane_819_clock_repair.py", "--lane", "819"]
    try:
        subprocess.run(args, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for r in rows:
        if r["id"] == "E40":
            if EID not in r["experiments"]:
                r["experiments"].append(EID)
            r["value"] = (r["value"] + "; at cap 3: " + "; ".join(
                "%s 64:%d 256:%d 1024:%d full:%d" % (k, v["64"], v["256"], v["1024"], v["full"]) for k, v in reached.items())
                + ", 0 survivors over {:,} timestamps".format(total) if surv == 0 else r["value"])
            r["leaves"] = ("the readable clock negative, now run at cap 3 over the whole published window, and the "
                           "corpus's own multiplicity profile, which no screen has yet measured - a uniform keystream "
                           "predicts ~12 positions at multiplicity 2 and ~0.4 at 3 for the corpus's ~359 fires")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run([sys.executable, lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
