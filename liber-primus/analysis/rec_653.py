"""The keytext library as a class, not as a straight read: reversal, the 28 offsets, per-page reset and two other alphabet maps, all rejected.

EXP-737 rejected 86 texts read straight through. A keystream can be derived from a text in more ways, and the earlier keytext work never covered those either. The
screen also had a waste worth removing: it built the constraint matrix for all 12 956 positions before starting, when a wrong candidate dies by rune 20. Computing
each row as the search reaches it takes the cost from 220 ms to 16.8 ms per candidate.

Four plants, one per derivation class - straight, reversed, per-page reset, shifted by 13 - all survive with 359 to 419 fires, so the negative is about the
candidates. The sweep: 87 texts x (straight, reversed, 28 offsets, page reset, 1-based map, reversed alphabet) = 2 838 candidates, 47.7 s, zero survivors.

The plant also caught a bug in my own generator, which is worth recording because it is the whole reason plants exist: encode kept one counter that advanced per
position and per fire and then added the position base on top, counting the position twice, and every plant died at rune 21. The screen was right and the
generator was wrong, and without the guard the sweep would have reported a clean zero for the wrong reason.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
COOKFILE = os.path.join(HERE, "opt-cookbook.json")
DOC = os.path.join(os.path.dirname(HERE), "docs", "OPTIMIZATION-COOKBOOK.md")
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-738-KEYTEXT-VARIANTS", lane="817",
           question="Is the keytext library closed as a class - derived forms included - or only as a straight read?",
           method="Lazy drift Viterbi: the constraint row for a position is computed when the search reaches it instead of for all 12 956 positions up front. Four "
                  "plants, one per derivation class (straight, reversed, per-page reset, offset 13), each enciphered with the same generator the sweep uses. Then "
                  "87 texts x (straight, reversed, 28 non-zero offsets, per-page reset, a 1-based map, a reversed alphabet) screened against the corpus.",
           result="All four plants survive with 359 to 419 fires and scores near -31 000. 2 838 derived candidates screened in 47.7 s at 16.8 ms each, zero "
                  "survivors. The plant guard also caught a bug in the generator (position counted twice), which is why the first run of the sweep was refused.",
           verdict="pass", artifact="analysis/lane_817_keytext_variants.py")

CLAIM = dict(id="K-INST-372", section=INST, lane="817", epistemic="bounded",
             text="The keytext library is closed as a class under the derivations tested: none of 2 838 candidates - 87 texts read straight, reversed, shifted by "
                  "each of the 28 non-zero offsets, reset at every page, or mapped through a 1-based or reversed alphabet - survives a repair-aware screen against "
                  "the corpus, at 16.8 ms per candidate. Four plants, one per derivation class, read at full length with 359 to 419 fires, so the negative is about "
                  "the candidates and not the screen.",
             detail="Why bounded. The derivations are an enumeration of what a text can be turned into without a second key: reversal, offset, page reset, two "
                    "alphabet maps. Not covered: resets at other boundaries, texts truncated per word, two texts mixed, and any derivation needing material the "
                    "text does not supply. What it settles: the keytext negatives are now about a decoder that carries the repair and about a class rather than a "
                    "single reading, and the screen costs a sixtieth of a second, so the instrument is routine. Caveat on the perturbation: at least one of the 28 "
                    "offsets is not a genuine hypothesis but a truncation, so its rejection is weak evidence - offsets are cheap enough that the distinction is not "
                    "worth making in the loop, but it should not be read as 28 independent tests. related: EXP-737, K-INST-371, K-INST-366.",
             evidence=["analysis/lane_817_keytext_variants.py", "analysis/lane_817_keytext_variants.json"],
             exp="EXP-738-KEYTEXT-VARIANTS")

ROW = {"id": "E34", "date": "2026-12-15", "lane": "817", "claims": ["K-INST-372"], "experiments": ["EXP-738-KEYTEXT-VARIANTS"],
       "statistic": "survival of derived keytext candidates under a repair-aware screen, and the cost of one candidate",
       "value": "0 of 2 838 survive; 16.8 ms per candidate (220 ms before the rows were computed lazily); four plants read at full length with 359-419 fires",
       "null": "four plants, one per derivation class, enciphered by the same generator the sweep uses",
       "argument": "instrument",
       "excludes": ["the keytext library as a class under reversal, the 28 offsets, per-page reset and two alphabet maps"],
       "leaves": "resets at other boundaries, per-word truncation, mixed texts, and derivations that need material the text does not supply",
       "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey"],
       "next": "the screen is now cheap enough to run over generated keystreams rather than library texts - short-seed PRNG families at the corpus length, which is "
               "where the priced spaces actually live"}

OPT = dict(id="OPT-12", lever="compute a search's constraint rows lazily, as the search reaches them",
           device="cpu", measured=True,
           before="220 ms per candidate: the constraint matrix for all 12 956 positions built before the search starts",
           after="16.8 ms per candidate (13x), because a rejected candidate dies by rune 20 and never needs the rest",
           speedup=13.1, unit="seconds per candidate keytext on a 12 956-rune corpus, numpy on this host", share_of_task=1.0, verdict="adopt",
           why="The waste was structural rather than arithmetic: the screen rejects in twenty runes, so 99.8 per cent of the precomputed work was thrown away. "
               "Anything that dies early should pay only for what it reaches, and a plant per candidate class keeps that honest.",
           evidence=["analysis/lane_817_keytext_variants.py", "analysis/lane_817_keytext_variants.json"],
           date="2026-12-15")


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

    cook = json.load(io.open(COOKFILE, encoding="utf-8"))
    if OPT["id"] not in {e["id"] for e in cook["entries"]}:
        cook["entries"].append(OPT)
        with io.open(COOKFILE, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(cook, ensure_ascii=False, indent=1) + "\n")
        text = io.open(DOC, encoding="utf-8").read().split("\n")
        idx = max(i for i, ln in enumerate(text) if ln.startswith("| OPT-"))
        row = ("| OPT-12 | compute a search's constraint rows lazily, as the search reaches them | cpu | 220 ms → 16.8 ms per candidate keytext (13.1x): a "
               "rejected candidate dies by rune 20 and never needs the other 12 936 rows | adopt |")
        text = text[:idx + 1] + [row] + text[idx + 1:]
        io.open(DOC, "w", encoding="utf-8", newline="\n").write("\n".join(text))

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
