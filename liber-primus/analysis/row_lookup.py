#!/usr/bin/env python3
"""Render one registry row, and the rows it is tied to, as a page a reader can be pointed at.

The ledger is one JSON object per line, which is right for a program and wrong for a person: someone asking "can I see
row K-INST-373" cannot use a link into a 1 100-line JSONL file, and a summary typed by hand would drift from the record
the moment anything is superseded. So this renders the row verbatim - text, detail, epistemic status, evidence with its
hashes, and every relation - together with the rows on the other end of those relations, which is the part a reader
actually needs: K-INST-373 is superseded by K-INST-375, and showing the first without the second would be misleading.

    python3 analysis/row_lookup.py K-INST-373          # writes docs/ROW-K-INST-373.md
    python3 analysis/row_lookup.py --check K-INST-373  # fail if the page is stale
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
OUTDIR = os.path.join(ROOT, "docs")


def load():
    rows = {}
    for line in io.open(LEDGER, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            rows[r["id"]] = r
    return rows


def lines_of():
    """Which physical line of the ledger each row sits on, so a reader can jump to the raw record."""
    out, n = {}, 0
    for line in io.open(LEDGER, encoding="utf-8"):
        if not line.strip():
            continue
        n += 1
        out[json.loads(line)["id"]] = n
    return out


def render(rows, rid, line):
    r = rows[rid]
    out = []
    out.append("# %s" % rid)
    out.append("")
    out.append("Generated from `analysis/map-ledger.jsonl` line %d by `analysis/row_lookup.py`. Do not edit by hand - "
               "the page is a rendering of the record, and the record is the authority." % line)
    out.append("")
    out.append("| field | value |")
    out.append("|---|---|")
    out.append("| kind | `%s` |" % r.get("kind", ""))
    out.append("| epistemic status | **%s** |" % r.get("epistemic", "n/a (experiment)"))
    if r.get("section"):
        out.append("| section | %s |" % r["section"])
    if r.get("lane"):
        out.append("| lane | `%s` |" % r["lane"])
    for key in ("created_at", "updated_at"):
        if r.get(key):
            out.append("| %s | %s |" % (key, r[key]))
    out.append("")
    if r.get("text"):
        out.append("## The claim")
        out.append("")
        out.append(r["text"])
        out.append("")
    if r.get("detail"):
        out.append("## Why it holds, and what it does not cover")
        out.append("")
        out.append(r["detail"])
        out.append("")
    if r.get("question"):
        out.append("## The experiment")
        out.append("")
        out.append("**Question.** " + r["question"])
        out.append("")
        out.append("**Method.** " + (r.get("method") or ""))
        out.append("")
        out.append("**Result.** " + (r.get("result") or ""))
        out.append("")
        if r.get("verdict"):
            out.append("**Verdict.** `%s`" % r["verdict"])
            out.append("")
    ev = r.get("evidence") or r.get("artifacts") or []
    if ev:
        out.append("## Evidence, with the hash each artifact had when this row was written")
        out.append("")
        out.append("| artifact | sha256 | how it is attached |")
        out.append("|---|---|---|")
        for e in ev:
            out.append("| `%s` | `%s` | %s |" % (e.get("source", ""), e.get("sha256", ""), e.get("strength", "")))
        out.append("")
    rel = r.get("relations") or []
    if rel:
        out.append("## What this row is tied to")
        out.append("")
        out.append("| relation | row |")
        out.append("|---|---|")
        for x in rel:
            out.append("| %s | `%s` |" % (x.get("type", ""), x.get("target", "")))
        out.append("")
    return "\n".join(out) + "\n"


def related_pages(rows, rid):
    """Every row on the other end of a relation, so a superseded row is never shown alone."""
    out = []
    for x in rows[rid].get("relations") or []:
        t = x.get("target")
        if t in rows:
            out.append(t)
    for other, r in rows.items():
        for x in r.get("relations") or []:
            if x.get("target") == rid and other not in out:
                out.append(other)
    return sorted(set(out))


def path_for(rid):
    return os.path.join(OUTDIR, "ROW-%s.md" % rid)


def build(rid):
    rows = load()
    if rid not in rows:
        raise SystemExit("no such row: %s" % rid)
    lines = lines_of()
    page = render(rows, rid, lines[rid])
    linked = related_pages(rows, rid)
    if linked:
        page += "\n## Rows joined to this one\n\n"
        for t in linked:
            page += "### %s\n\n%s\n" % (t, render(rows, t, lines[t]).split("\n", 2)[2].strip())
        page += "\n"
    io.open(path_for(rid), "w", encoding="utf-8", newline="\n").write(page)
    return path_for(rid), linked


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit("usage: row_lookup.py [--check] ROW-ID")
    rid = args[0]
    if "--check" in sys.argv:
        rows = load()
        lines = lines_of()
        want = render(rows, rid, lines[rid])
        have = io.open(path_for(rid), encoding="utf-8").read() if os.path.exists(path_for(rid)) else ""
        if not have.startswith(want.split("\n## Rows joined")[0].strip()[:200]):
            print("STALE: %s" % path_for(rid))
            return 1
        print("current: %s" % path_for(rid))
        return 0
    path, linked = build(rid)
    print("wrote %s (joined rows: %s)" % (path, ", ".join(linked) if linked else "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
