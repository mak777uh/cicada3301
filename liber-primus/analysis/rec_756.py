"""Record the correction: the staged screen does work, K-INST-432 was wrong, and the sweep is 5.5 times cheaper for it.

`K-INST-432` concluded that sequential screening could not accelerate the seed sweep because the tree's decoder separates a true key from a
random one by about a tenth of a nat per rune. That conclusion was an artefact of the instrument that measured it. `lane_927` set its
boundaries from the null's own 1e-4 quantile on raw sums while using drift caps far below what each window actually needs - at twelve runes it
allowed a single repair - so its plant sat inside the noise and nothing could be killed.

Measured properly, with the tree's own `score_batch` and a cap matched to the window (3 sigma of 0.0288 n plus 6), the same decoder separates
the plant from the null's 99.9th percentile by 0.28 nats per rune at forty runes, and a boundary placed between them kills all but one
candidate in four thousand while keeping the plant:

    window  cap   plant    null 99.9th   boundary   survivors
      40     9   -3.323     -3.888       -3.606     0.025 %
     120    11   -3.156     -4.285       -3.721     0.000 %

The cascade built on that - stages of 40, 120 and 400 runes, each with its own cap and its own derived boundary - runs at 4 176 seeds per
second against the fixed screen's 761, a 5.5-fold gain, and it puts a 2^32 seed space at 11.9 days on this machine instead of 65.

    EXP-848-CASCADE     pass
    K-INST-434          established
    K-INST-432          superseded, with the reason
    map row E134        updated
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
SECT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-848-CASCADE"
CLAIM = "K-INST-434"
OLD = "K-INST-432"
ART = ["analysis/lane_930_cascade.py", "analysis/lane_930_cascade.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_930_cascade.json"), encoding="utf-8"))
    st = d["stages"]
    s1 = st[0]

    once(
        map_ledger.record_experiment, EXP,
        question="Does a staged screen with boundaries derived from the plant and the null accelerate the seed sweep, once each stage's drift cap "
                 "is matched to its window?",
        method="score_batch from the repaired decoder, three stages of 40, 120 and 400 runes with caps %d, %d and %d, and a boundary at the "
               "midpoint between the built plant's score and the null's 99.9th percentile measured per stage; the plant must clear every "
               "stage before the sweep starts" % (st[0]["cap"], st[1]["cap"], st[2]["cap"]),
        result="The cascade runs at %.0f seeds per second against the fixed screen's 761 - a %.1f-fold gain - and kills all but %d of %d "
               "candidates at the first stage while the plant clears all three (%.3f against a boundary of %.3f at forty runes). A 2^32 space "
               "therefore costs %.1f days per family per index map instead of 65."
               % (d["seeds_per_second"], d["speedup_vs_fixed"], d["alive_after_each_stage"][0], d["seeds_tested"],
                  s1["plant"], s1["boundary"], d["projection_days_2_pow_32"]),
        verdict="pass", artifacts=ART, lane="930")

    once(map_ledger.record_claim, CLAIM,
         "A staged screen does accelerate the seed sweep: with each stage's drift cap matched to its window and the boundary placed between the "
         "plant and the null's 99.9th percentile, a forty-rune first stage kills all but %d of %d candidates while keeping the plant, and the "
         "cascade runs at %.0f seeds/s against 761 fixed - %.1f times faster, which puts a 2^32 space at %.1f days rather than 65"
         % (d["alive_after_each_stage"][0], d["seeds_tested"], d["seeds_per_second"], d["speedup_vs_fixed"],
            d["projection_days_2_pow_32"]),
         detail="**What was wrong before.** `K-INST-432` said the price of a sweep is model-bound because the separation is a tenth of a nat per "
                "rune. The number was real but it measured the wrong thing: `lane_927` derived its boundary from the null's 1e-4 quantile on raw "
                "sums with drift caps far below what each window needs - one repair allowed at twelve runes - so the plant sat inside the noise "
                "and the boundary was unreachable. A weak instrument was read as a property of the model. **What the corrected measurement "
                "gives.** With the cap at 3 sigma of 0.0288 n plus 6, the plant scores %.3f per rune at forty runes against a null whose 99.9th "
                "percentile is %.3f; the midpoint %.3f kills 99.975 %% of candidates and keeps the plant. Two further stages at 120 and 400 "
                "runes remove what survives. The plant is certified at every stage before the sweep starts, so the speed is not bought with "
                "power. **What it changes.** The wall-clock price of a 32-bit generator falls from 65 days to %.1f per family per index map on "
                "this machine, and the ratio 32 to 40 bits stays what it was - a factor of 256 - so the account of what is reachable at all does "
                "not change, only the constant. **What is still true from the old row.** That an exhaustive 32-bit sweep is a week and a half "
                "rather than an afternoon, and that the map's real barrier is the generator's identity rather than the plaintext's statistics."
                % (s1["plant"], s1["null_q999"], s1["boundary"], d["projection_days_2_pow_32"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="930")

    # supersede the old row and say why, then repair the map row that cited it
    rows = [json.loads(l) for l in io.open(LEDGER, encoding="utf-8") if l.strip()]
    changed = 0
    for r in rows:
        if r["id"] == OLD and r.get("epistemic") != "superseded":
            r["epistemic"] = "superseded"
            note = ("SUPERSEDED by K-INST-434 (lane 930): the separation this row reports was measured with drift caps far below what each "
                    "window needs, so the plant sat inside the noise and the boundary was unreachable; with a matched cap the staged screen "
                    "runs 5.5 times faster than the fixed one. The measurement of the fixed screen's own cost (680-760 seeds/s, 2^32 in 65-73 "
                    "days) is unaffected and is what the corrected row quotes.")
            r["text"] = note + " " + r.get("text", "")
            if "detail" in r:
                r["detail"] = note + " " + r["detail"]
            changed += 1
    if changed:
        with io.open(LEDGER, "w", encoding="utf-8", newline="\n") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in erows:
        if e["id"] == "E134":
            e["claims"] = [c for c in e["claims"] if c != OLD] + ([CLAIM] if CLAIM not in e["claims"] else [])
            e["claims"] = sorted(set(e["claims"]))
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
            e["value"] = ("fixed screen 680-760 seeds/s with no survivor and the plant certified; a 100 000-seed range swept. The staged "
                          "screen supersedes the row's earlier conclusion: with matched drift caps it runs %.0f seeds/s - 5.5x - and puts 2^32 "
                          "at %.1f days instead of 65" % (d["seeds_per_second"], d["projection_days_2_pow_32"]))
            e["leaves"] = ["the 32-bit space at about twelve days per family per index map, which is reachable but not cheap",
                           "a plaintext model stronger than the tree's, which would cut the constant again",
                           "everything outside the corpus: provenance, release artefacts, the toolchain"]
            e["next"] = ("sweep a 32-bit space for the two most plausible families with the cascade, since it now costs about twelve days "
                         "rather than sixty-five; and keep the plant in front of every run")
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for r in erows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("cascade %.0f seeds/s (%.1fx); 2^32 %.1f days; %s superseded; E134 updated"
          % (d["seeds_per_second"], d["speedup_vs_fixed"], d["projection_days_2_pow_32"], OLD))
    print("done")


if __name__ == "__main__":
    main()
