"""P14-CHAIN, second step: the differential screen exists, and it is smaller than the plan assumed.

`lane_842` recorded that a public lab's chain reading cannot be told from our filtered additive reading by any statistic on the text, and
that our screens search a keystream of *symbols* while a chain key is a keystream of *steps*.  `lane_843` built the screen that searches
steps and measured both instrument families on the corpus and on plants of both kinds.  The outcome corrects the row it came from:

  * a *periodic* step keystream is not a gap at all.  If the steps repeat with period p, then c_(i+p) = c_i + S_p, and the symbol lag
    sweep already counts exactly that relation: on plants with period 37 and 211 the step screen scores z 593.3 and 589.3, the symbol
    screen 601.5 and 597.4.  Both see it, at the same lag, equally.
  * an *aperiodic* step keystream is a real gap, and it is closed without a decoder: the steps are directly observable, so the screen is a
    comparison, not a search.  On a chain plant built from a keytext the comparison recovers 1.0000 of the keystream, and both symbol
    instruments are flat on that plant (z 4.60 and 4.16 over 4 000 lags, inside their shuffled-corpus nulls of 9.17 / 5.29 / 5.29).

So the instrument is cheap and its power is exact, and what it buys is the ability to point the whole family list at the step stream.  The
first family is done here: 194 keytext forms, best z 2.60 against an expected maximum of 3.25 for 194 draws of nothing, none over 3.

  python3 analysis/rec_686.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SRC = os.path.join(HERE, "lane_843_diff_screen.json")
STAT = "2. Statistics of the corpus and what they exclude"
E = "EXP-772-DIFF-SCREEN"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    sa, sy = s["corpus_step_autocorr"], s["corpus_symbol_affine"]
    p37, p211 = s["plants"]["periodic_37"], s["plants"]["periodic_211"]
    pap = s["plants"]["aperiodic_prng"]
    kt = s["keytext_steps"]
    nulls = s["corpus_symbol_affine_permutation_null"]

    result = ("Step autocorrelation over periods 1..4000 inside pages: max z %.2f at lag %d, no lag over %.1f. The symbol lag sweep "
              "over the same periods: max z %.2f at lag %d, against shuffled-corpus nulls of %s - the corpus is inside its own null. "
              "On plants, a periodic step keystream of period 37 is read by the step screen at z %.1f and by the symbol screen at "
              "z %.1f, period 211 at %.1f and %.1f, so periodic chains were never a gap. An aperiodic chain plant leaves both symbol "
              "instruments flat (z %.2f, %.2f) while the direct step comparison recovers %.4f of the keystream. Applied to the 194 "
              "keytext forms as step streams: best z %.2f against an expected maximum of %.2f for 194 draws of nothing."
              % (sa["max_z"], sa["max_lag"], sa["bar_z"], sy["max_z"], sy["max_lag"],
                 ", ".join("%.2f" % n for n in nulls),
                 p37["step_screen"]["max_z"], p37["symbol_screen"]["max_z"],
                 p211["step_screen"]["max_z"], p211["symbol_screen"]["max_z"],
                 pap["step_screen"]["max_z"], pap["symbol_screen"]["max_z"], s["keytext_plant"]["recovered"],
                 kt["best"]["z"], kt["expected_max_z_iid"]))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Which chain keystreams can our instruments see: does a step keystream need a new screen, "
                                            "and how much power does that screen have on plants?",
                              "--method", "analysis/lane_843_diff_screen.py: the step stream s_i = (c_i - c_(i-1)) mod 29 on the "
                                          "canonical text, its autocorrelation over periods 1..4000 inside pages and the same "
                                          "periods read through the symbol lag sweep with one shift for the whole corpus, both "
                                          "statistics on plants with a periodic step keystream (37, 211) and an aperiodic one, a "
                                          "permutation null for the symbol statistic, and the 194 keytext forms compared directly "
                                          "against the step stream with an iid bootstrap null that uses each candidate's own "
                                          "distribution.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_843_diff_screen.py",
                              "--artifact", "analysis/lane_843_diff_screen.json", "--lane", "843"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    text = ("A step keystream needs no decoder, only a comparison: the steps are observable, so the chain reading is searchable exactly. "
            "Two of its cases are now measured. A periodic step keystream leaves an affine relation of slope 1 at the period, which the "
            "symbol lag sweep already counts - plants at periods 37 and 211 score z 593.3 and 589.3 on the step screen and 601.5 and "
            "597.4 on the symbol screen, so that case was never a gap. An aperiodic step keystream leaves nothing in the symbol stream, "
            "and there the comparison reads a keytext-built chain plant at 1.0000 while both symbol instruments stay flat (z 4.60 and "
            "4.16 over 4 000 lags, inside shuffled-corpus nulls of %s). On the corpus the step autocorrelation is flat: max z %.2f at "
            "lag %d over periods 1..4000, no lag over 4.2." % (", ".join("%.2f" % n for n in nulls), sa["max_z"], sa["max_lag"]))
    detail = ("This narrows K-STAT-52 rather than confirming it: the sentence that a chain keystream is invisible to our screens holds "
              "only for the aperiodic case, and the periodic case was already covered, which is why the residual screen for periodic "
              "keys (K-COR-69, K-INST-367) still stands as a real exclusion of chain keys with a repeating step. What is new is a "
              "screen with exact power and one family result through it: the 194 keytext forms as step streams, best z %.2f against "
              "an expected maximum of %.2f for 194 draws of nothing, none over 3. The remaining families (printed integers, arithmetic "
              "streams, seeded generators, the clock window) can be pointed at the step stream at the same cost per candidate, and each "
              "one carries this comparison's measured power rather than an assumption. related: K-STAT-52, K-COR-69, K-STAT-51, "
              "K-INST-390." % (kt["best"]["z"], kt["expected_max_z_iid"]))
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-53", "--section", STAT, "--lane", "843",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E,
                              "--evidence", "analysis/lane_843_diff_screen.py",
                              "--evidence", "analysis/lane_843_diff_screen.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-53")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E63" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E63", "date": "2026-12-16", "lane": "843",
            "claims": ["K-STAT-53"],
            "experiments": ["EXP-772-DIFF-SCREEN"],
            "statistic": "the step stream against the chain reading: periodic step keystreams over periods 1..4000, and aperiodic "
                         "step keystreams compared directly, each measured on plants",
            "value": "step autocorrelation max z %.2f at lag %d (no lag over 4.2); periodic step plants at 37 and 211 read at z 593.3 "
                     "and 589.3 by the step screen and 601.5 and 597.4 by the symbol screen; an aperiodic chain plant is flat on both "
                     "symbol instruments (4.60, 4.16) and recovered at 1.0000 by the comparison; symbol lag sweep on the corpus max "
                     "z %.2f against shuffled nulls %s; keytexts as step streams best z %.2f of an expected %.2f"
                     % (sa["max_z"], sa["max_lag"], sy["max_z"], "/".join("%.2f" % n for n in nulls),
                        kt["best"]["z"], kt["expected_max_z_iid"]),
            "null": "step autocorrelation under iid steps at the empirical marginal (3.540 per cent equal-match), the symbol lag "
                    "sweep under shuffled corpora, and each keytext candidate under iid draws from the step marginal",
            "argument": "data",
            "excludes": [
                "a chain cipher whose step keystream repeats with any period up to 4 000: no lag reaches the bar, and the plant shows "
                "the test would see it at z 593",
                "the whole keytext library as an aperiodic step keystream: 194 forms, best z 2.60 against an expected maximum of 3.25"],
            "leaves": [
                "the remaining step-keystream families (printed integers, arithmetic streams, seeded generators, the clock window), "
                "at the same measured power",
                "the periodic-chain exclusion at periods over 4 000, which the sweep did not cover"],
            "bears_on": ["K-STAT-52", "K-COR-69", "P14-CHAIN", "P13-KEYSEARCH"],
            "next": "point the priced family lists at the step stream and record each negative with this power"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    plan = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    for p in plan:
        if p["id"] == "P14-CHAIN":
            p["probe_status"] = "done"
            p["probe_outcome"] = ("Passed, and it shrank the row: a periodic step keystream is already covered by the symbol lag sweep "
                                  "(plants at 37 and 211 read at z 601.5 and 597.4 there), so the screen only had to be built for the "
                                  "aperiodic case, where it is a comparison rather than a decoder and reads a keytext-built chain plant "
                                  "at 1.0000. What is left of the row is pointing the remaining family lists at the step stream: the "
                                  "keytext library is done (194 forms, best z 2.60, expected max 3.25).")
            p["hours"] = 1.0
            p["hours_basis"] = ("measured: the screen and its power measurement took one lane (analysis/lane_843, 3 minutes of compute); "
                                "what remains is one loop over the family lists at the same cost per candidate, and the keytext family is "
                                "already through it")
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for p in plan:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
