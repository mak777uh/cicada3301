"""The elephant has to be built in writing, one observation at a time, and the debt has to be visible.

The point of this lane is a rule rather than a page: **every experiment we run owes an entry here.** A run that changes what we know about the
object and does not change the map is a night spent making the map wrong by omission - and the failure mode this project keeps finding is
exactly that, prose drifting ahead of the artifacts. So the map is data (`analysis/elephant.jsonl`), it is regenerated rather than written,
and the check refuses when an experiment recorded since the map began has no row.

What a row says, and why each field is there:

  statistic / value / null   the measurement, its number, and the thing it was compared with - a value without a null is a wish
  argument                   theorem, statistic, coverage or instrument: the four kinds, kept apart because they fail differently
  excludes                   the families this observation takes off the table
  leaves                     what it does not touch, stated so the next reader does not have to infer it
  bears_on                   which surviving family the row has evidence about - the coverage matrix, and the place gaps show up
  next                       the measurement that would move the row's own question, written while the row is fresh

    python3 analysis/elephant_map.py            # regenerate docs/ELEPHANT-MAP.md and report debt
    python3 analysis/elephant_map.py --check    # fail if an experiment recorded since the map began has no row
    python3 analysis/elephant_map.py --owed     # just the debt, one line per item
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAP = os.path.join(HERE, "elephant.jsonl")
EXEMPT = os.path.join(HERE, "elephant-exempt.jsonl")
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
PAGE = os.path.join(ROOT, "docs", "ELEPHANT-MAP.md")

#: The map's own start date. Experiments recorded before it are legacy and are not owed an entry; the point of the date is that the rule can
#: bite from now on without pretending the previous five hundred runs were mapped when they were not.
SINCE = "2026-12-15"

FAMILIES = [
    ("V-DELETE", "deletion of plaintext runes under a feedback filter", "highest"),
    ("V-SILENT", "runes hidden by a value threshold", "high"),
    ("V-TWOLAYER", "two applied constructions", "medium"),
    ("autokey", "plaintext-dependent feedback", "medium"),
    ("external-OTP", "an external one-time pad, not from this CD-ROM", "cannot be excluded"),
]


def rows():
    out = []
    for line in io.open(MAP, encoding="utf-8"):
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def ledger():
    claims, experiments = {}, {}
    for line in io.open(LEDGER, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r.get("kind") == "claim" or "epistemic" in r:
            claims[r["id"]] = r
        elif r.get("kind") == "experiment":
            experiments[r["id"]] = r
    return claims, experiments


def exemptions():
    """Experiments excluded from the map by an entry that says why. Listed in a file rather than skipped in code, so the exemption can be
    audited: an exemption that is not argued is the same silent drift this lane exists to prevent."""
    out = {}
    if os.path.exists(EXEMPT):
        for line in io.open(EXEMPT, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            for eid in r.get("experiments") or []:
                out[eid] = r.get("reason") or ""
    return out


def debt(exp):
    """Experiments recorded since the map began that no row mentions and no entry exempts. This is the rule the lane exists for."""
    covered = set(exemptions())
    for r in rows():
        covered.update(r.get("experiments") or [])
    out = []
    for eid, r in sorted(exp.items()):
        if eid in covered:
            continue
        when = (r.get("created_at") or "")[:10]
        if when and when >= SINCE:
            out.append({"id": eid, "date": when, "lane": r.get("lane"),
                        "question": (r.get("question") or "")[:120]})
    return out


def build():
    rs = rows()
    claims, exps = ledger()
    owed = debt(exps)
    by_family = {f[0]: [] for f in FAMILIES}
    for r in rs:
        for fam in r.get("bears_on") or []:
            by_family.setdefault(fam, []).append(r["id"])
    instruments = [r for r in rs if r.get("argument") == "instrument"]

    lines = []
    add = lines.append
    add("# The elephant, built one observation at a time")
    add("")
    add("Generated from `analysis/elephant.jsonl` and `analysis/map-ledger.jsonl` by `analysis/elephant_map.py`. Do not edit by hand; edit "
        "the data, or run an experiment and add a row for it.")
    add("")
    add("The rule this page exists to enforce: **every experiment owes an entry.** An observation that changes what we know about the object "
        "and does not change this map is a night spent making the map wrong by omission, which is the failure mode this project keeps "
        "finding in prose. A row that says nothing about the cipher is allowed and is marked `argument: instrument` - what is not allowed is "
        "silence.")
    add("")
    add("## The object, in the shortest form the rows support")
    add("")
    add("An iid uniform 29-ary stream whose adjacent equalities are suppressed by a factor **5.17**, with the strength of that suppression "
        "drifting slowly along the book. Everything measured at distance >= 2 is flat, which is a property of the model rather than a gap in "
        "the data: a memory-one chain with a uniform margin predicts it.")
    add("")
    add("## What the rows exclude, and by what kind of argument")
    add("")
    add("| # | observation | value | null it was compared with | argument | excludes |")
    add("|---|---|---|---|---|---|")
    for r in rs:
        add("| %s | %s | %s | %s | %s | %s |" % (
            r["id"], r["statistic"], r["value"], r["null"], r["argument"],
            "; ".join(r.get("excludes") or []) or "-"))
    add("")
    add("## The surviving families, and which rows bear on each")
    add("")
    add("A row that *bears on* a family is evidence a later reader has to answer when attacking it. A family with few rows is a family "
        "nobody has measured, which is where a foothold would come from.")
    add("")
    add("| family | what it is | prior | rows that bear on it | rows |")
    add("|---|---|---|---|---|")
    for fam, what, prior in FAMILIES:
        ids = by_family.get(fam, [])
        add("| `%s` | %s | %s | %s | %d |" % (fam, what, prior, ", ".join(ids) or "**none**", len(ids)))
    add("")
    add("## What each row says should happen next")
    add("")
    for r in rs:
        add("- **%s** (%s): %s" % (r["id"], r["argument"], r.get("next") or "-"))
    add("")
    if instruments:
        add("## Rows that are about the instruments, not the cipher")
        add("")
        add("Kept in the same file because a dead instrument is knowledge, and because the next reader should not have to rediscover that "
            "it is dead: %s." % ", ".join("%s (%s)" % (r["id"], r["claims"][0] if r.get("claims") else "-") for r in instruments))
        add("")
    add("## Debt: experiments recorded since %s with no row" % SINCE)
    add("")
    if owed:
        for o in owed:
            add("- `%s` (%s, lane %s): %s" % (o["id"], o["date"], o["lane"], o["question"]))
    else:
        add("None. Every experiment recorded since the map began has been read back into it.")
    add("")
    add("Rows: %d observations, %d claims cited, %d instruments, %d experiments exempt with a written reason." % (
        len(rs), len({c for r in rs for c in (r.get("claims") or [])}), len(instruments), len(exemptions())))
    add("")
    return "\n".join(lines) + "\n", owed


def main():
    text, owed = build()
    if "--owed" in sys.argv:
        for o in owed:
            print("%s\t%s\t%s" % (o["id"], o["date"], o["question"]))
        return 0 if not owed else 1
    if "--check" in sys.argv:
        if owed:
            for o in owed:
                print("  RED  %s (recorded %s) has no row in analysis/elephant.jsonl" % (o["id"], o["date"]))
            return 1
        old = io.open(PAGE, encoding="utf-8").read() if os.path.exists(PAGE) else None
        if old != text:
            print("  RED  docs/ELEPHANT-MAP.md is stale (run analysis/elephant_map.py)")
            return 1
        print("elephant map: %d rows, no debt" % len(rows()))
        return 0
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote docs/ELEPHANT-MAP.md: %d rows, %d owed" % (len(rows()), len(owed)))
    for o in owed:
        print("  OWED  %s (%s): %s" % (o["id"], o["date"], o["question"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
