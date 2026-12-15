"""K-INST-386: the clock space is three minutes of cap-3 screen, not a purchase - and the model, not the compute, is what is left.

`K-INST-385` established the cap and priced it single-key: 0.0198 s per wrong key, 7.35 hours serial for 1 336 959 keys. That
price is honest for one key at a time and misleading for a sweep, because the sweep's cost is not the cost of a key read to
the last rune - it is the cost of 1 024 keys dying early, amortised into one array step per position.

Lane 835 builds that shape and gates it three ways: a plain dictionary recurrence written with no rolls and no batching, the
single-key decoder of lane 834, and the batched screen must agree to the last bit at caps 0 to 3, and on the whole 12 956-rune
stream the batched score must be finite exactly for the keys the single decoder reads to the end. They do. One correction came
out of the gate and is worth keeping: the residue axis is cyclic - the drift is the key offset and the key repeats, so a fire
from residue L-1 lands on residue 0 through the ordinary transition - and an implementation that pads the axis instead of
rolling it forbids that wrap and loses the true key its path at corpus length. The padding version failed this gate on the
true key and the roll version passes.

The price that follows: 0.150 s per 1 024-key batch on the corpus stream, 0.000147 s per key, so 1 336 959 keys are 0.0545 h
serial - 3.3 minutes - and 0.0045 h on twelve threads. The worst case is bounded and stated: a key read to the last rune costs
2.54 s, so a space in which every key survived would be 942 hours; no sweep pays that, and the batch figure is itself an upper
bound because each batch stops when its last key dies.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SRC = os.path.join(HERE, "lane_835_batch_cap3.json")
STAT = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EID = "EXP-763-BATCH-CAP3"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    pr, gt = d["price"], d["gate_cap_equality"]
    gates = ", ".join("%s: %.1e" % (k, v["segment_brute_vs_batched_max_abs_difference"] or 0.0) for k, v in gt.items())
    b = pr["seconds_per_batch_corpus_stream"]
    per_key = pr["seconds_per_key_corpus_stream"]
    hours = pr["clock_space_serial_hours_on_corpus_stream"]
    hours12 = pr["clock_space_hours_on_12_threads"]

    result = (
        "Gate: the batched cap-3 screen equals a plain dictionary recurrence on an 80-rune segment at caps 1 to 3 (%s; cap 0 "
        "both have no finite path) and equals the single-key decoder's whole-stream verdict for all eight keys at every cap; "
        "the padding variant that forbade the cyclic wrap failed exactly this check on the true key. Price at K = 1 024 on "
        "the corpus stream: %.3f s per batch, so %.6f s per key, 1 336 959 keys = %.4f h serial (%.4f h on twelve threads). "
        "Worst case, one key read to the last rune: %.2f s, so a space in which every key survived would be %.1f h."
        % (gates, b, per_key, hours, hours12, pr["seconds_one_key_read_whole"],
           pr["clock_space_serial_hours_if_every_key_read_whole"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "What does the cap-3 screen cost per key when it is batched over keys, and does the "
                                            "batched shape reproduce the single-key decoder exactly?",
                              "--method", "analysis/lane_835_batch_cap3.py: the drift DP carried as a (K, L) array with the "
                                          "residue axis rolled rather than padded, k-fire legality as a conjunction over the k "
                                          "rejected draws; gated against two independent implementations - a plain dictionary "
                                          "recurrence with no rolls and no batching, and lane_834's single-key decoder - at caps 0 "
                                          "to 3 on an 80-rune segment, and against the same decoder's whole-stream survival "
                                          "verdict on 12 956 runes; then timed at K = 1 024 on the corpus stream, on a plant "
                                          "stream, and for one key read whole.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_835_batch_cap3.py",
                              "--artifact", "analysis/lane_835_batch_cap3.json", "--lane", "835"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The 1 336 959-key clock space is three minutes of the corrected screen, not a purchase: batched over 1 024 keys at "
        "cap 3 the screen costs %.3f s per batch on the corpus stream, so %.6f s per key and %.4f hours serial (%.4f hours on "
        "twelve threads), against the 7.35 hours the single-key price implied. The batched shape reproduces a plain dictionary "
        "recurrence and the single-key decoder to the last bit at caps 0 to 3, and its whole-stream verdict matches on every "
        "key. What the gate taught: the residue axis is cyclic, so an implementation that pads it instead of rolling forbids a "
        "fire from residue 39 to 0 and loses the true key its path." % (b, per_key, hours, hours12))

    detail = (
        "Why this is the row `P4-CLOCK` needed. Its blocker was never the size of the space, it was that a null read with a "
        "blind or unfaithful instrument says nothing; `K-INST-366` gave the readability and `K-INST-385` gave the cap, and this "
        "gives the price, which is 3.3 minutes serial rather than 9.3 hours. What the number rests on: a wrong key dies within "
        "tens of runes under the hard letter mask - the mask is the screen's own formulation, and the batch price is an upper "
        "bound because each batch stops at its last survivor, so the figure cannot be too low through that route. What it does "
        "not settle, and this is the honest state of the row: which stream the clock keys are applied to. The probe's "
        "convention is one corpus-length stream per key, which is what is priced here; a sweep that applies each key to each "
        "unread page separately, or that uses the families' own 900-symbol keystreams with the drift modulo 900 rather than 40, "
        "is a different and larger job - 22 times the state width at 900, which is still under a day but is not this "
        "measurement. So the queue's remaining work on the clock hypothesis is a modelling decision and a family wiring, not "
        "compute. related: K-INST-366, K-INST-367, K-INST-385, EXP-762, EXP-729.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-386", "--section", STAT, "--lane", "835",
                              "--epistemic", "bounded", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "analysis/lane_835_batch_cap3.py",
                              "--evidence", "analysis/lane_835_batch_cap3.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-386")

    # the plan: the screen is now priced at three minutes, so the row's hours are the wiring rather than the compute
    rows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    found = False
    for r in rows:
        if r["id"] != "P4-CLOCK":
            continue
        found = True
        r["hours"] = 0.1
        r["hours_basis"] = (
            "measured 2026-12-16: the cap-3 screen is %.3f s per 1 024-key batch, so the whole 1 336 959-key space is %.4f h "
            "serial and %.4f h on twelve threads (EXP-763, K-INST-386) - 3.3 minutes of compute, and the 0.1 h is the family "
            "wiring and the modelling decision that the screen cannot make. Worst case if every key were read whole: %.0f h, "
            "which no sweep pays. Was blocked on an unreadable null and an unpriced screen; both closed (K-INST-366, "
            "K-INST-385)."
            % (b, hours, hours12, pr["clock_space_serial_hours_if_every_key_read_whole"]))
        r["optimization"] = [
            "batch 1 024 keys per solver step: the batch axis is the only axis that matters, and the residue axis is 40 wide",
            "roll the residue axis, never pad it: the drift is cyclic mod the period, and padding loses the true key's path",
            "cap the fires at three per position, which corpus-length plants require (K-INST-385)",
            "stop a batch when its last key dies, so the price is what a sweep pays rather than what a survivor pays",
            "checkpoint per family so the lane can be stopped and resumed",
        ]
        r["evidence"] = sorted(set(r["evidence"] + ["analysis/lane_835_batch_cap3.json"]))
    if not found:
        raise SystemExit("P4-CLOCK not in the plan file")
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    row = {
        "id": "E55", "date": "2026-12-16", "lane": "835", "claims": ["K-INST-386"], "experiments": [EID],
        "statistic": "the cost of the cap-3 screen batched over keys, gated against two independent implementations",
        "value": "%.3f s per 1 024-key batch on the corpus stream = %.6f s per key; 1 336 959 keys = %.4f h serial, %.4f h on "
                 "twelve threads; one key read whole 2.54 s, and a space of such keys 942 h; agreement with the dictionary "
                 "recurrence and with lane 834 at caps 0-3 on 80 runes, and on the whole stream by survival verdict"
                 % (b, per_key, hours, hours12),
        "null": "two independent implementations of the same recurrence, one of them written without rolls, padding or "
                "batching, plus the single-key decoder's survival verdict on all eight keys at every cap",
        "argument": "instrument",
        "excludes": [
            "the reading that the clock space is a compute purchase: at cap 3 and batched it is 3.3 minutes serial",
            "padding the residue axis as an equivalent implementation: it forbids the cyclic fire from residue 39 to 0 and "
            "loses the true key's path"],
        "leaves": [
            "the clock hypothesis itself, unread, now for a modelling reason rather than a price: which stream the keys are "
            "applied to, and whether the state is the drift modulo 40 or modulo the families' 900-symbol length"],
        "bears_on": ["P4-CLOCK", "P13-KEYSEARCH", "K-INST-367"],
        "next": "settle the stream convention - one corpus-length stream per key against one page per key - and wire the three "
                "families; the compute is 3.3 minutes",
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
