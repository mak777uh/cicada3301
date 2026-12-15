"""One decision per cycle, across the three kinds of research, from artifacts rather than from mood.

This project does three kinds of work and they are paid for in different currencies, which is why "what next" has always been answered by
whoever was awake:

  WEB       what the community already published - costs network attention, and its state is *what has not been read yet*;
  HARDWARE  sweeps on CPU and GPU            - costs machine time, and its state is coverage, rate and the price of the next run;
  LEAN      theorems that remove a class     - costs seconds, and its state is which class still has no theorem.

Each state is readable from a file, so the cycle can be decided by a program instead of by memory. The program does four things:

  1  it reads the state of each lane from the artifacts that lane already writes;
  2  it scores every pending plan row as weight/hours, the rule `docs/PLAN-BY-IMPACT.md` is built on;
  3  it attributes each row to a lane, refuses rows whose probe is still pending as *unpriced*, and prints the single highest-scoring
     item with the reason, which is the only output a cycle needs;
  4  it looks for signatures in the sweep's own artifacts - a candidate stream whose skip or pmax distribution would discriminate between
     the surviving constructions - because that is the one place where the hardware lane can feed the theorem lane instead of the other
     way round.

    python3 analysis/three_lanes.py            # decide and write docs/CYCLE.md
    python3 analysis/three_lanes.py --check    # fail if the page is stale
"""
import io
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
PROBE_LOG = os.path.join(HERE, "probe-log.jsonl")
STATUS = os.path.join(HERE, "round27", "P1-engine", "run", "STATUS.json")
CANDIDATES = os.path.join(HERE, "round27", "P1-engine", "run", "candidates.jsonl")
CLOSURE = os.path.join(HERE, "lane_791_closure_map.json")
INBOX = os.path.join(HERE, "gh-inbox-cursor.json")
PAGE = os.path.join(ROOT, "docs", "CYCLE.md")

LANES = {
    "WEB": ("P5-PUBLISH", "P6-C17", "P7-ROUNDS"),
    "HARDWARE": ("P1-DECODER", "P10-GPU", "P2-MARSAGLIA", "P4-CLOCK", "P12-STEPPING", "P9-GNHITS"),
    "LEAN": ("P11-LEAN",),
}


def lane_of(pid):
    for lane, ids in LANES.items():
        if pid in ids:
            return lane
    return "UNASSIGNED"


def rows():
    out = []
    for line in io.open(PLAN, encoding="utf-8"):
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def ledger_counts():
    c = {}
    for line in io.open(LEDGER, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if "epistemic" in r:
            c[r["epistemic"]] = c.get(r["epistemic"], 0) + 1
    return c


def hardware_state():
    st = {"running": False}
    if os.path.exists(STATUS):
        s = json.load(io.open(STATUS, encoding="utf-8"))
        ws = s.get("workers") or []
        done = sum(min(w["seeds_done"], w["band_end"] - w["band_start"]) for w in ws)
        total = sum(w["band_end"] - w["band_start"] for w in ws) or 1
        st = {"running": True, "lane": s.get("current_lane"), "relation": s.get("relation"),
              "coverage": round(done / total, 4), "workers_done": sum(1 for w in ws if w.get("done")),
              "workers": len(ws), "best_pmax": max((w["best_pmax"] for w in ws), default=0.0),
              "claim_bar": round(s.get("claim_bar", 0.0), 4),
              "checkpoint_age_s": round(time.time() - os.path.getmtime(STATUS), 1)}
    st["candidate_file"] = os.path.exists(CANDIDATES)
    return st


def web_state():
    st = {"cursor": None, "unread": "unknown"}
    if os.path.exists(INBOX):
        try:
            d = json.load(io.open(INBOX, encoding="utf-8"))
            st = {"cursor": d.get("cursor") or d.get("since"), "unread": d.get("unread", "unknown")}
        except (ValueError, OSError):
            st = {"cursor": None, "unread": "cursor unreadable"}
    return st


def lean_state():
    ex = json.load(io.open(CLOSURE, encoding="utf-8")) if os.path.exists(CLOSURE) else {}
    t_classes = [c for c in ex.get("excluded", []) if "T" in c.get("type", "")]
    page = os.path.join(ROOT, "docs", "LEAN-LOOP.md")
    pinned = theorems = 0
    if os.path.exists(page):
        for line in io.open(page, encoding="utf-8"):
            if "theorems and lemmas" in line and "pinned footprint" in line:
                nums = re.findall(r"`(\d+)`|(\d+)\s+with a pinned", line)
                vals = []
                for a, b in nums:
                    vals.append(int(a) if a else int(b))
                if len(vals) >= 3:
                    theorems, pinned = vals[0], vals[-1]
    return {"theorem_classes": len(t_classes), "theorems": theorems, "theorems_pinned": pinned}


def artifact_signatures():
    """What the sweep's own candidate stream would look like under each surviving construction, and whether it is there.

    This is the one place the hardware lane can point at a construction instead of at a key: a candidate file is a stream of near-miss
    decodes, and if a construction were the right shape, its near-misses would cluster in a particular statistic. Only the cheap, robust
    statistic is reported here - how many candidates there are and where their pmax sits relative to the claim bar - because a richer
    reading without a calibrated null is the failure mode this project keeps finding.
    """
    if not os.path.exists(CANDIDATES):
        return {"available": False}
    n, above, best = 0, 0, 0.0
    for line in io.open(CANDIDATES, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        n += 1
        v = r.get("pmax") or r.get("score") or 0.0
        if v > best:
            best = v
        if v >= 7.0:
            above += 1
    return {"available": True, "candidates": n, "pmax_ge_7": above, "best_pmax": round(best, 4)}


def elephant_debt():
    """What the elephant map is owed: experiments recorded since it began with no row. It outranks every plan row, because the map is the
    place results become understanding and an unmapped experiment is a night the map does not know about."""
    try:
        out = subprocess.run(["python3", os.path.join(HERE, "elephant_map.py"), "--owed"],
                             capture_output=True, text=True)
    except OSError:
        return []
    owed = []
    for line in (out.stdout or "").splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            owed.append({"id": parts[0], "date": parts[1], "question": parts[2]})
    return owed


def decide():
    """Pending means what `build_plan` means by pending: it has hours and no done_note. A row with hours null is blocked, and a row whose
    probe has not run is unpriced - both are reported, neither may win the cycle."""
    pending, blocked, unpriced, done = [], [], [], []
    for r in rows():
        rid = r["id"]
        if r.get("done_note"):
            done.append({"id": rid, "lane": lane_of(rid), "note": r["done_note"]})
            continue
        if not r.get("hours"):
            blocked.append({"id": rid, "lane": lane_of(rid), "why": (r.get("hours_basis") or "")[:150]})
            continue
        hours = float(r["hours"])
        score = round(float(r.get("weight") or 0) / hours, 2)
        entry = {"id": rid, "lane": lane_of(rid), "score": score, "hours": hours,
                 "yields_reading": r.get("yields_reading"), "probe": (r.get("probe") or "")[:200],
                 "probe_status": r.get("probe_status")}
        if r.get("probe_status") == "pending" and not r.get("probe_outcome"):
            entry["unpriced_reason"] = "probe pending"
            unpriced.append(entry)
        else:
            pending.append(entry)
    chosen = max(pending, key=lambda p: p["score"], default=None)
    cheapest_probe = min(unpriced, key=lambda p: p["hours"], default=None) if unpriced else None
    owed = elephant_debt()
    if owed:
        chosen = {"id": "ELEPHANT-DEBT", "lane": "LEAN", "score": 99.0, "hours": 0.25,
                  "probe": "%d experiment(s) recorded with no row in the elephant map; the oldest is %s: %s"
                           % (len(owed), owed[0]["id"], owed[0]["question"])}
    return {"pending": pending, "blocked": blocked, "unpriced": unpriced, "done": done,
            "chosen": chosen, "cheapest_probe": cheapest_probe, "elephant_debt": owed}


def build():
    d = decide()
    chosen, cheapest_probe = d["chosen"], d["cheapest_probe"]
    hw = hardware_state()
    web = web_state()
    lean = lean_state()
    sig = artifact_signatures()
    lanes = {"WEB": web, "HARDWARE": hw, "LEAN": lean}
    lines = []
    add = lines.append
    add("# This cycle")
    add("")
    add("Generated from `analysis/plan-by-impact.jsonl`, the sweep's checkpoint, `docs/LEAN-LOOP.md` and the gh inbox cursor by "
        "`analysis/three_lanes.py`. Do not edit by hand.")
    add("")
    add("Three kinds of research, three currencies, one decision. The program that writes this page reads each lane's state from the "
        "artifacts the lane already writes, then scores every pending row the way the impact plan does - weight over hours - and prints the "
        "single highest one. A row whose probe has not run is not priced, because an unmeasured row is a wish; a row with no hours is "
        "blocked, and blocked rows cannot win either.")
    add("")
    add("## The decision")
    add("")
    if chosen:
        add("**`%s`** - %s lane, %.2f per hour, %.1f h." % (chosen["id"], chosen["lane"], chosen["score"], chosen["hours"]))
        add("")
        if chosen.get("probe"):
            add("> %s" % chosen["probe"].strip())
            add("")
    else:
        add("**nothing is priced**: every pending row is waiting on a probe. Run the cheapest one below.")
        add("")
    if d.get("elephant_debt"):
        add("The map is owed %d entr(y/ies), and that outranks the table below: a result that is not read back into "
            "`docs/ELEPHANT-MAP.md` is a night the map does not know about. Ask `python3 analysis/elephant_map.py --owed`."
            % len(d["elephant_debt"]))
        add("")
    if cheapest_probe:
        add("The cheapest way to unpriced the board is `%s` (%.1f h, %s lane): %s"
            % (cheapest_probe["id"], cheapest_probe["hours"], cheapest_probe["lane"], cheapest_probe["probe"].strip()))
        add("")
    add("## The three lanes, as the artifacts report them")
    add("")
    add("| lane | currency | state |")
    add("|---|---|---|")
    add("| WEB | network attention | cursor %s, unread: %s |" % (web.get("cursor") or "none recorded", web.get("unread")))
    if hw.get("running"):
        add("| HARDWARE | machine time | a sweep is running (lane %s, %s); its live coverage, rate and candidate counts are in "
            "`analysis/cycle-state.json`, which is regenerated every cycle rather than checked |" % (hw.get("lane"), hw.get("relation")))
    else:
        add("| HARDWARE | machine time | no checkpoint on disk: nothing is running |")
    add("| LEAN | seconds | %d excluded classes rest on a theorem, %d theorems and lemmas, %d with a pinned footprint |"
        % (lean["theorem_classes"], lean["theorems"], lean["theorems_pinned"]))
    add("")
    add("## What the hardware lane is telling the theorem lane")
    add("")
    if sig.get("available"):
        add("A candidate file exists, and the numbers move every checkpoint, so they are written to `analysis/cycle-state.json` instead of "
            "into this checked page. The reading is unchanged: a construction's near-misses cluster in a statistic, so that stream is the "
            "material for a signature test, but only with a calibrated null on the same statistic, which does not exist yet. Recorded, not "
            "interpreted.")
    else:
        add("No candidate file: the sweep has not written one, so there is nothing for the theorem lane to read.")
    add("")
    add("## Every row, by state")
    add("")
    add("| row | lane | score | hours | state |")
    add("|---|---|---|---|---|")
    for p in sorted(d["pending"] + d["unpriced"], key=lambda x: (-x["score"], x["id"])):
        add("| `%s` | %s | %.2f | %.1f | %s |" % (p["id"], p["lane"], p["score"], p["hours"],
                                                  "priced" if p in d["pending"] else "probe pending"))
    for p in sorted(d["blocked"], key=lambda x: x["id"]):
        add("| `%s` | %s | - | - | blocked: %s |" % (p["id"], p["lane"], p["why"]))
    for p in sorted(d["done"], key=lambda x: x["id"]):
        add("| `%s` | %s | - | - | done: %s |" % (p["id"], p["lane"], (p.get("note") or "")[:90]))
    add("")
    io.open(os.path.join(HERE, "cycle-state.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps({"written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "lanes": lanes,
                    "hardware": hw, "candidate_signature": sig, "decision": chosen}, indent=1) + "\n")
    add("Live state, regenerated and not checked: `analysis/cycle-state.json`.")
    add("")
    c = ledger_counts()
    add("Ledger at this reading: %d established, %d bounded, %d open, %d superseded." %
        (c.get("established", 0), c.get("bounded", 0), c.get("open", 0), c.get("superseded", 0)))
    add("")
    return "\n".join(lines) + "\n"


def main():
    text = build()
    check = "--check" in sys.argv
    old = io.open(PAGE, encoding="utf-8").read() if os.path.exists(PAGE) else None
    if check:
        if old != text:
            print("  RED  docs/CYCLE.md is stale (run analysis/three_lanes.py)")
            return 1
        print("cycle page: current")
        return 0
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote docs/CYCLE.md (%d lines)" % text.count("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
