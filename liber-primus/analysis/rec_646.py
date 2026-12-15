"""The biggest priced item just got 187x cheaper, by two structural changes and one measurement, not by a faster machine.

The clock space was 1 742 hours because a candidate key cost 4.69 s to score. Two observations, both of them about the state of the search rather
than about the hardware:

  * the drift DP's state was (absolute drift, last emitted symbol), and neither half is needed: with the key known the printed symbol pins the
    plaintext, and the key index depends on the drift only modulo the period. Reduced, the DP is a 40-state Viterbi, O(n L) per key, and it
    reproduces the published decoder's plaintext exactly;
  * a Viterbi over keys has no coupling between keys, so the batch is free: the same recurrence on a (K, L) block amortises the interpreter
    overhead by K, 35x at K = 1024.

That turns the clock space from 1 742 hours serial into 9.3 hours serial and 0.78 hours on twelve threads in the worst case where every candidate
survives to the last rune, and 0.08 hours serial when candidates are rejected early, which is what a sweep mostly pays. The row's price falls from
6 hours to 1.

The caveat is recorded, not smoothed: the DP allows at most one fire per position while the encoder's own loop allows several, so the corpus run's
"no path" for every candidate is an exclusion conditional on that restriction, and lifting it is the next measurement.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
COOKFILE = os.path.join(HERE, "opt-cookbook.json")
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-729-BATCHED-DP", lane="810",
           question="What does a repair-aware key screen cost per candidate, once the DP state is minimal and the batch is over keys?",
           method="Reduced the drift DP to a Viterbi whose state is the drift modulo the key period, because the key index depends on the drift only "
                  "through the period and the printed symbol pins the plaintext. Checked it against the published decoder (lane_808) on the same "
                  "plant: identical plaintext, same score. Then batched the recurrence over keys at K = 1, 8, 64, 256, 1024 on a 12 956-rune plant "
                  "and timed a 1 024-key batch on the real corpus.",
           result="Identical decoding to lane_808, accuracy 0.9998 at 4 000 runes and 0.9996 at 12 956. Per key: 0.870 s at K = 1, 0.02506 s at "
                  "K = 1024 (35x), true key ranked first in the batch. Clock space 1 336 959 keys: 1 742.5 h serial at 4.692 s/key becomes 9.3 h "
                  "serial (0.78 h on twelve threads) in the worst case, and 0.08 h serial for candidates rejected early (2.20e-04 s each).",
           verdict="pass", artifact="analysis/lane_810_dp_batch.py")

CLAIM = dict(id="K-INST-367", section=SEC, lane="810", epistemic="bounded",
             text="A repair-aware key screen costs 0.025 s per candidate key on the corpus's own length, so the 1 336 959-key clock space is 9.3 hours "
                  "serial or 0.78 hours on twelve threads in the worst case, against 1 742 hours for the 4.7 s decode the earlier estimate rested on. "
                  "Two structural facts give the 187x, both measured: the drift DP needs only the drift modulo the key period as state (it reproduces "
                  "the published decoder's plaintext exactly, same score), and the Viterbi batches over keys because keys do not interact (35x at "
                  "K = 1024).",
             detail="Why bounded. The structure is exact and machine-independent; the constants are numpy on this host, and a C or device port is a "
                    "further factor rather than a further claim. The 0.78 h is the worst case in which every candidate survives to the last rune; a "
                    "wrong candidate dies early and costs 2.2e-04 s, so a real sweep pays far less. Not covered: the DP allows at most one fire per "
                    "position while the encoder's loop allows several, so the corpus run's rejection of all 1 024 candidates is conditional on that "
                    "restriction and is not yet an exclusion of the period-40 repair model. related: EXP-728, EXP-729, K-INST-366, K-INST-351.",
             evidence=["analysis/lane_809_dp_fast.py", "analysis/lane_809_dp_fast.json", "analysis/lane_810_dp_batch.py",
                       "analysis/lane_810_dp_batch.json", "analysis/opt-cookbook.json"],
             exp="EXP-729-BATCHED-DP")

ROW = {
    "id": "E29", "date": "2026-12-15", "lane": "810", "claims": ["K-INST-367"], "experiments": ["EXP-729-BATCHED-DP"],
    "statistic": "seconds per candidate key for a repair-aware screen, and the resulting price of the clock space",
    "value": "0.870 s at one key, 0.02506 s at a batch of 1 024 (35x); clock space 1 742.5 h serial becomes 9.3 h serial, 0.78 h on twelve threads",
    "null": "the same DP with the state the earlier lane used, timed on the same plant and host",
    "argument": "instrument",
    "excludes": ["the reading that a key-space screen is bound by months of compute rather than by arithmetic: the bound was the decoder's state, not the space"],
    "leaves": "at most one fire per position, which makes the corpus rejection conditional and is the next measurement",
    "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey"],
    "next": "lift the one-fire-per-position restriction, then point the screen at the clock key-pages and read what survives",
}

NEW_OPTS = [
    dict(id="OPT-10", lever="the DP state: drop every coordinate the constraint already determines",
         device="cpu", measured=True,
         before="drift DP with state (absolute drift, last emitted symbol): cost grows with the stream, 0.87 s per key at 12 956 runes",
         after="state is the drift modulo the key period only - the printed symbol pins the plaintext and the key index needs the drift only mod L: "
               "O(n L) per key, identical plaintext and identical score",
         unit="seconds per candidate key, 12 956 runes, numpy on this host", share_of_task=1.0, verdict="adopt",
         why="The quadratic-looking state was carrying no information: two of its three coordinates follow from the third. The check that it was safe "
             "was a cross-check against the published decoder - identical plaintext, same score - not an argument that it should be.",
         evidence=["analysis/lane_809_dp_fast.py", "analysis/lane_809_dp_fast.json", "analysis/lane_808_repair_decode.py"],
         date="2026-12-15"),
    dict(id="OPT-11", lever="batch independent candidates into one array and advance them together",
         device="cpu", measured=True,
         before="0.870 s per candidate key at K = 1", after="0.02506 s per candidate key at K = 1024 (35x), true key still ranked first",
         unit="seconds per candidate key, batch sizes 1/8/64/256/1024", share_of_task=1.0, verdict="adopt",
         why="The recurrence has no cross-candidate coupling, so the interpreter overhead - not the arithmetic - is what dominates at K = 1. Sharing "
             "one step across the batch divides it. The batch axis is also the GPU axis, so a device port would reuse the same shape; this was "
             "measured on the CPU alone and needs no device to be true.",
         evidence=["analysis/lane_810_dp_batch.py", "analysis/lane_810_dp_batch.json"],
         date="2026-12-15"),
]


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

    subprocess.run(["python3", "analysis/probe.py", "--id", "P13-KEYSEARCH", "--outcome", "needed",
                    "--note", "probed and priced by measurement rather than estimate: a repair-aware screen costs 0.025 s per candidate key batched "
                              "(0.870 s unbatched) and the clock space is 9.3 h serial / 0.78 h on twelve threads worst case, 0.08 h serial for "
                              "candidates rejected early (EXP-729, K-INST-367). The row is worth an hour, not six"], check=False)

    rows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    for r in rows:
        if r["id"] == "P13-KEYSEARCH":
            r["hours"] = 1.0
            r["hours_basis"] = ("measured 2026-12-15: the screen is 0.025 s per candidate key batched at K = 1024 (EXP-729), so the clock space is "
                                "0.78 h on twelve threads worst case and the hour goes to lifting the one-fire restriction and wiring the families, "
                                "not to compute")
            r["probe_status"] = "done"
            r["probe_outcome"] = "needed"
            r["title"] = "Screen the priced key spaces with the batched repair-aware DP"
            r["buys"] = ("Rejects a whole key family in one pass at 0.025 s per candidate: a candidate whose implied fire pattern cannot be realised "
                         "with the corpus's doublet structure is refused before any language model runs, and a candidate that survives arrives with its "
                         "plaintext already repaired rather than garbled by the fires.")
            r["optimization"] = [
                "state is the drift modulo the key period - 40 cells per position, and the last symbol is not part of it (OPT-10)",
                "batch 1 024 keys per step, because keys do not interact: 35x on the CPU alone (OPT-11)",
                "the batch axis is the GPU axis, so a device port would reuse the shape rather than rewrite it",
                "plant-and-recover every port before pointing it at the corpus, as EXP-728 did",
            ]
        if r["id"] == "P10-GPU":
            r["probe"] = ("Re-price: the screen this row was priced for now runs in 0.78 h on the CPU (EXP-729, K-INST-367), so the device case is "
                          "the language-model beam and not the key screen. Measure the beam's share of a sweep before renting anything. 15 min.")
            r["buys"] = (r["buys"] + " Re-priced 2026-12-15: the key screen it was written for is no longer a reason - on the CPU it is 0.78 h on "
                         "twelve threads (EXP-729). What remains on the device is the beam and the language model.")
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    cook = json.load(io.open(COOKFILE, encoding="utf-8"))
    have = {e["id"] for e in cook["entries"]}
    for e in NEW_OPTS:
        if e["id"] not in have:
            cook["entries"].append(e)
    with io.open(COOKFILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(cook, ensure_ascii=False, indent=1) + "\n")

    map_rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if ROW["id"] not in {r["id"] for r in map_rows}:
        map_rows.append(ROW)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in map_rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/build_opt_cookbook.py", "analysis/repin.py"):
        if os.path.exists(os.path.join(HERE, os.path.basename(lane))):
            subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
