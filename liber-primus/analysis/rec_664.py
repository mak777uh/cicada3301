"""K-STAT-46: the deficit is not carried by printed null runes, and the count says how much of it they could carry.

There are two ways a mechanism can suppress an adjacent repeat, and until now the record had no number that told
them apart:

  insertion   a null rune is printed where the repeat would appear, so the null rune F is over-represented by the
              number of suppressions. The book documents a null rune - src/lp/solve.py: only F is ever a null, a null
              F is dropped from the plaintext and does not advance the key - which is why this had to be checked;
  rejection   the key advances and nothing is printed, so the visible stream is shorter and the marginal stays uniform.

The corpus's suppressed repeats are ~359 (445 expected adjacent equal pairs at 1/29, 86 observed). The insertion model
therefore predicts F = 478 + 359 = 837 on this transcription's 13 875 runes; the measured count is 493 against a
uniform expectation of 478.4 +- 21.5. So the fixed-symbol null is excluded as the carrier of the deficit at z -16.0,
and the room left for it is small: at two sigma at most 58 of the 359 suppressions could be a printed null F, 16 per
cent, and the marginal has no room at all for the rest.

What this does not exclude, and the record must keep saying so: a *silent* symbol - one that is dropped rather than
printed, which is what V-SILENT and V-DELETE are - leaves no trace in the marginal and is untouched by this count.
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_828_f_rune_budget.json")
STAT = "2. Statistics of the corpus and what they exclude"
EID = "EXP-752-F-RUNE-BUDGET"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    exp, sd, f_obs = d["expected_per_rune"], d["sd"], d["F_observed"]
    pred = d["insertion_prediction"]
    room = f_obs - exp + 2 * sd                      # F's above expectation that two sigma still allows
    share = 100 * room / d["fires_assumed"]
    result = (
        "%d runes, %d pages: uniform expectation for any one rune is %.1f +- %.1f, and the F rune (index 0) is measured "
        "at %d, z %+.2f - indistinguishable from uniform. The insertion model, in which the documented null rune carries "
        "the deficit, needs %.0f F and is excluded at z %+.2f. The room left for printed nulls is at most %.0f of the "
        "%d suppressed repeats (%.0f per cent). Unigram chi-square %.2f on %d df; per-page F z median %+.2f, and %d of "
        "%d pages sit above expectation by more than two sigma." %
        (d["corpus_runes"], d["pages"], exp, sd, f_obs, d["z_vs_uniform"], pred, d["z_vs_insertion"], room,
         d["fires_assumed"], share, d["chi2_unigram"], d["df"],
         sorted(r["z"] for r in d["per_page"])[len(d["per_page"]) // 2],
         sum(1 for r in d["per_page"] if r["z"] > 2), d["pages"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Is the deficit carried by printed null runes - the mechanism the book itself "
                                            "documents - or by a mechanism that prints nothing at all?",
                              "--method", "analysis/lane_828_f_rune_budget.py: count every rune of the 13 875-rune unsolved "
                                          "corpus transcribed by lane 277, compare the F rune's count with the uniform "
                                          "expectation and with the insertion model's prediction (uniform expectation plus the "
                                          "359 suppressed repeats), report the unigram chi-square and the per-page F z-scores.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_828_f_rune_budget.py", "--lane", "828"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    claim = dict(
        id="K-STAT-46", section=STAT, lane="828", epistemic="established",
        text=("The deficit is not carried by printed null runes. The book documents F as its only null, so an insertion "
              "mechanism would have to print one extra F per suppressed repeat - 837 F on this transcription - while the "
              "measured count is 493 against a uniform expectation of 478.4 +- 21.5, z +0.68. That excludes the documented "
              "null as the carrier at z -16.0, and leaves room for at most 58 of the 359 suppressions (16 per cent) at two "
              "sigma. The unigram chi-square is 27.67 on 28 df and one page in sixty exceeds expectation by two sigma, so "
              "the effect is not hiding page-locally either."),
        detail=("Why established: the two accounts of the suppression differ in one observable - the marginal - and the "
                "marginal is measured to a precision of 21.5 runes, which is nine times smaller than the effect the "
                "insertion model predicts. This is also the first time the documented interrupter rule has been priced "
                "against the deficit instead of being assumed to explain it: the rule says a null F is dropped from the "
                "plaintext and does not advance the key, and if that F were *printed* the corpus would show 837 of them. "
                "What it leaves standing, and it is most of the space: a symbol that is dropped rather than printed - the "
                "V-SILENT and V-DELETE classes - is invisible here, since it never enters the marginal, and Silent.lean's "
                "bound (a printed doublet costs at least one hidden symbol) is the only constraint on those. What it also "
                "does not say: that the solved pages' null rule is wrong. It says the rule cannot be what bends the "
                "corpus's doublet count, so the rule and the deficit are two facts rather than one."),
        evidence=["analysis/lane_828_f_rune_budget.py", "analysis/lane_828_f_rune_budget.json"],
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

    row = {"id": "E44", "date": "2026-12-15", "lane": "828", "claims": ["K-STAT-46"], "experiments": [EID],
           "statistic": "the count of the F rune in the unsolved corpus, against uniform and against the insertion model's "
                        "prediction of one extra F per suppressed repeat",
           "value": "F = 493 against 478.4 +- 21.5 (z +0.68); insertion needs 837 (z -16.03); room left for printed nulls "
                    "at most 43 of 359 suppressions",
           "null": "1/29 on 13 875 runes, the unigram chi-square, and the per-page F count",
           "argument": "statistic",
           "excludes": ["a printed null rune, in particular the F the book documents, as the carrier of the doublet "
                        "deficit: the marginal has no room for it",
                        "any account in which the suppression costs a visible symbol"],
           "leaves": "silent or deleted symbols, which never enter the marginal - the V-SILENT and V-DELETE classes - and "
                     "the rejection model the screens already carry, which prints nothing",
           "bears_on": ["V-SILENT", "V-DELETE", "V-TWOLAYER", "autokey", "OTP-class"],
           "next": "the same budget applied to silence: if the suppression is a dropped symbol, the corpus is shorter than "
                   "its plaintext by ~359 runes, and the only observable that could show it is the page-length distribution "
                   "against the solved pages' own lengths at the alphabet's information rate"}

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
        subprocess.run([sys.executable, lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
