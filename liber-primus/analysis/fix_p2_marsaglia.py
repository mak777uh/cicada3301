"""Correct the queue's new top row: the Marsaglia sweep is not "running now", 679 of its 756 units have never run.

The row became the top of the queue the moment P9 was closed, which is exactly when a stale phrase in a title stops being harmless prose and
starts steering the next half-day. Its own artifact settles it: out_marsaglia_space.json carries the unit count and ledger.json the checkpoint,
and MARSAGLIA-STATE.md reconciles them - 756 units, 77 checkpointed, 679 unrun. Nothing is running; the sweep has been idle since August.
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")

NEW_TITLE = ("Finish the Marsaglia public-pad sweep: 679 of 756 units were never run")
NEW_BASIS = ("estimate unchanged at 2 h, but the state is now stated instead of assumed: 756 units over the pad grid, 77 checkpointed, 679 unrun "
             "(C2/ledger.json and C2/MARSAGLIA-STATE.md, which reconciles the three counts 63/679/756 that circulate)")

rows = []
with open(PLAN, encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r["id"] == "P2-MARSAGLIA":
            print("was: %s" % r["title"])
            r["title"] = NEW_TITLE
            r["hours_basis"] = NEW_BASIS
            print("now: %s" % r["title"])
        rows.append(r)

tmp = PLAN + ".tmp"
with open(tmp, "w", encoding="utf-8") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")
os.replace(tmp, PLAN)

subprocess.run(["python3", os.path.join(HERE, "build_plan.py")], check=True)
