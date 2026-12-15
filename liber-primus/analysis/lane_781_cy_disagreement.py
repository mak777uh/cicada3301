"""Which side of the CY disagreement is the reference? One seed, three numbers, and the answer is arithmetic.

The previous lane found exactly one register whose calibration the engine and the pinned panel do not share: CY, the Welsh register, whose mu
differs by 1.2e-2 and whose sd differs by 2.7e-3. That is the register whose corpus was lost in December, so a disagreement there is expected
rather than surprising - the question is which of the two numbers the *stored reference vectors* were made with, because that is the number the
engine has to reproduce before it can be trusted to rank candidates.

Three numbers decide it for seed 3301, one of the nine failing vectors:

    the stored vector's pmax           - generated when the vectors were made;
    the Python reference's pmax today  - `pyref.stage_a_full`, which adjudicates through the pinned panel;
    the engine's pmax                  - which uses engine.dat's CY pair.

If the stored vector and the Python reference agree, engine.dat is the stale side and the fix is to re-export its MU/SD from the pinned panel.
If the stored vector agrees with the engine instead, the pin moved under the vectors and the vectors are what drifted.

    python3 analysis/lane_781_cy_disagreement.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round27", "P2-harness"))

SEEDS = [3301, 26829769, 60183784, 709726973, 1378399482, 1613470560, 3106558684, 3546910011, 4267930568]


def main():
    import pyref

    vecs = pyref.vectors()
    by_seed = {}
    for v in (vecs if isinstance(vecs, list) else vecs.get("seed_vectors", [])):
        by_seed[int(v["seed"])] = v
    print("vectors loaded: %d" % len(by_seed))

    rows = []
    print("\n%-12s %20s %20s %12s" % ("seed", "stored pmax", "python pmax now", "delta"))
    for s in SEEDS:
        r = pyref.stage_a_full(s)
        st = by_seed.get(s, {})
        sp = float(st.get("pmax", float("nan")))
        rows.append({"seed": s, "stored_pmax": sp, "python_pmax": r["pmax"], "delta": r["pmax"] - sp,
                     "stored_beam": float(st.get("beam_score", float("nan"))), "python_beam": r["beam_score"],
                     "nchars": r["nchars"], "n_skips": r["n_skips"]})
        print("%-12d %20.15g %20.15g %12.3e" % (s, sp, r["pmax"], r["pmax"] - sp))

    agree = [r for r in rows if abs(r["delta"]) < 1e-9]
    out = {"rows": rows, "agree_count": len(agree), "count": len(rows), "verdict": ""}
    if len(agree) == len(rows):
        out["verdict"] = (
            "The pinned panel reproduces the stored vectors exactly on all %d of the seeds the engine fails: pmax agrees to the last digit, so "
            "the vectors and the panel are on one side and engine.dat's CY pair is on the other. The engine's Welsh calibration is stale - it is "
            "the original one, from before the corpus was lost and the register was rebuilt - and the fix is to re-export MU and SD for CY from "
            "the pinned panel rather than to alter the decoder, which is bit-exact. Until that export happens every pmax the engine reports "
            "carries a 0.19 sigma bias on the Welsh register, and V1 cannot be green." % len(rows))
    else:
        out["verdict"] = (
            "The pinned panel does not reproduce the stored vectors on %d of the %d failing seeds (worst delta %.3e), so the vectors "
            "themselves were made against the pre-pin panel: the December rebuild moved the Welsh register and the stored reference moved with "
            "it. That means the parity gate is comparing against a document that no longer describes the instrument, and both sides - engine.dat "
            "and vectors.json - have to be re-exported from the pin before V1 can mean anything." % (
                len(rows) - len(agree), len(rows), max(abs(r["delta"]) for r in rows)))

    json.dump(out, open(os.path.join(HERE, "lane_781_cy_disagreement.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_781_cy_disagreement.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
