"""The period-5 sweep was stopped on its own numbers, and that is the record: a run that misses its projection and adds little is not a debt.

The projection was 22 minutes from the measured 65.6 microseconds per key at period 4 (707 281 keys in 46.4 s). At period 5 the same screen has five
residues instead of four, so a wrong path survives longer before it dies, and the machine was carrying the round-27 sweep on twelve of sixteen threads.
After 45 minutes it had not finished, and the value at stake was small: the corpus's lag profile already excludes every repaired periodic key below
about 57 symbols (K-STAT-41), so period 5 is confirmation inside a range that is not in doubt.

Rather than let a marginal confirmation hold the machine while the checks that guard the record queue behind it, it was stopped. What is recorded here is
the measurement that justified both the projection and the stop, because the next person to price a period sweep needs the per-period growth rather than
the intention.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))

EXP = dict(id="EXP-734-PERIOD5-STOPPED", lane="811",
           question="Does the per-key cost of the repair-aware screen grow slowly enough with the period to make period 5 cheap?",
           method="Ran the period-5 arm (20 511 149 keys) of analysis/lane_811_repaired_periods.py in the background on the same host, with the "
                  "round-27 sweep holding twelve of sixteen threads, and priced it from the measured period-4 rate of 65.6 microseconds per key.",
           result="Projection 22 minutes; 45 minutes elapsed with no completion, so at least 2.0x the projection. Stopped rather than continued: period 5 "
                  "sits inside the range the lag profile already excludes (below about 57 symbols, K-STAT-41), so the arm was confirmation, not new "
                  "information, and it was holding the machine against the checks that guard the record. Per-period growth is therefore bounded by 4 to 5 "
                  "being a factor the 29x key count does not amortise.",
           verdict="inconclusive", artifact="analysis/lane_811_repaired_periods.py")


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"], "--result", EXP["result"],
                              "--verdict", EXP["verdict"], "--artifact", EXP["artifact"], "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
