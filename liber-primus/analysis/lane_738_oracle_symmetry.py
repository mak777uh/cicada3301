"""What the oracle's null was missing: measure the selection effect instead of asserting it.

F3 of the 2026-12 external audit: `judge_keystream` takes the best of four draws per page (rigid and beam, sign -1 and +1) while
`null_band` scored one (beam, sign -1), so a candidate had four chances against a null with one. Both now use the same four
variants; this lane measures what that costs, because a fix whose size nobody measured is a fix nobody can weigh.

For the first unsolved page, n shuffles are scored twice: with the old single variant, and with the matched four. Reported: the
mean and the maximum of each, and the shift in the bar the null implies.
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "campaign18_skip"))
import lib_numchannel as nc  # noqa: E402
import skipdecode as sk  # noqa: E402

VARIANT = (("rigid", sk.rigid_decode), ("beam", sk.beam_decode))
NW = 120


def score_one(seg, K, mech, sign):
    kw = {} if mech == "rigid" else {"beam_w": 400, "max_skip": 3}
    try:
        return sk.rigid_decode(seg, K, sign=sign, o=0, **kw)["score"] if mech == "rigid" \
            else sk.beam_decode(seg, K, sign=sign, o=0, **kw)["score"]
    except TypeError:
        return (sk.rigid_decode if mech == "rigid" else sk.beam_decode)(seg, K, sign=sign, **kw)["score"]


def main():
    seg = nc.unsolved()[:NW]
    K = [(7 * i + 3) % 29 for i in range(4096)]          # a wrong key: the null is measured under the null
    single, matched = [], []
    for k in range(60):
        r = random.Random(3301 + k)
        s = list(seg)
        r.shuffle(s)
        single.append(score_one(s, K, "beam", -1))
        matched.append(max(score_one(s, K, mech, sign) for mech, _ in VARIANT for sign in (-1, 1)))
    out = {"page": 0, "shuffles": 60, "window": NW,
           "single_variant": {"mean": statistics.mean(single), "max": max(single)},
           "matched_variants": {"mean": statistics.mean(matched), "max": max(matched)},
           "mean_shift": statistics.mean(matched) - statistics.mean(single),
           "max_shift": max(matched) - max(single)}
    print("single  variant null: mean %+.3f  max %+.3f" % (out["single_variant"]["mean"], out["single_variant"]["max"]))
    print("matched variants null: mean %+.3f  max %+.3f" % (out["matched_variants"]["mean"], out["matched_variants"]["max"]))
    print("shift: mean %+.3f  max %+.3f  (the candidate's advantage the old null gave away)"
          % (out["mean_shift"], out["max_shift"]))
    json.dump(out, open(os.path.join(HERE, "lane_738_oracle_symmetry.json"), "w"), indent=1)
    print("\nwrote lane_738_oracle_symmetry.json")


if __name__ == "__main__":
    main()
