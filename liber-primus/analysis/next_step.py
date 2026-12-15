"""What is the most valuable thing available right now? Print the queue, and nothing else.

The launch gate asks this question at the moment a run starts (K-INST-347). This asks it at the moment a *cycle* starts - the first command of
a working session, before anything is chosen - because the failure it prevents is not starting a bad run, it is starting a good run on the
wrong item. On 2026-12-15 an inherited lane was made 35% faster while the queue's own top row - a three-quarter-hour fix to the hit counter -
sat untouched, and no check was in a position to say so, because nothing was launching.

Deliberately not clever: it reads analysis/plan-by-impact.jsonl, ranks by the same weight/hours the plan document uses, and says which rows are
already probed, blocked, or trivial. If the answer is wrong, the fix is to change a weight in that file, in public, and re-run.

    python3 analysis/next_step.py
    python3 analysis/next_step.py --json
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")


def ranked():
    rows = []
    with open(PLAN, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            hours = r.get("hours")
            if not hours:
                r["score"] = None
                r["note"] = "unscheduled: %s" % (r.get("hours_basis") or "no basis given")
            else:
                r["score"] = float(r.get("weight", 0)) / float(hours)
                basis = str(r.get("hours_basis") or "")
                r["note"] = "probe %s" % r.get("probe_status")
                if basis.startswith("blocked"):
                    r["note"] = "BLOCKED: %s" % basis[7:].strip()[:80]
                if r.get("done_note"):
                    r["note"] = "DONE"       # finished work must not keep winning the queue
            rows.append(r)
    rows.sort(key=lambda r: (-(r["score"] if r["score"] is not None else -1), r["id"]))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = ranked()
    if a.json:
        print(json.dumps(rows, indent=1))
        return 0
    live = [r for r in rows if r["score"] is not None and not r["note"].startswith(("BLOCKED", "unscheduled"))
            and not r.get("done_note")]
    print("the queue, ranked by impact per hour (%d rows, %d schedulable)" % (len(rows), len(live)))
    for i, r in enumerate(rows, 1):
        score = "  n/a " if r["score"] is None else "%5.2f" % r["score"]
        print("  %2d. %-18s %s/h  %4s h  %-22s %s"
              % (i, r["id"], score, r.get("hours") or "-", r["note"], r["title"][:52]))
    if live:
        top = live[0]
        print("\nmost valuable available step: %s - %s (%.2f/h, %.1f h)"
              % (top["id"], top["title"][:70], top["score"], top["hours"]))
        probe = str(top.get("probe") or "").strip()
        if top.get("probe_status") == "pending" and probe:
            print("  it is unprobed: its own probe is the cheap first move -")
            print("    %s" % probe[:300])
        cheap = sorted(live, key=lambda r: (r["hours"], -r["score"]))[0]
        if cheap["id"] != top["id"]:
            print("  cheapest live alternative: %s at %.1f h (%.2f/h)" % (cheap["id"], cheap["hours"], cheap["score"]))
    blocked = [r for r in rows if r["note"].startswith("BLOCKED")]
    if blocked:
        print("\nblocked, and on what:")
        for r in blocked:
            print("  %-18s %s" % (r["id"], r["note"][9:]))
    print("\nif you disagree with the order, change a weight in analysis/plan-by-impact.jsonl and re-run - "
          "the ranking is two numbers a reader can argue with.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
