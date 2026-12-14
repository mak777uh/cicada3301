"""Round 27: re-score seed 35563892 under the exact relation, which the project left as an open doctrine item.

The round-27 run directory holds two artifacts that disagree. `HIT-CANDIDATE.json` says lane S2 flagged one seed, 35563892, at
pmax 7.6707232992600876 against the S2 claim bar 7.6341931878728095; `STATUS.json` says `n_claim_bar_hits: 0` while its own
aggregate best is that same 7.6707. PARKED-SWEEPS recorded the condition for closing it - "re-screen seed 35563892 under the exact
relation and compare against the stored pmax" - and nobody ran it.

This runs it, with the reference pipeline the oracle used (`pyref`, which imports round 25's runner verbatim), and reports:

  1. the stage-A pmax under the relation the *C screen* used for this lane;
  2. the same decode restricted to the exact relation (skip budget 3 rather than 8), which is what S2 scores;
  3. the plain decode with no skips at all, to test the explanation that the optimum does not need a skip.

If (2) reproduces 7.6707 to the last printed digit, the flag is genuine and the original adjudication carries over unchanged,
because the decode - not just the number - is the same object. If it does not, the flag is an artifact of the lane transition and
the audit's reading is wrong.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P2 = os.path.join(ROOT, "analysis", "round27", "P2-harness")
sys.path.insert(0, P2)
sys.path.insert(0, os.path.join(ROOT, "analysis", "round25", "compute-tail"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "campaign18_skip"))

import pyref                                       # noqa: E402
from pyref import runner, AD, DB                   # noqa: E402

SEED = 35563892
STORED = 7.6707232992600876                        # run/top_S2.json row 1 and run/HIT-CANDIDATE.json
S2_BAR = 7.6341931878728095


def decode_pmax(max_skip):
    C = list(runner.C_SCREEN)[:runner.L_SCREEN]
    K = runner.word_stream(SEED, runner.L_SCREEN * 6 + 64)
    kw = dict(DB.PRESETS[runner.PRESET])
    kw["max_skip"] = max_skip
    d = DB.beam_decode(C, K, sign=-1, o=0, beam_w=runner.SCREEN_BEAM_W, **kw)
    a = AD.adjudicate(d["plain_idx"], translit=d.get("translit"))
    return {"max_skip": max_skip, "pmax": float(a["pmax"]), "beam_score": float(d["score"]),
            "n_skips": d.get("n_skips"), "preg_name": AD.panel().registers[a["preg"]],
            "z": [round(float(v), 3) for v in a["z"]],
            "head": AD.idx_to_trans(d["plain_idx"])[:90]}


def main():
    print("preset %r, screen beam %d, L_SCREEN %d" % (runner.PRESET, runner.SCREEN_BEAM_W, runner.L_SCREEN))
    base = decode_pmax(DB.PRESETS[runner.PRESET].get("max_skip", 8))
    print("reference preset: max_skip %s pmax %.16f (stored %.16f, delta %.2e)"
          % (base["max_skip"], base["pmax"], STORED, abs(base["pmax"] - STORED)))
    rows = [base]
    for ms in (3, 0):
        r = decode_pmax(ms)
        rows.append(r)
        print("max_skip %d: pmax %.16f  delta_vs_stored %.2e  skips %s  firing register %s"
              % (ms, r["pmax"], abs(r["pmax"] - STORED), r["n_skips"], r["preg_name"]))
        print("   head: %s" % r["head"])
    exact = rows[1]
    out = {"seed": SEED, "stored_pmax": STORED, "s2_claim_bar": S2_BAR, "rows": rows,
           "exact_relation_reproduces_flag": abs(exact["pmax"] - STORED) < 1e-12,
           "exact_pmax_above_s2_bar": exact["pmax"] >= S2_BAR,
           "skip_free_identical": abs(rows[2]["pmax"] - STORED) < 1e-12}
    print("\nexact relation reproduces the flag: %s" % out["exact_relation_reproduces_flag"])
    print("no-skip decode is the same object: %s" % out["skip_free_identical"])
    json.dump(out, open(os.path.join(HERE, "lane_742_round27_rescore.json"), "w"), indent=1)
    print("wrote lane_742_round27_rescore.json")


if __name__ == "__main__":
    main()
