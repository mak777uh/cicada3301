"""Lane 825 - the derived keytext forms, re-run at the fire cap each form needs.

Lane 823 showed every keytext in the library has a run of three or more equal letters, so a screen that allows two
fires at a position cannot represent the true path of any of them; lane 824 re-ran the 86 straight readings at their
own run cap and rejected all of them with a median death at rune 17. This lane does the same for the 2 838 derived
forms lane 817 enumerated (straight, reversed, every non-zero shift, page reset, a 1-based alphabet, a reversed
alphabet) - the cap is computed on the materialised keystream of each form, because a rotation can join a head run to
a tail run and page-relative indexing can break one.

    python3 analysis/lane_825_variants_cap.py [--limit 100]
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_817_keytext_variants as L17   # noqa: E402
import lane_823_keyrun_audit as L23       # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "lane_825_variants_cap.json"))
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    text = L17.letters(L17.KJV, 40000)
    logp, logu = L17.trigram_model(text[20000:])
    corpus, page_base = L17.load_corpus_with_pages()
    flat = list(range(len(corpus)))

    files = sorted(L17.glob.glob(os.path.join(L17.KEYDIR, "**", "*.txt"), recursive=True))
    pool = [(os.path.relpath(f, L17.ROOT), L17.letters(f)) for f in files]
    pool = [(name, ks) for name, ks in pool if len(ks) >= L17.LEN]

    def candidates():
        for name, ks in pool:
            yield name, "straight", ks, flat
            yield name, "reversed", list(reversed(ks)), flat
            for shift in range(1, L17.N):
                yield name, "shift%d" % shift, ks[shift:] + ks[:shift], flat
            yield name, "page_reset", ks, page_base
            yield name, "a1z26", [v + 1 for v in ks], flat
            yield name, "rev_alphabet", [25 - v for v in ks], flat

    t0 = time.perf_counter()
    tried = 0
    survivors = []
    caps = {}
    deaths = []
    for name, tag, ks, base in candidates():
        cap = max(1, L23.max_run(ks))
        caps[cap] = caps.get(cap, 0) + 1
        sc, fires, died = L17.screen(corpus, ks, logp, logu, base=base, maxfire=cap)
        tried += 1
        if np.isfinite(sc):
            survivors.append({"file": name, "variant": tag, "cap": cap, "score": round(sc, 1), "fires": fires})
        else:
            deaths.append(died)
        del ks
        if a.limit and tried >= a.limit:
            break
    dt = time.perf_counter() - t0
    deaths.sort()
    out = {"corpus_runes": len(corpus), "tried": tried, "survivors": survivors[:20],
           "survivor_count": len(survivors), "caps": dict(sorted(caps.items())),
           "median_death_at": deaths[len(deaths) // 2] if deaths else None,
           "seconds": round(dt, 2), "per_candidate_ms": round(1000 * dt / max(tried, 1), 2),
           "verdict": {}}
    out["verdict"] = {
        "statement": (
            ("All %d derived forms are rejected when the screen is allowed the fires their own longest run permits "
             "(caps %s), median death at rune %s, %.1f ms per candidate, %.0f s in total - so the derived keytext "
             "class does not depend on the two-fire cap either." %
             (tried, dict(sorted(caps.items())), out["median_death_at"], out["per_candidate_ms"], dt))
            if not survivors else
            ("%d of %d derived forms survive at their own cap; the best is %s." %
             (len(survivors), tried, survivors[0]))),
        "what_it_settles": ("Whether the derived-form negative of K-INST-372 survives an instrument that can represent "
                            "each candidate, since lane 823 showed the cap-2 screen could not read any of these texts in "
                            "principle."),
        "caveat": ("The cap is the longest equal run of each materialised keystream, which is exact for the construction; "
                   "forms that are not in lane 817's enumeration remain uncovered, as they were before."),
    }
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(out["verdict"]["statement"])
    print("caps", out["caps"], "survivors", out["survivor_count"])
    print("wrote", a.out)


if __name__ == "__main__":
    main()
