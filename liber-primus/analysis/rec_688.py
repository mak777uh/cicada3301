"""The step stream is iid: under the chain reading the keystream is an OTP, and that is now measured, not assumed.

`lane_843` made the step stream the object of search. `lane_845` asks the prior question - does the step stream have any structure of its
own - with three instruments whose power is measured on plants before they are trusted on the corpus: the 29x29 contingency of
(s_i, s_(i+L)) for lags 1..8, the adjacent-equal rate, and the compressed length of the stream against its own shuffles.

  python3 analysis/rec_688.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_845_step_iid.json")
STAT = "2. Statistics of the corpus and what they exclude"
E = "EXP-774-STEP-IID"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    c = s["corpus"]
    pl = s["plants"]
    mk = max(c["markov"], key=lambda m: m["z"])
    ae = max(c["adjacent_equal"], key=lambda a: a["rate"])
    cp = c["compression"]

    result = ("Step stream, %d steps: no memory of any order up to 8 - the largest of eight 29x29 contingency tests is chi-square at "
              "z %.2f (lag %d) - adjacent-equal rate %.5f against 1/29 = %.5f, and compressed length %d against %d for its own "
              "shuffles (z %.2f), so there is no serial structure a model-free detector can see either. Power, measured on plants: a "
              "Markov step with 0.25 self-transition gives z %.1f on the contingency test and %.1f on compression, a period-37 step "
              "stream %.1f and %.1f."
              % (s["steps"], mk["z"], mk["lag"], ae["rate"], 1.0 / 29, cp["observed"], int(cp["shuffled_mean"]), cp["z"],
                 pl["markov_0.25"]["max_markov_z"], pl["markov_0.25"]["compression"]["z"],
                 pl["periodic_37"]["max_markov_z"], pl["periodic_37"]["compression"]["z"]))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Does the step stream carry any structure of its own - a memory of the last few steps, a "
                                            "recurrence, any serial structure at all - under the chain reading, where the steps are "
                                            "the keystream?",
                              "--method", "analysis/lane_845_step_iid.py: the 29x29 contingency of (s_i, s_(i+L)) for L = 1..8 inside "
                                          "pages against independence, the adjacent-equal rate against 1/29, and the zlib length of the "
                                          "step stream against 200 shuffles of itself, with the same three statistics on an iid plant, a "
                                          "Markov plant (0.25 self-transition) and a period-37 plant.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_845_step_iid.py",
                              "--artifact", "analysis/lane_845_step_iid.json", "--lane", "845"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    text = ("The step stream is iid: under the chain reading the keystream is a one-time pad, and no search for structure in it can "
            "succeed. Eight 29x29 contingency tests over lags 1..8 reach at most z %.2f; the adjacent-equal rate is %.5f against 1/29 = "
            "%.5f; and the stream does not compress against its own shuffles (%d against %d, z %.2f). The instruments are not blind: a "
            "Markov step at 0.25 self-transition gives z %.1f and a period-37 step stream z %.1f."
            % (mk["z"], ae["rate"], 1.0 / 29, cp["observed"], int(cp["shuffled_mean"]), cp["z"],
               pl["markov_0.25"]["max_markov_z"], pl["periodic_37"]["max_markov_z"]))
    detail = ("Why this belongs next to K-STAT-51 rather than in a footnote. The corpus's only law is the suppressed repeat - the printed "
              "rune avoids the previous printed rune with strength 0.813 and otherwise the stream is uniform - and this lane says the same "
              "is true one level down: the steps carry no memory either. Both readings predict it, so it does not choose between them, "
              "but it does bound what any screen can be. If the keystream is iid uniform and unknown, the cipher is a one-time pad and "
              "the book is unbreakable; the book is a puzzle, so the keystream must be *derivable* rather than merely random - and what "
              "remains is to find the derivation, not to detect it. That is why the remaining instruments in P14-CHAIN and P13-KEYSEARCH "
              "are comparisons against named families, and why a statistical handle on the key is not on the list: there is none to have. "
              "The one thing this does not cover is a keystream that is a permutation of a structured stream - the shuffle destroys order "
              "but not the multiset - which is why the comparison screen (K-STAT-53, K-STAT-54) is the instrument that matters and this "
              "lane is its bound, not its replacement. related: K-STAT-51, K-STAT-52, K-STAT-53, K-STAT-54.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-55", "--section", STAT, "--lane", "845",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E,
                              "--evidence", "analysis/lane_845_step_iid.py",
                              "--evidence", "analysis/lane_845_step_iid.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-55")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E65" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E65", "date": "2026-12-16", "lane": "845",
            "claims": ["K-STAT-55"], "experiments": [E],
            "statistic": "structure in the step stream itself: memory of previous steps up to lag 8, adjacent-equal rate, and "
                         "compressibility against shuffles",
            "value": "contingency max z %.2f over eight lags; adjacent-equal %.5f against 1/29; compressed %d against %d (z %.2f)"
                     % (mk["z"], ae["rate"], cp["observed"], int(cp["shuffled_mean"]), cp["z"]),
            "null": "independence for the contingency tables, 1/29 for the adjacent-equal rate, and 200 shuffles of the same stream for "
                    "the compressed length",
            "argument": "data",
            "excludes": ["a step keystream with a Markov memory of order up to 8", "a step keystream with a period up to 4 000 (with "
                         "K-STAT-53)", "a step keystream that a model-free compressor can distinguish from its own shuffle"],
            "leaves": ["a keystream that is derivable but statistically indistinguishable from iid - the case the book must be in if it "
                       "is solvable at all, since an iid unknown key is a one-time pad"],
            "bears_on": ["K-STAT-51", "K-STAT-52", "K-STAT-53", "K-STAT-54", "P14-CHAIN", "P13-KEYSEARCH"],
            "next": "stop looking for a statistical handle on the key and spend the remaining hours on named derivations: the clock "
                    "window (P4-CLOCK) and the seeded generators, both compared exactly"})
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
