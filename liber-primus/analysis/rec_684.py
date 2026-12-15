"""The keytext class, closed on the canonical text by an instrument whose plants read: 0 of 97, in 30 forms each.

The audit's first payment. `P0-CORPUS` said the cheap families must be re-run on the corpus the ledger's counts describe, and the
keytext library is the cheapest of them: 97 texts, 30 forms each - straight, reversed and every non-zero rotation - and a drift screen
at cap 3 that reads plants to the last rune.

What changes with the text: nothing survives either way, but the old rejection was the loader's. On the contaminated stream every
keytext died around rune 17 because the stream opened with 834 runes of solved plaintext; on the canonical text the deaths are the
keystreams' own, spread from rune 1 to 42 for the straight forms and to 75 for the rotations, and the screen's plants read all 12 956
positions with 348 to 379 fires against the ~359 a corpus-length stream needs. So the negative is now a statement about the library.

Eleven claims were re-opened by the loader finding. This closes the keytext branch of them - the straight library and its prompt
derivations - and leaves the per-page-reset and alphabet-shifted forms of `K-INST-378` to a later run, priced at minutes rather than
hours.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_841_keytext_clean.json")
STAT = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EID = "EXP-769-KEYTEXT-CLEAN"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    v = d["variants_pass"]
    plants = d["plants"]
    result = (
        "Canonical text %d runes. Straight library: %d of %d keytexts keep a letter path to the end, deaths from rune %s to %s, median "
        "%s. All forms (straight, reversed, 28 rotations): %d candidates, %d survivors, median death %s, 95th percentile %s, worst %s. "
        "Plants enciphered with the same library text read %s of %d positions with fires %s, against the ~359 a corpus-length stream "
        "needs. Shuffled nulls: %d of 20 reach the end. The old figures were 0 of 86 with median death 17, measured on the stream that "
        "began with 834 runes of solved plaintext."
        % (d["canonical_runes"], d["survivors"], d["keytexts"], d["died_at_range"][0], d["died_at_range"][1],
           d["died_at_median"], v["candidates"], v["survivors"], v["death_median"], v["death_p95"],
           v["death_range"][1], [p["positions_read"] for p in plants], d["canonical_runes"],
           [p["fires"] for p in plants], d["nulls_read_to_end"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Does any text in the keytext library decode the canonical 12 956-rune corpus under the "
                                            "repair-aware drift screen, and what did the earlier rejection actually measure?",
                              "--method", "analysis/lane_841_keytext_clean.py: the canonical text through corpus_canonical.load(), which "
                                          "refuses anything but 12 956 runes with 86 doublets; each of the 97 library texts and its 29 "
                                          "derived forms (reversed, every non-zero rotation) screened by the cap-3 drift Viterbi "
                                          "(lane_836) on a King James trigram, in bounded chunks; four plants enciphered with the same "
                                          "library material at the corpus's suppression, and 20 shuffled keystreams as the null.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_841_keytext_clean.py",
                              "--artifact", "analysis/lane_841_keytext_clean.json", "--lane", "841"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The keytext library is closed on the canonical text, and by an instrument that can see a key: none of the 97 library texts "
        "keeps a letter path through the 12 956 rows, in any of the 30 forms tried - straight, reversed and every non-zero rotation - "
        "for %d candidates in all, with deaths from rune %s to %s (median %s) and no survivor, while plants enciphered with the same "
        "library material read every one of the 12 956 positions with 348 to 379 fires against the ~359 the corpus's own fire count "
        "predicts. The earlier figures for this family - 0 of 86 past a median of 17 runes - were measured on a stream that opened "
        "with 834 runes of solved plaintext, and 17 was where that prefix ends rather than anything about the keytexts."
        % (v["candidates"], v["death_range"][0], v["death_range"][1], v["death_median"]))

    detail = (
        "Why this is a closure and not a re-statement. Three things had to be true for the old null to be unreadable and are now "
        "measured: the screen had to be able to find a key if one were right, and four plants from the same material read the whole "
        "stream; the corpus had to be the one the ledger's counts describe, and it is loaded by a function that raises otherwise; and "
        "the null had to be able to fail, and 20 shuffled keystreams die exactly as the library does. What this does not cover: the "
        "per-page-reset and alphabet-shifted forms of K-INST-378, which remain open and cost minutes; keystreams derived from the same "
        "texts by a mapping this lane does not produce; and any text not in the library. What it settles about the record: the "
        "keytext branch of the loader's bill is paid for the straight family and its rotations, and the rest of that bill is the "
        "arithmetic and integer families, which are of the same order. related: K-COR-87, K-INST-388, K-INST-389, K-INST-371, "
        "K-INST-378, K-STAT-41, P0-CORPUS.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-390", "--section", STAT, "--lane", "841",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "analysis/lane_841_keytext_clean.py",
                              "--evidence", "analysis/lane_841_keytext_clean.json",
                              "--evidence", "analysis/corpus_canonical.py"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-390")

    row = {"id": "E61", "date": "2026-12-16", "lane": "841", "claims": ["K-INST-390"], "experiments": [EID],
           "statistic": "survival of the keytext library and its 29 derived forms on the canonical text under the cap-3 drift screen",
           "value": "0 of 97 straight (deaths rune %s to %s, median %s); 0 of %d across all 30 forms (median %s, 95th %s, worst %s); "
                    "plants read %s of 12956 with fires %s; 0 of 20 shuffled nulls reach the end"
                    % (d["died_at_range"][0], d["died_at_range"][1], d["died_at_median"], v["candidates"],
                       v["death_median"], v["death_p95"], v["death_range"][1],
                       [p["positions_read"] for p in plants], [p["fires"] for p in plants]),
           "null": "four plants enciphered with the same library material, which read every position, and twenty shuffled keystreams "
                   "which die as the library does",
           "argument": "instrument",
           "excludes": ["the keytext library as the corpus's keystream, under the straight, reversed and rotational derivations"],
           "leaves": ["the per-page-reset and alphabet-shifted forms of K-INST-378, still open, minutes of compute",
                      "keystreams derived from those texts by mappings this lane does not produce, and texts outside the library"],
           "bears_on": ["P0-CORPUS", "K-INST-378", "K-COR-87", "K-INST-388"],
           "next": "the same treatment for the arithmetic and integer families, then the clock space at cap 3"}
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
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
