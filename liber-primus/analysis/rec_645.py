"""The decoder was never blind: it was written without the repair in its state. Measured, and the plan row corrected.

P1-DECODER has been ranked first for three cycles on the argument that the drift decoders recover 2 and 4 per cent of a plant, so their negatives
are blind rather than empty. That argument has two possible causes and they call for different work: the key is unknown (a compute problem), or
the *repair* is unknown and every fire shifts the key by one, so a decoder assuming one advance per printed position reads garbage even with the
right key.

This separates them on a plant: give the decoder the key, hide only the fire pattern, and carry the key drift in the state. Result on a
4 000-rune plant at s = 0.807 with a period-40 key: **99.9 per cent** character accuracy, against **7.5 per cent** for the same decode with one
key advance per position. The repair is not what blinds the decoders - not carrying it is.

Consequences, taken seriously:

  * the decoder exists and works given a key, so "build a decoder whose power is measured on plants" is done rather than pending;
  * the remaining obstacle is the key, which is a priced compute question and not an instrument question;
  * and the fire count is what a repair-aware decode can be screened on before any language model, which is what row E27 asked for.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-728-REPAIR-DECODE", lane="808",
           question="With the key known and only the fire pattern hidden, does the repair stop a decoder - or is the key the only obstacle?",
           method="Planted English plaintext (4 000 runes), period-40 key, soft filter at s = 0.807. Decoded by a DP whose state is (key drift, "
                  "last emitted plaintext symbol), with the fire condition taken from the ciphertext alone: a fire at position i is only "
                  "possible if the unadvanced key would have printed ct[i-1]. Compared against the same decode assuming one key advance per "
                  "position, and scored by character accuracy against the known plaintext.",
           result="Repair-aware DP: 0.999 accuracy (3 996 of 4 000 runes). Ignoring the repair: 0.075. The plant's 95 fires are recovered from "
                  "the ciphertext without knowing where they were, so the repair is transparent given the key.",
           verdict="pass", artifact="analysis/lane_808_repair_decode.py")

CLAIM = dict(id="K-INST-366", section=SEC, lane="808", epistemic="established",
             text="The soft repair does not blind a decoder that carries it: given the key and nothing else about the fires, a DP whose state is "
                  "(key drift, last emitted plaintext) recovers 99.9 per cent of a 4 000-rune plant at s = 0.807 (3 996 of 4 000), against 7.5 per "
                  "cent for the same decode assuming one key advance per printed position. The fire condition is read entirely from the "
                  "ciphertext - a fire is possible only where the unadvanced key would have printed the previous symbol.",
             detail="Why established. A plant with a known answer, a baseline that differs in exactly one variable (whether the drift is in the "
                    "state), and character accuracy against the truth. What it settles: the reason the drift decoders recover 2 to 4 per cent is "
                    "that they do not carry the fire state, not that the construction is unreadable - so the decoder item is an instrument that "
                    "now exists, and the remaining obstacle is the key. What it does not settle: recovery with the key unknown, which is the priced "
                    "problem, and whether the DP's 99.9 per cent survives a wrong key being ranked above the right one (it is a search, not a "
                    "certificate). related: EXP-728, K-INST-364, K-STAT-40, EXP-614.",
             evidence=["analysis/lane_808_repair_decode.py", "analysis/lane_808_repair_decode.json", "docs/ELEPHANT-MAP.md"],
             exp="EXP-728-REPAIR-DECODE")

ROW = {
    "id": "E28", "date": "2026-12-15", "lane": "808", "claims": ["K-INST-366"],
    "experiments": ["EXP-728-REPAIR-DECODE"],
    "statistic": "character accuracy of a repair-aware DP on a plant, key known and fires hidden",
    "value": "0.999 repair-aware against 0.075 for the same decode ignoring the fires; 95 fires recovered from the ciphertext alone",
    "null": "the baseline that differs in one variable - whether the key drift is in the DP state",
    "argument": "instrument",
    "excludes": ["the reading that the repair makes the construction unreadable: it does not, given a key",
                 "the 2-4 per cent plant recovery of the earlier drift decoders as evidence about the cipher"],
    "leaves": "the key as the only obstacle, which is priced compute rather than an instrument gap",
    "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey"],
    "next": "run the repair-aware DP over the priced spaces - the clock key-pages and the MT seed families - with the fire count as the screen, "
            "since a candidate that cannot produce ~359 fires at 0.807 is rejected before any language model is consulted",
}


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

    subprocess.run(["python3", "analysis/probe.py", "--id", "P1-DECODER", "--outcome", "retired",
                    "--note", "the premise is refuted: with the key known and only the fires hidden, a DP carrying (key drift, last symbol) "
                              "reads 99.9 per cent of a plant against 7.5 per cent ignoring the fires (EXP-728, K-INST-366). The decoder "
                              "exists; what remains is the key, which is priced compute"], check=False)

    rows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    for r in rows:
        if r["id"] == "P1-DECODER":
            r["probe_status"] = "done"
            r["probe_outcome"] = "retired"
            r["done_note"] = ("2026-12-15: retired - the decoder reads 99.9 per cent of a plant once the key drift is in its state "
                              "(EXP-728), so the blindness was the decoder's, not the cipher's")
    if not any(r["id"] == "P13-KEYSEARCH" for r in rows):
        rows.append({
            "id": "P13-KEYSEARCH",
            "title": "Run the repair-aware DP over the priced key spaces, screened by the fire count",
            "buys": "Turns the clock space and the MT seed families from 'cannot be read even if swept' into 'can be read, and rejected cheaply "
                    "when wrong': the DP reads a plant at 99.9 per cent given a key, and a candidate key whose implied fire count is far from "
                    "359 +- 19 at s = 0.807 is inconsistent before any language model is consulted.",
            "yields_reading": "maybe",
            "weight": 3,
            "hours": 6.0,
            "hours_basis": "estimate: port the DP inner loop to C (it is 104 states per position), then run the clock key-pages and one MT family",
            "optimization": [
                "state is (key drift, last symbol) - 104 cells per position, not 29^n",
                "screen on the fire count first: it costs one pass and rejects whole families",
                "the DP is embarrassingly parallel over key candidates, so threads help linearly",
                "plant-and-recover every port before pointing it at the corpus, as EXP-728 did",
            ],
            "evidence": ["analysis/lane_808_repair_decode.json", "analysis/lane_798_repair_screen.py", "docs/ELEPHANT.md"],
            "probe": "Time the Python DP on one key page and multiply by the clock space; if a C port is needed to make the lane cheaper than "
                     "the 1 742-hour full decode, say so before starting. 20 min.",
            "probe_status": "pending",
            "probe_outcome": "",
        })
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    map_rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if ROW["id"] not in {r["id"] for r in map_rows}:
        map_rows.append(ROW)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in map_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
