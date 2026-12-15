"""The 86 candidate keytexts, re-tested with the fires in the state: a class the earlier negatives did not really cover.

Every keytext test in this tree assumed one key advance per printed position, so every one of those negatives was produced by a decoder that cannot represent
the corpus's own doublet law - the same objection that retired the decoder item. The drift reduction that made the clock space cheap generalises: for an
arbitrary keystream the state is the drift alone, bounded by the fire count, because the printed symbol pins the plaintext.

Measured on all 86 texts in data/keys that are at least as long as the corpus: every one is rejected outright, none spells a letter-valued plaintext for more
than 17 runes, at 0.22 s per candidate. The plant, whose keystream is one of those texts, reads at 99.9 per cent with 388 fires - so the decoder is not the
limit, and the negative is about the keystreams.

One structural point the numbers make: for a wrong keystream the fire transitions are almost never permitted, since a fire needs the unadvanced key symbol to
print the previous rune, so the search collapses to a single path and dies in a handful of runes. For the true keystream the DP has to find ~360 fire steps.
That is why the screen is so cheap here and why it has almost no false positives.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-737-KEYTEXT-REPAIR", lane="816",
           question="Do the 86 candidate keytexts in data/keys survive a decoder that carries the repair, which the earlier keytext negatives did not?",
           method="The drift Viterbi for an arbitrary keystream: state is the drift alone (the printed symbol pins the plaintext), drift capped at 520 against the "
                  "~359 fires the deficit implies, at most two fires per position. Plant first: a plant whose keystream is self_reliance.txt, English plaintext, "
                  "12 956 runes, s = 0.807. Then every text in data/keys at least as long as the corpus, each with shuffled-order nulls.",
           result="Plant reads 0.999 with 388 fires. All 86 keytexts rejected outright - no letter-valued plaintext path beyond 17 runes, median 17, 0 survivors - "
                  "at 0.22 s per candidate, 4.5 per second, 19.0 s for the set. Shuffled-order nulls reject identically.",
           verdict="pass", artifact="analysis/lane_816_keytext_repair.py")

CLAIM = dict(id="K-INST-371", section=INST, lane="816", epistemic="bounded",
             text="None of the 86 candidate keytexts in data/keys is the corpus's keystream under the repair model: each is rejected outright - no letter-valued "
                  "plaintext path beyond 17 runes - by a drift Viterbi that carries the fire state and reads a plant from the same material at 99.9 per cent with "
                  "388 fires. Cost 0.22 s per candidate, so the whole set in 19 s.",
             detail="Why bounded. The rejection is conditional on the mapping (letters a-z to 0..25, the convention the earlier lanes used), on this corpus length, "
                    "on this repair rate, and on two fires per position with drift capped at 520; another mapping of the same text is a different keystream. What it "
                    "settles: the earlier keytext negatives are no longer excusable as decoder blindness, since the decoder now represents the doublet law and reads "
                    "its own plant almost perfectly. What the numbers show structurally: for a wrong keystream almost no fire transition is permitted, so the search "
                    "collapses to a single path and dies within a handful of runes, while the true keystream needs the DP to find ~360 fires - which is why the screen "
                    "is cheap and has almost no false positives. Not covered: keystreams derived from the same texts by other mappings, offsets or per-page resets, and "
                    "any keystream longer than the corpus with structure the letter filter cannot see. related: EXP-728, EXP-729, K-INST-366, K-INST-367.",
             evidence=["analysis/lane_816_keytext_repair.py", "analysis/lane_816_keytext_repair.json"],
             exp="EXP-737-KEYTEXT-REPAIR")

ROW = {"id": "E33", "date": "2026-12-15", "lane": "816", "claims": ["K-INST-371"], "experiments": ["EXP-737-KEYTEXT-REPAIR"],
       "statistic": "survival of candidate keytexts under a repair-aware decoder",
       "value": "0 of 86 survive past 17 runes (median 17), 0.22 s each; plant from the same material read at 99.9 % with 388 fires",
       "null": "shuffled-order versions of the same keystreams, which reject identically",
       "argument": "instrument",
       "excludes": ["every one of the 86 keytexts as the keystream under this mapping, this length and this repair rate"],
       "leaves": "other mappings and offsets of the same texts, per-page resets, and shorter key material used more cleverly than as a single keystream",
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey"],
       "next": "run the same screen over derived variants of the same material - reversed, offset, per-page reset, alphabet folded onto 29 - since the screen costs "
               "a fifth of a second and the library is already here"}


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
