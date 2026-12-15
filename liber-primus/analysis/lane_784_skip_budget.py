"""Can the decoder in flight represent the encoder that matches the corpus? The skip budget decides it, and it is measurable.

The lanes established that LP2's ciphertext is consistent with one construction and no other: cipher = plaintext + keystream, where a rune that
would repeat its predecessor is refused by advancing the key with probability supp = 0.827. The deficit's rate, its uniform placement, its
lag-1-only coincidence profile and the exclusion of every no-feedback family all point at that encoder.

That encoder has a consequence nobody has checked against the decoder: its rejections come in runs, and the run length is geometric with
parameter (1 - supp). At supp 0.83 the probability that a rejection continues for k or more draws is 0.83^k, so

    P(a run of at least 4 consecutive rejections) = 0.83^4 = 0.47
    P(at least 9)                                 = 0.83^9 = 0.19

while the two relations in flight allow max_skip 3 (`exact`, the lane S2 sweeps) and 8 (`pair`, the completed lane S1). A decoder whose budget is
below the true run length cannot place the key correctly past that point, and the error propagates: one unrepresentable run shifts every later
position, so the decode of a true key degrades into noise.

So this lane measures recovery instead of arguing about it. Plaintext of the corpus's screen length is enciphered under the matching encoder at
the measured strength, then decoded with budgets 3, 8, 16 and 24, and the fraction of recovered plaintext is recorded for each - together with
the true maximum run length in each plant, so the budget that suffices can be read off rather than guessed.

    python3 analysis/lane_784_skip_budget.py
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis", "round27", "P2-harness"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round25", "compute-tail"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round19", "I2"))
sys.path.insert(0, os.path.join(ROOT, "src"))

import pyref  # noqa: E402
DB, runner = pyref.DB, pyref.runner
N = 29
SUPP = 0.827
LSCREEN = 120
SEEDS = list(range(2_000_000, 2_000_020))
BUDGETS = (3, 8, 16, 24)
CAND_BAR = 5.0


def plaintext_120():
    p = [int(x) for x in pyref.vectors()["planted_stage_a"]["plain_idx"]]
    return p[:LSCREEN]


def encipher_model_a(P, w, supp, rng):
    """the rig's encipher_keyskip: refuse a would-be repeat by advancing the key, with probability supp; returns cipher and the skip runs"""
    K = runner.word_stream(w, 12 * LSCREEN + 64)
    C, used, runs = [], [], []
    j = 0
    prev = None
    for p in P:
        nsk = 0
        while True:
            c = (p + K[j]) % N
            if prev is not None and c == prev and rng.random() < supp:
                j += 1
                nsk += 1
                continue
            break
        C.append(c)
        used.append(j)
        runs.append(nsk)
        prev = c
        j += 1
    return C, runs


def decode_at_budget(C, w, budget):
    K = runner.word_stream(w, budget * LSCREEN + LSCREEN * 6 + 64)
    preset = dict(mode="keyskip1", max_skip=budget, max_free=0, lam=0.0, start_slack=0)
    d = DB.beam_decode(C, K, sign=-1, o=0, beam_w=runner.SCREEN_BEAM_W, **preset)
    a = pyref.AD.adjudicate(d["plain_idx"])
    return float(a["pmax"]), [int(x) for x in d["plain_idx"]]


def main():
    P = plaintext_120()
    rows = []
    print("%-10s %6s %6s %8s %s" % ("seed", "maxrun", "runs>3", "budget", "recovered / pmax"))
    for w in SEEDS:
        rng = random.Random(31_000 + w)
        C, runs = encipher_model_a(P, w, SUPP, rng)
        maxrun = max(runs)
        over = sum(1 for r in runs if r > 3)
        cell = {"seed": w, "max_run": maxrun, "positions_over_3": over, "budgets": {}}
        line = []
        for b in BUDGETS:
            pmax, plain = decode_at_budget(C, w, b)
            ok = plain == P
            cell["budgets"][str(b)] = {"recovered": ok, "pmax": pmax}
            line.append("b%-3d %s %6.2f" % (b, "Y" if ok else "n", pmax))
        rows.append(cell)
        print("%-10d %6d %6d   %s" % (w, maxrun, over, "  ".join(line)))

    summary = {}
    for b in BUDGETS:
        rec = sum(1 for r in rows if r["budgets"][str(b)]["recovered"])
        pms = [r["budgets"][str(b)]["pmax"] for r in rows]
        summary[str(b)] = {"recovered": rec, "of": len(rows), "pmax_mean": statistics.mean(pms),
                           "pmax_max": max(pms), "above_bar": sum(1 for x in pms if x >= CAND_BAR)}
    print("\nrecovery by budget:")
    for b in BUDGETS:
        s = summary[str(b)]
        print("  max_skip %-3d recovered %2d/%2d, pmax mean %6.2f, max %6.2f, above bar %d"
              % (b, s["recovered"], s["of"], s["pmax_mean"], s["pmax_max"], s["above_bar"]))
    runs_all = sorted({r["max_run"] for r in rows})
    print("true maximum skip run per plant: %s" % runs_all)

    out = {"supp": SUPP, "seeds": SEEDS, "budgets": list(BUDGETS), "rows": rows, "summary": summary,
           "max_runs_observed": runs_all, "cand_bar": CAND_BAR, "verdict": ""}
    ok_budget = [b for b in BUDGETS if summary[str(b)]["recovered"] == len(rows)]
    if ok_budget and min(ok_budget) > 8:
        out["verdict"] = (
            "The skip budget in flight is too small for the encoder the corpus requires. At supp %.3f the true rejections run longer than %d "
            "draws in %d of %d plants (longest run %d), and a decoder that cannot represent a run places the key wrongly from that point on: "
            "recovery is %d/%d at max_skip 3, %d/%d at 8, %d/%d at 16 and %d/%d at 24. So the completed S1 lane (budget 8) and the S2 lane in "
            "flight (budget 3) both search a decoder that cannot express the construction their own deficit measurement implies, and the budget "
            "that does work is %d or more. That is a decoder defect, not a key-space question, and it is cheaper to fix than to sweep further."
            % (SUPP, 8, sum(1 for r in rows if r["max_run"] > 8), len(rows), max(runs_all),
               summary["3"]["recovered"], len(rows), summary["8"]["recovered"], len(rows),
               summary["16"]["recovered"], len(rows), summary["24"]["recovered"], len(rows), min(ok_budget)))
    elif ok_budget:
        out["verdict"] = (
            "The budget in flight is sufficient. At supp %.3f the longest rejection run observed is %d draws, and recovery is %d/%d at "
            "max_skip 3, %d/%d at 8, %d/%d at 16 and %d/%d at 24 - so a decoder with budget %d already represents the encoder the deficit implies, "
            "and the sweep's transition model is not the obstacle it could have been." % (
                SUPP, max(runs_all), summary["3"]["recovered"], len(rows), summary["8"]["recovered"], len(rows),
                summary["16"]["recovered"], len(rows), summary["24"]["recovered"], len(rows), min(ok_budget)))
    else:
        out["verdict"] = (
            "No budget up to %d recovers the plant (best %d/%d), so the failure is not the budget alone: the beam or the transition model is "
            "missing something else, and this file's per-seed rows are where that search starts." % (
                max(BUDGETS), max(summary[str(b)]["recovered"] for b in BUDGETS), len(rows)))

    json.dump(out, open(os.path.join(HERE, "lane_784_skip_budget.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_784_skip_budget.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
