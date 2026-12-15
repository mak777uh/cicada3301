"""docs/PLAN-BY-IMPACT.md: the queue ranked by what a unit of time buys, with the hours measured where they can be.

The audits produced five open findings, the registry carries a handful of open lanes, and the natural response is to work them in the order
they were written down - which is the order of the audits, not the order of value. This generator ranks the same work by impact per hour,
and states its own weights so a reader who disagrees can re-rank the files rather than argue with the prose.

How the ranking works, explicitly:

    score = weight / hours

    weight 3  the item can yield a reading, and its failure mode is 'our instrument cannot see it'
    weight 2  the item removes a named exception, or improves every decoder downstream of it
    weight 1  the item produces something external: a citable artifact, or a check on someone else's result
  weight 0.5  the item only improves a reader's access to work that is already done

Hours are measured where a measurement exists and are labelled an estimate otherwise, with the basis attached: the Marsaglia figure is
19.16 CPU-hours divided by twelve workers; the rest are estimated from the shape of the lane. The distinction is printed in the table,
because a plan that hides which numbers were measured is the failure this project writes against.

The optimisation column is the second half of the question - how each item gets cheaper - and every technique listed there has already been
executed somewhere in this repository: the rejection sampler replaced by its exact O(1) transition (290 s to 7.7 s on the power curve),
memmap instead of a per-worker copy of a 634 MB pad (nproc 3 to 12), a standard-library ISO9660 reader where 7z was absent and unstallable.

    python3 analysis/build_plan.py            # regenerate docs/PLAN-BY-IMPACT.md
    python3 analysis/build_plan.py --check    # fail if the committed copy is stale
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
SRC = os.path.join(HERE, "plan-by-impact.jsonl")
PROBE_LOG = os.path.join(HERE, "probe-log.jsonl")
OUT = os.path.join(ROOT, "docs", "PLAN-BY-IMPACT.md")
PROBE_STATUSES = ("pending", "done", "not_applicable")
WEIGHTS = {3: "can yield a reading", 2: "removes an exception or lifts every decoder", 1: "external artifact or external check",
           0.5: "reader access only"}


def load():
    out = []
    with open(SRC, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def resolve(path):
    for cand in (os.path.join(ROOT, path), os.path.join(REPO, path), os.path.join(HERE, path)):
        if os.path.exists(cand):
            return cand
    return None


def validate(items):
    """every plan row must be schedulable: a weight on the scale, hours or a blocked reason, an optimisation, resolving evidence,
    and a probe - the cheap measurement that decides whether the hours are worth spending at all."""
    bad = []
    logged = set()
    if os.path.exists(PROBE_LOG):
        with open(PROBE_LOG, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    logged.add(json.loads(line)["id"])
    for it in items:
        rid = it.get("id") or "(no id)"
        if not it.get("id") or not it.get("title") or not it.get("buys"):
            bad.append("%s: needs id, title and buys" % rid)
        if it.get("weight") not in (3, 2, 1, 0.5):
            bad.append("%s: weight %r not on the scale" % (rid, it.get("weight")))
        basis = str(it.get("hours_basis") or "")
        if not it.get("hours") and not basis.startswith("blocked"):
            bad.append("%s: unscored (no hours, and the basis does not say blocked)" % rid)
        if not it.get("optimization"):
            bad.append("%s: no optimisation listed" % rid)
        probe = str(it.get("probe") or "").strip()
        if len(probe) < 20:
            bad.append("%s: no probe - every row needs the cheap measurement that decides whether it is worth its hours" % rid)
        status = it.get("probe_status")
        if status not in PROBE_STATUSES:
            bad.append("%s: probe_status %r not in %s" % (rid, status, "|".join(PROBE_STATUSES)))
        elif status == "done" and rid not in logged:
            bad.append("%s: probe_status done without an entry in analysis/probe-log.jsonl (record it with analysis/probe.py)" % rid)
        elif status == "not_applicable" and "blocked" not in probe.lower():
            bad.append("%s: probe_status not_applicable, but the probe does not say what it is blocked on" % rid)
        ev = it.get("evidence") or []
        if not ev:
            bad.append("%s: no evidence" % rid)
        for e in ev:
            if not resolve(e):
                bad.append("%s: evidence does not resolve: %s" % (rid, e))
    return bad


def render(items):
    blocked = [r for r in items if not r.get("hours")]
    # Finished work must not keep winning a queue whose whole purpose is to say what to do next: a row with a done_note is a record, not a
    # candidate. It is listed separately so the completion is still visible.
    done = [r for r in items if r.get("done_note")]
    items = [r for r in items if r.get("hours") and not r.get("done_note")]
    for it in items:
        it["score"] = it["weight"] / it["hours"]
    items = sorted(items, key=lambda r: (-r["score"], r["id"]))
    lines = ["# The plan, ranked by impact per hour", "",
             "Generated from `analysis/plan-by-impact.jsonl` by `analysis/build_plan.py`. Do not edit by hand.", "",
             "`score = weight / hours`, with the weights printed below so the ranking can be argued with by re-weighting the file rather "
             "than by re-writing the prose. `hours` says **measured** where a measurement exists (with its source) and **estimate** "
             "otherwise, and the difference is not smoothed over.", "",
             "| # | item | hours | score | can it read? | hours measured? |", "|---|---|---|---|---|---|"]
    for i, it in enumerate(items, 1):
        basis = "measured" if it["hours_basis"].startswith("measured") else "estimate"
        lines.append("| %d | `%s` | %.1f | %.2f | %s | %s |" % (i, it["id"], it["hours"], it["score"],
                                                               it["yields_reading"], basis))
    lines += ["", "Weights: " + "; ".join("**%s** — %s" % (k, v) for k, v in sorted(WEIGHTS.items(), reverse=True)), ""]
    if done:
        lines += ["## Completed, kept as record", ""]
        for it in sorted(done, key=lambda r: r["id"]):
            lines.append("- `%s` — %s _%s_" % (it["id"], it.get("done_note") or "done", it["title"]))
        lines.append("")
    reading = [it for it in items if it["yields_reading"] != "no"]
    lines += ["## The same list, restricted to items that could produce a reading", "",
              "Cost-efficiency and strategy disagree, and the disagreement is the useful part: the cheapest item overall is a closure that is",
              " nearly finished, while the cheapest item that could put plaintext on the page is not the cheapest item overall.", "",
              "| item | hours | score |", "|---|---|---|"]
    for it in sorted(reading, key=lambda r: (-r["score"], r["id"])):
        lines.append("| `%s` | %.1f | %.2f |" % (it["id"], it["hours"], it["score"]))
    lines += ["", "**The tie-break that used to be interpretability has been spent, by measurement.** A clock-space or pad sweep returns a negative "
              "that only means something if the decoder can see the construction it swept. That was open when this section first said so - the "
              "drift decoders recovered 2 and 4 per cent of a plant (EXP-614) - and it closed on 2026-12-15: a DP carrying (key drift, last "
              "emitted symbol) reads 99.9 per cent of a plant once the key is known, against 7.5 per cent for the same decode without that state "
              "(EXP-728, K-INST-366). So no item has to precede the sweeps any more, and the obstacle the sweeps address - the key - is exactly "
              "what is left. The order above is therefore cost per point of weight, with no interpretability override.", "",
              "The techniques that make each row cheaper, separated into what has been measured on this host and what is only reported",
              "elsewhere, are kept in [`OPTIMIZATIONS.md`](OPTIMIZATIONS.md). The rule they encode is the one this plan is built on: measure",
              "whether the work is worth doing before measuring how fast it can be done.", ""]
    owed = [it for it in items if it.get("probe_status") == "pending"]
    if owed:
        lines += ["## The first hour, before any of the above is started", "",
                  "Every row above carries a *probe*: the smallest measurement - minutes, not hours - whose outcome decides whether the row",
                  "deserves its budget. This is the habit the audits paid for three times over. The beam-ranking probe took two minutes and",
                  "retired a three-hour lane; the loader-equivalence probe retired a rewrite of the sweep; the score anchors retired a",
                  "folklore threshold that was two nats off. None of these were planned as probes; they were what a careful reader did",
                  "before starting, and each one was worth more than the work it replaced.", "",
                  "So it is a field now, and `analysis/build_plan.py` refuses a row without one. The probes still owed, cheapest first:", "",
                  "| item | budget it decides | what the probe measures |", "|---|---|---|"]
        for it in sorted(owed, key=lambda r: (r.get("hours") is None, r.get("hours") or 0, r["id"])):
            lines.append("| `%s` | %s | %s |" % (it["id"], ("%.1f h" % it["hours"]) if it.get("hours") else "unscored",
                                                 it["probe"]))
        lines += ["", "Record the outcome with `python3 analysis/probe.py --id <row> --outcome needed|retired --note \"<what it measured>\"`.",
                  "`retired` removes the row from this file: an item whose probe made it unnecessary is not pending work, it is done.",
                  ""]
    if blocked:
        lines += ["## Recorded but blocked on input", ""]
        for b in blocked:
            lines.append("- `%s` — %s. **Cost basis.** %s" % (b["id"], b["buys"].rstrip("."), b["hours_basis"]))
        lines.append("")
    for i, it in enumerate(items, 1):
        lines.append("## %d. %s" % (i, it["title"]))
        lines.append("")
        lines.append("**What it buys.** %s" % it["buys"])
        lines.append("")
        lines.append("**Cost.** %.1f h — %s" % (it["hours"], it["hours_basis"]))
        lines.append("")
        lines.append("**The probe that decides it** (%s). %s" % (it.get("probe_status"), it.get("probe")))
        lines.append("")
        lines.append("**How it gets cheaper.**")
        for o in it["optimization"]:
            lines.append("- %s" % o)
        lines.append("")
        if it.get("evidence"):
            lines.append("**Evidence it rests on.** " + ", ".join("`%s`" % e for e in it["evidence"]))
            lines.append("")
    lines += ["## Why this order, in one paragraph", "",
              "The project's own history decides the order more than any theory does: every new fact in the last three audits came from "
              "auditing a closure, an instrument or a front door, and no sweep produced one. So the top item is not the cheapest one - it is "
              "the one whose failure mode is blindness rather than emptiness, because a blind decoder makes every negative above it "
              "uninterpretable and every sweep below it pointless. The sweeps that remain are kept because a named exception that is never "
              "closed is a hole a reader cannot see the shape of, but they are ranked below the instrument work they depend on.", ""]
    return "\n".join(lines) + "\n", items


def main():
    items = load()
    bad = validate(items)
    for b in bad:
        print("  RED  %s" % b)
    if bad:
        return 1
    text, ranked = render(items)
    if "--check" in sys.argv:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if old != text:
            print("  RED  docs/PLAN-BY-IMPACT.md is stale (run analysis/build_plan.py)")
            return 1
        print("plan: %d items, top %s at %.2f per hour" % (len(ranked), ranked[0]["id"], ranked[0]["score"]))
        return 0
    for it in items:
        for e in it.get("evidence") or []:
            if not resolve(e):
                print("  RED  %s pins an evidence path that does not resolve: %s" % (it["id"], e))
                return 1
    open(OUT, "w", encoding="utf-8").write(text)
    print("wrote docs/PLAN-BY-IMPACT.md: %d items, top %s at %.2f per hour"
          % (len(ranked), ranked[0]["id"], ranked[0]["score"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
