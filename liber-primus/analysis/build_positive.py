"""POSITIVE.md and ELIMINATED.md, generated from the ledger so they cannot drift from it.

Adopted from marfagenez's split: an assertion has exactly three fates - POSITIVE (confirmed, with the command that reproduces it and
the boundary where it stops being true), ELIMINATED (refuted, with the reason and what replaced it), or a directory entry meaning
"not yet checked". This repository already carries that information in `analysis/map-ledger.jsonl`; what it lacked was the two
readable faces of it. Generating them beats writing them, because a hand-written POSITIVE file is a file that forgets.

POSITIVE gets every claim whose epistemic level is `established` or `bounded`, with its evidence paths and the experiment that
produced it. ELIMINATED gets every experiment whose verdict is negative or failed, with the question it asked and the first line
of what happened. Nothing is invented here: a reader who wants the reasoning follows the ids back into the ledger.
"""
import json
import os
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
DOCS = os.path.join(ROOT, "docs")


def load(path=LEDGER):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def wrap(text, width=96):
    return textwrap.fill(" ".join(str(text).split()), width=width)


def sources_of(claim, exps):
    out = []
    for item in claim.get("evidence", []):
        if isinstance(item, dict) and item.get("source"):
            out.append(item["source"])
    exp = exps.get(claim.get("experiment"))
    if exp is not None:
        for item in exp.get("artifact", []):
            if item not in out:
                out.append(item)
    return out


def main():
    records = load()
    claims = [r for r in records if r.get("kind") == "claim"]
    exps = {r["id"]: r for r in records if r.get("kind") == "experiment"}

    pos = ["# POSITIVE — what we have actually established", "",
           "Generated from `analysis/map-ledger.jsonl` by `analysis/build_positive.py`; do not edit by hand.",
           "A claim is here only at level `established` or `bounded`. Each entry carries the experiment that produced it, the",
           "evidence paths that reproduce it, and - inside the claim text - the boundary where it stops being true.",
           "`NOT-CLAIMED.md` wins over anything below it.", "",
           "Records: %d claims, %d experiments." % (len(claims), len(exps)), ""]
    rows = [c for c in claims if c.get("epistemic") in ("established", "bounded")]
    by_section = {}
    for c in rows:
        by_section.setdefault(c.get("section", "unfiled"), []).append(c)
    for section in sorted(by_section):
        pos.append("## %s" % section)
        pos.append("")
        for c in sorted(by_section[section], key=lambda r: r["id"]):
            pos.append("**%s** · `%s`" % (c["id"], c.get("epistemic")))
            pos.append("")
            pos.append(wrap(c.get("text", "")))
            pos.append("")
            src = sources_of(c, exps)
            if src:
                pos.append("- reproduces: " + ", ".join("`%s`" % s for s in src[:6]))
            if c.get("experiment"):
                pos.append("- experiment: `%s`" % c["experiment"])
            if c.get("detail"):
                pos.append("- boundary: " + wrap(c["detail"], 92).replace("\n", " "))
            pos.append("")

    elim = ["# ELIMINATED — what we tried and what happened", "",
            "Generated from `analysis/map-ledger.jsonl` by `analysis/build_positive.py`; do not edit by hand.",
            "One line per negative or failed experiment: the question it asked, and the first sentence of the answer.",
            "This is the file that stops us re-running the same idea in six months.", ""]
    negs = [e for e in exps.values() if str(e.get("verdict", "")).lower() in ("negative", "fail", "failed")]
    for e in sorted(negs, key=lambda r: r["id"]):
        elim.append("- **%s** — %s" % (e["id"], wrap(e.get("question", ""), 110)))
        first = wrap(e.get("result", ""), 110).split(". ")
        elim.append("  → %s" % first[0].rstrip("."))
    elim.append("")
    elim.append("Total: %d eliminated or failed." % len(negs))

    open(os.path.join(DOCS, "POSITIVE.md"), "w", encoding="utf-8").write("\n".join(pos) + "\n")
    open(os.path.join(DOCS, "ELIMINATED.md"), "w", encoding="utf-8").write("\n".join(elim) + "\n")
    print("wrote docs/POSITIVE.md (%d claims) and docs/ELIMINATED.md (%d negatives)" % (len(rows), len(negs)))


if __name__ == "__main__":
    main()
