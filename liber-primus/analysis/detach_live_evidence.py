"""Detach live files from evidence pins, so a running instrument cannot turn the strict check red.

The registry pins a sha256 for every evidence path, and a pin asserts "this is what the file held when the claim was made". A file that a live
run rewrites - run/STATUS.json every thirty seconds, run/candidates.jsonl on every checkpoint, analysis/run-plan.jsonl on every slice - cannot
honour that assertion, so pinning it guarantees a red check caused by nothing but the passage of time. The registry's own instruction is to
pin the script that produced the artifact rather than the growing log; this enforces it for records that were written before that instruction
was followed.

What it does not do: it never empties a record's evidence. If every path of a record is live, the record is reported and left alone, because a
claim with no evidence is a worse defect than a claim with a drifting one - the first is inadmissible, the second is merely noisy.

    python3 analysis/detach_live_evidence.py            # fix and report
    python3 analysis/detach_live_evidence.py --dry-run  # report only
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
LED = ["python3", os.path.join(HERE, "map_ledger.py")]

# A path is live if a running process rewrites it while claims are being made about it.
LIVE = [
    re.compile(r"/run/STATUS\.json$"),
    re.compile(r"/run/candidates\.jsonl$"),
    re.compile(r"/run/hits_.*\.jsonl$"),
    re.compile(r"/run/top_.*\.json$"),
    re.compile(r"/run/hist_.*\.u64$"),
    re.compile(r"analysis/run-plan\.jsonl$"),
    re.compile(r"analysis/device-rates\.json$"),
]


def is_live(path):
    return any(p.search(path) for p in LIVE)


def scan():
    hit = []
    with open(LEDGER, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            paths = [e.get("source") if isinstance(e, dict) else e for e in rec.get("evidence") or []]
            live = [p for p in paths if isinstance(p, str) and is_live(p)]
            if live:
                keep = [p for p in paths if isinstance(p, str) and not is_live(p)]
                hit.append((rec["id"], rec.get("kind"), live, keep))
    return hit


def main():
    dry = "--dry-run" in sys.argv
    rows = scan()
    fixed = blocked = 0
    for rid, kind, live, keep in rows:
        if not keep:
            print("KEEP: %s pins only live files (%s) - left alone, an evidence-less claim is the worse defect"
                  % (rid, ", ".join(live)))
            blocked += 1
            continue
        print("DETACH: %s drops %s, keeps %d frozen path(s)" % (rid, ", ".join(live), len(keep)))
        if dry or kind != "claim":
            continue
        cmd = LED + ["attach", "--id", rid, "--replace"]
        for p in keep:
            cmd += ["--evidence", p]
        subprocess.run(cmd, check=True)
        fixed += 1
    if not dry:
        subprocess.run(["python3", os.path.join(HERE, "repin.py")], check=True)
    print("live evidence: %d record(s) had live paths, %d re-attached, %d left alone" % (len(rows), fixed, blocked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
