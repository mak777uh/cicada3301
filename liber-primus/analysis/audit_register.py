"""The audit register: every claim of every external audit, its verdict, and the evidence for the verdict.

Why this exists
---------------
Three external audits have been run against this tree and each was triaged in prose, in three different documents, at three different
times. Prose triage loses items: the second audit's fourth point was almost dropped, and the third audit contains a finding (F5.1) that
is simply wrong about a file that exists. The rule this project already applies to its own claims - nothing is deleted, everything
carries evidence - is applied here to what auditors say.

So `analysis/audit-register.jsonl` holds one row per atomic audit claim: the audit it came from, the claim in one line, the verdict,
the number or file that decides it, and what was done. `docs/AUDIT-REGISTER.md` is generated from it - the same discipline as
`docs/MAP-STATE.md`, so a disposition that is not in the file did not happen.

Verdict vocabulary, and why it is this small
--------------------------------------------
  confirmed   the claim holds and the deciding measurement is named
  partly      the direction holds but the number, or the scope, does not
  refuted     the claim does not survive reconstruction; the counter-measurement is named
  executed    the audit proposed a *test* rather than a claim; the test was run and this is what it returned
  accepted    work, not a defect: recorded with a price
  open        confirmed but not yet paid for

    python3 analysis/audit_register.py            # writes docs/AUDIT-REGISTER.md
"""
import collections
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REG = os.path.join(HERE, "audit-register.jsonl")
OUT = os.path.join(ROOT, "docs", "AUDIT-REGISTER.md")
TITLES = {
    "A1": "Audit 1 - 2026-12-10, five findings, all five accepted",
    "A2": "Audit 2 - 2026-12-16, four findings, one of which took a claim away",
    "A3": "Audit 3 - 2026-12-17, F1-F8, the instrument audit",
    "A5": "Audit 5 - 2026-12-16, public corpus only: reproduction, the running-key magnitude, and an autokey closure that needs its screens named",
    "A4": "Audit 4 - 2026-12-17, the same defect found independently, plus two self-corrections by the auditor",
}
VERDICT_ORDER = ["confirmed", "partly", "refuted", "executed", "accepted", "open"]


def load():
    return [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]


def main():
    rows = load()
    by_audit = collections.OrderedDict()
    for r in rows:
        by_audit.setdefault(r["audit"], []).append(r)
    counts = collections.Counter(r["verdict"].split(",")[0].strip() for r in rows)
    state = collections.Counter(r["state"] for r in rows)

    out = []
    out.append("# The audit register")
    out.append("")
    out.append("Every atomic claim made by an external audit against this tree, with the verdict and the measurement that decides it.")
    out.append("Generated from `analysis/audit-register.jsonl` by `analysis/audit_register.py`; do not hand-edit this page.")
    out.append("")
    out.append("**%d claims from %d audits.** %s. By state: %d closed, %d open." % (
        len(rows), len(by_audit),
        ", ".join("%s %d" % (v, counts[v]) for v in VERDICT_ORDER if counts[v]),
        state["closed"], state["open"]))
    out.append("")
    out.append("Two rows are worth reading first, because they are the ones where the register contradicts the auditor rather than")
    out.append("agreeing with them: **A3-14** (the contingency hyper-flatness does not reproduce - observed 8.316 against a null of")
    out.append("7.402 +- 1.091, lower-tail p 0.79, where the audit reports a corpus value of 0.40 against a null of 1.80) and **A3-17**")
    out.append("(R28/L3's write-up exists, at `analysis/round28/L3/RESULTS.md`, and the ledger cites the round five times).")
    out.append("")
    for audit, rs in by_audit.items():
        out.append("## %s" % TITLES.get(audit, audit))
        out.append("")
        out.append("| id | claim | verdict | what decides it | disposition |")
        out.append("|---|---|---|---|---|")
        for r in rs:
            claim = r["claim"].strip().replace("|", "/")
            ev = r.get("evidence", "").strip().replace("|", "/")
            act = r.get("action", "").strip().replace("|", "/")
            out.append("| %s | %s | **%s** | %s | %s |" % (r["id"], claim, r["verdict"], ev, act))
        out.append("")
    out.append("## What the register is for")
    out.append("")
    out.append("A triage that lives in prose decays: the three earlier triages disagree about how many findings they answered, and one of")
    out.append("them answers a finding the re-measurement has since refuted. This file is the machine answer to \"did we deal with point")
    out.append("N\", and `map_ledger.py check` keeps it honest in the same way it keeps the claims honest - every row names a file or a")
    out.append("claim id, and a row that names neither would be visible in review.")
    out.append("")
    io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("wrote %s from %d rows (%d closed, %d open)" % (os.path.relpath(OUT, ROOT), len(rows), state["closed"], state["open"]))
    for v in VERDICT_ORDER:
        if counts[v]:
            print("  %-10s %d" % (v, counts[v]))


if __name__ == "__main__":
    main()
