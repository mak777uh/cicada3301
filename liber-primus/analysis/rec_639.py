"""A crib against a stepping wheel: sharp as a verifier, useless as a finder, and that retires P12's premise.

The probe asked whether phase consistency would reopen the clock space at a cheap price, by identifying the stepping with a crib. It does not:
with no key in hand, 79 per cent of the step patterns survive at crib length 12. What it does do is reject a wrong key at zero observed false
positive rate (0 of 177 147 patterns for each of 20 random keys), which is an adjudicator rather than a search. Both halves are recorded, and
the plan row that promised the search is retired rather than left to be rediscovered.
"""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
PLAN = "analysis/plan-by-impact.jsonl"

EXP = dict(id="EXP-719-CRIB-POWER", lane="799",
           question="Does a crib identify the stepping of a repair-driven wheel, and can it therefore reopen the clock space at a cheaper "
                    "price?",
           method="Planted English plaintext, period-24 stepping key, soft filter at s = 0.807. Enumerated every non-decreasing cumulative step "
                  "pattern over a crib at a known position, with increments capped at 2 per position, for crib lengths 4 to 12; counted the "
                  "patterns consistent with the ciphertext and the crib (a) with the key unknown, (b) for the true key, (c) for 20 random keys.",
           result="With the key unknown, 140 337 of 177 147 patterns survive at length 12 (79.2 per cent), so one crib does not identify the "
                  "stepping. With a candidate key in hand, a random key admits 0 of 177 147 patterns on every one of 20 draws, so the test "
                  "rejects a wrong key with no observed false positive. The instrument is a verifier, not a finder, and P12's premise - that "
                  "phase consistency reopens the clock space cheaply - is retired.",
           verdict="pass", artifact="analysis/lane_799_crib_power.py")

CLAIM = dict(id="K-INST-364", section=SEC, lane="799", epistemic="established",
             text="Crib consistency under an unknown stepping is a sharp verifier of a candidate key and a poor identifier of the stepping "
                  "itself: on a period-24 plant with the soft filter at s = 0.807, a random key admits 0 of 177 147 admissible step patterns "
                  "(20 of 20 draws), while with the key unknown 140 337 of those patterns (79.2 per cent) survive a 12-rune crib. Any proposed "
                  "decode can therefore be tested for whether it fits the ciphertext under some monotone stepping at essentially zero "
                  "false-positive rate and without a language model.",
             detail="Why established. Plant with a known answer, exhaustive enumeration of the step patterns within a stated cap, and a null of "
                    "20 random keys - the count 0 is an observation of the null, not an analytic claim, and the cap is stated so a reader can "
                    "disagree with it. What it settles: the instrument's two halves, and the reason the clock space stays priced as before "
                    "(K-INST-360's reformulation does not become cheap). What it does not settle: whether a *combination* of cribs sharing phases "
                    "recovers the stepping - each crib multiplies the surviving set rather than narrowing it unless phases coincide, and that "
                    "coincidence rate has not been measured. related: EXP-719, K-INST-360 (reformulation, unchanged in price), K-INST-359, "
                    "EXP-717.",
             evidence=["analysis/lane_799_crib_power.py", "analysis/lane_799_crib_power.json", "docs/ELEPHANT.md"],
             exp="EXP-719-CRIB-POWER")


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                              "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                              "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])

    subprocess.run(["python3", "analysis/probe.py", "--id", "P12-STEPPING", "--outcome", "retired",
                    "--note", "a crib does not identify the stepping (79 per cent of patterns survive with the key unknown) and does not "
                              "reduce the key search, so it does not reopen the clock space; the same test is kept as an adjudicator "
                              "(K-INST-364) instead"], check=False)
    rows = [json.loads(l) for l in open(PLAN, encoding="utf-8") if l.strip()]
    for r in rows:
        if r["id"] == "P12-STEPPING":
            r["probe_status"] = "done"
            r["probe_outcome"] = "retired"
    with open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/three_lanes.py",
                 "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
