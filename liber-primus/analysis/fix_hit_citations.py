"""Point the two records that cite the live hit file at the archived copy instead.

HIT-CANDIDATE.json was written before the hit log existed, and it was archived rather than destroyed when the lane's accounting became
log-based (see K-INST-350). Two records still cite the live path - K-EX-49 in the ledger and A2-R27 in the findings register - and they
are not wrong about what they describe, only about where it now lives. This moves the citation to the archive, which is a frozen file and
therefore the artifact those records should have been pointing at in the first place.
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MISSING = "analysis/round27/P1-engine/run/HIT-CANDIDATE.json"
ARCHIVED = "analysis/round27/P1-engine/run/HIT-CANDIDATE.pre-log-2026-09.json"

assert os.path.isfile(os.path.join(ROOT, ARCHIVED)), "the archived file must exist before anything cites it"

# 1. the ledger record, through its own tool so the pin is recomputed
ledger = os.path.join(HERE, "map-ledger.jsonl")
rows = [json.loads(l) for l in open(ledger, encoding="utf-8") if l.strip()]
rec = next((r for r in rows if r["id"] == "K-EX-49"), None)
assert rec, "K-EX-49 not found"
paths = []
for e in rec.get("evidence") or []:
    src = e.get("source") if isinstance(e, dict) else e
    if not isinstance(src, str):
        continue
    paths.append(ARCHIVED if src == MISSING else src)
if ARCHIVED not in paths:
    paths.append(ARCHIVED)
cmd = ["python3", os.path.join(HERE, "map_ledger.py"), "attach", "--id", "K-EX-49", "--replace"]
for p in paths:
    cmd += ["--evidence", p]
subprocess.run(cmd, check=True)
print("K-EX-49: evidence moved to the archive (%d path(s))" % len(paths))

# 2. the audit finding, as a plain path substitution
findings = os.path.join(HERE, "audit-findings.jsonl")
rows = [json.loads(l) for l in open(findings, encoding="utf-8") if l.strip()]
changed = 0
for r in rows:
    ev = r.get("evidence")
    if isinstance(ev, list):
        for i, e in enumerate(ev):
            src = e.get("source") if isinstance(e, dict) else e
            if src == MISSING:
                if isinstance(e, dict):
                    ev[i]["source"] = ARCHIVED
                else:
                    ev[i] = ARCHIVED
                changed += 1
    elif isinstance(ev, str) and ev == MISSING:
        r["evidence"] = ARCHIVED
        changed += 1
with open(findings, "w", encoding="utf-8") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")
print("audit-findings.jsonl: %d citation(s) moved" % changed)
