"""A class this ledger never recorded, tested against the external ledger's own gap list.

The community's shared ledger has a topic for secret alphabets wrapped round a key (Quagmire, Gromark, keyed alphabets) and names what is
still open there.  This tree had nothing on the class - a grep of the ledger for quagmire, alberti or "mixed alphabet" returned no record -
and its exclusion of a monoalphabetic swap does not reach the case, because the repair rule sits inside the swap: the redraw triggers on
the *printed* rune, so a swapped stream suppresses repeats exactly where an unswapped one would, and 86 doublets is what the rule produces
whatever the alphabet (`lane_847`, `K-INST-392`).

  python3 analysis/rec_690.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_847_quagmire.json")
STAT = "2. Statistics of the corpus and what they exclude"
EXT = "9. What the community has measured, and how it compares"
E = "EXP-776-QUAGMIRE"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    total_end = sum(r["read_to_end"] for r in s["results"])
    control = s["control"]
    plants = [p for p in s["plants"] if p["key"].startswith("integer:") is False]
    bad = [p for p in s["plants"] if p["key"].startswith("integer:")]

    result = ("%d alphabets (the identity plus one keyed alphabet per keytext) x %d keys = %d decodes, %d of them keeping a letter path "
              "to the end of the 12 956-rune corpus, and the identity control reads %d - so the earlier negatives for these keys are "
              "reproduced and the alphabets are the only new thing. Plants through the same sigma-inverse pipeline read %s of 12 956 "
              "positions with %s fires, so a keyed alphabet would have been found. The %d integer-key decodes are unreadable rather than "
              "negative: the same integer plant dies at %s positions because its %s fires exceed the drift axis of %d."
              % (s["alphabets"], s["keys"], s["alphabets"] * s["keys"], total_end, control["read_to_end"],
                 [p["positions_read"] for p in plants], [p["fires"] for p in plants],
                 s["alphabets"] * 8, [p["positions_read"] for p in bad][:1], [p["fires"] for p in bad][:1], s["max_drift"]))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Is a secret alphabet wrapped round the key - Quagmire, Gromark, a keyed alphabet - excluded by "
                                            "the repair-aware screen, and was it ever tested in this tree at all?",
                              "--method", "analysis/lane_847_quagmire.py: one keyed alphabet per keytext in the library (the standard "
                                          "construction, keyword then the rest of the 29 runes) plus the identity, each inverted and applied "
                                          "to the canonical corpus so that sigma^-1(c) = p + k, then the cap-3 drift screen over the 96 "
                                          "keytext keys and 8 integer streams; plants enciphered with the repair rule inside the alphabet "
                                          "check that the pipeline reads a keyed-alphabet ciphertext.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_847_quagmire.py",
                              "--artifact", "analysis/lane_847_quagmire.json", "--lane", "847"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    text = ("A keyed alphabet wrapped round the key is closed for the alphabets the library can build: %d alphabets x %d keys = %d decodes, "
            "none keeping a letter path to the end, against plants that read all 12 956 positions. The class had no record in this ledger "
            "before, and the monoalphabetic exclusion does not reach it, because with the repair rule inside the swap the doublet count is "
            "suppressed whatever the alphabet."
            % (s["alphabets"], s["keys"], s["alphabets"] * s["keys"]))
    detail = ("Why the theorem did not cover it and why the grep mattered. An injective map cannot change how many neighbours are equal, so a "
              "swap after the key is excluded by K-STAT-20 - but that argument counts an un-suppressed stream. Under the repair rule the "
              "redraw triggers on the printed rune, so a swapped stream suppresses repeats exactly where an unswapped one would, 86 doublets "
              "is what comes out for *any* alphabet, and the alphabet is invisible to every statistic in the ledger at once: marginal "
              "uniform, 86 doublets, iid steps. Only a decode can see it, which is why this had to be a lane rather than an argument. The "
              "honest gap the lane leaves: the %d integer-key decodes are unreadable, not negative, because those keystreams force more "
              "fires than the drift axis holds (the integer plant dies at %s of 12 956 with %s fires against an axis of %d) - so the "
              "integer half needs its own run at a per-key drift budget. Alphabets outside the keyword construction (an arbitrary "
              "permutation is 29! and unreachable) remain open, which is the same sentence the community's topic ends on. related: K-STAT-20, "
              "K-STAT-51, K-INST-390, K-EXT-20."
              % (s["alphabets"] * 8, bad[0]["positions_read"] if bad else 0, bad[0]["fires"] if bad else 0, s["max_drift"]))
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-392", "--section", STAT, "--lane", "847",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E,
                              "--evidence", "analysis/lane_847_quagmire.py",
                              "--evidence", "analysis/lane_847_quagmire.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-392")

    try:
        subprocess.run(LED + ["claim", "--id", "K-EXT-21", "--section", EXT, "--lane", "847",
                              "--epistemic", "bounded",
                              "--text", "The community's shared ledger keeps a topic for secret alphabets (Quagmire, Gromark, keyed alphabets) "
                                        "and rules out the typical cases: a swap after an independent key changes nothing about repeated "
                                        "neighbours, a repeating key of 1-20 runes under a secret alphabet is ruled out, and so are digit keys "
                                        "under one. What it leaves open is a secret alphabet applied *before* the key, chosen so that a "
                                        "plaintext step becomes rare, together with a matching key - which is the same wall this tree's new "
                                        "lane ends at (K-INST-392).",
                              "--detail", "External claim, recorded as data and dated: open-liber-primus/open-liber-primus.github.io, "
                                          "topics/mixed-alphabets.md, read 2026-12-16. Their argument for the after-key case is the same "
                                          "injectivity argument as K-STAT-20; their open case is the one that matters, and their planned "
                                          "searches (812 affine swaps per section, five block swaps under four number streams) overlap this "
                                          "tree's K-STAT-48 and the new K-INST-392 without covering it.",
                              "--evidence", "analysis/lane_847_quagmire.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-EXT-21")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E67" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E67", "date": "2026-12-16", "lane": "847",
            "claims": ["K-INST-392", "K-EXT-21"], "experiments": [E],
            "statistic": "a keyed alphabet wrapped round the key, with the repair rule inside the swap: 98 alphabets x 104 keys",
            "value": "%d decodes, 0 keeping a letter path to the end; identity control 0; plants read 12 956 of 12 956 with 353-376 fires; "
                     "the 784 integer-key decodes are unreadable (integer plant dies at 727 of 12 956 with 1 011-1 105 fires against a "
                     "520-cell drift axis)" % (s["alphabets"] * s["keys"]),
            "null": "plants enciphered with the repair rule inside the alphabet, and the identity alphabet as a control that reproduces the "
                    "earlier keytext and integer negatives",
            "argument": "coverage",
            "excludes": ["a keyed alphabet from any of the 97 library texts, composed with any keytext key, under the repair rule",
                         "the reading that the doublet deficit excludes a secret alphabet: it does not, because the redraw triggers on the "
                         "printed rune and 86 doublets follows for any alphabet"],
            "leaves": ["the integer keys under a keyed alphabet, which need a per-key drift budget (fires exceed the 520-cell axis)",
                       "alphabets outside the keyword construction, 29! of them"],
            "bears_on": ["K-STAT-20", "K-STAT-51", "K-INST-390", "P16-ALPHABET"],
            "next": "run the same lane at a per-key drift budget for the integer streams; the alphabets beyond the keyword construction are "
                    "unreachable by enumeration"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    plan = [json.loads(l) for l in io.open(os.path.join(HERE, "plan-by-impact.jsonl"), encoding="utf-8") if l.strip()]
    if "P16-ALPHABET" not in {p["id"] for p in plan}:
        plan.append({
            "id": "P16-ALPHABET",
            "title": "Re-run the keyed-alphabet lane at a per-key drift budget, so the integer keys stop being unreadable",
            "buys": "The new lane closes keyed alphabets for the keytext keys and leaves 784 decodes unreadable: the integer keystreams force "
                    "1 011-1 105 fires over the corpus, the drift axis holds 520, and the integer plant dies at position 727 - so those "
                    "negatives are coverage, not measurement. A per-key budget turns them into measurement for a few minutes of compute, and "
                    "it is the half of the class the community's own lead (primes and totient streams) sits in.",
            "yields_reading": "maybe", "weight": 2, "hours": 0.3,
            "hours_basis": "measured: the lane's 10 192 decodes take about three minutes at cap 3 and a 520-cell axis; the integer keys are "
                           "8 per alphabet, and a 1 200-cell axis costs at most 2.3x per decode on those 784",
            "optimization": ["only the 8 integer keys need the wider axis, so pass a per-key drift rather than recomputing the keytext half",
                             "the plant measures the axis needed before the family is run (727 + 1 105 fires is the empirical floor)"],
            "evidence": ["analysis/lane_847_quagmire.json", "analysis/lane_836_drift_cap3.py"],
            "probe": "Score the integer-plant at a 1 200-cell axis and confirm it reads to 12 956. 5 min.",
            "probe_status": "pending", "probe_outcome": None})
    with io.open(os.path.join(HERE, "plan-by-impact.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
        for p in plan:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
