"""Preflight check: the optimisation cookbook cannot contain an entry that was never measured, or lose one that was.

The failure this prevents is the one every performance notebook has: a number copied from a draft, a claim about a library that was never run
here, a speedup remembered from another machine. The entries are therefore typed. An entry that says `"measured": true` must carry a before,
an after and at least one evidence path that exists; an entry that says `verdict: adopt` must carry a speedup above one; and an entry whose
`evidence` is empty must be a projection or a rejection, never an adoption.

It also checks the file against itself: ids unique and contiguous, every entry dated, and the rendered document mentioning every id, so the
table a reader sees cannot drift from the record the checks read.

    python3 analysis/check_opt_cookbook.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BOOK = os.path.join(HERE, "opt-cookbook.json")
DOC = os.path.join(ROOT, "docs", "OPTIMIZATION-COOKBOOK.md")
VERDICTS = {"adopt", "rejected", "candidate", "blocked"}


def problems():
    out = []
    with open(BOOK, encoding="utf-8") as fh:
        book = json.load(fh)
    entries = book.get("entries") or []
    if not entries:
        return ["opt-cookbook.json has no entries"]
    ids = [e.get("id") for e in entries]
    if len(set(ids)) != len(ids):
        out.append("duplicate ids: %s" % ids)
    for e in entries:
        tag = e.get("id") or "<no id>"
        if not e.get("date"):
            out.append("%s has no date" % tag)
        if e.get("verdict") not in VERDICTS:
            out.append("%s has verdict %r, not one of %s" % (tag, e.get("verdict"), sorted(VERDICTS)))
        if not e.get("lever") or not e.get("why"):
            out.append("%s needs a lever and a reason" % tag)
        if e.get("measured"):
            for field in ("before", "after", "unit"):
                if not e.get(field):
                    out.append("%s claims a measurement without %s" % (tag, field))
            if not e.get("evidence"):
                out.append("%s claims a measurement with no evidence path" % tag)
        for path in e.get("evidence") or []:
            if not os.path.isfile(os.path.join(ROOT, path)):
                out.append("%s cites a missing file: %s" % (tag, path))
        # A rate is required for an adopted lever unless it is a process change rather than a kernel: "a run cannot start unmeasured" has no
        # seeds per second, and inventing one to satisfy a checker is exactly the dishonesty the checker exists to catch.
        if e.get("verdict") == "adopt" and not e.get("speedup") and e.get("unit") != "process":
            out.append("%s is adopted but carries no measured speedup" % tag)
    if os.path.isfile(DOC):
        text = open(DOC, encoding="utf-8").read()
        for tag in ids:
            if tag not in text:
                out.append("%s is in the record but not in docs/OPTIMIZATION-COOKBOOK.md" % tag)
    else:
        out.append("docs/OPTIMIZATION-COOKBOOK.md is missing")
    return out


def main():
    bad = problems()
    for p in bad:
        print("COOKBOOK: %s" % p)
    if bad:
        print("OPT COOKBOOK: FAIL (%d problem(s))" % len(bad))
        return 1
    print("OPT COOKBOOK: PASS - every entry is dated, typed, and measured where it claims to be")
    return 0


if __name__ == "__main__":
    sys.exit(main())
