"""Record P9: the hit counter now counts seeds, and the probe the plan asked for was run rather than reasoned about.

The plan's own probe said: apply the patch to a copy, restart the engine against a fixture, and if the counter in STATUS equals the count in the
hit file after the restart, the item is done inside an hour. That is what was done, and the fixture turned up a third defect that reasoning had
not: HIT-CANDIDATE.json was rewritten only when a new hit arrived, so after a resume it could list a different set of seeds than the log.
"""
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")

EXPS = [
    dict(id="EXP-707-HIT-DEDUPE", lane="788",
         question="After a restart, does the hit counter equal the number of distinct seeds on file - and can a restart manufacture a hit?",
         method="A fixture run directory, copied from the live one, with a log holding three lines and two distinct seeds - the shape a re-score "
                "after an interruption produces. The engine was restarted against it (real restart path, not a re-implementation), twice in "
                "one test, and STATUS, HIT-CANDIDATE.json and the log were compared each time.",
         result="Two of three properties held on the first run and the third did not, which is why the fixture was worth building. Counting "
                "seeds worked (2 distinct, 3 lines, memory counter rebuilt to 2), and a second restart did not inflate. But HIT-CANDIDATE.json "
                "still listed the seed from the copied directory, not the fixture's, because it was rewritten only when a new hit arrived: two "
                "artifacts disagreeing after a resume - the same class as the December confusion. Fixed by re-rendering the file from the log at "
                "lane start; all three properties now pass (3 tests, 17 s).",
         verdict="pass", artifact="analysis/round27/P1-engine/grind27.c"),
]

CLAIMS = [
    dict(id="K-INST-350", section=SEC, lane="788", epistemic="established",
         text="Hit accounting is now by distinct seed rather than by line, and the three artifacts agree after a restart: STATUS reports "
              "n_claim_bar_hits (distinct), n_hit_lines (raw) and n_claim_bar_hits_memory (rebuilt from the log), HIT-CANDIDATE.json is "
              "re-rendered from the log at lane start, and a re-scored seed is skipped rather than appended twice. A fixture with two distinct "
              "seeds in three lines reports 2/3/2, and a second restart changes nothing.",
         detail="Why established. It was tested through the engine's real restart path on a copy of the live run directory, in both directions "
                "(counts right, idempotent, artifacts agreeing), and the third property failed first - HIT-CANDIDATE.json is written only when a "
                "new hit arrives, so after a resume it could disagree with the log. That is the same failure mode as the December desync, found "
                "by the probe rather than by argument, which is the whole reason the plan row carried a probe instead of a patch. What it "
                "settles: a resume can no longer manufacture, lose or double-count a claim-bar hit, and the raw line count makes a duplicate "
                "visible if one ever appears. What it does not settle: the historical flag. Hits written before the log existed live only in "
                "HIT-CANDIDATE.json, and the live lane's was archived as HIT-CANDIDATE.pre-log-2026-09.json rather than destroyed - the seed "
                "35563892 is still in candidates.jsonl and still adjudicated NOISE-CROSSER in ROUND27-S2-FLAG-RESOLUTION.md. related: EXP-707, "
                "P9-GNHITS, K-INST-339, K-INST-349.",
         evidence=["analysis/round27/P1-engine/grind27.c", "tests/test_hit_accounting.py"],
         exp="EXP-707-HIT-DEDUPE"),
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

    # the probe the plan asked for, recorded where the plan reads it
    subprocess.run(["python3", os.path.join(HERE, "probe.py"), "--id", "P9-GNHITS", "--outcome", "needed",
                    "--note", "fixture restart: 2 distinct seeds in 3 lines reported 2/3/2, idempotent under a second restart; "
                              "found and fixed a third defect, HIT-CANDIDATE.json not re-rendered from the log at lane start"], check=True)

    rows = []
    with open(PLAN, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r["id"] == "P9-GNHITS":
                r["probe_status"] = "done"
                r["hours"] = 0.5
                r["done_note"] = ("done 2026-12-15: counts distinct seeds, reports raw lines beside it, skips a re-scored seed, re-renders "
                                  "HIT-CANDIDATE.json from the log at lane start; three tests through the real restart path (K-INST-350)")
                print("P9-GNHITS: marked done, hours 0.75 -> 0.5")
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
