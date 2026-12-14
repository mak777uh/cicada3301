"""Why the trie decoder had no power: skipping a rune was cheaper than reading one.

EXP-616 measured the failure - true key tenth of thirty-one on its own plant - but not the cause.  The cause is a price.  At
-9.0 a rune, giving up on a rune costs less than recognising a word (a three-rune word at log p = -11 is -3.7 per rune), so
the cheapest policy under *any* key is to skip a third of the runes and never mind the message: both the true key and thirty
random ones settle at -3.3 per rune, which is exactly what "no separation" looks like.  Real English covers 98 % of its runes,
so the true path has almost nothing to skip; the penalty has to be steep enough that skipping is a last resort.  This lane
sweeps the gap penalty and asks a single question at each value: does the true key rank first against random keys on a plant
whose plaintext is known?
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("PYTHONHASHSEED", "0")
import lane_701_trie_words as L  # noqa: E402


def rank_test(gap, C, K, mod, n_random=30, seed=9, width=30):
    L.UNKNOWN = gap
    tv = L.decode(C, K, mod, width=width)[0]
    rng = np.random.default_rng(seed)
    scores = [L.decode(C, [int(x) for x in rng.integers(0, mod, size=len(K))], mod, width=width)[0]
              for _ in range(n_random)]
    scores.sort(reverse=True)
    return tv, scores


def main():
    C, truth, K, mod = L.plants(8)["V-DELETE"]
    out = {}
    for gap in (-9.0, -14.0, -20.0, -26.0):
        tv, sc = rank_test(gap, C, K, mod)
        rank = sum(1 for s in sc if s > tv) + 1
        margin = tv - sc[0]
        print("gap %6.1f: true %.4f | best random %.4f | median %.4f | rank %2d/31 | margin %+.4f"
              % (gap, tv, sc[0], sc[len(sc) // 2], rank, margin), flush=True)
        out["%.0f" % gap] = {"true": tv, "best_random": sc[0], "median": sc[len(sc) // 2], "rank": rank,
                             "margin": margin}
    json.dump(out, open(os.path.join(HERE, "lane_703_gap_calibration.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
