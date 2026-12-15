"""Record the clock-space probe: the plan asked whether this lane is a measurement or a purchase, and the answer is a purchase.

The probe was written into the plan row before anyone ran it: count how many keys the current screen decides per CPU-second, multiply by the size
of the space, and if the product exceeds a day on this host the lane is a compute purchase. It does, by a factor of seventy.

Two independent reasons come out of the same measurement, and they point the same way:

  * the arithmetic. 445 653 seconds in the authenticated window times three families is 1 336 959 keys; each key must be read against 60
    unsolved pages, and a (key, page) decision through the two-draw repair plus the adjacency certificate costs 0.078 s. That is 4.69 s per key and
    1 742 hours for the space.
  * the instrument. EXP-614 measured the drift decoders recovering 2% and 4% of a plant while scoring at or above real English. A null from this
    space would therefore be unreadable - not "we searched and found nothing", but "we searched with an instrument that could not have seen it".
    That is why P1-DECODER is the precondition for this lane rather than a rival to it.
"""
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")

EXPS = [
    dict(id="EXP-709-CLOCK-PROBE", lane="790",
         question="Is the clock-space lane a measurement or a compute purchase on this host, and what does one key-page decision cost?",
         method="Timed the same pipeline lane 313 used - dp_two_draws for the repair, phrase_score for the adjacency certificate - on real unsolved "
                "pages and on keys drawn at evenly spaced seconds of the authenticated window, for all three families. Multiplied the measured "
                "mean by the space: 445 653 seconds (first to last authenticated timestamp) x 3 families x 60 unsolved pages per key.",
         result="A purchase, by a factor of seventy. Mean cost is 0.0782 s per (key, page) - 0.0759 mt, 0.0778 sha256, 0.0809 drand48 - so 4.69 s "
                "per key and 1 742 hours for the 1 336 959-key space. Under a day would have made it a measurement. Timed while the round-27 sweep "
                "held twelve of sixteen threads, so the cost is if anything pessimistic, which does not close a 70x gap.",
         verdict="negative", artifact="analysis/lane_790_clock_probe.json"),
]

CLAIMS = [
    dict(id="K-INST-352", section=SEC, lane="790", epistemic="established",
         text="The clock space is 1 336 959 keys (445 653 authenticated seconds x 3 families) and the current screen decides one key-page pair in "
              "0.0782 s, so a full sweep of it costs 1 742 hours on this host - 4.69 s per key against 60 unsolved pages. Combined with the "
              "decoders' measured 2-4% plant recovery (EXP-614), the lane is a compute purchase whose null would be unreadable, not a measurement.",
         detail="Why established. Both halves are measured: the window from the eight authenticated timestamps, the cost by timing the exact "
                "pipeline lane 313 ran, on real pages, across all three families, with the spread reported per family. Nothing here depends on a "
                "model of the screen. What it settles: the plan row's own probe rule - over a day means price it before starting - returns "
                "'purchase', so P4-CLOCK leaves the queue until either the instrument changes or a cheaper sound screen exists. What it does not "
                "settle: whether a C kernel or a GPU port would bring it into range. At the measured cost the port would need 70x to reach a day, "
                "and the decoder-power objection would still stand, so the honest order is instrument first. related: EXP-709, P4-CLOCK, "
                "P1-DECODER, K-COR-60, K-OPEN-18.",
         evidence=["analysis/lane_790_clock_probe.py", "analysis/lane_790_clock_probe.json"],
         exp="EXP-709-CLOCK-PROBE"),
]


def main():
    for e in EXPS:
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % c["id"])

    subprocess.run(["python3", os.path.join(HERE, "probe.py"), "--id", "P4-CLOCK", "--outcome", "needed",
                    "--note", "priced: 1 336 959 keys at 4.69 s each = 1 742 h; the probe rule says purchase, not measurement, and the "
                              "decoders recover 2-4% of a plant so the null would be unreadable"], check=True)

    rows = []
    with open(PLAN, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r["id"] == "P4-CLOCK":
                r["hours"] = None
                r["hours_basis"] = ("blocked on instrument: probe measured 1 336 959 keys at 0.0782 s per key-page = 1 742 h on this host "
                                    "(analysis/lane_790_clock_probe.json), and EXP-614's 2-4% plant recovery means a null here would be "
                                    "unreadable. Unblocks when P1-DECODER lands or a sound cheap screen exists")
                r["probe_status"] = "done"
                print("P4-CLOCK: 5.0 h -> blocked on instrument (measured 1742 h)")
            rows.append(r)
    tmp = PLAN + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    os.replace(tmp, PLAN)

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_plan.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/detach_live_evidence.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
