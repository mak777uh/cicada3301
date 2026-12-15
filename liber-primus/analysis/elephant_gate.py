"""The gate the map needs: the elephant view must agree with the corpus, the ledger and the audit, or preflight is red.

A map that is only read is a document; a map that is checked is an instrument. This gate takes the machine view
(`analysis/elephant-view.json`, built by `elephant_view.py`) and checks it against the things it claims to summarise:

  1. the canonical text is what the view says it is, recomputed from the transcription rather than quoted from a document;
  2. the one free parameter lies inside the ledger's independent interval;
  3. the audit document exists and still carries the numbers the view computes;
  4. every claim the view names as void exists in the ledger and still has the status the reason implies;
  5. no elephant row cites a claim id the ledger does not have;
  6. a row that cites a superseded claim says so in its own text, so a reader of that row cannot mistake it for live;
  7. the queue the project would act on respects its precedences - a row held behind an unfinished prerequisite must name a row
     that exists and is unfinished, and there must be something available to do;
  8. the view on disk is current.

Each check prints what did not agree, because a gate that only fails is a gate nobody can act on.
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.dirname(HERE))
LEDGER = "analysis/map-ledger.jsonl"
ROWS = "analysis/elephant.jsonl"
PLAN = "analysis/plan-by-impact.jsonl"
AUDIT = "docs/ELEPHANT-AUDIT-2026-12-16.md"
VIEW = "analysis/elephant-view.json"


def load(path):
    return [json.loads(l) for l in io.open(path, encoding="utf-8") if l.strip()]


def main():
    problems = []
    view = json.load(io.open(VIEW, encoding="utf-8"))
    import elephant_view as ev
    import next_step as ns

    # 1. the corpus, recomputed
    fresh = ev.corpus_invariants()
    for key in ("runes", "pages", "doublets", "ioc_x_29", "filter_strength", "runs_of_three", "distinct_2grams",
                "entropy_bits", "lag2_to_64_mean"):
        if view["corpus"].get(key) != fresh.get(key):
            problems.append("corpus %s: the view says %r, the transcription gives %r"
                            % (key, view["corpus"].get(key), fresh.get(key)))

    # 2. the parameter inside the ledger's interval
    lo, hi = ev.S_FIT_LEDGER - ev.S_FIT_TOL, ev.S_FIT_LEDGER + ev.S_FIT_TOL
    if not (lo <= fresh["filter_strength"] <= hi):
        problems.append("filter strength %.4f is outside the ledger's interval [%.3f, %.3f]"
                        % (fresh["filter_strength"], lo, hi))

    # 3. the audit document still carries the numbers
    if not os.path.exists(AUDIT):
        problems.append("%s is missing" % AUDIT)
    else:
        text = io.open(AUDIT, encoding="utf-8").read()
        for needle, why in (("12 956", "canonical length"), ("86 doublets", "canonical doublet count"),
                            ("0.813", "the filter parameter"), ("840 distinct 2-grams", "the mixing statement"),
                            ("K-COR-87", "the corpus claim"), ("K-INST-388", "the loader claim")):
            if needle not in text:
                problems.append("the audit no longer states the %s (%r)" % (why, needle))

    # 4. the voids exist and agree with their reason
    claims = {c["id"]: c for c in load(LEDGER) if c.get("kind") == "claim"}
    for v in ev.VOIDS:
        if "id" not in v:
            continue
        if v["id"] not in claims:
            problems.append("void %s is named in the view but is not in the ledger" % v["id"])
        elif v.get("reason") == "loader" and claims[v["id"]].get("epistemic") != "superseded":
            problems.append("void %s is given as superseded by the loader finding but its status is %r"
                            % (v["id"], claims[v["id"]].get("epistemic")))

    # 5. and 6. the rows against the ledger
    for r in load(ROWS):
        for cid in r.get("claims", []):
            if cid not in claims:
                problems.append("row %s cites %s, which the ledger does not have" % (r["id"], cid))
            elif claims[cid].get("epistemic") == "superseded":
                blob = " ".join(str(r.get(k, "")) for k in
                                ("statistic", "value", "null", "excludes", "leaves", "next")).lower()
                if not any(w in blob for w in ("supersed", "retir", "replac", "loader", "void")):
                    problems.append("row %s cites superseded %s without saying so" % (r["id"], cid))

    # 7. the queue respects its precedences
    rows = ns.ranked()
    ids = {r["id"] for r in rows}
    done = {r["id"] for r in rows if r.get("done_note")}
    for r in rows:
        for q in r.get("held_on") or []:
            if q not in ids:
                problems.append("%s is held on %s, which is not a plan row" % (r["id"], q))
            elif q in done:
                problems.append("%s is held on %s, which is finished - the precedence is stale" % (r["id"], q))
    available = [r for r in rows if r["score"] is not None
                 and not r["note"].startswith(("BLOCKED", "unscheduled", "HELD")) and not r.get("done_note")]
    if not available:
        problems.append("nothing is available to do: every schedulable row is blocked, held or done")

    # 8. the view is current
    r = subprocess.run([sys.executable, "analysis/elephant_view.py", "--check"], capture_output=True, text=True)
    if r.returncode != 0:
        problems.append(r.stdout.strip() or r.stderr.strip() or "the view is stale")

    if problems:
        for p in problems:
            print(p)
        print("%d problem(s) between the elephant view, the corpus, the ledger and the audit" % len(problems))
        sys.exit(1)
    print("elephant gate: %d runes / %d doublets, filter %.4f inside [%.3f, %.3f], %d void(s), %d rows, next %s"
          % (fresh["runes"], fresh["doublets"], fresh["filter_strength"], lo, hi, len(ev.VOIDS),
             view["rows"]["count"], available[0]["id"] if available else "-"))


if __name__ == "__main__":
    main()
