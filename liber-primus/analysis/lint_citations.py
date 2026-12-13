"""Lint citations: every K-*-NNN and EXP-* named in a file must exist in the ledger.

Row 8 of the audit plan.  The defect this catches is not cosmetic.  `lane_520` justified a per-page read with `K-INST-215`,
an id that did not exist at the time, and paraphrased it as the opposite of `K-STAT-19`; because the sentence looked
sourced, a reader had no reason to check it, and a per-page search looked derived from a measurement instead of assumed
(K-INST-183).  A one-screen grep finds that class in milliseconds, which makes it the cheapest integrity check this tree
can run and the one most worth having in CI.

Scope and honesty about it: the lint checks *existence*, not agreement.  A file that cites a real id for the wrong thing
passes, and no tool here can read intent.  It also cannot tell a deliberate mention of a historical id (an audit quoting a
claim that was later superseded) from a live citation, so it reports rather than fails, and the caller decides.

Usage:
    python3 analysis/lint_citations.py             # report
    python3 analysis/lint_citations.py --staged     # only files changed against HEAD
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
CLAIM_RE = re.compile(r"\bK-[A-Z]{2,4}-\d{2,4}\b")
EXP_RE = re.compile(r"\bEXP-[A-Z0-9][A-Z0-9-]{2,}\b")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "build", "dist"}
# generated from the ledger on every run, so a finding there would be a finding about the ledger's own prose
SKIP_FILES = {"map-ledger.jsonl", "lint_citations.py", "MAP-STATE.md", "HYPOTHESES.md"}

# Deliberate mentions, each with its reason.  An entry here is a decision, not a suppression: the id is named because the
# sentence is *about* it, and a reader can check the reason against the sentence.
ALLOW = {
    "K-XXX-00": "the id regex's own example, inside map_ledger.py",
    "K-GEN-10": "historical id cited inside the correction note that removed its row from LP2-KNOWN-MAP.md",
    "EXP-538-R28L3-VERDICT": "an external addendum's own identifier, quoted in AUDIT-PLAN; this tree filed the same read as "
                             "EXP-544-R28L3-VERDICT",
    "EXP-538-R28L3": "the same external identifier abbreviated to fit a table column, in COMMIT-MSG-200",
}


def known(cite, ids):
    """A citation may be a short form of a registered id: EXP-282 for EXP-282-PAGECENSUS.

    The direction matters.  A short form of a real id is how this tree writes ids, so it is accepted; a longer id built by
    appending to a real one is exactly the phantom failure this lint exists for, so it is not.
    """
    if cite in ALLOW:
        return True
    if cite in ids:
        return True
    return any(rid.startswith(cite + "-") for rid in ids)


def ledger_ids():
    claims, exps = set(), set()
    with open(LEDGER, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            rid = rec.get("id")
            if not rid:
                continue
            if rid.startswith("EXP-"):
                exps.add(rid)
            elif rid.startswith("K-"):
                claims.add(rid)
    return claims, exps


def changed_files():
    try:
        out = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=ROOT, capture_output=True, text=True)
        return {os.path.join(ROOT, p) for p in out.stdout.split()}
    except OSError:
        return set()


def walk(only=None):
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith((".py", ".md", ".txt", ".json")):
                continue
            if name in SKIP_FILES:
                continue
            path = os.path.join(base, name)
            if only is not None and path not in only:
                continue
            yield path


def main(argv):
    claims, exps = ledger_ids()
    only = changed_files() if "--staged" in argv else None
    if only is not None and not only:
        print("no changed files")
        return 0
    problems = 0
    scanned = 0
    for path in walk(only):
        scanned += 1
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in CLAIM_RE.finditer(line):
                if not known(m.group(0), claims):
                    print("%s:%d  unknown claim %s" % (rel, lineno, m.group(0)))
                    problems += 1
            for m in EXP_RE.finditer(line):
                if not known(m.group(0), exps):
                    print("%s:%d  unknown experiment %s" % (rel, lineno, m.group(0)))
                    problems += 1
    print("\nscanned %d files, claims %d, experiments %d, unknown citations %d"
          % (scanned, len(claims), len(exps), problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
