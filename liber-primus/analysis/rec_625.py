"""Record where a seed's 65 microseconds actually go, and what that says about which device to use.

The published split was two stages: keystream 9.2%, "beam plus panel" 90.8%. That is too coarse to act on, and the obvious reading of it - the
panel gather touches a 878 KB table and does 1062 float adds per seed, so vectorise it or move it to the GPU - turned out to be wrong by three
orders of magnitude. The panel costs 0.1%. Everything is the decode.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-700-STAGE-SPLIT", lane="786",
         question="Inside the 90.8% that 'beam plus panel' covers, how much is the nine-register gather and how much is the beam decode?",
         method="Three builds from one source, timed on the same 200 000 seeds single-threaded: the shipping build; the same with the panel "
                "loop compiled out behind a diagnostic flag (GRIND27_STAGE_SKIP_PANEL); and the keystream alone (mt_only.c). The flag is "
                "absent from the screening build, which was rebuilt and re-verified afterwards.",
         result="The panel is free. Full build 11 140 seeds/s, panel compiled out 11 151 seeds/s - a difference of 0.1% in the wrong "
                "direction, i.e. the gather is inside the noise floor. With the keystream at 9.2% (183 965/s alone against 11 140/s full), the "
                "beam decode is 90.7% of a seed. The stage everyone would optimise first is the one with nothing in it.",
         verdict="negative", artifact="analysis/round27/P1-engine/stage_cost.sh"),

    dict(id="EXP-701-BEAM-MEMCPY", lane="786",
         question="Is the per-step copy of the surviving beam, 2 KiB each of 119 steps or 238 KiB per seed, a bottleneck worth removing?",
         method="Replaced the copy with two alternating buffers so the surviving children are read in place, verified bit-exactness (V1 64/64 "
                "vector parity, V3 drill to the last digit, V2 plant), then timed both binaries back to back on the same 120 000 seeds at six "
                "and sixteen threads.",
         result="No gain, and it was reverted. Previous build 83 622 / 117 843 seeds/s at 6 / 16 threads; double-buffered build 81 357 / "
                "115 655 - a 3% regression inside a run-to-run spread of about 15%. The copy lives in L1 and the store buffer while the cost is "
                "the branchy transition scan that produces the children, which is the opposite of what the byte count suggests.",
         verdict="negative", artifact="analysis/round27/P1-engine/grind27.c"),
]

CLAIMS = [
    dict(id="K-INST-343", section=SEC, lane="786", epistemic="established",
         text="The stage-A screen's cost is the beam decode and essentially nothing else: with the nine-register panel compiled out the rate is "
              "11 151 seeds/s against 11 140/s with it, so the 118-trigram gather over nine registers is 0.1% of a seed, while the keystream is "
              "9.2% (183 965/s alone) and the decode 90.7%. Removing the per-step beam copy, worth 238 KiB per seed of traffic, changed nothing "
              "(83 622 vs 81 357 seeds/s at six threads, inside a 15% run-to-run spread) and was reverted.",
         detail="Why established. Both numbers are A/B measurements on the same binary tree and the same seed range in one sitting, and the "
                "refactor was verified bit-exact (V1 64/64, V3, V2) before and after, so the negative is about speed only. What it settles: the "
                "device question. The three levers that look obvious - vectorise the gather, port the gather to the GPU, cut the memory traffic - "
                "have 0.1%, 0.1% and 0% to divide between them, which is why the GPU keystream's perfect 17-75x on its stage is worth 1.09x on "
                "the task. What it does not settle: whether the decode itself can be made faster, only that it is where the time is. related: "
                "EXP-700, EXP-701, K-INST-341, OPT-01, OPT-05.",
         evidence=["analysis/round27/P1-engine/stage_cost.sh", "analysis/round27/P1-engine/grind27.c",
                   "analysis/opt-cookbook.json"],
         exp="EXP-700-STAGE-SPLIT"),

    dict(id="K-INST-344", section=SEC, lane="786", epistemic="bounded",
         text="Thread scaling of the stage-A screen saturates at about twelve of sixteen logical cores: 62 307 seeds/s at four threads, 78 754 at "
              "six, 96 348 at eight, 101 922 at twelve, 104 389 at sixteen, so 1.42x over the six threads the S2 lane runs at. The gain is "
              "reachable only by re-partitioning a lane, which the engine refuses mid-lane by design (K-INST-339) because the bands and cursors "
              "are a function of the worker count.",
         detail="Why bounded. The curve is measured on an idle box over four independent runs, and the saturation is the hardware: eight physical "
                "cores plus hyperthreads, so the plateau is expected and the numbers agree with it. It is bounded rather than established "
                "because the 1.42x has not been taken: doing so needs a tool that splits every band at its cursor and rewrites the per-worker "
                "histogram rows and candidate attribution with it, and that tool does not exist yet. What it settles: the remaining S2 lane is "
                "7.8-8.3 h at six threads and would be 5.4-6.3 h at sixteen, so thread count is real but second-order; thirty minutes needs a "
                "GPU port of the decode, which is the only lever in the cookbook with the right order of magnitude. related: OPT-02, OPT-07, "
                "K-INST-343, K-INST-339.",
         evidence=["analysis/opt-cookbook.json", "docs/OPTIMIZATION-COOKBOOK.md"],
         exp="EXP-700-STAGE-SPLIT"),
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
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
