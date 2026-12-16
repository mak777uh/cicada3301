"""Recover the orphaned measurements into one coverage table.

`lane_878` found 227 artifacts that no claim, map row, experiment or document mentions. They are not junk: many are shards of long sweeps - a
progress file names how many seeds were screened, the best score it saw, the null it compares against, and how many survivors it passed on. That is
exactly a coverage x power statement, and it was sitting on disk unrecorded.

This lane groups the orphans into families by filename prefix, extracts whatever quantitative fields each family carries under a handful of known
names, and prints one line per family. Nothing is inferred: a field that is absent is reported as absent, and a family whose files disagree on shape
is reported as mixed rather than averaged.

    python3 analysis/lane_879_orphan_recovery.py
"""
import io
import json
import os
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))

SCREENED = ("screened", "seeds", "tried", "tested", "count", "n_keys", "keys")
BEST = ("best", "best_score", "max_score", "max_z", "max_ioc", "max_llr")
NULL = ("null_median", "null_mean", "null", "null_max")
SD = ("null_sd", "sd")
SURV = ("survivors", "survivor", "hits", "hits_total")
HITFLAG = ("hit", "found", "reading", "plaintext")


def family(name):
    base = re.sub(r"\.json$", "", name)
    base = re.sub(r"(_era)?(_(early|late))?(_r\d+)?$", "", base)
    base = re.sub(r"[0-9]+$", "", base)
    base = re.sub(r"_+$", "", base)
    return base or name


def walk(obj, acc, depth=0):
    if depth > 4:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                acc[kl].append(float(v))
            elif isinstance(v, dict):
                walk(v, acc, depth + 1)
            elif isinstance(v, list) and v and all(isinstance(x, (int, float)) for x in v[:8]):
                acc[kl + "_len"].append(float(len(v)))
    return acc


def main():
    audit = json.load(io.open(os.path.join(HERE, "lane_878_orphan_audit.json"), encoding="utf-8"))
    names = [r["file"] for r in audit["quiet"]]
    fams = defaultdict(lambda: {"files": [], "screened": 0.0, "best": None, "null": [], "sd": [],
                                "survivors": 0.0, "hits": 0, "shapes": set()})
    for n in names:
        p = os.path.join(HERE, n)
        if not os.path.exists(p):
            continue
        try:
            obj = json.load(io.open(p, encoding="utf-8"))
        except Exception:
            continue
        f = fams[family(n)]
        f["files"].append(n)
        f["shapes"].add(type(obj).__name__)
        acc = walk(obj, defaultdict(list))
        for key in SCREENED:
            if key in acc:
                f["screened"] = max(f["screened"], max(acc[key]))
                break
        for key in BEST:
            if key in acc:
                v = max(acc[key])
                f["best"] = v if f["best"] is None else max(f["best"], v)
                break
        for key in NULL:
            if key in acc:
                f["null"].extend(acc[key])
                break
        for key in SD:
            if key in acc:
                f["sd"].extend(acc[key])
                break
        for key in SURV:
            if key in acc:
                f["survivors"] = max(f["survivors"], max(acc[key]))
                break
        for key in HITFLAG:
            if key in acc and max(acc[key]) > 0:
                f["hits"] += 1
        txt = json.dumps(obj)[:4000].lower()
        if '"hit": true' in txt or '"found": true' in txt or '"plaintext"' in txt:
            f["hits"] += 1

    rows = []
    for name, f in sorted(fams.items(), key=lambda kv: -len(kv[1]["files"])):
        null = sorted(f["null"])[:200]
        rows.append({
            "family": name, "files": len(f["files"]), "shapes": sorted(f["shapes"]),
            "screened_max": f["screened"] or None,
            "best": round(f["best"], 5) if f["best"] is not None else None,
            "null_median_of_medians": round(null[len(null) // 2], 5) if null else None,
            "hits": f["hits"],
            "example": f["files"][0],
        })
    out = {"orphans": len(names), "families": len(rows), "hits_anywhere": sum(r["hits"] for r in rows), "rows": rows}
    print("orphans %d in %d families; files with any hit-shaped field: %d"
          % (out["orphans"], out["families"], out["hits_anywhere"]), flush=True)
    print("\n%-34s %5s %14s %10s %10s %5s" % ("family", "files", "screened_max", "best", "null_med", "hits"))
    for r in rows[:30]:
        print("%-34s %5d %14s %10s %10s %5d"
              % (r["family"][:34], r["files"],
                 "-" if r["screened_max"] is None else "%.3g" % r["screened_max"],
                 "-" if r["best"] is None else "%.4f" % r["best"],
                 "-" if r["null_median_of_medians"] is None else "%.4f" % r["null_median_of_medians"],
                 r["hits"]), flush=True)
    with io.open(os.path.join(HERE, "lane_879_orphan_recovery.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_879_orphan_recovery.json")


if __name__ == "__main__":
    main()
