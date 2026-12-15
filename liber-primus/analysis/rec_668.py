"""K-STAT-47: the arithmetic of neighbouring runes carries nothing beyond the deficit - and the first null said otherwise.

If the integer motif were key material, the place it would show is not the marginal (uniform, E03) but the relations
between neighbours: differences, sums, products, second differences. The first version of this lane tested them against
1/29 and read chi-square 332 on 28 df for the difference table as structure. It was not: almost the whole of that
number was the single cell d = 0 - 113 observed against 478 - which is the adjacent-repeat deficit this record measured
in June, and the product table has the same mechanical defect, since a product is zero whenever either neighbour is.

The null is therefore the model's, refitted on the same statistic: 120 simulated repair streams at the suppression that
reproduces this corpus's own doublet rate (s = 0.764 here, doublets 114 +- 12 against 113 observed). Against that,
twelve tests across four families and three statistics each put the smallest p at 0.050 - second differences landing on
a prime value - which twelve tests at that level is exactly what chance supplies.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_830_prime_arithmetic.json")
STAT = "2. Statistics of the corpus and what they exclude"
EID = "EXP-755-PRIME-ARITHMETIC"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    fams = {r["family"]: r for r in d["families"]}
    diff = fams["difference"]
    worst = min(d["families"], key=lambda r: min(r["p_chi"], r["p_prime"], r["p_max_z"]))
    result = (
        "Difference, sum, product and second-difference tables of the corpus, each against 120 simulated repair streams "
        "refitted to the corpus's own doublet rate (s = %s, doublets %s against %d observed): the difference table's "
        "chi-square is %.2f against a null of %s (p %.3f), its prime count %d against %s (p %.3f), its largest cell "
        "excess %.2f standard deviations against %s (p %.3f). The smallest p over the twelve tests is %.3f (%s). The "
        "first version of this lane used 1/29 and read the same chi-square as structure; the whole of it was the d = 0 "
        "cell, which is the repeat deficit." %
        (d["supp_fitted"], d["doublets_model"], d["doublets_observed"], diff["chi2"], diff["null_chi2"],
         diff["p_chi"], diff["prime"], diff["null_prime"], diff["p_prime"], diff["max_z"], diff["null_max_z"],
         diff["p_max_z"], min(worst["p_chi"], worst["p_prime"], worst["p_max_z"]), worst["family"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Does the integer motif leave a fingerprint in the arithmetic between "
                                            "neighbouring runes, which is the only place a marginal-uniform stream could "
                                            "hide one?",
                              "--method", "analysis/lane_830_prime_arithmetic.py: four families of relations on the printed "
                                          "order (first differences, adjacent sums, adjacent products, second differences), "
                                          "each tested three ways - chi-square on 28 df, the count landing on a prime value "
                                          "against the 10/29 of the alphabet that is prime, and the largest standardised cell "
                                          "excess - with the null supplied by 120 simulated memory-one repair streams refitted "
                                          "to the corpus's own doublet rate rather than by 1/29.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_830_prime_arithmetic.py", "--lane", "830"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    claim = dict(
        id="K-STAT-47", section=STAT, lane="830", epistemic="established",
        text=("The arithmetic between neighbouring runes carries no structure beyond the adjacent-repeat deficit. Against a "
              "null of 120 simulated repair streams refitted to the corpus's own doublet rate, four families of relations "
              "- first differences, adjacent sums, adjacent products, second differences - sit inside their null "
              "distributions on three statistics each: chi-square, the count landing on a prime value, and the largest cell "
              "excess; the smallest of the twelve p-values is 0.050. The difference table's raw chi-square of 332 on 28 df "
              "is not structure, it is the deficit: the single cell d = 0 holds 113 pairs where 1/29 predicts 478, and the "
              "model null reproduces that cell exactly."),
        detail=("Why established, and why the correction belongs in the record: the first version of this lane compared with "
                "1/29 and read chi-square 332 as a finding, which is the same defect this project has caught in other labs' "
                "nulls - a uniform null applied to a corpus whose own law is that repeats are suppressed. Refitting the null "
                "on the same statistic (s = 0.764 for the 13 875-rune transcription, doublets 114 +- 12 against 113 "
                "observed) leaves nothing, and the product family shows the same mechanical trap in a second form: a product "
                "is zero whenever either neighbour is zero, so its chi-square of 588 is expected under the null (p 0.250). "
                "What it excludes: a prime-valued key advancing over a plaintext in the printed order - the difference table "
                "would have moved and it does not - and any construction whose integer relations are visible in position. "
                "What it leaves: the same numbers as positions rather than as arithmetic, higher-order or nonlinear mixing, "
                "and any mechanism whose arithmetic sits before a permutation, which this and every other statistic on the "
                "printed order cannot see."),
        evidence=["analysis/lane_830_prime_arithmetic.py", "analysis/lane_830_prime_arithmetic.json"],
        exp=EID)

    cmd = LED + ["claim", "--id", claim["id"], "--section", claim["section"], "--lane", claim["lane"],
                 "--epistemic", claim["epistemic"], "--text", claim["text"], "--detail", claim["detail"],
                 "--experiment", claim["exp"]]
    for ev in claim["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % claim["id"])

    row = {"id": "E47", "date": "2026-12-15", "lane": "830", "claims": ["K-STAT-47"], "experiments": [EID],
           "statistic": "first differences, adjacent sums, adjacent products and second differences of the rune values, "
                        "each on three statistics",
           "value": ("difference chi-square %.2f against a null of %s (p %.3f); prime count %d against %s (p %.3f); "
                     "smallest p over twelve tests %.3f (%s)" %
                     (diff["chi2"], diff["null_chi2"], diff["p_chi"], diff["prime"], diff["null_prime"],
                      diff["p_prime"], min(worst["p_chi"], worst["p_prime"], worst["p_max_z"]), worst["family"])),
           "null": "120 simulated memory-one repair streams refitted to the corpus's own doublet rate (s = %s), not 1/29" %
                   d["supp_fitted"],
           "argument": "statistic",
           "excludes": ["a prime-valued key advancing over the plaintext in the printed order, and any construction whose "
                        "integer relations are visible in position",
                        "the reading that the difference table's raw chi-square of 332 is structure: it is the d = 0 cell, "
                        "which is the repeat deficit"],
           "leaves": "the same numbers as positions rather than as arithmetic, higher-order or nonlinear mixing, and any "
                     "arithmetic sitting before a permutation",
           "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "autokey", "OTP-class"],
           "next": "carry the corrected null into the other statistics that still use 1/29 as their comparison: E01's lag "
                   "profile and E04's bigram table are already nulled by simulations, but the prime-value counts in this row "
                   "show how easily a marginal test reads a mechanism effect as structure"}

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
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
