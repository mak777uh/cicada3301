"""K-INST-387: the clock space does not inherit the residue screen's price - the drift axis is thirteen times wider.

`K-INST-386` priced 1 336 959 keys at 3.3 minutes and that price belongs to one hypothesis only: a keystream that *repeats*
with a period, so the DP state is the drift modulo the period and 40 cells carry it. The clock families are a different
machine - a timestamp expanded to a few hundred symbols and tiled over the stream, which does not repeat - so the state is
the drift itself, bounded at 520 cells by `lane_816`'s convention, and the sweep is a purchase again, just a much smaller one
than the 1 742 hours the pre-repair screen implied.

Lane 836 carries cap 3 on that axis, batches 256 keystreams per step, and gates the batch against a hand-written dictionary
recurrence and against `lane_816`'s cap-2 decoder where the caps agree - both to the last bit. The measurement: 2.24 s per
256-key batch, 0.00876 s per keystream, so 3.25 hours serial and 0.27 hours on twelve threads, against 0.0545 hours for the
residue screen. The worst case is stated: a keystream that survives to the last rune costs 3.463 s, so a space in which every
key survived would be 1 286 hours; the batch figure is an upper bound for a real sweep because the batch runs until its last
member dies, at position 83 of 12 956.

One thing the gate also recorded: both caps read this plant to the end, because it carries no triple fire. That is not a
retraction of `K-INST-385` - the cap question was settled on multiplicity (4 triples in 518 240 positions, so 0.1 expected at
corpus length, and a double fire that cap 1 cannot represent at all) - but it does say a single plant cannot see the
difference between cap 2 and cap 3, and no row here claims otherwise.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SRC = os.path.join(HERE, "lane_836_drift_cap3.json")
STAT = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EID = "EXP-764-DRIFT-CAP3"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    pr, gt = d["price"], d["gate"]
    serial = pr["clock_space_serial_hours"]
    twelve = pr["clock_space_hours_on_12_threads"]
    per_key = pr["seconds_per_key"]
    batch_s = pr["seconds_per_batch"]
    whole = pr["seconds_one_keystream_read_whole"]

    result = (
        "Gate: the batched cap-3 drift screen equals a hand-written dictionary recurrence on a 200-rune segment (max "
        "|difference| %s, same finite pattern %s) and equals lane_816's cap-2 decoder where the caps agree (%s). Price: %.2f s "
        "per 256-keystream batch on the corpus stream, %.5f s per keystream, so 1 336 959 keystreams are %.2f h serial and %.2f "
        "h on twelve threads; the batch stops at position %d of %d because every member has died. Worst case, one keystream "
        "read to the last rune: %.3f s, so a space of such keystreams would be %.0f h. Both caps read the plant to the end, "
        "because it carries no triple fire."
        % (gt["segment_200_batched_vs_brute_max_abs"], gt["segment_200_same_finite_pattern"],
           gt["segment_200_cap2_batched_vs_lane816_max_abs"], batch_s, per_key, serial, twelve,
           pr["batch_stopped_at_position"], pr["stream_length"], whole,
           pr["clock_space_serial_hours_if_read_whole"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "What does the clock space cost at cap 3 when the keystream does not repeat, so the "
                                            "state is the drift itself rather than the drift modulo a period?",
                              "--method", "analysis/lane_836_drift_cap3.py: the drift-state Viterbi at cap 3 carried as a (K, 521) "
                                          "array, the drift axis padded rather than rolled because it only grows, and the k-fire "
                                          "legality as a conjunction over the k rejected draws; gated against a hand-written "
                                          "dictionary recurrence (independent code) on a 200-rune segment and against lane_816's "
                                          "cap-2 decoder where the caps agree; then timed at K = 256 on the concatenated corpus "
                                          "stream, with the survivor case timed separately as the worst case.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_836_drift_cap3.py",
                              "--artifact", "analysis/lane_836_drift_cap3.json", "--lane", "836"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The clock space does not inherit the residue screen's price. A clock family's keystream does not repeat, so the DP "
        "state is the drift itself - 521 cells in lane 816's convention - rather than the drift modulo a period in 40, and at "
        "cap 3 the batched screen costs 0.00876 s per keystream: 1 336 959 keystreams are 3.25 hours serial and 0.27 hours on "
        "twelve threads, against the 0.0545 hours the residue screen gave and the 1 742 hours the pre-repair screen implied. "
        "The batch price is an upper bound for a real sweep, because a batch runs until its last member dies (position 83 of "
        "12 956), and the worst case - a keystream read to the last rune - is 3.463 s, which is 1 286 hours if every key "
        "survived.")

    detail = (
        "Why the two prices differ by sixty times and both are right. The residue screen's 40-cell state exists because the key "
        "repeats: a fire at residue 39 lands on residue 0 through the ordinary transition, and lane 835's gate showed that an "
        "implementation which forbids that wrap loses the true key entirely. A clock keystream does not repeat, so nothing wraps, "
        "the drift is a fire count and only grows, and the state is 521 wide - which is why the same code shape must pad here and "
        "roll there, and why a row that quotes one price for 'the repair screen' is quoting a hypothesis rather than an "
        "instrument. What this does not settle: the stream the keys are applied to. The price is for the corpus concatenated, "
        "the convention the probe and lane 816 use; a sweep that applies each second to each unread page separately is a "
        "different multiplication, and the families' own symbol counts per second may be shorter than the 13 476 symbols the "
        "concatenation needs, so tiling is part of the model rather than an implementation detail. related: K-INST-352, "
        "K-INST-366, K-INST-367, K-INST-371, K-INST-385, K-INST-386, EXP-763.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-387", "--section", STAT, "--lane", "836",
                              "--epistemic", "bounded", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "analysis/lane_836_drift_cap3.py",
                              "--evidence", "analysis/lane_836_drift_cap3.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-387")

    rows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    found = False
    for r in rows:
        if r["id"] != "P4-CLOCK":
            continue
        found = True
        r["hours"] = round(twelve, 2)
        r["hours_basis"] = (
            "measured 2026-12-16: 0.00876 s per keystream at cap 3 on the drift axis, so 1 336 959 keystreams are %.2f h serial "
            "and %.2f h on twelve threads (EXP-764, K-INST-387). Not the residue screen's minutes: a clock keystream does not "
            "repeat, so the state is the drift (521 cells) rather than the drift mod 40 (EXP-763). Worst case if every keystream "
            "were read whole: %.0f h. Remaining work is the stream convention - per key against per page - not the compute."
            % (serial, twelve, pr["clock_space_serial_hours_if_read_whole"]))
        r["optimization"] = [
            "batch 256 keystreams per step: the batch axis is what removes the Python overhead",
            "pad the drift axis and roll the residue axis - they are different machines, and mixing them up loses the key",
            "cap the fires at three per position: 4 triples in 518 240 plant positions mean 0.1 expected at corpus length",
            "stop a batch when its last keystream dies, which is position 83 of 12 956 and why the sweep is hours not days",
            "generate each family's keystream inside the batch loop rather than materialising 80 million symbols",
            "checkpoint per family so the lane can be stopped and resumed",
        ]
        r["evidence"] = sorted(set(r["evidence"] + ["analysis/lane_836_drift_cap3.json"]))
    if not found:
        raise SystemExit("P4-CLOCK not in the plan file")
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    row = {
        "id": "E56", "date": "2026-12-16", "lane": "836", "claims": ["K-INST-387"], "experiments": [EID],
        "statistic": "the cost of the drift-state cap-3 screen, batched over keystreams that do not repeat",
        "value": "%.2f s per 256-keystream batch (%.5f s each) on the corpus stream; 1 336 959 keystreams = %.2f h serial, %.2f h "
                 "on twelve threads; worst case one keystream read whole %.3f s = %.0f h if every keystream survived; agreement "
                 "with a dictionary recurrence and with lane 816's cap-2 decoder to 0.0"
                 % (batch_s, per_key, serial, twelve, whole, pr["clock_space_serial_hours_if_read_whole"]),
        "null": "two independent implementations of the drift recurrence, one written by hand as a dictionary, plus the "
                "cap-2 decoder this lane replaces; and the residue screen's price, which is the wrong instrument for this "
                "hypothesis and is quoted only to show the difference",
        "argument": "instrument",
        "excludes": [
            "quoting the residue screen's 3.3 minutes for the clock space: a non-repeating keystream needs the drift axis, "
            "which is 521 cells wide and costs 3.25 h serial",
            "the reading that the clock space is still a compute purchase at the pre-repair price: it is 3.25 h serial "
            "against 1 742 h"],
        "leaves": [
            "the clock hypothesis itself, unread, with its remaining question a modelling one: the corpus concatenated per key "
            "as priced here, or one unread page per key"],
        "bears_on": ["P4-CLOCK", "K-INST-367", "K-INST-386"],
        "next": "decide the stream convention and run the three families: 0.27 h on twelve threads, generating each family's "
                "keystream inside the batch loop",
    }
    rows_all = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows_all}:
        rows_all.append(row)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows_all:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
