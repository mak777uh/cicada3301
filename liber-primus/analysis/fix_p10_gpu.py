"""Correct a false row in the plan: it says this host has no GPU, and this host has one, measured.

A plan that carries a stale blocker is worse than a gap, because the blocker is what excuses the row from being scheduled. P10-GPU has been
reading "blocked on input: this host has no GPU" while K-INST-341 measured an RTX 3070 doing the keystream bit-exact at 3.05M-13.9M seeds/s.
The row is now scheduled on the measurement: the keystream port is real and worth 1.09x the task, the decode port is the one that pays and is
projected at 20-50x, and both numbers are already in the cookbook. The hours are the decode port's, because that is the work with the payoff.
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")

NEW = {
    "hours": 12.0,
    "hours_basis": ("estimate from the measured split: the keystream port already works (RTX 3070, bit-exact 200/200, 3.05M-13.9M seeds/s) and "
                    "buys 1.09x the task, so the hours go to the decode port, which carries 90.7% of the work and is projected at 20-50x. A "
                    "narrow beam per thread is affordable (width 16 costs 4 candidates of 135) and V1 64/64 must pass before it replaces anything"),
}

rows = []
with open(PLAN, encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r["id"] == "P10-GPU":
            r.update(NEW)
            if not any("K-INST-341" in str(e) for e in (r.get("evidence") or [])):
                r.setdefault("evidence", []).append("analysis/opt-cookbook.json")
            print("P10-GPU: scheduled at %.1f h, basis replaced" % NEW["hours"])
        rows.append(r)

tmp = PLAN + ".tmp"
with open(tmp, "w", encoding="utf-8") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")
os.replace(tmp, PLAN)

subprocess.run(["python3", os.path.join(HERE, "build_plan.py")], check=True)
print("plan rebuilt")
