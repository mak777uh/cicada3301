"""Adjudicate flag 35563892 from this tree's own artifacts, and name which field actually disagreed.

AGENTS §8 item 2 calls it the one unadjudicated flag: HIT-CANDIDATE.json records an S2 claim-bar crosser on seed
35563892 while the same run's STATUS.json reports zero, and "both files cannot be right".  The ninth intake proposed that
the S2 file inherits an S1 hit because the engine does not persist G_NHITS across lanes.  That mechanism is falsified by
the engine source, and the artifacts support a narrower and more useful diagnosis.
"""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
LEDGER = "analysis/map-ledger.jsonl"


def ids():
    return {json.loads(l)["id"] for l in open(LEDGER, encoding="utf-8") if l.strip()}


EXPERIMENTS = [
    dict(id="EXP-547-S2-FLAG-ADJUDICATED", lane="R27-S2",
         question="HIT-CANDIDATE.json in round27/P1-engine/run records seed 35563892 as an S2 claim-bar crosser at pmax "
                  "7.6707232992600876 against S2's exact bar 7.6341931878728095, while the same run's STATUS.json reports "
                  "n_claim_bar_hits 0. Which file is right, and is the seed a candidate?",
         method="Read the engine source rather than the reports, then the two artifacts against each other: where G_NHITS "
                "is set and reset (grind27.c:724, 919), whether load_lane_state restores it (:854-900), what write_hits_file "
                "writes beside the hit list (:755-770), what write_status prints for flagged_survivors and "
                "n_claim_bar_hits (:805, :818). Then the substantive question: the seed's stage-C pmax under `exact` from "
                "STATUS against the same seed's already-adjudicated `pair` value in ORACLE-35563892.md.",
         result="Neither report's story survives. flagged_survivors is a hard-coded empty list in the STATUS writer, so it "
                "can never be non-empty and is not evidence of zero hits. n_claim_bar_hits prints the process-global "
                "G_NHITS, which run_lane() zeroes at every lane start and load_lane_state() does not restore, while "
                "HIT-CANDIDATE.json is never cleared - so a resume mid-lane yields a hits file with a hit in it and a "
                "counter reading 0, which is exactly the pair of files on disk. The file is not an S1 hit relabelled S2: "
                "it carries S2's own bar (7.6341931878728095) and S2's own lane field, and seed 35 563 892 lies inside "
                "worker 0's already-swept band (cursor 319 436 286). Substantively the seed scores 7.670723299260088 "
                "under `exact` and 7.6707232992600876 under `pair` - the same double - and under `pair` it was already "
                "adjudicated in ORACLE-35563892.md: hitfn20 clause 1 measures 4.963841996903331 against the panel-max bar "
                "7.3835202943286884, a miss of 2.42, clauses 2 and 3 pass trivially because a deterministic decode "
                "reproduces itself. Crossers of this size are expected in numbers: the bar is a 1e6-seed alpha=0.01 Gumbel "
                "bar over a 4.3e9-seed lane.",
         verdict="pass", artifact="analysis/round27/ORACLE-35563892.md"),
]

CLAIMS = [
    dict(id="K-EX-49", section="5. External keys and the string-seed class", lane="R27-S2", epistemic="established",
         text="Flag 35563892 is a NOISE-CROSSER in both relations, and the 'two files cannot both be right' conflict was "
              "a reporting bug, not a disagreement about the seed. It crosses the claim bar in stage C (7.6707232992600876 "
              "against 7.3835202943286884 under pair, the same double against 7.6341931878728095 under exact) and fails "
              "the panel-max clause of hitfn20 by 2.42 (4.963841996903331 measured), with clauses 2 and 3 passing only "
              "because a deterministic decode reproduces itself.",
         detail="The diagnosis matters more than the verdict, because the wrong one would have invalidated a lane. STATUS's "
                "flagged_survivors is a hard-coded empty list (grind27.c:805) - it says nothing about hits and never has. "
                "STATUS's n_claim_bar_hits prints G_NHITS (grind27.c:818), a process-global that run_lane() zeroes at lane "
                "start (:919) while HIT-CANDIDATE.json survives the resume, so the two files on disk are the expected "
                "signature of an interrupted lane, not of a cross-paste between lanes. The ninth intake's version - that "
                "G_NHITS is not persisted and so S1's hit is relabelled S2 - is the same observation with the direction "
                "inverted, and it is falsified by the file's own bar field, which is S2's. NOT FIXED on purpose: grind27.c "
                "is the evidence the ledger pins by sha256, and a one-line fix (clear or re-label the hits file at lane "
                "start, or print a persisted counter) would invalidate every pin that cites the engine. Recorded as a "
                "decision for the owner, with the exact line numbers, rather than applied.",
         evidence=["analysis/round27/ORACLE-35563892.md", "analysis/round27/P1-engine/run/HIT-CANDIDATE.json",
                   "analysis/round27/P1-engine/run/STATUS.json", "analysis/round27/P1-engine/grind27.c"],
         exp="EXP-547-S2-FLAG-ADJUDICATED"),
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
        subprocess.run(cmd, check=True)
        print("recorded", c["id"])
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/validate_ledger.py"], check=True)


if __name__ == "__main__":
    main()
