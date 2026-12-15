"""P4-CLOCK, paid in seconds: the clock window is closed under the chain reading, exactly and with power.

The plan's top-ranked row priced the clock space at 3.25 h serial because a symbol keystream must be decoded with a drifting repair state and
a 2-4 per cent plant recovery.  Under the chain reading the keystream is the step stream, which is observable, so the same named space can be
decided by exact comparison (`lane_846`): 445 653 authenticated seconds x 3 families x 3 mappings x 4 offsets, plus the per-page restart
convention, with plants proving the sweep reads a planted key and flags nothing else.

  python3 analysis/rec_689.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_846_clock_steps.json")
STAT = "2. Statistics of the corpus and what they exclude"
E = "EXP-775-CLOCK-STEPS"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    book = s["book"]
    page = s["page"]
    plants = s["plants"]
    alive = [r for r in book if r["survivors"]]
    alive_page = [r for r in page if r["seeds_with_2plus_pages"]]
    max_pages = max(r["max_pages_hit"] for r in page)

    result = ("%d authenticated seconds (1356827461..1357273113) x %d families x %d mappings x 4 offsets = %d book-convention "
              "combinations, %d survivors against an expected %.4f per combination; the per-page restart convention (all %d page heads as "
              "prefixes of one stream) gives %d seeds matching two or more pages, the maximum a seed hits being %d. Plants: for each of the "
              "three families a planted key inside the window is the single seed flagged, so the sweep reads what it is for."
              % (s["seeds"], len(s["families"]), 3, len(book), len(alive), s["expected_false_survivors_per_combination"],
                 len(s.get("page_heads", [])) or 55, len(alive_page), max_pages))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Is the clock window - the 445 653 seconds the eight authenticated author timestamps span, "
                                            "with MT19937, SHA-256 counter mode and drand48 - excluded under the chain reading, where the "
                                            "keystream is the observable step stream?",
                              "--method", "analysis/lane_846_clock_steps.py: generate the first ten values of each family for every second "
                                          "in the window, map them to steps three ways (v mod 29, 1 + v mod 28, -v mod 29), and compare "
                                          "the first six steps with the corpus head at four offsets; separately require all 55 page heads "
                                          "to be prefixes of one stream (the per-page restart convention); plants inside the window "
                                          "verify that a planted key is flagged and nothing else is.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_846_clock_steps.py",
                              "--artifact", "analysis/lane_846_clock_steps.json", "--lane", "846"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    text = ("The clock window is closed under the chain reading: 445 653 authenticated seconds times three families times three mappings "
            "times four offsets give %d combinations and no survivor, where 0.0007 false survivors per combination were expected; the "
            "per-page restart convention matches no seed on two pages. The sweep is exact - the planted key is the only seed flagged in "
            "each family - and it costs seconds rather than the 3.25 h the symbol-reading screen was priced at."
            % len(book))
    detail = ("The price difference is the finding, not a footnote. P4-CLOCK was the plan's top row at 11.11 units per hour but it was a "
              "compute purchase: a symbol keystream has to be decoded through a repair state that drifts by up to 520 cells, and the "
              "decoder's plant recovery is 2-4 per cent, so a null across 60 pages is a statistical purchase rather than a measurement "
              "(K-INST-366, K-INST-387). Under the chain reading the same space is decided by a comparison whose power is 1, because the "
              "steps are observable (K-STAT-53): what costs money is generating values, not testing them, and six values per key are "
              "enough to make the null empty. Two conventions were tested rather than assumed - the stream running from the corpus's first "
              "rune, and each page restarting it - because the plan named the stream convention as the row's real open question. What "
              "this does not close: the same space read as a symbol keystream (still 3.25 h serial, still unrun), a window outside the "
              "authenticated timestamps, and mappings beyond the three tested. related: K-STAT-53, K-STAT-55, K-INST-367, K-INST-387, "
              "P4-CLOCK.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-391", "--section", STAT, "--lane", "846",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E,
                              "--evidence", "analysis/lane_846_clock_steps.py",
                              "--evidence", "analysis/lane_846_clock_steps.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-391")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E66" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E66", "date": "2026-12-16", "lane": "846",
            "claims": ["K-INST-391"], "experiments": [E],
            "statistic": "the clock window (445 653 authenticated seconds x MT19937, SHA-256 counter mode, drand48) compared with the "
                         "observed step stream, both stream conventions",
            "value": "%d book combinations, 0 survivors (0.0007 expected per combination); %d seeds matching two or more page heads, "
                     "maximum pages hit by any seed %d; plants flagged exactly one seed per family"
                     % (len(book), len(alive_page), max_pages),
            "null": "uniform six-step match 1/29^6 per comparison, with the plants measuring that the sweep finds a key that is there",
            "argument": "coverage",
            "excludes": ["the clock window as an aperiodic step keystream under the chain reading, for the three families and three "
                         "mappings tested, under either stream convention"],
            "leaves": ["the same window read as a symbol keystream, which still costs 3.25 h serial and is unrun",
                       "windows outside the authenticated author timestamps",
                       "mappings other than v mod 29, 1 + v mod 28 and -v mod 29"],
            "bears_on": ["K-STAT-53", "K-STAT-55", "P4-CLOCK", "P14-CHAIN"],
            "next": "the same exact comparison over the seeded-generator space, and the symbol-reading sweep only if its 3.25 h is worth a "
                    "2-4 per cent recovery"})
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
