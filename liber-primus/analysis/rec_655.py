"""The clock-space sweep was built, plant-checked, smoke-run - and stopped before it finished, which is what gets recorded.

The instrument is worth having even though the full window did not complete: the screen now runs on 64 generated symbols per candidate and only extends what survives,
so the 1.34-million-timestamp clock space is priced in minutes rather than in the 1 742 hours the original decode cost. The plants at every family survive the prefix
and the full-length decode, which is what licenses the sweep.

The smoke run: 20 000 MT19937 timestamps, 85 of them survive the 64-rune prefix and none survive to 256. The full window was started and stopped, because WSL became
unresponsive under the load it shared with the round-27 sweep - and a stopped run with a plant-verified instrument is a different object from a finished negative, so
it is filed as inconclusive rather than dressed as a result.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-740-CLOCK-REPAIR-SMOKE", lane="819",
           question="Is the clock space affordable to re-screen with the repair carried, and what survives a 64-rune prefix?",
           method="Drift Viterbi batched over candidate keystreams from analysis/lane_clock_families.py, screening the first 64 corpus runes and generating only the "
                  "symbols the prefix needs, then extending survivors to 256, 1024 and 12 956. A plant per generator family, enciphered at the corpus's suppression, "
                  "must survive both the prefix and the full decode before any timestamp is judged - and it caught two generator bugs on the way, both of which had "
                  "dropped the position term from the key index.",
           result="Plants survive at mt, sha256 and drand48 (prefix and full-length). Smoke run: 20 000 timestamps of the mt family in 31 s, 1.53 ms per candidate; 85 "
                  "survive the 64-rune prefix, 0 survive to 256. The full 445 653-timestamp window across three families was started and stopped: WSL became "
                  "unresponsive under the load it shared with the round-27 sweep, so the family totals are unmeasured and no exclusion is claimed from them.",
           verdict="inconclusive", artifact="analysis/lane_819_clock_repair.py")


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
    print(json.dumps({"recorded": EXP["id"], "verdict": EXP["verdict"]}, indent=1))


if __name__ == "__main__":
    main()
