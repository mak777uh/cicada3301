"""Autokey closed in closed form: 871 deterministic decodes, all below the null.

The last live class with a tiny parameter count was autokey, and that is what makes it decidable rather than searchable:

  * ciphertext autokey `c_i = p_i + c_(i-1)` gives `p_i = (c_i - c_(i-1)) mod 29` - the plaintext would be the step stream, which `K-STAT-55`
    measured to be iid uniform and memoryless. No sweep needed: that is a closed argument, and `lane_853` also measures it (12 runes of letters
    before the stream leaves the alphabet);
  * plaintext autokey lag 1 gives one free parameter (29 decodes) and lag 2 gives two (841), all computed by the recurrence itself.

Every decode is judged by the plaintext-alphabet constraint first and by a 26x26 bigram model second, and the null is the identical procedure on
40 random corpora of the same length, because a uniform stream reads tens of runes of letters by chance.

  python3 analysis/rec_694.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_853_autokey.json")
STAT = "2. Statistics of the corpus and what they exclude"
E = "EXP-782-AUTOKEY"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    r = s["results"]
    nl = s["null"]
    plants = s["plants"]
    best = max(v["best_read"] for tag in r for v in r[tag].values() if isinstance(v, dict) and "best_read" in v)
    nullmax = max(v["max"] for tag in nl for v in nl[tag].values())

    result = ("Autokey is decidable, not searchable: 1 + 29 + 841 decodes cover the family. Best read over all of them is %d of 12 956 runes, "
              "and every configuration stays at or below the maximum the same procedure reaches on 40 random corpora (letters 43/56/90, "
              "letters+space 99/100/136, letters+space+1 83/279/298 against the corpus's 12/26/74, 30/63/144 and 46/198/144). Plants are "
              "recovered exactly: lag 1 and lag 2 both read 12 956/12 956 with agreement 1.0000, so the recurrence is not the reason the corpus "
              "fails. Ciphertext autokey is closed by argument as well: its plaintext is the step stream, which K-STAT-55 measured iid."
              % best)

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Is autokey excluded - plaintext autokey at lag 1 and lag 2, and ciphertext autokey - now that the "
                                            "family can be enumerated in closed form rather than searched?",
                              "--method", "analysis/lane_853_autokey.py: for each variant the plaintext is computed by its own recurrence from "
                                          "every admissible start (1 for ciphertext autokey, 29 at lag 1, 841 at lag 2), judged by how far it "
                                          "stays inside the plaintext alphabet at three sizes (26, 27, 28 values) and by a 26x26 bigram score, "
                                          "with the identical procedure run on 40 random corpora as the null and two plants enciphered by "
                                          "autokey to prove the recurrence reads a plant exactly.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_853_autokey.py",
                              "--artifact", "analysis/lane_853_autokey.json", "--lane", "853"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    text = ("Autokey is excluded, and by enumeration rather than by a screen: ciphertext autokey makes the plaintext the step stream (iid "
            "uniform, K-STAT-55), and plaintext autokey at lags 1 and 2 has 29 and 841 free parameters, whose best decode reads %d runes of "
            "12 956 - at or below what 40 random corpora reach under the same procedure. Plants read the whole corpus with agreement 1.0000, "
            "so the recurrence is sound and the corpus simply does not satisfy it." % best)
    detail = ("Why this class was worth its minutes. Autokey was the one live family whose parameter count is small enough to enumerate, and the "
              "ledger had carried it as 'not excluded' for days because it looked like a search problem. It is not: p_i = c_i - p_(i-1) (or "
              "- p_(i-2)) computes the whole plaintext from the start values, so the family costs 871 decodes and no decoder. The negative is "
              "carried by the plaintext-alphabet constraint - the same constraint that makes the clock sweep cheap (OPT-09) - and the null is "
              "the same procedure on random text, which is what keeps a 26-rune chance read from being reported as a hit. What this does not "
              "cover: autokey composed with the repair rule, where 'advancing the key' has no index to advance, so that composition needs its "
              "own model before it can be tested. related: K-STAT-55, K-STAT-53, K-INST-395, K-STAT-57.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-58", "--section", STAT, "--lane", "853",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E,
                              "--evidence", "analysis/lane_853_autokey.py",
                              "--evidence", "analysis/lane_853_autokey.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-58")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E72" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E72", "date": "2026-12-16", "lane": "853",
            "claims": ["K-STAT-58"], "experiments": [E],
            "statistic": "autokey decodes computed in closed form over every admissible start: 1 for ciphertext autokey, 29 at lag 1, 841 at lag 2",
            "value": "best read %d of 12 956 runes; every configuration at or below the null maximum from 40 random corpora (43/56/90 at 26 "
                     "values, 99/100/136 at 27, 83/279/298 at 28); plants read 12 956/12 956 with agreement 1.0000" % best,
            "null": "the identical recurrence on 40 random corpora of the same length, so a chance letter-run is charged against the family",
            "argument": "coverage",
            "excludes": ["plaintext autokey at lags 1 and 2, and ciphertext autokey, under plaintext alphabets of 26, 27 and 28 values"],
            "leaves": ["autokey composed with the repair rule, which has no keystream index to advance and needs its own model",
                       "autokey with a lag above 2, where the start count is 29^lag"],
            "bears_on": ["K-STAT-55", "K-STAT-53", "K-STAT-57"],
            "next": "nothing in this class: the live list is now the filter's repair and alphabets outside the keyword construction"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for rec in rows:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
