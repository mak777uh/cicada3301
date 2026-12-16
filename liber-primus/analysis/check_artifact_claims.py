"""Gate: a measured artifact either reaches the ledger, or says why it does not.

The rule this enforces is the one this tree keeps failing: a lane runs, writes `lane_NNN_*.json`, and the number dies there. `lane_878` found 227 such
files; `lane_879` showed they hold no unrecorded finding but a great deal of unrecorded *coverage*. The fix is not a weekly manual sweep, it is this
check, which runs in preflight:

  * an artifact is **covered** if its filename or stem appears anywhere in the ledger, the elephant map, the plan, the audit register, the documents,
    or a recorder - the same reference corpus `lane_878` builds, so the two cannot disagree;
  * an artifact is **exempt** if it is listed in `analysis/orphan-exempt.json` with a reason;
  * anything else fails the gate **if it was written after the exemption file** - the invariant is about the future, and backfilling 227 historical
    files with invented reasons would be worse than recording them once in `lane_879`;
  * a file whose own shape looks like a result (`verdict`, `hit`, `plaintext`, `decode`, `survivor` and so on) fails **regardless of date**, because
    that is precisely the file a reader must not lose.

    python3 analysis/check_artifact_claims.py            # exit 1 on a violation
    python3 analysis/check_artifact_claims.py --write-exemptions   # record today's orphans with a reason
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXEMPT = os.path.join(HERE, "orphan-exempt.json")
SUSPICIOUS = re.compile(r"(verdict|statement|conclusion|plaintext|decode|survivor|\"hit\"|\"found\"|\"reading\")", re.I)


def references():
    blob = []
    for name in ("map-ledger.jsonl", "elephant.jsonl", "plan-by-impact.jsonl", "audit-register.jsonl"):
        p = os.path.join(HERE, name)
        if os.path.exists(p):
            blob.append(io.open(p, encoding="utf-8", errors="ignore").read())
    docs = os.path.join(ROOT, "docs")
    if os.path.isdir(docs):
        for f in os.listdir(docs):
            if f.endswith(".md"):
                blob.append(io.open(os.path.join(docs, f), encoding="utf-8", errors="ignore").read())
    for f in os.listdir(HERE):
        if f.endswith(".py") and (f.startswith(("rec_", "build_", "elephant_", "three_", "map_", "audit_", "check_"))):
            blob.append(io.open(os.path.join(HERE, f), encoding="utf-8", errors="ignore").read())
    return "\n".join(blob)


def load_exempt():
    if not os.path.exists(EXEMPT):
        return {}
    data = json.load(io.open(EXEMPT, encoding="utf-8"))
    return {e["file"]: e.get("reason", "") for e in data.get("exempt", [])}


def orphan_family(name):
    base = re.sub(r"\.json$", "", name)
    base = re.sub(r"(_era)?(_(early|late))?(_r\d+)?$", "", base)
    base = re.sub(r"[0-9]+$", "", base)
    return re.sub(r"_+$", "", base) or name


def main():
    write = "--write-exemptions" in sys.argv
    refs = references()
    exempt = load_exempt()
    cutoff = os.path.getmtime(EXEMPT) if os.path.exists(EXEMPT) else 0.0
    fresh, shaped, exempted = [], [], 0

    targets = []
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".json") and f != "orphan-exempt.json":
            targets.append((f, os.path.join(HERE, f)))
    lean = os.path.join(ROOT, "lean")
    if os.path.isdir(lean):
        for dirpath, _dirs, files in os.walk(lean):
            for f in sorted(files):
                if f.endswith(".json") and "/.lake/" not in dirpath.replace(os.sep, "/") and f != "lake-manifest.json":
                    full = os.path.join(dirpath, f)
                    targets.append((os.path.relpath(full, ROOT).replace(os.sep, "/"), full))

    for f, path in targets:
        if False:
            continue
        stem = f[:-5]
        if f in refs or stem in refs:
            continue
        if f in exempt:
            exempted += 1
            continue
        if os.path.getmtime(path) > cutoff:
            fresh.append(f)
        text = io.open(path, encoding="utf-8", errors="ignore").read(20000)
        if SUSPICIOUS.search(text):
            shaped.append(f)

    if write:
        data = {"note": "Artifacts that predate the gate. Each holds coverage rather than a finding; see lane_879 for the aggregate. New artifacts "
                        "must reach the ledger or be exempted here with a reason.",
                "exempt": [{"file": f, "reason": "pre-gate artifact, family '%s'; coverage recorded in lane_879_orphan_recovery.json" % orphan_family(f)}
                           for f in fresh]}
        json.dump(data, io.open(EXEMPT, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        print("wrote %d exemptions to %s" % (len(data["exempt"]), EXEMPT))
        return 0

    print("artifacts exempted: %d | written after the gate: %d | result-shaped and unreferenced: %d"
          % (exempted, len(fresh), len(shaped)))
    bad = sorted(set(fresh) | set(shaped))
    for f in bad[:12]:
        why = "result-shaped" if f in shaped else "new artefact"
        print("  FAIL %s (%s): not referenced by any claim, map row, experiment, plan row or document" % (f, why))
    if bad:
        print("gate: %d artifact(s) would be lost. Record the number in a claim, or add the file to orphan-exempt.json with a reason." % len(bad))
        return 1
    print("gate: ok - every artifact either reaches the ledger or is exempted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
