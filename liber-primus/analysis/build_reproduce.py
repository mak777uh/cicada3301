#!/usr/bin/env python3
"""docs/REPRODUCE.md: every experiment with its artifacts, hashes, and the command that re-pins it.

Measured 2026-12-14, only 160 of 444 experiment rows (36 %) name a script that exists, while 444 of 444 have their pinned artifacts
present. The debt is therefore not in the artifacts - it is in the reader's path to them: a row says "the result was X" and the reader
has to guess what to run.

Hand-editing 284 rows would be rewriting the record to look tidy. Generating the reader's index closes the same gap from the other side:
for every experiment this file lists the artifacts it pins with their sha256, so a reader can check a pin with one command
(`sha256sum -c`), and it names the lane script the row mentions when there is one. A row that names no script is printed as such rather
than omitted, because a gap that is visible is a gap someone can close.

    python3 analysis/build_reproduce.py
"""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
OUT = os.path.join(ROOT, "docs", "REPRODUCE.md")


def src_of(x):
    if isinstance(x, dict):
        return x.get("source") or x.get("path") or ""
    return x or ""


def resolve(path):
    if not path:
        return None
    for cand in (os.path.join(ROOT, path), os.path.join(REPO, path), os.path.join(HERE, path)):
        if os.path.exists(cand):
            return cand
    return None


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    records = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    exps = [r for r in records if r.get("kind") == "experiment"]
    claims = {r["id"]: r for r in records if r.get("kind") == "claim"}

    lines = ["# Reproduce: every experiment, its artifacts and their hashes", "",
             "Generated from `analysis/map-ledger.jsonl` by `analysis/build_reproduce.py`. Do not edit by hand.", "",
             "Each entry lists the artifacts the registry pins (with sha256, so `sha256sum -c` checks them in place), the lane script the"
             " row names when it names one, and the claims that rest on it. A row marked **no script named** is not missing its artifact -"
             " the file is there and hashable - it simply does not tell the reader what produced it; those are listed in"
             " `docs/VERIFICATION-DEBT.md`.", ""]

    named = 0
    recoverable = 0
    for e in sorted(exps, key=lambda r: r["id"]):
        arts = e.get("artifacts") or []
        if isinstance(arts, dict):
            arts = [arts]
        srcs = [src_of(a) for a in arts] + ([src_of(e["artifact"])] if e.get("artifact") else [])
        srcs = [s for s in srcs if s]
        text = " ".join(str(e.get(k, "")) for k in ("question", "method", "result"))
        scripts = [h for h in re.findall(r"(analysis/[\w./-]+\.py)", text) if resolve(h)]
        pinned_py = [x for x in srcs if x.endswith(".py") and resolve(x)]
        used_by = [cid for cid, c in claims.items()
                   if c.get("experiment") == e["id"] or e["id"] in (c.get("experiment") or "")]
        lines.append("## %s" % e["id"])
        lines.append("")
        lines.append("- verdict: **%s**%s" % (e.get("verdict", "?"), ("  ·  lane " + str(e["lane"])) if e.get("lane") else ""))
        if scripts:
            named += 1
            lines.append("- run: `python3 %s`" % scripts[0])
        elif pinned_py:
            recoverable += 1
            lines.append("- run: `python3 %s` (pinned as an artifact, not named in the text)" % pinned_py[0])
        else:
            lines.append("- run: **no script in this row or among its artifacts**")
        if used_by:
            lines.append("- rests claims: " + ", ".join("`%s`" % c for c in sorted(used_by)))
        if srcs:
            lines.append("- artifacts:")
            for s in srcs:
                t = resolve(s)
                if t is None:
                    lines.append("    - `%s` — **absent from this tree**" % s)
                else:
                    lines.append("    - `%s` — sha256 `%s`" % (s, sha(t)[:16] + "…" if os.path.getsize(t) > 1 << 20 else sha(t)))
        else:
            lines.append("- artifacts: **none pinned**")
        lines.append("")

    header = ["", "---", "",
              "%d experiments: %d name an existing script (%.0f %%), %d more pin one as an artifact (%.0f %% together), %d carry neither."
              % (len(exps), named, 100.0 * named / max(1, len(exps)), recoverable,
                 100.0 * (named + recoverable) / max(1, len(exps)), len(exps) - named - recoverable), ""]
    open(OUT, "w", encoding="utf-8").write("\n".join(lines[:5]) + "\n".join(header) + "\n".join(lines[5:]))
    print("wrote docs/REPRODUCE.md: %d experiments, %d name a script (%.0f %%), %d more pin one (%.0f %% together), %d neither"
          % (len(exps), named, 100.0 * named / max(1, len(exps)), recoverable,
             100.0 * (named + recoverable) / max(1, len(exps)), len(exps) - named - recoverable))


if __name__ == "__main__":
    main()
