#!/usr/bin/env python3
"""Re-pin the evidence of records whose pinned files were regenerated.

The registry pins a sha256 for every evidence path, which is what makes an artifact a proof rather than a link. The cost is that regenerating
a generated document - MAP-STATE.md, REPRODUCE.md, AUDIT-FINDINGS.md, ROUNDS.md, SCRIPTS.md, PLAN-BY-IMPACT.md - invalidates every record
that pins it, and the strict check refuses the tree until each one is re-attached. That is the right refusal: it is the difference between
"the number is in a file" and "the number was in the file when the claim was made".

Doing it by hand is a sequence of long command lines that is easy to get wrong in exactly the way that silently drops an evidence path. This
does it mechanically: read what `map_ledger.py check` complains about, re-attach each affected record with its own current evidence list
(never a shorter one), and report what moved.

    python3 analysis/repin.py            # fix and report
    python3 analysis/repin.py --dry-run  # report only
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LED = ["python3", os.path.join(HERE, "map_ledger.py")]
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
STALE = re.compile(r"^  (\S+): evidence (\S+) (?:changed since the claim was pinned|is missing)")


def current_evidence():
    out = {}
    with open(LEDGER, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            paths = []
            for ev in r.get("evidence") or []:
                paths.append(ev.get("source") if isinstance(ev, dict) else ev)
            out[r["id"]] = [p for p in paths if isinstance(p, str) and p]
    return out


def main():
    dry = "--dry-run" in sys.argv
    res = subprocess.run(LED + ["check"], capture_output=True, text=True)
    text = (res.stdout or "") + (res.stderr or "")
    stale = {}
    for line in text.splitlines():
        m = STALE.match(line)
        if m:
            stale.setdefault(m.group(1), []).append(m.group(2))
    if not stale:
        print("nothing to re-pin (check is clean)")
        return 0
    ev = current_evidence()
    for rid, paths in sorted(stale.items()):
        keep = ev.get(rid) or []
        print("%s: %d pinned path(s) drifted, re-attaching %d" % (rid, len(paths), len(keep)))
        if dry:
            continue
        cmd = LED + ["attach", "--id", rid, "--replace"]
        for p in keep:
            cmd += ["--evidence", p]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    if dry:
        return 1
    res = subprocess.run(LED + ["check"], capture_output=True, text=True)
    tail = ((res.stdout or "") + (res.stderr or "")).strip().splitlines()[-4:]
    print("\n".join(tail))
    return 0 if res.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
