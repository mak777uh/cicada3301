"""Record the re-partition: eight hours to five for half an hour of work, with the lane's integrity checked first.

This is the shape of change the schedule needs more of. The lever was already measured - six threads 77.9-86.6k seeds/s, twelve 101.9k, the box
saturating at twelve - and it was out of reach for a live lane only because the worker count is baked into the checkpoint and the engine refuses
a resume across a different count. That refusal is right. So the fix is not a flag, it is ten lines of arithmetic done once and proved twice.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-703-REBAND", lane="786",
         question="Can a half-finished lane be re-partitioned onto more cores without losing or double-counting a single seed?",
         method="analysis/reband.py cuts every band at its cursor into contiguous pieces, sets each piece's cursor to clamp(c, start, end), and "
                "carries the old band's candidate count and best pmax onto the piece that contains the old cursor. The per-worker histogram "
                "rows are summed into row 0 because they cannot be split by seed. Both invariants - sum(cursor - band_start) and the band "
                "tiling - are checked before writing, and the previous checkpoint is copied aside. Tested on a copy of the live run directory "
                "first, then on the live lane, then resumed and timed.",
         result="Exact, and worth 35%. On a copy: coverage 1 990 174 428 words before and after, candidates 180 003, best pmax 7.670723, bands "
                "tiling with no gap; resuming at twelve threads advanced coverage and reported 124 190 seeds/s sustained over 151 s, against "
                "77 870-86 627 at six. Applied to the live lane, the same invariants held and the launch gate recomputed the projection from "
                "6.65-8.3 h to 5.56 h. Seven tests pin the property, including that a refused shrink leaves the checkpoint untouched.",
         verdict="pass", artifact="analysis/reband.py"),
]

CLAIMS = [
    dict(id="K-INST-346", section=SEC, lane="786", epistemic="established",
         text="A lane's worker bands can be re-partitioned without moving coverage by one seed: splitting each band at its cursor preserves "
              "sum(cursor - band_start), the tiling, the candidate count and the best pmax exactly, which took the S2 lane from six workers at "
              "77.9-86.6k seeds/s to twelve at 124 190/s sustained and its projection from 6.65-8.3 h to 5.56 h.",
         detail="Why established. The invariants were computed from the checkpoint before and after, on a copy first and then on the live lane, "
                "and they matched to the seed; the resumed run then advanced coverage under the engine's own bookkeeping, which is the check "
                "that would catch a gap left behind. The per-worker histogram cannot be split by seed and is summed into row 0, with the loss of "
                "attribution written into the checkpoint's own note. What it settles: the thread lever (K-INST-344) is reachable mid-lane, so it "
                "is no longer blocked. What it does not settle: whether sixteen threads is better than twelve on a loaded box - the bench says "
                "2.4% and the box says the plateau is hardware. related: EXP-703, K-INST-344, K-INST-339, OPT-02.",
         evidence=["analysis/reband.py", "tests/test_reband.py", "analysis/opt-cookbook.json"],
         exp="EXP-703-REBAND"),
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
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/detach_live_evidence.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
