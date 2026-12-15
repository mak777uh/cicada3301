"""Restore the four claims the taint detector flagged wrongly, and keep the exemption list as the place that decision lives.

The detector matches a source pattern: `parse_master()` together with a stale readable-page set. That pattern is right for the screens it
was written for and wrong for four claims, and the mistake was visible the moment it printed: it flagged `K-COR-87`, which *is* the
finding about the contaminated loader, and three rows whose statistic is a price rather than a verdict. A detector that cannot tell a
measurement from its own subject will eventually mark the audit as evidence of the thing it audited, so the exemption is written down with
a reason per claim, in `analysis/loader-taint-exempt.json`, and the detector reads it.

This restores those four to the status they had before the previous lane re-opened them, taking the prior status from the committed ledger
rather than from memory.
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
LED = ["python3", "analysis/map_ledger.py"]
GIT = "git"


def prior_status():
    """The committed ledger's status for each claim, so a restore uses evidence rather than recollection."""
    out = subprocess.run([GIT, "show", "HEAD:liber-primus/analysis/map-ledger.jsonl"], capture_output=True, text=True, cwd=ROOT)
    if out.returncode != 0:
        raise SystemExit("cannot read the committed ledger: %s" % out.stderr.strip()[:200])
    out2 = subprocess.run([GIT, "show", "HEAD^:liber-primus/analysis/map-ledger.jsonl"], capture_output=True, text=True, cwd=ROOT)
    rows = [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
    before = {c["id"]: c.get("epistemic") for c in rows if c.get("kind") == "claim"}
    if out2.returncode == 0:
        rows2 = [json.loads(l) for l in out2.stdout.splitlines() if l.strip()]
        for c in rows2:
            if c.get("kind") == "claim" and c["id"] not in before:
                before[c["id"]] = c.get("epistemic")
    return before


def main():
    exempt = json.loads(io.open(os.path.join(HERE, "loader-taint-exempt.json"), encoding="utf-8").read())
    prior = prior_status()
    restored = []
    for e in exempt:
        cid = e["id"]
        want = prior.get(cid) or "established"
        r = subprocess.run(LED + ["promote", "--id", cid, "--to", want,
                                  "--reason", "exempt from the loader-taint list: %s" % e["reason"]],
                           capture_output=True, text=True)
        if r.returncode == 0:
            restored.append("%s -> %s" % (cid, want))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "build"], check=True)
    print("restored: %s" % ", ".join(restored))
    r = subprocess.run([sys.executable, "analysis/loader_taint.py", "--check"], capture_output=True, text=True, cwd=ROOT)
    print(r.stdout.strip()[-600:])


if __name__ == "__main__":
    main()
