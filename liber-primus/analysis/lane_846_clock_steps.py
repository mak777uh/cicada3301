"""P4-CLOCK under the chain reading: the same 1 336 959 keys, decided exactly, in seconds instead of 3.25 hours.

The plan priced the clock window at 3.25 h serial / 0.27 h on twelve threads because a *symbol* keystream has to be decoded: the repair state
drifts by up to 520 cells and the screen's recovery on plants is 2-4 per cent, so every negative carries a power question.  Under the chain
reading the keystream is the step stream, which is observable, so no decode is needed: the comparison is exact, the power is 1 by
construction, and the cost is generating the first few values of each candidate keystream.

Two stream conventions, both named in the plan row, are tested rather than assumed:

  * **book** - the generator's output runs continuously from the first rune of the canonical corpus;
  * **page** - each page restarts the generator's output at its first rune, so all 55 page heads must be prefixes of the same stream.

Three families (MT19937 output mod 29, SHA-256 in counter mode over the second, drand48) x three mappings (v mod 29, 1 + v mod 28, -v mod 29)
x four stream offsets, against the first six steps.  Under the null the expected number of six-step matches is 445 653 / 29^6 = 0.0007 per
combination, so a survivor is either the answer or a bug: the plants decide which.

  python3 analysis/lane_846_clock_steps.py
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_clock_families as cf  # noqa: E402
from corpus_canonical import load  # noqa: E402

N = 29
STAMP_LO, STAMP_HI = 1356827461, 1357273113
FAMILIES = ("mt", "sha256", "drand48")
M = 6
DRAWS = M + 4


def mappings(v):
    v = np.asarray(v, dtype=np.int64)
    return {"mod29": v % N, "1+mod28": 1 + v % (N - 1), "-mod29": (-v) % N}


def main():
    runes, pg = load()
    steps = np.diff(np.asarray(runes, dtype=np.int64)) % N
    page_heads = np.asarray([[((p[i + 1] - p[i]) % N) for i in range(M)] for p in pg if len(p) > M + 1], dtype=np.int64)
    seeds = np.arange(STAMP_LO, STAMP_HI + 1, dtype=np.int64)
    print("window %d..%d = %d seconds, %d families, prefix %d steps, %d pages with a head" %
          (STAMP_LO, STAMP_HI, len(seeds), len(FAMILIES), M, len(page_heads)))
    print("corpus head: %s" % steps[:M].tolist())

    out = {"window": [STAMP_LO, STAMP_HI], "seeds": int(len(seeds)), "families": list(FAMILIES), "prefix": M,
           "expected_false_survivors_per_combination": len(seeds) / N ** M,
           "expected_page_matches_per_seed": len(page_heads) / N ** M,
           "corpus_head": steps[:M].tolist(), "book": [], "page": [], "plants": []}

    rng = np.random.default_rng(5)
    plant_seed = int(rng.integers(STAMP_LO, STAMP_LO + 200))

    for fam in FAMILIES:
        draws = cf.FAMILIES[fam](seeds, DRAWS)
        vals = mappings(draws)
        print("  %s: %d x %d draws" % (fam, draws.shape[0], draws.shape[1]), flush=True)

        # book convention
        for conv, v in vals.items():
            for off in range(4):
                hit = np.all(v[:, off:off + M] == steps[:M][None, :], axis=1)
                idx = np.flatnonzero(hit)
                out["book"].append({"family": fam, "conv": conv, "offset": off, "survivors": int(len(idx)),
                                    "seeds": idx[:5].tolist()})

        # page convention: how many of the 55 page heads this seed's stream produces at offset 0
        for conv, v in vals.items():
            seg = v[:, 0:M]
            counts = np.zeros(seg.shape[0], dtype=np.int16)
            for head in page_heads:
                counts += np.all(seg == head[None, :], axis=1).astype(np.int16)
            idx = np.flatnonzero(counts >= 2)
            out["page"].append({"family": fam, "conv": conv, "seeds_with_2plus_pages": int(len(idx)),
                                "max_pages_hit": int(counts.max()), "seeds": idx[:5].tolist()})

        # the plant for this family: the sweep must read a planted key under the book convention
        pd = cf.FAMILIES[fam](np.asarray([plant_seed]), DRAWS)
        pv = mappings(pd)["mod29"][0]
        planted_head = pv[0:M]
        hit = np.all(vals["mod29"][:, 0:M] == planted_head[None, :], axis=1)
        out["plants"].append({"family": fam, "seed": plant_seed, "head": planted_head.tolist(),
                              "flagged": int(hit.sum()), "flagged_seed_ok": bool(hit[plant_seed - STAMP_LO])})
        print("    plant seed %d: flagged %d seed(s), own seed flagged: %s"
              % (plant_seed, int(hit.sum()), bool(hit[plant_seed - STAMP_LO])))

    alive = [r for r in out["book"] if r["survivors"]]
    page_hits = [r for r in out["page"] if r["seeds_with_2plus_pages"]]
    print("\nbook convention: %d combinations, %d with a survivor" % (len(out["book"]), len(alive)))
    for r in alive:
        print("  %s %s offset %d -> %d %s" % (r["family"], r["conv"], r["offset"], r["survivors"], r["seeds"]))
    print("page convention: %d combinations, %d with two or more pages matching" % (len(out["page"]), len(page_hits)))
    for r in page_hits:
        print("  %s %s -> %d seeds, max pages hit %d" % (r["family"], r["conv"], r["seeds_with_2plus_pages"], r["max_pages_hit"]))

    with io.open(os.path.join(HERE, "lane_846_clock_steps.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote lane_846_clock_steps.json")


if __name__ == "__main__":
    main()
