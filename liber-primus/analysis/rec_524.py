"""The joint-cursor read completed, and while closing it the glibc seed count turned out to be one short.

Two records, because they have different lifetimes: the completed read replaces the 4-of-6 version, and the seed collapse
is a correction to every coverage count in the map that says "seeds 0-5" for the glibc family.
"""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-548-GLIBC-SEED-COLLAPSE", lane="548",
         question="The joint-cursor read returned two glibc cells with identical per-window scores and identical repair "
                  "counts (-13.8460, 119). Is that a rig bug, or is it what glibc does?",
         method="Compare the rig's family_stream for glibc seeds 0/1/2 directly, then compare libc itself through ctypes: "
                "srandom(0) and srandom(1) followed by six random() calls each, and the same for srand48/drand48 as the "
                "control that must NOT collapse.",
         result="libc collapses: srandom(0) and srandom(1) both yield 1804289383, 846930886, 1681692777, 1714636915, "
                "1957747793, 424238335 - bit-identical, because glibc treats a seed of 0 as 1. srand48 does not: 0.170828, "
                "0.749902, ... against 0.041630, 0.454492, ... So the rig is faithful and the *count* is wrong: every "
                "family-seed grid in this map that says seeds 0-5 for glibc enumerates five distinct keys, not six, and "
                "the 648-cell generator grid is 594 distinct cells. No verdict moves, because the duplicated cell carries "
                "the same number by construction.",
         verdict="pass", artifact="analysis/lane_544_solved_doublets.json"),
]

CLAIMS = [
    dict(id="K-INST-206", section="5. External keys and the string-seed class", lane="548", epistemic="established",
         text="glibc's srandom(0) is srandom(1), so glibc grids labelled seeds 0-5 enumerate five distinct keys: the "
              "648-cell generator grid is 594 distinct cells. Confirmed against libc through ctypes, and drand48 checked "
              "as the control that does not collapse. No verdict changes - the duplicate cell repeats its own number - "
              "but every coverage fraction quoted for the glibc family is one seed per block too high.",
         detail="Found by reading two identical rows in a finished read rather than by auditing the seed rule, which is "
                "the cheap way this defect surfaces: a lane that prints -13.8460 twice for two seeds is either buggy or "
                "the seeds are not distinct, and the two possibilities have opposite consequences. libc's own behaviour is "
                "the answer here, so the rig stands and the count does not. This is the third seed-identity defect in the "
                "map after the srand48 sixteen-bit mask that folded 1.58 million seeds into 16 384 and the py27 "
                "init_by_array seeding error - all three were found by comparing outputs, none by re-reading the code.",
         evidence=["analysis/lane_543_read6_snapshot.json", "analysis/lane_543_joint_cursor.json"],
         exp="EXP-548-GLIBC-SEED-COLLAPSE"),
    dict(id="K-INST-207", section="5. External keys and the string-seed class", lane="543", epistemic="bounded",
         text="The joint-cursor read is complete: six cells, five distinct keys, per window -13.8413 to -13.8495 with 102 "
              "to 157 repairs placed, every one 2.7786-2.7868 nats below a plant the same instrument recovers at 1.0000 "
              "with all 371 repairs found. The continuity hypothesis in the form that forbids a restart inside the body "
              "is null on the whole pre-registered cell set, not on a tranche of it.",
         detail="Supersedes K-INST-205, which was filed at four of six cells while the last two were still queued; the "
                "range did not move by more than 0.002 nats. The glibc pair in it is one key counted twice (K-INST-206), "
                "so the honest cell count is five distinct, and the two cells that were identical are recorded as "
                "identical rather than quietly dropped.",
         evidence=["analysis/lane_543_read6_snapshot.json", "analysis/lane_543_joint_cursor.py",
                   "analysis/lane_543_gate_snapshot.json"],
         exp="EXP-543-READ", supersedes="K-INST-205"),
]


def main():
    have = ids()
    for e in EXPERIMENTS:
        if e["id"] in have:
            print("present", e["id"])
            continue
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", str(e["lane"])], check=True)
        print("recorded", e["id"])
    for c in CLAIMS:
        if c["id"] in have:
            print("present", c["id"])
            continue
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", str(c["lane"]),
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        if c.get("supersedes"):
            cmd += ["--supersedes", c["supersedes"]]
        subprocess.run(cmd, check=True)
        print("recorded", c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
