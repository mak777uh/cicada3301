"""What is the most valuable thing available right now? Print the queue, and nothing else.

The launch gate asks this question at the moment a run starts (K-INST-347). This asks it at the moment a *cycle* starts - the first command of
a working session, before anything is chosen - because the failure it prevents is not starting a bad run, it is starting a good run on the
wrong item. On 2026-12-15 an inherited lane was made 35% faster while the queue's own top row - a three-quarter-hour fix to the hit counter -
sat untouched, and no check was in a position to say so, because nothing was launching.

Deliberately not clever: it reads analysis/plan-by-impact.jsonl, ranks by the same weight/hours the plan document uses, and says which rows are
already probed, blocked, or trivial. If the answer is wrong, the fix is to change a weight in that file, in public, and re-run.

Two things the weights cannot express are added below, both discovered by the audit of 2026-12-16: a *precedence*, because a sweep of the
corpus is not a measurement while the corpus the screens hashed into is the contaminated one, and a *void*, because a row that leans on an
instrument the audit retired is not available however good its score. The state those are judged against comes from the machine view,
analysis/elephant-view.json, so this is where the map is looked at rather than remembered.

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
VIEW = os.path.join(HERE, "elephant-view.json")

# Prerequisites the score cannot hold: a row waits until the row it names is finished. The corpus fix is owed by every sweep, because
# the corpus the screens loaded began with 834 runes of solved plaintext (K-COR-87, K-INST-388) and no null from those screens is a
# statement about the book until it is re-run.
PRECEDENCE = {
    "P4-CLOCK": ["P0-CORPUS"],
    "P13-KEYSEARCH": ["P0-CORPUS"],
}


def view_state():
    """The map's own summary, or None if it has never been built - which the caller reports rather than assumes away."""
    if not os.path.exists(VIEW):
        return None
    with open(VIEW, encoding="utf-8") as fh:
        return json.load(fh)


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
    done = {r["id"] for r in rows if r.get("done_note")}
    for r in rows:
        held = [q for q in PRECEDENCE.get(r["id"], []) if q not in done]
        if held:
            r["held_on"] = held
            r["note"] = "HELD on %s" % ", ".join(held)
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
    live = [r for r in rows if r["score"] is not None and not r["note"].startswith(("BLOCKED", "unscheduled", "HELD"))
            and not r.get("done_note")]
    view = view_state()
    print("the queue, ranked by impact per hour (%d rows, %d schedulable)" % (len(rows), len(live)))
    if view is None:
        print("  the map has not been built: python3 analysis/elephant_view.py")
    else:
        c = view["corpus"]
        print("  on: %d runes, %d doublets, filter %.4f, %d void(s) - %s"
              % (c["runes"], c["doublets"], c["filter_strength"], len(view["voids"]["explicit"]),
                 view["law"]["consequence"]))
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
