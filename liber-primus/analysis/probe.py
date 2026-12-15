"""The cheap measurement that decides whether an expensive item is worth its hours.

The lesson this file makes mechanical is the one every audit here repeated: the expensive work is usually avoidable, and what avoids it is a
fifteen-minute measurement that answers the question the hours were going to answer. The beam ranking probe (two minutes, 24 plants) retired a
three-hour lane; the loader equivalence probe retired a rewrite of the sweep; the score-anchor measurement retired a folklore bar. Three for
three, and each was found by accident.

So every row of `analysis/plan-by-impact.jsonl` must now carry a `probe`: the smallest measurement - minutes, not hours - whose outcome
decides whether the row deserves its budget. `probe_status` is one of

    pending          owed, and the item may not be started until it is run
    done             run, and its outcome is recorded in analysis/probe-log.jsonl
    not_applicable   the item is blocked on input, so there is nothing to measure yet; the probe text must say so

This script runs the accounting side, so the discipline does not depend on anyone remembering it:

    python3 analysis/probe.py --list                          # what is owed, and what it decides
    python3 analysis/probe.py --id P1-DECODER --outcome needed --note "recovery 0.02 at d=1; decoder is the lane"
    python3 analysis/probe.py --id P3-BEAM    --outcome retired --note "identical recovery on both rankings; lane unnecessary"

`--outcome retired` removes the row from the plan, because an item whose probe made it unnecessary is not work that is pending, it is work
that is done. `--outcome needed` keeps the row and records that its hours are now justified by a measurement rather than by an argument.

The log is append-only and is checked by analysis/build_plan.py: a row may not claim `probe_status: done` without an entry here.
"""
import argparse
import io
import json
import os
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
LOG = os.path.join(HERE, "probe-log.jsonl")
REGISTRY = os.path.join(HERE, "map-ledger.jsonl")
STATUSES = ("pending", "done", "not_applicable")
OUTCOMES = ("needed", "retired")


def load():
    with io.open(PLAN, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def save(rows):
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def registry():
    with io.open(REGISTRY, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def log():
    if not os.path.exists(LOG):
        return []
    with io.open(LOG, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="show every probe and its status")
    ap.add_argument("--id", help="plan row id, e.g. P1-DECODER")
    ap.add_argument("--outcome", choices=OUTCOMES, help="did the probe make the item necessary, or unnecessary")
    ap.add_argument("--note", default="", help="what the probe measured, in one line")
    ap.add_argument("--exp", default="", help="for P1-* retirement: the recorded experiment that measured the row away")
    args = ap.parse_args()

    rows = load()

    if args.list or not args.id:
        owed = [r for r in rows if r.get("probe_status") == "pending"]
        done = [r for r in rows if r.get("probe_status") == "done"]
        na = [r for r in rows if r.get("probe_status") == "not_applicable"]
        print("probes owed before expensive work: %d" % len(owed))
        for r in owed:
            hrs = r.get("hours")
            print("  %-14s %6s h  %s" % (r["id"], "%.1f" % hrs if hrs else "?", r["probe"]))
        print("decided: %d   not applicable (blocked on input): %d" % (len(done), len(na)))
        for r in done:
            print("  %-14s done: %s" % (r["id"], r["probe"][:100]))
        return 0

    hit = [r for r in rows if r["id"] == args.id]
    if not hit:
        print("  RED  no plan row %s" % args.id)
        return 1
    if not args.outcome:
        print("  RED  --id needs --outcome %s" % "|".join(OUTCOMES))
        return 1
    if not args.note.strip():
        print("  RED  --note is required: the log is the evidence that the probe happened")
        return 1
    if args.outcome == "retired" and args.id.startswith("P1-"):
        # The decoder is the item the tie-break rests on, so it may not be retired by a note alone. The first version of this gate refused
        # the retirement outright, which made it unfalsifiable: on 2026-12-15 a measurement did refute the premise (EXP-728: 0.999 with the
        # key drift in the state, 0.075 without), and the only way past a permanent no was to edit the JSON by hand - the gate protecting the
        # plan would have become the reason to bypass it. So it now demands a measurement instead of forbidding the move.
        if not args.exp:
            print("  RED  retiring %s needs --exp: the id of a recorded experiment, because this row rests on an argument, not a measurement"
                  % args.id)
            return 1
        rec = [r for r in registry() if r.get("id") == args.exp]
        if not rec:
            print("  RED  no record %s in analysis/map-ledger.jsonl, so the retirement has no measurement behind it" % args.exp)
            return 1
        if rec[0].get("kind") != "experiment" or rec[0].get("verdict") != "pass":
            print("  RED  %s is a %s with verdict %s: an argument is not a measurement"
                  % (args.exp, rec[0].get("kind"), rec[0].get("verdict")))
            return 1

    row = hit[0]
    entry = {
        "id": args.id,
        "outcome": args.outcome,
        "note": args.note.strip(),
        "hours_before": row.get("hours"),
        "recorded": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "title": row.get("title"),
    }
    with io.open(LOG, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    if args.outcome == "retired":
        rows = [r for r in rows if r["id"] != args.id]
        print("retired %s: removed from the plan, logged. %d rows left, %s hours that will not be spent."
              % (args.id, len(rows), ("%.1f" % entry["hours_before"]) if entry["hours_before"] else "unscored"))
    else:
        row["probe_status"] = "done"
        row["probe_outcome"] = "needed"
        print("probed %s: necessary on measurement, %s hours now justified." % (args.id, entry["hours_before"]))
    save(rows)
    print("now run: python3 analysis/build_plan.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
