"""Record the Marsaglia public-pad lane as closed at full coverage, and promote the bounded claim that said it could not be verified.

The lane's own summary said 8.73% of the pad space with 77 units checkpointed, the state page repeated it, and the plan called it "running now".
The checkpoints in this clone say 756 units, one per declared unit, summing to exactly the pad-space total. So the sweep finished after that
summary and the null is about the whole space, not an eighth of it - which is the opposite of the error I corrected this morning, and it is the
same lesson: a document about a running instrument goes stale, and nothing reads it.

This is the public-pad branch of the OTP-class question: if the key is one of the Marsaglia CD-ROM's published random streams, the ciphertext
would decode under one offset. It does not, and now that statement covers 17 639 963 712 offsets rather than 1.5e9.
"""
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")

EXPS = [
    dict(id="EXP-708-MARSAGLIA-CLOSE", lane="789",
         question="Is the public-pad branch closed over the whole Marsaglia space, and is the coverage claim checkable from the tree?",
         method="Read all 756 per-unit checkpoints rather than the summary: verified the unit set is the declared product (63 pads x 6 builders "
                "x 2 byte orders), summed the offsets scanned, took the best score_norm over every unit, and compared it with both bars the lane "
                "published - threshold_for(N) and its own ms=8 shuffle null. Then wrote a sha256 manifest of the 756 checkpoints, because the "
                "state that proves coverage is what was missing from the clone.",
         result="Complete and null. 756 unique units of 756 declared, 17 639 963 712 offsets scanned against a pad-space total of 17 639 963 712 "
                "- 100.0000% - best score_norm -6.738686 (BITS.22 / mod29), which is 1.3543 below the binding bar -5.3844 with zero units above "
                "it. The summary artifact's 8.73% and 77 units describe the state in August, not now. Manifest written: 756 lines, "
                "analysis/round18/L6-offset-marsaglia/out/ckpt_M.sha256.",
         verdict="pass", artifact="analysis/lane_789_marsaglia_close.json"),
]

CLAIMS = [
    dict(id="K-INST-351", section=SEC, lane="789", epistemic="established",
         text="The public-pad branch is closed over the full Marsaglia space: all 756 declared units (63 pads x 6 builders x 2 byte orders) are "
              "checkpointed, they cover 17 639 963 712 offsets - 100.0000% of the pad space - and the best score_norm anywhere is -6.738686, "
              "which is 1.3543 below the binding bar of -5.3844 with no unit above it. A published random stream as the key is therefore "
              "excluded at full coverage, not at the 8.73% the summary recorded.",
         detail="Why established. Coverage is recomputed from the checkpoints rather than taken from the summary, the unit set is checked against "
                "the declared product so 756 files cannot pass for coverage on their own, and the bar used is the stricter of the two the lane "
                "published. The manifest makes the claim checkable from a fresh clone, which was the one thing this lane could not offer. What it "
                "settles: one member of the OTP-class dilemma - the outer, publicly available pad - is now excluded at full coverage, so the "
                "remaining live branch is the derived-key one and that is where the ledger's open work sits. What it does not settle: pads "
                "outside this CD-ROM, which is a different space and would need its own inputs; and nothing here says anything about the "
                "Marsaglia generators as keystream sources, which is a different lane. related: EXP-708, K-INST-304, P2-MARSAGLIA.",
         evidence=["analysis/lane_789_marsaglia_close.py", "analysis/lane_789_marsaglia_close.json",
                   "analysis/round18/L6-offset-marsaglia/out/ckpt_M.sha256"],
         exp="EXP-708-MARSAGLIA-CLOSE"),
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

    # the bounded claim that said the coverage could not be checked from the tree: the manifest is exactly what it asked for
    subprocess.run(LED + ["promote", "--id", "K-INST-304", "--to", "established",
                          "--reason", "coverage recomputed from all 756 per-unit checkpoints (100.0000% of the pad space, best -6.738686 vs "
                                      "binding bar -5.3844) and a sha256 manifest of those checkpoints committed as "
                                      "analysis/round18/L6-offset-marsaglia/out/ckpt_M.sha256, which is the state whose absence made this "
                                      "claim bounded"], check=True)

    rows = []
    with open(PLAN, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r["id"] == "P2-MARSAGLIA":
                r["probe_status"] = "done"
                r["hours"] = 0.5
                r["done_note"] = ("done 2026-12-15: the sweep had already finished - 756/756 units, 17 639 963 712 offsets = 100% of the pad "
                                  "space, best -6.738686 vs binding bar -5.3844, zero units above it; closed from the checkpoints with a sha256 "
                                  "manifest rather than re-run (K-INST-351)")
                print("P2-MARSAGLIA: closed, hours 2.0 -> 0.5")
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
