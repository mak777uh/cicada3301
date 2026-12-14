"""The strategic note's own numbers, measured in this tree instead of believed.

The 2026-12 big-picture note is a frame, not a measurement, but it rests on seven counts about our own process (19 % of scripts mentioned
nowhere, 8 rounds without a SYNTHESIS, front doors five rounds stale, reproduce commands on 49 % of ledger rows, 39 dangling evidence
links in 17 rows, two rows describing one lane oppositely, 692 KB of state in .gitignore). A frame built on unmeasured counts is exactly
the failure this project writes against, so each count is recomputed here from the tree and the registry, and the differences are
recorded rather than smoothed over.

Definitions, fixed before the numbers (a count without a definition is not a count):

  dangling evidence   a path named in a claim's `evidence` or an experiment's `artifacts` that no file satisfies, tried against the
                      liber-primus root and then the repository root, since the ledger has recorded both conventions.
  unmentioned script  a .py file whose basename appears in no other file of the tree (text, json, jsonl, markdown, shell, yml).
  round without notes an analysis/round* directory with no SYNTHESIS.md anywhere inside it.
  reproducible row    one of two definitions, both reported: `names_a_script` (the row's text names an existing .py under analysis/)
                      and `artifact_resolves` (every pinned artifact exists). The note's "49 %" is closest to the first.
  front-door lag      rounds between the highest round the registry claims and the highest round directory the tree holds.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
TEXT_EXT = (".md", ".txt", ".json", ".jsonl", ".sh", ".yml", ".yaml", ".py", ".c", ".h", ".lean", ".cfg", ".ini")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".mypy_cache", "out", "build"}


def walk_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            yield os.path.join(base, f)


def src_of(x):
    if isinstance(x, dict):
        return x.get("source") or x.get("path") or ""
    return x or ""


def resolve(path):
    path = src_of(path)
    if not path:
        return None
    for cand in (os.path.join(ROOT, path), os.path.join(REPO, path), os.path.join(HERE, path)):
        if os.path.exists(cand):
            return cand
    return None


def main():
    records = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    claims = [r for r in records if r.get("kind") == "claim"]
    exps = [r for r in records if r.get("kind") == "experiment"]
    out = {"records": len(records), "claims": len(claims), "experiments": len(exps)}

    # 1. dangling evidence
    dangling, rows_with_dangling = [], set()
    for r in claims:
        for ev in r.get("evidence") or []:
            if not resolve(ev):
                dangling.append({"id": r["id"], "path": src_of(ev)})
                rows_with_dangling.add(r["id"])
    for r in exps:
        arts = r.get("artifacts") or []
        if isinstance(arts, dict):
            arts = [arts]
        for a in arts:
            src = a.get("source") if isinstance(a, dict) else a
            if src and not resolve(src):
                dangling.append({"id": r["id"], "path": src})
                rows_with_dangling.add(r["id"])
        if r.get("artifact") and not resolve(r["artifact"]):
            dangling.append({"id": r["id"], "path": r["artifact"]})
            rows_with_dangling.add(r["id"])
    out["dangling"] = {"count": len(dangling), "rows": len(rows_with_dangling), "detail": dangling[:40]}

    # 2. schema inconsistency: singular artifact key
    out["singular_artifact_key"] = [r["id"] for r in exps if "artifact" in r]

    # 3. reproducible rows, two definitions
    named = 0
    resolves = 0
    for r in exps:
        text = " ".join(str(r.get(k, "")) for k in ("question", "method", "result"))
        hits = re.findall(r"(analysis/[\w./-]+\.py)", text)
        if any(resolve(h) for h in hits):
            named += 1
        arts = r.get("artifacts") or []
        if isinstance(arts, dict):
            arts = [arts]
        srcs = [a.get("source") if isinstance(a, dict) else a for a in arts] + ([r["artifact"]] if r.get("artifact") else [])
        srcs = [s for s in srcs if s]
        if srcs and all(resolve(s) for s in srcs):
            resolves += 1
    out["reproducible"] = {"experiments": len(exps), "names_a_script": named, "names_a_script_pct": 100.0 * named / len(exps),
                           "artifact_resolves": resolves, "artifact_resolves_pct": 100.0 * resolves / len(exps)}

    # 4. scripts mentioned nowhere
    files = list(walk_files())
    texts = {}
    for f in files:
        if f.lower().endswith(TEXT_EXT):
            try:
                texts[f] = open(f, encoding="utf-8", errors="ignore").read()
            except OSError:
                pass
    blob = "\n".join(texts.values())
    scripts = [f for f in files if f.endswith(".py")]
    unmentioned = []
    for s in scripts:
        base = os.path.basename(s)
        if blob.count(base) <= 1:                    # only its own mention in itself, if at all
            unmentioned.append(os.path.relpath(s, ROOT))
    out["scripts"] = {"total": len(scripts), "unmentioned": len(unmentioned),
                      "unmentioned_pct": 100.0 * len(unmentioned) / max(1, len(scripts)),
                      "examples": unmentioned[:25]}

    # 5. rounds without SYNTHESIS
    rounds = sorted(d for d in os.listdir(HERE) if re.fullmatch(r"round\w*", d) and os.path.isdir(os.path.join(HERE, d)))
    missing = [d for d in rounds
               if not any("SYNTHESIS" in f.upper() for f in (os.path.join(b, fn) for b, _, fs in os.walk(os.path.join(HERE, d)) for fn in fs))]
    out["rounds"] = {"total": len(rounds), "without_synthesis": len(missing), "list": missing}

    # 6. front-door lag
    status = json.load(open(os.path.join(REPO, "STATUS-NOW.json"), encoding="utf-8"))
    claimed = status.get("latest_round_in_tree")
    highest = max(int(re.sub(r"\D", "", d)) for d in rounds)
    out["front_door"] = {"claimed": claimed, "highest_round_dir": highest, "lag": highest - claimed if claimed else None}

    # 7. one lane described oppositely
    contra = []
    for r in claims:
        text = (r.get("text", "") + " " + r.get("detail", "")).lower()
        if "marsaglia" in text:
            contra.append({"id": r["id"], "epistemic": r.get("epistemic"),
                           "says_coverage": "8.73" in text or "8.7302" in text,
                           "says_never_run": "never-run" in text or "0 of 679" in text or "never run" in text})
    out["marsaglia_rows"] = contra

    print("records %d (%d claims, %d experiments)" % (len(records), len(claims), len(exps)))
    print("dangling evidence: %d paths in %d rows" % (out["dangling"]["count"], out["dangling"]["rows"]))
    print("singular 'artifact' key (schema drift): %d rows %s" % (len(out["singular_artifact_key"]), out["singular_artifact_key"][:5]))
    print("reproducible: %d/%d name an existing script (%.0f %%), %d/%d have all artifacts present (%.0f %%)"
          % (named, len(exps), out["reproducible"]["names_a_script_pct"],
             resolves, len(exps), out["reproducible"]["artifact_resolves_pct"]))
    print("scripts: %d total, %d mentioned nowhere (%.1f %%)" % (len(scripts), len(unmentioned), out["scripts"]["unmentioned_pct"]))
    print("rounds: %d, without SYNTHESIS.md: %d %s" % (len(rounds), len(missing), missing))
    print("front door: claims round %s, tree holds %d, lag %s" % (claimed, highest, out["front_door"]["lag"]))
    print("marsaglia rows: %s" % json.dumps(contra))

    json.dump(out, open(os.path.join(HERE, "lane_755_integration_debt.json"), "w"), indent=1)
    print("\nwrote lane_755_integration_debt.json")


if __name__ == "__main__":
    main()
