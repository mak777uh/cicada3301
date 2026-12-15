"""Their three corrections verified from the shipped coordinates, and one of my own verdicts retracted.

Juno & Eugene answered the audit: the "33" was a slip and the count of identical 13-dot marks is 30; the [4,9] patterns for pages 7 and 23 are transcription slips
in redmark-census.json whose coordinates show the standard [4,5,4]; page 7's [1,2,1] is a separate small diamond rather than a detector split; and the flower ghosts
live in dot-census.json under flower_dots.left.ghost, filled-only in flower-detect-raw.json.

All three check out on their data, and the third one corrects me rather than them. Recomputed:

  * page 7 coordinates: 30 dots over nine x positions in three clusters (727/742/756, 1065/1081/1096, 1638/1652/1668) - three marks, all of them counted in
    redmark-census.json (13 + 4 + 13 = 30), so nothing is missing and my worry about a shortfall was unfounded;
  * page 23: 13 dots in one mark, columns [4,5,4], matching the correction;
  * flowers: dot-census.json carries flower_dots.left.ghost with two slots on every page of 40..55, and the per-page signature is 2 ghost / 3 left filled /
    5 right filled on all 16 pages - so the prose's flower claim does reproduce, from the file I did not open.

So my C5 verdict ("does not reproduce") was my error, and my 28 was a count of *labels* in redmark-census.json rather than of marks - the marks are 30, as they now
say, with two of the labels mistyped. That distinction is worth keeping: the census file needed an erratum, the census itself did not.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-741-CENSUS-CORRECTIONS", lane="820",
           question="Do the authors' three corrections hold, and does any of my audit verdicts need retracting?",
           method="Recomputed the marks from dot-census.json coordinates rather than from redmark-census.json labels: clustered dots into marks by x gap (three "
                  "columns 14 px apart, a 300 px gap, three more, a 550 px gap, three more on page 7), read each mark's column sizes, and checked the flower ghost "
                  "slots in dot-census.json under flower_dots.left.ghost across pages 40-55.",
           result="Their corrections hold. Pages 7 and 23 cluster as [4,5,4]; page 7 has three marks totalling 30 dots, all counted in the census file, so there is no "
                  "shortfall; the ghost slots exist with two per page and the signature 2 ghost / 3 left filled / 5 right filled is identical on all 16 pages. My earlier "
                  "verdict that the flower counts do not reproduce was wrong: I looked in flower-detect-raw.json, which is filled-only.",
           verdict="pass", artifact="analysis/lane_820_census_corrections.py")

CLAIM = dict(id="K-INST-375", section=INST, lane="820", epistemic="established", supersedes="K-INST-373",
             text="The artwork census (zip SHA-256 ed5c2d2d...3237cf) closes claim by claim against its own data and its authors' corrections: 36 marks and 457 dots "
                  "reproduce; 30 marks are the standard 13-dot [4,5,4] form, the two [4,9] labels for pages 7 and 23 being transcription slips whose coordinates "
                  "cluster as [4,5,4]; 4 ten-dot [3,4,3] marks sit on pages 36/38/49/56; page 7 carries three marks (13+4+13, all counted); one 23-dot [4,5,5,5,4] "
                  "mark sits on page 57; and the flower ghosts exist in dot-census.json under flower_dots.left.ghost with two slots and the signature 2 ghost / 3 "
                  "left filled / 5 right filled identical on all sixteen pages of 40-55.",
             detail="This supersedes K-INST-373 in two directions at once, which is why it is a supersede rather than an edit. Their correction: the identical-form "
                    "count is 30, not 33, and the [4,9] labels are erratum in redmark-census.json rather than detections - the census needs an erratum, the census "
                    "itself does not need redoing. My correction: the flower claim does reproduce, from dot-census.json, and my earlier 'does not reproduce' verdict came "
                    "from opening flower-detect-raw.json, which is filled-only; the 28 I reported was a count of labels in the census file, not of marks. What remains "
                    "outside the audit: the detection itself, since the 58 page images are not shipped, so the byte-identical rebuild is still unverified; and the ghost "
                    "centres are eyeballed within about six pixels, so existence and invariance are measured while positions are approximate. Credit: Juno & Eugene, "
                    "whose work this audits and whose answers made the row cleaner rather than more expensive.",
             evidence=["analysis/lane_820_census_corrections.py", "analysis/lane_820_census_corrections.json",
                       "analysis/lane_818_artwork_census_audit.json"],
             exp="EXP-741-CENSUS-CORRECTIONS")


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"], "--result", EXP["result"],
                              "--verdict", EXP["verdict"], "--artifact", EXP["artifact"], "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"], "--epistemic", CLAIM["epistemic"],
                 "--text", CLAIM["text"], "--detail", CLAIM["detail"], "--supersedes", CLAIM["supersedes"], "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for r in rows:
        if r["id"] == "E35":
            if "EXP-741-CENSUS-CORRECTIONS" not in r["experiments"]:
                r["experiments"].append("EXP-741-CENSUS-CORRECTIONS")
            if "K-INST-375" not in r["claims"]:
                r["claims"].append("K-INST-375")
            r["leaves"] = ("the detection itself - unverifiable here without the 58 page images - and the ghost centres, which are eyeballed within about six pixels. "
                           "The census's numbers are closed: 36 marks, 457 dots, 30 of the standard form, page 7's three marks all counted")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
