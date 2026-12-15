"""Re-attach the three claims that pinned live files, per the registry's own rule: pin the script, not the growing log.

The claims written today cited run/STATUS.json (rewritten every 30 s by the sweep) and analysis/run-plan.jsonl (appended every slice). Both are
the state a claim describes; neither can hold a pin, because a pin asserts "this is what it was when the claim was made" and a live file
contradicts that every minute. The check then goes red for a reason that has nothing to do with the claim being wrong, which is how a strict
check gets switched off.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

FIX = {
    "K-INST-339": ["analysis/round27/P1-engine/grind27.c",
                   "analysis/round27/P1-engine/THREADS-4-RESET-EVIDENCE-STATUS.json"],
    "K-INST-341": ["analysis/lane_785_gpu_keystream.py",
                   "analysis/lane_785_gpu_keystream.json",
                   "analysis/launch.py"],
    "K-INST-342": ["analysis/launch.py",
                   "analysis/check_launch_gate.py",
                   "tests/test_launch_gate.py",
                   "analysis/preflight.sh"],
}

for cid, paths in FIX.items():
    cmd = LED + ["attach", "--id", cid, "--replace"]
    for p in paths:
        cmd += ["--evidence", p]
    subprocess.run(cmd, check=True)
    print("re-attached %s on %d frozen path(s)" % (cid, len(paths)))

subprocess.run(LED + ["build"], check=True)
subprocess.run(["python3", "analysis/build_positive.py"], check=True)
subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
subprocess.run(["python3", "analysis/repin.py"], check=True)
subprocess.run(LED + ["check"], check=True)
