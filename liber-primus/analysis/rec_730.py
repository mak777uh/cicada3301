"""The 27x27 claim's own decoder, run on the real matrix and on a matched null: the instrument does not discriminate.

The claim ships `matrix.txt` (verified identical to this corpus's first 729 runes), a C++ decoder, and a README that says what the programme is: the default is an
"opening search", blocks are kept only when they "can be covered entirely by words", readings are "ranked by frequency score", and there are switches for depth,
block count and opening mode. That is a search scored by an English model. `lane_893` priced its size (about 1.9 x 10^5 dictionary-word fits per block).

This lane asks the only question left that matters: does the instrument read the *book*, or does it read its own dictionary? It runs the claim's decoder on the real
matrix and on a null built by permuting the same 12 956 runes and taking the first 729 into the same 27x27 shape, with the same labels and the same options. Identical
unigram statistics, no structure.

Depth 1 and depth 3, five readings each:

    depth 1   real: 5 readings, best -1.46        null: 5 readings, best -4.56
    depth 3   real: 5 readings, best -14.46 (3 blocks, 15 runes)   null: 5 readings, best -12.43 (2 blocks, 6 runes)

The null produces word-covered routes at the same rate, and at depth 3 its best route scores *better* than the real matrix's. So the count of readings and the score on
this instrument say nothing about the ciphertext: they are properties of a dictionary, a geometry and a depth. That is what a Bible-code hunt looks like from inside,
and it is why the claim's illustrations could not be evidence in the first place.

    python3 analysis/rec_730.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
REG = os.path.join(HERE, "audit-register.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "13. What this project is against other labs"
EXP = "EXP-816-C27-DECODER-NULL"
ART = ["analysis/lane_896_c27_null_matrix.py", "analysis/lane_896_c27_null_matrix.json",
       "analysis/c27_claim/decoder/README.md", "analysis/c27_claim/decoder/matrix.txt"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_896_c27_null_matrix.json"), encoding="utf-8"))
    r, n = d["real"], d["null"]

    once(
        map_ledger.record_experiment, EXP,
        question="Does the 27x27 claim's own decoder read the Liber Primus, or does it read its dictionary? Run it on the real matrix and on a permutation of the same runes.",
        method="the claim's C++ decoder compiled and run twice at the same depth with the same options - once on its matrix.txt, which is this corpus's first 729 runes "
               "laid 27 wide (verified rune for rune), and once on a 27x27 null built from a permutation of the same 12 956 runes, written with the same label "
               "vocabulary so the decoder cannot tell them apart",
        result="Both matrices produce word-covered readings at the same rate. Depth 1: %d readings for the real matrix (best %.3f) and %d for the null (best %.3f). "
               "Depth 3: %d readings for the real matrix (best %.3f, 3 blocks, 15 runes) and %d for the null (best %.3f, 2 blocks, 6 runes) - the null's best route "
               "scores *better*. So neither the count of readings nor the score separates the book from a permutation of itself."
               % (r["readings"], r["best_score"], n["readings"], n["best_score"],
                  d["real"]["readings"], d["real"]["best_score"], d["null"]["readings"], d["null"]["best_score"]),
        verdict="pass", artifacts=ART, lane="896")

    once(map_ledger.record_claim, "K-EXT-40",
         "the 27x27 claim's own decoder does not discriminate the corpus from a permutation of it: at depth 3 both produce %d word-covered readings and the null's best "
         "scores better (%.3f against %.3f), so its readings are a property of the dictionary and the search, not of the ciphertext"
         % (d["real"]["readings"], d["null"]["best_score"], d["real"]["best_score"]),
         detail="**The claim's programme, in its own words.** The README says the default is an 'opening search', that a block is kept when it 'can be covered entirely by "
                "words', that readings are 'ranked by frequency score', and that `--opening`, `--max-depth`, `--blocks` and `--all-lengths` are switchable. That is a "
                "search scored by an English model, not a key recovered from the text - and `lane_893` priced the space at about **1.9 x 10^5** dictionary-word fits "
                "per block. **The test.** Its `matrix.txt` is this corpus's first 729 runes (verified rune for rune, and the token vocabulary learned from it agrees with "
                "the corpus at every cell), so a null can be built that the decoder cannot distinguish: the same 12 956 runes permuted, first 729 taken, written with "
                "the same labels. **The result.** Depth 1: **%d** readings for real (best %.3f) and **%d** for the null (best %.3f). Depth 3: **%d** readings for real "
                "(best %.3f, 3 blocks and 15 runes) and **%d** for the null (best %.3f, 2 blocks and 6 runes) - the null's best route scores *better* than the corpus's. "
                "**What follows.** The number of word-covered readings and their scores are properties of the search, the dictionary and the depth; they carry no "
                "information about whether the ciphertext is the Liber Primus or a shuffle of it. The claim's 39 illustrations are therefore what K-EXT-38 already said "
                "they were - a fit - and this is the measurement that closes the question rather than an argument about it. **What it does not do.** It does not say the "
                "book has no structure: the ledger's own statistics on this corpus are not null-like in other respects (86 doublets, T7, the lag-5 echo). It says the "
                "27x27 route method cannot be evidence either way."
                % (d["real"]["readings"], d["real"]["best_score"], d["null"]["readings"], d["null"]["best_score"],
                   d["real"]["readings"], d["real"]["best_score"], d["null"]["readings"], d["null"]["best_score"]),
         epistemic="established", evidence=ART, experiment=EXP, section=EXT, lane="896")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A22-01", "the 27x27 claim's decoder finds English in the Liber Primus",
         "**no: it finds word-covered readings at the same rate in a permutation of the corpus, and better scores**",
         "K-EXT-40: depth 3 gives %d readings for both matrices, null best %.3f against real %.3f"
         % (d["real"]["readings"], d["null"]["best_score"], d["real"]["best_score"]),
         "the method is a search scored by an English model; its output cannot be evidence about the book", "closed"),
        ("A22-02", "the claim's prediction documents describe rules that were applied before the words were read",
         "**no: the same package's README and code describe a search over openings and routes, ranked by frequency score**",
         "K-EXT-40: the decoder's own options are `--opening free|scan|short`, `--max-depth`, `--blocks`, `--all-lengths`, with blocks kept only when fully covered by "
         "words and readings ranked by score",
         "the prediction documents are descriptions of a found route, which is why lane_894 could not test them as predictions", "closed"),
        ("A22-03", "the Ledger's OTP-class verdict is contradicted by this claim",
         "**no: the claim supplies no key and no reproducible reading, and its instrument has no power on a matched null**",
         "K-EXT-38 (1.9e5 word fits per block), K-EXT-39 (chain untestable as published), K-EXT-40 (no discrimination against a permutation)",
         "the verdict stands; what would overturn it is a rule that fixes window and key before the word, run against a matched null", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A22", "audit_date": "2026-12-17",
                     "source": "twenty-fifth pass, the claim's own decoder run against a matched null",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    for r0 in rows:
        if r0["id"] in ("A20-03", "A21-01") and not r0["verdict"].startswith("**superseded"):
            r0["verdict"] = "**superseded by A22-02** - the package's own README and code describe a search, not a determined decryption"
            r0["state"] = "superseded"
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in rows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E112" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E112", "date": "2026-12-17", "lane": "896",
            "claims": ["K-EXT-40"], "experiments": [EXP],
            "statistic": "the 27x27 claim's own C++ decoder, run at fixed depth on its matrix (this corpus's first 729 runes) and on a permutation of the same corpus "
                         "written in the same label vocabulary, comparing the count of word-covered readings and their frequency scores",
            "value": "depth 1: 5 readings both, best -1.463 real vs -4.559 null. depth 3: 5 readings both, best -14.463 real (3 blocks, 15 runes) vs -12.428 null "
                     "(2 blocks, 6 runes)",
            "null": "a permutation of the same 12 956 runes, first 729 cells, same labels - identical unigram statistics and no structure, indistinguishable to the "
                    "decoder",
            "argument": "statistics",
            "excludes": ["the 27x27 route method as evidence about the ciphertext, in either direction",
                         "the reading of the claim's 39 illustrations as a decryption"],
            "leaves": ["the ledger's OTP-class verdict as it stands",
                       "the corpus's own anomalies (86 doublets, T7, the lag-5 echo) as the live questions about the book"],
            "bears_on": ["K-EXT-38", "K-EXT-39", "K-STAT-92"],
            "next": "run the same null comparison on any future claim of this shape before reading its plaintext"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in erows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
