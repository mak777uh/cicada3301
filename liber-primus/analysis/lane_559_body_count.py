"""Lane 559: verify the body's doublet count, then let the two models predict it from the same floor.

Lane 558 proved a keystream-independent bound: an additive cipher c = p + k shows doublets at rate sum_v q(v) r(-v), a
weighted average of the plaintext's adjacent-difference distribution, so it can never dip below q_min = 1.494 % (21.4M runes
of English, bootstrap CI 1.489-1.499).  The body shows 0.698 %.  No keystream of any kind closes that gap, which means the
three days of additive sweeps could not have succeeded however long they ran.

This lane does the two things that make that a result rather than an assertion.

  verify   recount the body from the corpus itself rather than from a constant in a lane docstring, and recount the six
           solved pages the same way, so the counting convention is proved identical on both sides.

  predict  the repair model makes its own number from the same q.  With the keystream uniform over 29 values the unfiltered
           rate is sum_v q(v)/29 = 1/29 = 3.448 %; a repair that fires on every candidate repeat and keeps a fraction
           rho of them shows rho * 3.448 %.  K-STAT-23 measured rho = 0.196, so the model predicts 0.676 % before seeing
           the body.  The additive model predicts "not below 1.494 %".  Two predictions, one number observed.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.ciphers as lc  # noqa: E402
import lp.gematria as gp  # noqa: E402
import lane_558_floor as l558  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_559_body_count.json")
RHO = 0.196


def doubles(x):
    x = np.asarray(x, dtype=np.int64)
    return int((np.diff(x) % N == 0).sum()), int(len(x) - 1)


def main():
    # the floor, recomputed through lane 558's own pool so both lanes agree by construction
    lib = l558.l553.library()
    tot = np.zeros(N)
    for name, x in lib.items():
        if len(x) >= 200:
            tot += np.bincount(l558.diffs(x), minlength=N)
    q = tot / tot.sum()
    floor = float(q.min())
    unfiltered = 1.0 / N

    # recount the body straight from the corpus the map itself reads
    ds = json.load(open(os.path.join(ROOT, "dataset", "liber_primus.json")))
    body_d = body_n = 0
    per_block = {}
    for entry in ds["pages"]:
        page = int(entry["page"])
        if page == 0 or page in (1, 3, 5, 6, 14):
            continue
        x = np.asarray(gp.runes_to_indices(entry["runes"]), dtype=np.int64)
        if len(x) < 2:
            continue
        d, n = doubles(x)
        body_d += d
        body_n += n
        per_block[str(page)] = dict(doubles=d, pairs=n, rate=round(d / float(n), 5))
    body_rate = body_d / float(body_n)

    # the six solved pages, counted with the same function
    solved = {}
    for page, kw in ((1, "DIVINITY"), (3, "DIVINITY"), (5, "CIRCUMFERENCE"), (6, "CIRCUMFERENCE"),
                     (12, "PARABLE"), (14, "FIRFUMFERENFE")):
        if page not in lib:
            continue
        d, n = doubles(lib[page])
        solved[str(page)] = dict(key=kw, doubles=d, pairs=n, rate=round(d / float(n), 5),
                                 above_floor=bool(d / float(n) >= floor))

    pred_repair = RHO * unfiltered
    obs = body_rate
    # Poisson scale for the observed count against each prediction
    exp_repair = pred_repair * body_n
    exp_additive = floor * body_n
    sd = (exp_repair) ** 0.5

    print("body: %d doubles in %d pairs, rate %.5f" % (body_d, body_n, body_rate))
    print("floor from English: %.5f ; unfiltered additive rate 1/29 = %.5f" % (floor, unfiltered))
    print("additive model predicts >= %.5f (%d doubles) - observed %d" % (floor, round(exp_additive), body_d))
    print("repair model   predicts    %.5f (%d doubles, sd %.1f) - observed %d, z = %+.2f"
          % (pred_repair, round(exp_repair), sd, body_d, (body_d - exp_repair) / sd))
    print("\nsolved pages counted the same way:")
    for p, v in solved.items():
        print("  page %-2s %-13s %3d doubles / %3d pairs = %.3f %%" % (p, v["key"], v["doubles"], v["pairs"], 100 * v["rate"]))
    print("  all six above the floor: %s" % all(v["above_floor"] for v in solved.values()))
    print("\nbody blocks: %d ; lowest rates %s" % (len(per_block), sorted(
        (v["rate"], k) for k, v in per_block.items())[:3]))

    out = dict(floor=round(floor, 6), unfiltered_additive=round(unfiltered, 6),
               body=dict(doubles=body_d, pairs=body_n, rate=round(body_rate, 6), blocks=len(per_block)),
               per_block=per_block, solved=solved,
               additive_prediction=dict(min_rate=round(floor, 6), min_doubles=int(round(exp_additive))),
               repair_prediction=dict(rho=RHO, rate=round(pred_repair, 6), expected_doubles=round(exp_repair, 1),
                                      sd=round(sd, 2), z=round((body_d - exp_repair) / sd, 2)),
               verdict=("the body sits at %.3f x the additive floor, which no keystream can reach, and %.3f x the repair "
                        "model's prediction, which was made from rho alone before this count"
                        % (body_rate / floor, body_rate / pred_repair)))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
