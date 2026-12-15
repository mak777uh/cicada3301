"""Which claims were measured through the loader that read solved plaintext? Detected by code, not by memory.

The audit found that `lane_810` and `lane_816` build their corpus as `parse_master()` minus a readable-page set that is stale by fifteen
pages, so the stream they screen begins with 834 runes of solved plaintext and a correct keystream dies inside it
(`K-COR-87`, `K-INST-388`). One claim was superseded by that finding. The question this script answers is the one that matters more:
how many others inherit it, and can the project tell without reading every lane?

It can, because the taint is a property of source text: a lane is tainted if it builds the corpus from the master transcription and
subtracts the stale page set, or if it imports a lane that does. So this walks each live claim's evidence files, follows imports among
`analysis/*.py` a bounded depth, and reports what it finds. Nothing is judged by title or by memory.

    python3 analysis/loader_taint.py            # report, grouped by claim and by loader
    python3 analysis/loader_taint.py --json     # the same as data
    python3 analysis/loader_taint.py --check    # fail if a live claim is tainted and not marked re-opened or superseded
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
EXEMPT = os.path.join(HERE, "loader-taint-exempt.json")

# The signature of the contaminated loader, in source: it parses the master transcription and then drops a page set.
STALE_SET = re.compile(r"READABLE\s*=\s*\{[^}]*73[^}]*\}")
PARSE_MASTER = re.compile(r"parse_master\s*\(")
LOADS_CORPUS = re.compile(r"=\s*[A-Za-z0-9_.]*load_corpus(?:_with_pages)?\s*\(")
IMPORT_LANE = re.compile(r"^\s*(?:from\s+(lane_\w+)\s+import|import\s+(lane_\w+))", re.M)


def read(path):
    try:
        return io.open(path, encoding="utf-8").read()
    except OSError:
        return ""


def uses_stale_loader(text):
    return bool(PARSE_MASTER.search(text) and STALE_SET.search(text))


def imports_of(text):
    out = set()
    for a, b in IMPORT_LANE.findall(text):
        name = a or b
        if name:
            out.add(name)
    return out


def taint_of(path, seen=None, depth=2):
    """Is the corpus this file screens the contaminated one? Follows imports of other lanes, bounded.

    An import alone is not inheritance: `lane_841` imports `lane_836` for its screening kernel and loads its corpus from
    `corpus_canonical`, so following any import would mark a clean lane tainted. Inheritance is a *corpus load* through a tainted
    lane, so the import is followed only when this file also calls a loader by name.
    """
    seen = seen or set()
    if path in seen or depth < 0:
        return None
    seen.add(path)
    text = read(path)
    if not text:
        return None
    if uses_stale_loader(text):
        return os.path.relpath(path, ROOT)
    if not LOADS_CORPUS.search(text):
        return None
    for name in imports_of(text):
        other = os.path.join(HERE, name + ".py")
        if os.path.exists(other):
            found = taint_of(other, seen, depth - 1)
            if found:
                return found
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    rows = [json.loads(l) for l in io.open(LEDGER, encoding="utf-8") if l.strip()]
    claims = [c for c in rows if c.get("kind") == "claim"]
    exempt = {e["id"]: e["reason"] for e in json.loads(io.open(EXEMPT, encoding="utf-8").read())}
    tainted, by_loader = [], {}
    for c in claims:
        if c.get("epistemic") == "superseded" or c["id"] in exempt:
            continue
        for ev in c.get("evidence", []):
            src = ev.get("source") or ""
            if not src.endswith(".py"):
                continue
            loader = taint_of(os.path.join(ROOT, src))
            if loader:
                tainted.append({"id": c["id"], "epistemic": c.get("epistemic"), "evidence": src, "loader": loader})
                by_loader.setdefault(loader, []).append(c["id"])
                break

    tainted.sort(key=lambda t: t["id"])
    if a.json:
        print(json.dumps({"tainted": tainted, "by_loader": by_loader, "count": len(tainted), "exempt": exempt}, indent=1))
        return 0
    print("%d live claim(s) rest on an evidence file that screens the contaminated corpus (%d exempt with a written reason)"
          % (len(tainted), len(exempt)))
    for loader, ids in sorted(by_loader.items(), key=lambda kv: -len(kv[1])):
        print("  via %s: %d claim(s)" % (loader, len(ids)))
        print("    %s" % ", ".join(sorted(ids)[:14]))
    if a.check:
        unmarked = [t for t in tainted if t["epistemic"] not in ("open", "superseded")]
        if unmarked:
            print("%d tainted claim(s) are still marked live and not re-opened:" % len(unmarked))
            for t in unmarked:
                print("  %s (%s) via %s" % (t["id"], t["epistemic"], t["loader"]))
            return 1
        print("every tainted claim is marked open or superseded: nothing silently inherited the loader")
    return 0


if __name__ == "__main__":
    sys.exit(main())
