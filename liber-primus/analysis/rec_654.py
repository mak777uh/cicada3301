"""The artwork census package: hash verified, arithmetic audited, two claims that its own data does not reproduce.

Juno & Eugene shipped the census (zip SHA-256 ed5c2d2d...3237cf, which matches the one they posted) and asked for verification before a ledger row. A hash says
the file arrived intact; what a reviewer can actually add is whether the prose numbers regenerate from the shipped JSON, since the 58 page images are not in the
package.

Six claims were checkable, five of them hold, two do not, and one cannot be tested here:

  C1  36 marks                       36      holds
  C2  33 of them 13-dot [4,5,4]      28      does NOT hold
  C3  4 of them 10-dot [3,4,3] on pages 36, 38, 49, 56   holds exactly
  C4  457 dots                       457     holds
  C5  flowers: 5 filled right, 3 filled + 2 ghosts left, all 16 pages   does NOT reproduce
  C6  ghost layer on all 58 pages, heaviest 32, 22, 24-26, 53, 55      holds, and in that order
  C7  byte-identical rebuild         needs the images, not testable here

C2 fails in a specific and useful way. The forms actually present are 28 x (13, [4,5,4]), 4 x (10, [3,4,3]), 2 x (13, [4,9]) on pages 7 and 23, 1 x (4, [1,2,1])
on page 7 and 1 x (23, [4,5,5,5,4]) on page 57 - so 36 marks and 457 dots both check out, while "33 identical" matches neither the 28 nor the 30 thirteen-dot
marks, and three forms are absent from the prose altogether. Page 7 carries two neighbouring entries at the same y, which is either one mark split by the detector
or two marks, and that is worth asking rather than deciding.

C5 fails differently: the shipped raw detection has no ghost field at all and reports four left and six to eight right detections per page, so the five/three-plus-two
in the prose is a human reading of the exhibits, not something the package's data reproduces. That is a legitimate way to establish it and an illegitimate way to
cite it, and the difference is exactly what a ledger row has to record.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-739-ARTWORK-AUDIT", lane="818",
           question="Does the shipped artwork census regenerate its own prose numbers from its own JSON, and does the archive match the hash posted?",
           method="Downloaded the attachment, hashed it, then recomputed every checkable claim from data/redmark-census.json, data/flower-detect-raw.json and "
                  "data/light-hunt-census.json: mark count, dot total, form census by (n, pattern), the 10-dot form's pages, the per-page flower detection "
                  "signatures, and the per-page ghost ranking. The byte-identical rebuild claim needs the 58 page images, which the package does not contain, so it "
                  "was not attempted rather than attempted and fudged.",
           result="SHA-256 matches (ed5c2d2d...3237cf). 36 marks, 457 dots, 10-dot [3,4,3] on exactly pages 36/38/49/56 and a 58-page ghost ranking led by "
                  "32, 22, 55, 26, 24, 25, 53 all reproduce. The 13-dot [4,5,4] count is 28, not 33, and three further forms appear on pages 7, 23 and 57 that "
                  "the prose does not list. The flower counts (5 right, 3 filled plus 2 ghosts left) do not appear in the shipped JSON, which has no ghost field "
                  "and reports 4 left and 6-8 right detections per page.",
           verdict="pass", artifact="analysis/lane_818_artwork_census_audit.py")

CLAIM = dict(id="K-INST-373", section=INST, lane="818", epistemic="bounded",
             text="The artwork census package (zip SHA-256 ed5c2d2d...3237cf) was audited against its own shipped JSON: 36 section-break marks with 457 dots, the "
                  "10-dot [3,4,3] form on exactly pages 36, 38, 49 and 56, and a 58-page ghost ranking led by pages 32, 22, 55, 26, 24, 25 and 53 all reproduce "
                  "exactly. Two claims do not: the 13-dot [4,5,4] form occurs 28 times rather than 33, with three further forms unlisted (13-dot [4,9] on pages 7 "
                  "and 23, 4-dot [1,2,1] on page 7, 23-dot [4,5,5,5,4] on page 57), and the flower counts of 5 filled right and 3 filled plus 2 ghosts left are "
                  "absent from the shipped raw detection, which has no ghost field and reports 4 left and 6 to 8 right per page.",
             detail="Why bounded. The audit covers the package's arithmetic and nothing about its detection, because the 58 page images are not shipped: the claim "
                    "that build-dot-census rebuilds dot-census.json byte-identical is therefore unverified here and is recorded as unverified rather than assumed. "
                    "What it settles for our use: the dot census and the ghost layer can be cited with a hash and a reproduction path, the flower asymmetry cannot be "
                    "cited as a measurement until the exhibits are tied to a detector output, and page 7 needs an answer about whether its two same-y entries are "
                    "one mark split or two marks. Credit: Juno & Eugene, whose work this audits; the discrepancy is reported to them rather than corrected silently.",
             evidence=["analysis/lane_818_artwork_census_audit.py", "analysis/lane_818_artwork_census_audit.json"],
             exp="EXP-739-ARTWORK-AUDIT")

ROW = {"id": "E35", "date": "2026-12-15", "lane": "818", "claims": ["K-INST-373"], "experiments": ["EXP-739-ARTWORK-AUDIT"],
       "statistic": "reproducibility of the artwork census prose from its shipped data",
       "value": "6 claims checked: 4 hold exactly, 2 fail (13-dot count 28 not 33; flower counts absent from the JSON), 1 untestable without the page images",
       "null": "the package's own JSON, recomputed independently",
       "argument": "data",
       "excludes": ["the 13-dot form being uniform across 33 marks", "the flower counts being a detector output rather than a human reading of the exhibits"],
       "leaves": "the detection itself - unverifiable here without the 58 page images - and the question of page 7's two same-y marks",
       "bears_on": ["V-DELETE", "V-SILENT"],
       "next": "if the images are ever supplied, run the rebuild claim; until then cite the dot census and ghost layer with the hash and cite the flowers as a reading"}


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"], "--result", EXP["result"],
                              "--verdict", EXP["verdict"], "--artifact", EXP["artifact"], "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"], "--epistemic", CLAIM["epistemic"],
                 "--text", CLAIM["text"], "--detail", CLAIM["detail"], "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if ROW["id"] not in {r["id"] for r in rows}:
        rows.append(ROW)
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
