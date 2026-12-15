"""K-INST-378: the keytext negatives, re-measured with an instrument that can read the candidates.

Lane 822 found the clock sweep's cap of two fires per position could not represent its own plant. The keytext
screens carry the same cap, and lane 823 shows the same defect applies to every candidate in the library rather than
to one plant in two: each of the 97 keytexts has a run of three or more equal letters (the shortest run is 3, the
longest 10), and multiplicity k needs k consecutive equal key symbols, so a cap of two cannot represent any of them.

This records the three parts: the audit (lane 823), the 86 straight readings re-screened at their own run cap
(lane 824), and the 2 838 derived forms re-screened at the cap of each materialised keystream (lane 825).
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
AUDIT = os.path.join(HERE, "lane_823_keyrun_audit.json")
STRAIGHT = os.path.join(HERE, "lane_824_keytext_cap.json")
VARIANTS = os.path.join(HERE, "lane_825_variants_cap.json")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"


def load(p):
    return json.load(io.open(p, encoding="utf-8"))


def main():
    a = load(AUDIT)
    s = load(STRAIGHT)
    v = load(VARIANTS)
    assert s["survived"] == 0, "straight re-screen found a survivor; this record must not claim a negative"
    assert v["survivor_count"] == 0, "variant re-screen found a survivor; this record must not claim a negative"

    exp_audit = dict(
        id="EXP-747-KEYTEXT-RUN-AUDIT", lane="823",
        question="How many fires at a position can a keytext keystream need, and therefore what cap do the keytext screens require?",
        method="analysis/lane_823_keyrun_audit.py: read every text in data/keys as letters a-z mapped to 0..25 and compute the longest run of equal consecutive symbols, which is exactly the multiplicity the repair model can demand at a position, since a rejected draw must print the previous symbol and k rejections need k consecutive equal key symbols.",
        result="%d keytexts read, longest run %d; the max-run histogram is %s. %d texts are long enough to key the whole corpus and every one of them has a run of at least three, so a two-fire screen cannot represent any candidate in the library." %
               (a["texts"], max(r["max_run"] for r in a["files"]), a["max_run_histogram"],
                a["long_enough"]),
        verdict="pass", artifact="analysis/lane_823_keyrun_audit.py")

    exp_straight = dict(
        id="EXP-748-KEYTEXT-EXACT-CAP", lane="824",
        question="Do the keytext negatives survive when the screen is allowed the fires each candidate's own longest run permits?",
        method="analysis/lane_824_keytext_cap.py: the %d texts long enough to key the corpus, each screened against the 12 956-rune corpus with maxfire set to that text's own longest equal run, so the cap is exact rather than guessed." %
               (s["candidates"],),
        result="All %d rejected at their own cap (%s): none spells a letter-valued plaintext past the median rune %s, the whole run taking %.1f s at %.3f s per candidate." %
               (s["candidates"], s["caps"], s["median_death_at"], s["seconds_total"], s["seconds_total"] / s["candidates"]),
        verdict="pass", artifact="analysis/lane_824_keytext_cap.py")

    exp_var = dict(
        id="EXP-749-VARIANTS-EXACT-CAP", lane="825",
        question="Do the 2 838 derived keytext forms survive when each is screened at the cap its own materialised keystream needs?",
        method="analysis/lane_825_variants_cap.py: lane 817's enumeration (straight, reversed, each of the 28 non-zero shifts, page reset, a 1-based alphabet, a reversed alphabet), with maxfire computed on each materialised keystream rather than fixed, since a rotation can join a head run to a tail run.",
        result="All %d derived forms rejected at their own caps (%s), median death at rune %s, %.1f ms per candidate." %
               (v["tried"], v["caps"], v["median_death_at"], v["per_candidate_ms"]),
        verdict="pass", artifact="analysis/lane_825_variants_cap.py")

    claim = dict(
        id="K-INST-378", section=INST, lane="824", epistemic="established",
        text=("The keytext class is closed under the derivations tested, and now with an instrument that can represent the candidates. "
              "Every one of the %d keytexts in the library has a run of three or more equal letters (histogram %s), and a run of r "
              "letters is exactly a license to fire r times at a position, so the two-fire screen the earlier keytext lanes used could "
              "not read any candidate in that library in principle. Re-screened at the cap each candidate's own longest run implies, all "
              "%d straight readings and all %d derived forms are still rejected: no candidate spells a letter-valued plaintext past a "
              "median of rune %s (straight) and rune %s (derived)."
              % (a["texts"], a["max_run_histogram"], s["candidates"], v["tried"], s["median_death_at"], v["median_death_at"])),
        detail=("Why established: the cap is no longer a guess - it is the candidate's own longest equal run, which is the largest multiplicity "
                "the construction can demand of it - so a rejection is now a statement about the candidate rather than about the decoder's "
                "budget. This supersedes K-INST-372, whose conclusion survives and whose basis does not: that record's %s forms were screened "
                "at two fires, which lane 823 shows is insufficient for every text in the library. What it changes for later work: any screen "
                "over keystreams drawn from text has to set its cap from the material, and only screens over uniform 29-ary keystreams need a "
                "cap as high as three by default (K-INST-377). What it does not cover: two texts mixed, resets at boundaries other than pages, "
                "letter mappings outside the two tested, and any derivation needing material the text does not supply - the same boundary "
                "K-INST-372 drew, unchanged." % "2 838"),
        evidence=["analysis/lane_823_keyrun_audit.py", "analysis/lane_824_keytext_cap.py", "analysis/lane_825_variants_cap.py"],
        exp="EXP-748-KEYTEXT-EXACT-CAP", supersedes="K-INST-372")

    for e in (exp_audit, exp_straight, exp_var):
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])

    cmd = LED + ["claim", "--id", claim["id"], "--section", claim["section"], "--lane", claim["lane"],
                 "--epistemic", claim["epistemic"], "--text", claim["text"], "--detail", claim["detail"],
                 "--experiment", claim["exp"], "--supersedes", claim["supersedes"]]
    for ev in claim["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % claim["id"])

    row = {"id": "E41", "date": "2026-12-15", "lane": "824", "claims": ["K-INST-378"],
           "experiments": ["EXP-747-KEYTEXT-RUN-AUDIT", "EXP-748-KEYTEXT-EXACT-CAP", "EXP-749-VARIANTS-EXACT-CAP"],
           "statistic": "the longest run of equal symbols in each candidate keystream, against the number of fires the screen allows at a position",
           "value": "97 texts, longest runs %s; at exact caps, 0 of %d straight and 0 of %d derived candidates survive, median death at rune %s" %
                    (a["max_run_histogram"], s["candidates"], v["tried"], s["median_death_at"]),
           "null": "the same screens' plant-and-recover at the plant's own cap, and the identity multiplicity = length of the equal run",
           "argument": "instrument",
           "excludes": ["the reading that the keytext negative was an artefact of the decoder's fire budget: at the cap each candidate "
                        "requires, every one of them is rejected within a few dozen runes",
                        "any construction that uses one of these texts, straight or in the tested derivations, as a keystream at any "
                        "multiplicity its own runs allow"],
           "leaves": "mixes of two texts, resets at boundaries other than page breaks, letter mappings outside the two tested, and texts "
                     "shorter than the corpus",
           "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey", "OTP-class"],
           "next": "set the cap from the material in every remaining screen - the clock families are uniform 29-ary, so they need three "
                   "(K-INST-377), text keystreams need their own run length, and generated keystreams need the run length of the generator"}

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run([sys.executable, lane], check=True)


if __name__ == "__main__":
    main()
