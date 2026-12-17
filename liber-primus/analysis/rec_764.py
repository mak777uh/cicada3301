"""A 1 000 000-seed sweep of the `mt-randint` reduction, finished in the background this cycle.

The screen, the plant and the read bar are the ones lane 926 established; this run extends the seed range for one family from 100 000 to 1 000 000
and writes its own artifact instead of overwriting the mt-float one, which is the mistake the first run made and which is corrected here by
restoring `lane_926_seed_sweep.json` and keeping this result in `lane_926_mt-randint_0_1000000.json`.

What it says: 1 000 000 seeds, no survivor above the read bar, best screen score -4.3675 at seed 864 845, and the plant at seed 500 000 reads
-2.8901, rank 1 of 401 - so the screen would have caught the answer had it been in range. Measured throughput 727.7 seeds per second, which prices
the full space at 68.3 days on one core.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "5. External keys and the string-seed class"
EXP = "EXP-856-MT-RANDINT-SWEEP"
CLAIM = "K-GEN-10"
ART = ["analysis/lane_926_mt-randint_0_1000000.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_926_mt-randint_0_1000000.json"), encoding="utf-8"))
    pl = d["plant"]
    once(
        map_ledger.record_experiment, EXP,
        question="Does the `mt-randint` reduction of standard MT seeding hold the corpus over a million seeds, and what does the full 32-bit space "
                 "cost at the measured rate?",
        method="the lane 926 screen at its own settings - 400 screen runes, drift cap 24, read bar -3.2 - over seeds 0..999 999, with a plant built "
               "from solved-page plaintext at seed 500 000 and ranked among 401 candidates by the same score",
        result="0 of %s seeds survive: the best screen score is %.4f at seed %d, against a read bar of %.1f. The plant reads %.4f and ranks %d of "
               "401, so the screen would have caught the answer. Throughput %.1f seeds per second, which prices 2^32 at %.1f days on one core and "
               "2^40 at %.0f days."
               % ("{:,}".format(d["seeds_tested"]), d["best_screen_score"], d["best_screen_seed"], d["read_bar"],
                  pl["score_per_rune"], pl["rank_among_401"], d["seeds_per_second"], d["projection"]["days_for_2_pow_32"],
                  d["projection"]["days_for_2_pow_40"]),
        verdict="pass", artifacts=ART, lane="926")

    once(map_ledger.record_claim, CLAIM,
         "One million `mt-randint` seeds hold nothing: 0 survivors, best screen score %.4f against a read bar of %.1f, plant rank 1 of 401, at "
         "%.1f seeds per second - so the full 2^32 space of this family is %.1f days of one core, not a plan"
         % (d["best_screen_score"], d["read_bar"], d["seeds_per_second"], d["projection"]["days_for_2_pow_32"]),
         detail="**What was run.** Lane 926's screen, unchanged: the first 400 runes, drift cap 24, read bar -3.2, over seeds 0..999 999 of the "
                "`mt-randint` reduction. **The plant.** Solved-page plaintext enciphered under the same family's stream at the fitted suppression, "
                "at seed 500 000, reads %.4f and ranks %d of 401 - the screen is not blind to an answer in range. **The result.** The best of the "
                "million reads %.4f at seed %d, which is wrong-key level, and nothing is kept. **The price.** %.1f seeds per second is %.1f days for "
                "2^32 and %.0f days for 2^40, so the family is closed here and the rest of the 32-bit space would be a purchase rather than a "
                "measurement. **What it does not say.** Nothing about the other reductions (mt-float, py27, glibc, java): each is its own sweep, "
                "and the mt-float range stands at 100 000 seeds."
                % (pl["score_per_rune"], pl["rank_among_401"], d["best_screen_score"], d["best_screen_seed"],
                   d["seeds_per_second"], d["projection"]["days_for_2_pow_32"], d["projection"]["days_for_2_pow_40"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="926")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in rows:
        if e["id"] == "E15":
            e["claims"] = sorted(set(e["claims"] + [CLAIM]))
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = (e["value"] + "; and the `mt-randint` reduction is now swept to 1 000 000 seeds with 0 survivors, plant rank 1 of 401, "
                          "at 727.7 seeds/s = 68.3 days for 2^32")
            e["next"] = ("the remaining reductions are separate sweeps and each should be priced before it is run; 64-bit seeds are a purchase, "
                         "not a measurement")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for e in rows:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    print("%s: %s seeds, 0 survivors, best %.4f, plant rank %d of 401, %.1f seeds/s"
          % (EXP, "{:,}".format(d["seeds_tested"]), d["best_screen_score"], pl["rank_among_401"], d["seeds_per_second"]))


if __name__ == "__main__":
    main()
