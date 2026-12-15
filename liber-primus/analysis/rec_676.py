"""The plan rows that quoted a one-fire screen now quote the measured cap, and P4-CLOCK becomes priceable.

Two rows in `plan-by-impact.jsonl` rest on the cap-1 screen, and one of them says so out loud: `P13-KEYSEARCH`'s cost basis
reads "the hour goes to lifting the one-fire restriction and wiring the families, not to compute". Lane 834 lifted it and
measured the price (K-INST-385, EXP-762): the cap is 3, not 1, because at corpus length a true period-40 stream contains a
double fire with probability 0.9999 and the cap-1 screen has no path past the first one; the corrected screen costs +14 per
cent on the wrong keys a sweep spends its time on, which is 0.0198 s per candidate and 7.35 hours serial, 0.61 hours on
twelve threads.

That is also what `P4-CLOCK` was blocked on - "EXP-614's 2-4% plant recovery means a null here would be unreadable.
Unblocks when P1-DECODER lands or a sound cheap screen exists". The sound cheap screen exists and is now priced, so the row
stops being blocked and starts being a purchase with a number attached.
"""
import io
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SRC = os.path.join(HERE, "lane_834_fire_multiplicity.json")


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    pr, prof = d["price"], d["fire_profile"]
    cap3, cap1 = pr["cap3"], pr["cap1"]
    rows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    seen = set()
    for r in rows:
        if r["id"] == "P13-KEYSEARCH":
            r["hours_basis"] = (
                "measured 2026-12-16: the screen is %.3f s per candidate key at cap 3 and %.3f s at cap 1 (EXP-762), so the "
                "clock space is %.2f h on twelve threads instead of %.2f - the one-fire restriction this row's hour was "
                "meant to lift is lifted, and it was not cosmetic: at cap 1 the screen has no path past the first double "
                "fire, which occurs %.2f times per corpus-length stream (K-INST-385). The hour now goes to wiring the "
                "families, not to the cap."
                % (cap3["seconds_per_wrong_key"], cap1["seconds_per_wrong_key"],
                   cap3["clock_space_hours_on_12_threads"], cap1["clock_space_hours_on_12_threads"],
                   prof["expected_double_fires_at_corpus_length"]))
            r["optimization"] = [
                "state is the drift modulo the key period - 40 cells per position, and the last symbol is not part of it (OPT-10)",
                "batch 1 024 keys per step, because keys do not interact: 35x on the CPU alone (OPT-11)",
                "cap the fires at three per position, not one: cap 1 loses the true key at corpus length (K-INST-385)",
                "screen with the score only and decode the survivors: a wrong key dies within a handful of runes, so the "
                "sweep pays numpy overhead rather than positions",
                "plant-and-recover every port before pointing it at the corpus, as EXP-728 did",
            ]
            r["evidence"] = sorted(set(r["evidence"] + ["analysis/lane_834_fire_multiplicity.json"]))
            seen.add(r["id"])
        elif r["id"] == "P4-CLOCK":
            r["hours"] = cap3["clock_space_hours_on_12_threads"]
            r["hours_basis"] = (
                "measured 2026-12-16: %.3f s per candidate key at cap 3 on this host, so the 1 336 959-key space is %.2f h "
                "on twelve threads and %.2f h serial (EXP-762). Was blocked on two things and both are now closed - the null "
                "is readable because a DP carrying key drift and the last emitted symbol reads 99.9 per cent of a plant at a "
                "known key (K-INST-366), and the cheap screen is sound at corpus length only at a cap of three fires per "
                "position (K-INST-385), which it now carries. The price is for one corpus-length stream per key, the "
                "convention the probe and P13 both use; a sweep that applies each key to the unread pages separately "
                "multiplies it by the page count, and that price is not measured here."
                % (cap3["seconds_per_wrong_key"], cap3["clock_space_hours_on_12_threads"],
                   cap3["clock_space_serial_hours_wrong_key_cost"]))
            r["weight"] = 3
            r["evidence"] = sorted(set(r["evidence"] + ["analysis/lane_834_fire_multiplicity.json"]))
            seen.add(r["id"])
    missing = {"P13-KEYSEARCH", "P4-CLOCK"} - seen
    if missing:
        raise SystemExit("expected plan rows not found: %s" % ", ".join(sorted(missing)))
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    subprocess.run(["python3", "analysis/build_plan.py"], check=True)
    subprocess.run(["python3", "analysis/three_lanes.py"], check=True)
    print("P13-KEYSEARCH: %.6f s per wrong key at cap 3 (%.6f at cap 1), clock space %.2f h on twelve threads"
          % (cap3["seconds_per_wrong_key"], cap1["seconds_per_wrong_key"],
             cap3["clock_space_hours_on_12_threads"]))
    print("P4-CLOCK: priced at %.2f h on twelve threads, weight 3 (%s)"
          % (cap3["clock_space_hours_on_12_threads"], prof["double_fire_rate"]))


if __name__ == "__main__":
    main()
