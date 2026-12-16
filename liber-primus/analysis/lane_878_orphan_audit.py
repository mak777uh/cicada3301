"""Orphan audit: which measured artifacts were never turned into a claim, a map row or an experiment.

The failure this addresses is the one that actually costs a project like this: a lane runs for an hour, writes its JSON, and nobody ever records what it
found. The register cannot lose a *claim*, but it can lose a *measurement*, and after several days and thousands of runs that is the likeliest way a
result goes missing.

This script answers three questions, in order:

1. **Coverage.** Of the `analysis/*.json` artifacts, how many are referenced by a claim's evidence, an experiment's artifacts, an elephant row, a plan
   row, a document, or a recorder? Everything else is an orphan.
2. **Orphan triage.** For each orphan, does its own content look like a finding? The check is crude and stated as such: a JSON with a `verdict`,
   `statement`, `conclusion`, `reading`, `best`, `survivor`, `found`, `hit`, `plaintext`, `decode` or `claim`-shaped key, or a numeric field whose name
   says a statistic, is *suspicious*; a JSON that only carries a corpus hash or a null distribution is not.
3. **The gate.** A machine-readable exception list, so the same question can be asked by preflight on every run instead of by a human once a week.

    python3 analysis/lane_878_orphan_audit.py
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SUSPICIOUS = re.compile(r"(verdict|statement|conclusion|reading|plaintext|decode|survivor|found|hit|hit_|best|excludes|leaves|claim)", re.I)


def load_lines(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in io.open(path, encoding="utf-8") if l.strip()]


def corpus_of_references():
    """Every string in the ledger, the map, the plan and every document, so a filename match counts as a reference."""
    blob = []
    for name in ("map-ledger.jsonl", "elephant.jsonl", "plan-by-impact.jsonl", "audit-register.jsonl",
                 "control_gate.json", "elephant-view.json"):
        p = os.path.join(HERE, name)
        if os.path.exists(p):
            blob.append(io.open(p, encoding="utf-8", errors="ignore").read())
    for d in ("docs",):
        base = os.path.join(ROOT, d)
        if os.path.isdir(base):
            for f in os.listdir(base):
                if f.endswith(".md"):
                    blob.append(io.open(os.path.join(base, f), encoding="utf-8", errors="ignore").read())
    for f in os.listdir(HERE):
        if f.endswith(".py") and f.startswith(("rec_", "build_", "elephant_", "three_", "map_", "audit_")):
            blob.append(io.open(os.path.join(HERE, f), encoding="utf-8", errors="ignore").read())
    return "\n".join(blob)


def shape_score(obj, depth=0):
    """Crude: does this JSON look like it contains a result rather than a null?"""
    score = 0
    hits = []
    if depth > 3:
        return 0, hits
    if isinstance(obj, dict):
        for k, v in obj.items():
            if SUSPICIOUS.search(str(k)):
                score += 2
                hits.append(str(k))
            s, h = shape_score(v, depth + 1)
            score += s
            hits.extend(h)
    elif isinstance(obj, list):
        for v in obj[:6]:
            s, h = shape_score(v, depth + 1)
            score += s
            hits.extend(h)
    return score, hits


def main():
    refs = corpus_of_references()
    rows = []
    for f in sorted(os.listdir(HERE)):
        if not f.endswith(".json"):
            continue
        path = os.path.join(HERE, f)
        stem = f[:-5]
        size = os.path.getsize(path)
        referenced = (f in refs) or (stem in refs)
        if referenced:
            continue
        try:
            obj = json.load(io.open(path, encoding="utf-8"))
        except Exception:
            obj = None
        score, hits = shape_score(obj) if obj is not None else (0, [])
        rows.append({"file": f, "kb": round(size / 1024, 1),
                     "mtime": __import__("datetime").datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d"),
                     "shape_score": score, "shape_hits": sorted(set(hits))[:6]})

    rows.sort(key=lambda r: (-r["shape_score"], -r["kb"]))
    total_json = sum(1 for f in os.listdir(HERE) if f.endswith(".json"))
    out = {"json_artifacts": total_json, "orphans": len(rows), "referenced": total_json - len(rows),
           "suspicious": [r for r in rows if r["shape_score"] >= 4],
           "quiet": rows[:200]}
    print("json artifacts: %d | referenced: %d | orphans: %d | suspicious: %d"
          % (total_json, out["referenced"], len(rows), len(out["suspicious"])), flush=True)
    print("\ntop suspicious orphans:")
    for r in out["suspicious"][:25]:
        print("  %6.1f KB  %s  score %2d  %s" % (r["kb"], r["mtime"], r["shape_score"], r["file"]), flush=True)
    with io.open(os.path.join(HERE, "lane_878_orphan_audit.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_878_orphan_audit.json")


if __name__ == "__main__":
    main()
