"""Gate: a flag list is a to-do item, so no artifact may carry one that nobody has registered.

`K-INST-406` is the lesson the 114 forgotten GPU flags taught (`P27`): a JSON file listing "seeds above z" outlives the instrument that produced it, keeps
looking like a result, and is read by nobody. `lane_878` found 227 artifacts that never reached the ledger; this check closes the narrower and more
dangerous hole - the artifact whose *shape* is a candidate list.

The invariant:

  * any JSON in `analysis/` with a non-empty top-level `flags` array must appear in `analysis/flag-lists.json`;
  * that entry says whether the list has been **adjudicated** (re-scored under the current instrument at more than one length, per `K-INST-406`) or is
    **owed**, and why;
  * an entry claiming `adjudicated` must name a claim that exists in `analysis/map-ledger.jsonl`, so the word cannot be self-certified.

Registration is deliberately not automatic: the point is that adding a flag list to the tree forces a decision about it.

    python3 analysis/check_flag_lists.py           # exit 1 on an unregistered list or a claim-less adjudication
    python3 analysis/check_flag_lists.py --list     # every flag list and its status
"""
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REG = os.path.join(HERE, "flag-lists.json")
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
STATUSES = ("adjudicated", "owed")


def flag_files():
    out = {}
    for p in sorted(glob.glob(os.path.join(HERE, "**", "*.json"), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        if "/.lake/" in rel or "/node_modules/" in rel or rel.endswith("flag-lists.json"):
            continue
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and isinstance(d.get("flags"), list) and d["flags"]:
            out[rel] = len(d["flags"])
    return out


def registry():
    if not os.path.exists(REG):
        return {}
    return json.load(io.open(REG, encoding="utf-8"))


def claims():
    if not os.path.exists(LEDGER):
        return set()
    return {json.loads(l)["id"] for l in io.open(LEDGER, encoding="utf-8") if l.strip() and '"claim"' in l}


def main():
    files = flag_files()
    reg = registry()
    known = claims()
    missing = [f for f in files if f not in reg]
    bad = []
    for f, e in reg.items():
        if e.get("status") not in STATUSES:
            bad.append("%s: status %r not in %s" % (f, e.get("status"), "|".join(STATUSES)))
            continue
        if e["status"] == "adjudicated":
            c = e.get("claim")
            if not c:
                bad.append("%s: adjudicated without a claim id" % f)
            elif c not in known:
                bad.append("%s: adjudicated against %s, which is not in the ledger" % (f, c))
        if f in files and e.get("n_flags") not in (None, files[f]):
            bad.append("%s: registry says %s flags, the file has %d" % (f, e.get("n_flags"), files[f]))

    if "--list" in sys.argv:
        for f in sorted(files):
            e = reg.get(f, {})
            print("  %-5d %-9s %-46s %s" % (files[f], e.get("status", "MISSING"), f, e.get("why", "")[:60]))
        print("  %d flag lists: %d adjudicated, %d owed, %d unregistered"
              % (len(files), sum(1 for e in reg.values() if e.get("status") == "adjudicated"),
                 sum(1 for e in reg.values() if e.get("status") == "owed"), len(missing)))
        return 0 if not missing and not bad else 1

    for m in missing:
        print("  RED  %s carries %d flags and is not registered in analysis/flag-lists.json (say whether it is adjudicated or owed, and why)"
              % (m, files[m]))
    for b in bad:
        print("  RED  %s" % b)
    if missing or bad:
        print("  flag lists: %d registered, %d unregistered, %d inconsistent" % (len(reg), len(missing), len(bad)))
        return 1
    owed = [f for f, e in reg.items() if e["status"] == "owed"]
    print("  flag lists: %d registered (%d adjudicated, %d owed), none unregistered"
          % (len(reg), len(reg) - len(owed), len(owed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
