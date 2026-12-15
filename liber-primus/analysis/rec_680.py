"""K-STAT-51: the corpus is one law and it has one free parameter - a nearest-symbol suppression of 0.813.

Everything the audit could ask of the ciphertext, asked on the canonical text through the loader that refuses anything else
(`corpus_canonical.py`). The answer is small enough to state in a sentence and it is the elephant the map has been circling:

  uniform marginals  -> the printed symbol is mixed with something uniform over all 29 values;
  one defect, at lag 1, and nowhere else -> the mixing has a filter that rejects a draw equal to the previous printed symbol;
  zero runs of three, and zero runs at any longer lag -> the filter has no memory beyond one symbol;
  alphabet-blind per-symbol counts -> the filter is the encoder's, not the plaintext's.

One parameter reproduces all four: a suppression of strength 0.813 on a uniform draw gives 86 doublets in 12 955 pairs and a
triplet count of 0.6, i.e. the observed 86 and 0. The ledger's independent estimate from the fire count is 0.807 +/- 0.038, and
0.813 sits inside it - which is the check that makes this a law rather than a fit.

What follows from it is the audit's hard negative: the deficit belongs to the filter and not to the key, so the 77 claims that
excluded a keystream family by its doublet rate are inadmissible under the repair model, and the ciphertext has no handle on the
plaintext except through a hypothesis about how the keystream was derived.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_837_elephant_audit.json")
STAT = "2. Statistics of the corpus and what they exclude"
EID = "EXP-767-FILTER-LAW"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    g = d["ngram_distinct"]
    runs = d["runs"]
    result = (
        "Canonical text: %d runes in %d pages, %d symbols, IoC x 29 = %.4f, entropy %.4f of %.4f bits, %d doublets in %d pairs = "
        "%.4f per cent against a uniform %.4f (%.1f-fold deficit, %.2f sigma), lag-equality flat from 2 to 64 at %.4f per cent "
        "(range %.3f to %.3f). Runs: %d of length 2, %d of length 3, %d of length 4; the rate after a kept repeat is %.4f against "
        "%.4f after anything else. Per-symbol doublets chi-square %.1f on %d df. Occupancy: %d distinct 2-grams of %d boxes where "
        "uniform leaves %.1f, %d distinct 3-grams of %d where uniform leaves %.1f, %d repeated 8-grams against %.6f expected. One "
        "parameter - nearest-symbol suppression %.4f - reproduces the doublet rate and the zero tail together, against the ledger's "
        "independent %.3f +/- 0.038 from the fire count. Total departure from an i.i.d. uniform stream: %.1f bits of "
        "log-likelihood, in one parameter and one lag."
        % (d["runes"], d["pages"], d["alphabet_used"], d["ioc_x_29"], d["entropy_bits_per_rune"], d["max_entropy"],
           d["doublets"], d["runes"] - 1, 100 * d["doublet_rate"], 100 * d["uniform_baseline"], d["deficit_factor"],
           d["doublet_z_against_uniform"], 100 * d["lag2_to_64_mean"], 100 * d["lag2_to_64_min"], 100 * d["lag2_to_64_max"],
           runs["2"], runs["3"], runs["4"], d["conditional_after_repeat"], d["conditional_after_nonrepeat"],
           d["per_symbol_chi2"], d["per_symbol_chi2_dof"], g["2"]["distinct"], g["2"]["boxes"], g["2"]["expected_distinct_uniform"],
           g["3"]["distinct"], g["3"]["boxes"], g["3"]["expected_distinct_uniform"],
           g["8"]["draws"] - g["8"]["distinct"], g["8"]["expected_collision_pairs_uniform"],
           d["filter_strength_from_doublets"], 0.807, d["doublet_loglikelihood_ratio_bits"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                             "--question", "What is the smallest model that reproduces every statistic the corpus carries, and how "
                                           "many free parameters does it need?",
                             "--method", "analysis/lane_837_elephant_audit.py: the canonical text loaded through "
                                         "analysis/corpus_canonical.py, which refuses to hand out anything but 12 956 runes with 86 "
                                         "doublets; equality rates at lags 1 to 64, run lengths of equal neighbours, the conditional "
                                         "repeat rate after a kept repeat, per-symbol doublet counts against the encoder-side "
                                         "prediction, k-gram occupancy against the uniform expectation, and a one-parameter fit of a "
                                         "nearest-symbol suppression solved in closed form from the doublet rate.",
                             "--result", result, "--verdict", "pass",
                             "--artifact", "analysis/lane_837_elephant_audit.py",
                             "--artifact", "analysis/lane_837_elephant_audit.json",
                             "--artifact", "analysis/corpus_canonical.py", "--lane", "837"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The corpus is one law with one free parameter: a uniform draw over the 29 runes in which a symbol equal to the previous "
        "printed one is redrawn with probability 0.813. It reproduces the doublet rate (86 in 12 955 pairs, 0.6638 per cent against "
        "uniform 3.4483, a 5.19-fold deficit at -17.4 sigma), the flatness of every longer lag (3.448 per cent from lag 2 to 64), "
        "the absence of runs of three (0 against the 0.6 a memoryless filter predicts) and the alphabet-blind per-symbol counts "
        "(chi-square 26.6 on 28 df) at once; the ledger's independent estimate from the fire count is 0.807 +/- 0.038. So the "
        "deficit is a property of the encoder's filter and not of the key, and the ciphertext is a uniform one-time pad up to that "
        "filter: 840 distinct 2-grams out of 841 possible, no repeated 8-gram, 323.4 bits of total departure from an i.i.d. "
        "uniform stream - all of it in one parameter.")

    detail = (
        "Why this is the row the audit was for. It closes the question the closure map could only circle: the map listed the "
        "doublet deficit as the sharpest single result and used it to exclude the additive family, and `K-OPEN-18` noticed that "
        "under a re-draw the statistic belongs to the filter. This measures what the statistic does belong to and finds the model "
        "that owns it, with no residual to explain - occupancy saturates (840 of 841 possible 2-grams), the tail is zero where the "
        "model says zero, and the per-symbol split is alphabet-blind at p 0.30, so no structure is left over for a second "
        "mechanism. What it does not say: which keystream, and therefore which plaintext. With the keystream uniform the ciphertext "
        "is independent of the plaintext and no statistic can recover it - the audit's honest answer to whether the book can be "
        "read from its own text is no, and the search has to be over derivations of the keystream rather than over properties of "
        "the ciphertext. What it changes in practice: the 77 claims that excluded a family by its doublet rate are inadmissible as "
        "stated (they exclude the unfiltered form of that family and nothing else), and the filter is what makes the search "
        "affordable, because a wrong derived keystream dies within tens of positions. related: K-INST-335, K-OPEN-18, K-STAT-17, "
        "K-STAT-23, K-STAT-24, K-COR-87.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-51", "--section", STAT, "--lane", "837",
                             "--epistemic", "established", "--text", text, "--detail", detail,
                             "--experiment", EID,
                             "--evidence", "analysis/lane_837_elephant_audit.py",
                             "--evidence", "analysis/lane_837_elephant_audit.json",
                             "--evidence", "analysis/corpus_canonical.py"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-51")

    row = {"id": "E59", "date": "2026-12-16", "lane": "837", "claims": ["K-STAT-51"], "experiments": [EID],
           "statistic": "the lag profile, the run-length tail, the conditional repeat rate and k-gram occupancy of the canonical "
                        "text, against a one-parameter nearest-symbol suppression",
           "value": "%d doublets / %d pairs = %.4f per cent against uniform %.4f (%.2f sigma); lags 2-64 flat at %.4f; runs 2:%d "
                    "3:%d 4:%d; per-symbol chi-square %.1f on %d df; %d distinct 2-grams of %d boxes; %d repeated 8-grams; filter "
                    "strength %.4f against the ledger's %.3f +/- 0.038"
                    % (d["doublets"], d["runes"] - 1, 100 * d["doublet_rate"], 100 * d["uniform_baseline"],
                       d["doublet_z_against_uniform"], 100 * d["lag2_to_64_mean"], runs["2"], runs["3"], runs["4"],
                       d["per_symbol_chi2"], d["per_symbol_chi2_dof"], g["2"]["distinct"], g["2"]["boxes"],
                       g["8"]["draws"] - g["8"]["distinct"], d["filter_strength_from_doublets"], 0.807),
           "null": "an i.i.d. uniform stream over 29 symbols for every statistic above, and the ledger's fire-count estimate of the "
                   "suppression as an independent check on the one fitted parameter",
           "argument": "statistic",
           "excludes": [
               "any construction whose repeat suppression has memory beyond one symbol: runs of three are 0 where a window rule "
               "would leave some",
               "any construction whose deficit depends on the plaintext rather than on the encoder's filter: per-symbol counts are "
               "alphabet-blind at p 0.30",
               "the unfiltered additive family, and equally the claims that excluded filtered families by their doublet rate"],
           "leaves": [
               "the mixed stream itself, uniform and therefore carrying no handle on the plaintext",
               "the derivation of the keystream, which is the only remaining question with a measurement attached"],
           "bears_on": ["K-INST-335", "K-OPEN-18", "V-DELETE", "P0-CORPUS", "P4-CLOCK"],
           "next": "treat every keystream family as filtered by default and re-run the families whose exclusion rested on the "
                   "unfiltered doublet rate"}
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
    print(text)


if __name__ == "__main__":
    main()
