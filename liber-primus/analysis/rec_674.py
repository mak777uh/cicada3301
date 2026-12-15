"""K-STAT-50: V-SILENT as stated is refuted by the alphabet it would have had to truncate.

The closure map ranked V-SILENT second and called it "cheap and unstarted - the best value in the map": a hidden rune
between two equal ones leaves them adjacent, which is the mechanism the deficit needs, and what it asked for was "enumerate
the threshold family against the corpus and check the doublet rate and marginals it implies".

The enumeration is shorter than that, because the rule is deterministic. `silentPrint θ val` prints a symbol exactly when
`val a < θ`, so every printed symbol is below the threshold. When `val` is the symbol's own value - which is how the record
uses it, and how the Lean examples threshold it - the printed stream can use only the values 0..θ-1, and the number of
distinct values on the page is an upper bound on θ-1.

The corpus uses all 29 values, each at least 399 times: 458, 450, 455, 458, 424, 443, 438, 401, 414, 446, 471, 450, 399,
445, 458, 434, 442, 445, 439, 436, 460, 454, 492, 439, 482, 445, 448, 470, 460. So no threshold at or below 28 is
compatible: θ = 28 requires zero printed symbols at or above it and there are 460, which would need 3.55 per cent of the
corpus misread to stand, θ = 27 needs 7.18 per cent, and down the family it only gets worse. θ = 29 hides nothing, and a
mechanism that hides nothing cannot produce a deficit. The plants show the instrument is not blind - a stream actually
printed through a threshold keeps at most θ distinct values, so this is a measurement of a truncation that is not there.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_833_threshold_ceiling.json")
STAT = "2. Statistics of the corpus and what they exclude"
EID = "EXP-761-THRESHOLD-CEILING"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    c = d["corpus"]
    rows = {r["threshold"]: r for r in d["threshold_family"]}
    r28, r27 = rows[28], rows[27]
    plants = ", ".join("%d->%d values" % (p["threshold"], p["distinct_values_after"]) for p in d["plants"])

    result = (
        "Corpus %d runes, %d distinct values present, smallest per-value count %d, largest value present %d. Counts: %s. "
        "A threshold at theta prints only the values below theta, so the count of printed symbols at or above it must be "
        "zero: observed %d at theta 28 (%.2f per cent of the corpus would have to be misread), %d at theta 27 (%.2f per "
        "cent), and every lower threshold worse; theta 29 hides nothing. Plants: a stream genuinely printed through a "
        "threshold keeps at most theta distinct values (%s), so the instrument would see a truncation if one were there." %
        (c["runes"], c["distinct_values"], c["smallest_value_count"], c["largest_value_present"],
         ", ".join(str(v) for v in c["counts"]),
         r28["observed_at_or_above"], 100 * r28["misread_rate_needed_to_survive"],
         r27["observed_at_or_above"], 100 * r27["misread_rate_needed_to_survive"], plants))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Is V-SILENT - runes hidden by a value threshold - compatible with the printed "
                                            "alphabet, and if so at which thresholds?",
                              "--method", "analysis/lane_833_threshold_ceiling.py: the corpus's value histogram against the "
                                          "family of thresholds, exploiting that the rule is deterministic - a symbol at or "
                                          "above the threshold is never printed, so the number of distinct values on the "
                                          "page bounds the threshold from above; the required transcription error rate is "
                                          "reported per threshold, and four plants show that a genuinely thresholded stream "
                                          "does carry the truncation the instrument looks for.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_833_threshold_ceiling.py",
                              "--artifact", "analysis/lane_833_threshold_ceiling.json", "--lane", "833"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "V-SILENT as stated is excluded by the alphabet it would have had to truncate. A value threshold prints a symbol "
        "only when its value is below the threshold, so the printed stream can use at most the values 0..theta-1; the "
        "corpus uses all 29 values, each at least 399 times, so no threshold at or below 28 is compatible - theta 28 would "
        "require 3.55 per cent of the corpus to be misread, theta 27 7.18 per cent, and lower thresholds more - and "
        "theta 29 hides nothing, which cannot produce a deficit.")
    detail = (
        "Why this settles the class the closure map called the best value in the map. It asked for an enumeration of the "
        "threshold family against the corpus's doublet rate and marginals; the marginals settle it before the doublet "
        "rate can: a truncated alphabet of at most theta values cannot be uniform over 29, and this corpus is uniform over "
        "29 to within 1.0 (IOT x 29 = 1.000, K-STAT-01). The rule is deterministic rather than probabilistic, so the "
        "refutation does not need a null - it needs a denominator, and the denominator is the number of printed symbols "
        "the rule forbids, which is 460 at the most favourable threshold. The plants keep the negative honest: a stream "
        "actually printed through a threshold keeps exactly theta distinct values, so the instrument was capable of "
        "seeing a truncation. What survives of the family is a threshold on a value that is not the printed symbol's "
        "own - the plaintext value, the key, or a transformed symbol - and that has a free parameter per position, which "
        "makes it a container rather than a falsifiable hypothesis, the same reason V-TWOLAYER is ranked as residual. The "
        "record should stop carrying both readings under one name.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-50", "--section", STAT, "--lane", "833",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "analysis/lane_833_threshold_ceiling.py",
                              "--evidence", "analysis/lane_833_threshold_ceiling.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-50")

    row = {
        "id": "E53", "date": "2026-12-16", "lane": "833", "claims": ["K-STAT-50"], "experiments": [EID],
        "statistic": "the corpus's value histogram against the family of value thresholds, with the transcription error "
                     "rate each threshold would need in order to survive",
        "value": ("29 distinct values present, smallest per-value count 399; printed symbols at or above the threshold: "
                  "460 at theta 28 (3.55 per cent of the corpus would need to be misread), 930 at 27 (7.18 per cent), "
                  "1823 at 25, 4150 at 20, 12498 at 1; theta 29 hides nothing"),
        "null": "none needed: the rule is deterministic, so the mechanism predicts an exact zero and the denominator is the "
                "count the rule forbids; four plants confirm a thresholded stream does carry the truncation",
        "argument": "statistic",
        "excludes": [
            "V-SILENT read as a threshold on the printed symbol's own value, at every theta below 29",
            "the preserving reading of the class: theta 29 hides nothing, so it cannot be the deficit"],
        "leaves": ["a threshold on a value that is not the printed symbol's own (plaintext value, key, transformed symbol), "
                   "which has a free parameter per position and is a container rather than a hypothesis",
                   "the deletion family proper - hiding a random subset of positions - whose bound is 2d per position "
                   "with the 1.17 per cent floor of E50"],
        "bears_on": ["V-SILENT", "V-DELETE", "V-TWOLAYER"],
        "next": "state which value each surviving silent fit thresholds before it can be tested; a fit that thresholds the "
                "printed symbol is now excluded by inspection, so the next silent experiment has to be a different object",
    }

    rows_all = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows_all}:
        rows_all.append(row)
    for r in rows_all:
        if r["id"] == "E45" and "E53" not in (r.get("next") or ""):
            r["next"] = ("the threshold reading is closed in E53: a value threshold prints only values below it, the "
                         "corpus uses all 29, so only a threshold on something other than the printed symbol survives")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows_all:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
