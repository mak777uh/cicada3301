"""Lane 824 - the keytext screens, re-run at the fire cap each candidate actually needs.

Lane 823 found that every keytext in the library has a run of three or more equal letters (the shortest run is 3,
the longest 10). That matters because multiplicity k at a position needs k consecutive equal key symbols: a text
with a run of 3 can require three fires at a position, and the keytext screens (lane 816, lane 817) allow two. So
the negatives they produced were measured with an instrument that cannot represent the true path for any text in
the library - the same defect lane 822 found in the clock sweep, one cap stronger.

This lane re-runs the screen at the cap each candidate's own run implies, which is exact: a keystream whose longest
run is r cannot need more than r fires anywhere, so screening at r is neither too tight nor loose.

    python3 analysis/lane_824_keytext_cap.py [--nulls 0]
"""
import argparse
import glob
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_816_keytext_repair as L16   # noqa: E402
import lane_823_keyrun_audit as L23     # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "lane_824_keytext_cap.json"))
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    text = L16.letters(L16.KJV, 40000)
    logp, logu = L16.trigram_model(text[20000:])
    corpus = L16.load_corpus()

    files = sorted(glob.glob(os.path.join(L23.KEYDIR, "**", "*.txt"), recursive=True))
    rows = []
    for path in files:
        ks = L23.letters(path)
        if len(ks) < L16.LEN:
            continue
        cap = max(1, L23.max_run(ks))
        t0 = time.perf_counter()
        sc, fires, dec, died = L16.score_keystream(corpus, ks, logp, logu, maxfire=cap)
        dt = time.perf_counter() - t0
        rows.append({"file": os.path.relpath(path, L23.ROOT), "runes": len(ks), "cap": cap,
                     "score": round(sc, 1) if np.isfinite(sc) else None, "fires": fires,
                     "died_at": died, "seconds": round(dt, 3)})
        if a.limit and len(rows) >= a.limit:
            break

    died_rows = [r for r in rows if r["score"] is None]
    surv = [r for r in rows if r["score"] is not None]
    deaths = sorted(r["died_at"] for r in died_rows)
    total_s = sum(r["seconds"] for r in rows) or 1.0
    caps = {}
    for r in rows:
        caps[r["cap"]] = caps.get(r["cap"], 0) + 1
    best = max(surv, key=lambda r: r["score"]) if surv else None

    print(f"{len(rows)} keytexts screened at their own cap; caps {dict(sorted(caps.items()))}")
    print(f"rejected {len(died_rows)}, survived {len(surv)}; median death at rune "
          f"{deaths[len(deaths)//2] if deaths else None}; {total_s:.1f} s total "
          f"({total_s / len(rows):.3f} s per candidate)")
    if best:
        print("best survivor:", best)

    out = {"corpus_runes": len(corpus), "candidates": len(rows), "caps": dict(sorted(caps.items())),
           "rejected": len(died_rows), "survived": len(surv),
           "median_death_at": deaths[len(deaths) // 2] if deaths else None,
           "seconds_total": round(total_s, 2), "files": rows,
           "verdict": {}}
    out["verdict"] = {
        "statement": (
            ("Every one of the %d keytexts is still rejected when the screen is allowed the fires its own longest run "
             "permits (caps %s): none spells a letter-valued plaintext past the median rune %s, so the negative about "
             "the keytext library is not an artefact of the two-fire cap." %
             (len(rows), dict(sorted(caps.items())), deaths[len(deaths) // 2] if deaths else None))
            if not surv else
            ("%d of %d keytexts survive at their own cap and are decoded and scored; the best is %s at %.1f."
             % (len(surv), len(rows), best["file"], best["score"]))),
        "what_it_settles": ("Whether the keytext negative survives an instrument that can represent the candidate. Lane 823 "
                            "found a run of three or more equal letters in every one of these texts, so the cap-2 screen "
                            "could not read any of them in principle; this run removes that doubt rather than asserting it."),
        "caveat": ("Keys are read as letters a-z mapped to 0..25 in file order; a different mapping, a different offset, a "
                   "page reset or a fold is a different keystream and is covered by lane 817's variants, not here. The cap is "
                   "the longest equal run of each candidate, which is exact for this construction and this corpus length."),
    }
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
