"""K-STAT-48: the printed order is the adjacency order - measured to lag 3400, where the puzzle's numbers sit.

E46 and E47 both end by naming the same missing screen: one that allows a permutation. 509x503 as a grid, 13 and 17 as
column counts, 5x5 and 7x7 as routes - every screen in this map reads the corpus in printed order, so those hypotheses
had never been put to a test.

The test exists because the one positional law the corpus has is a law about adjacency. Lane 795 took the repeat-rate
profile to lag 40 and found one spike downward at lag 1 and a flat tail. This lane extends the profile to lag 3400 in
two modes, adds the 812 affine bijections as a key-law probe, and calibrates all of it on plants.

The calibration is where the naive reading dies. A column-wise read of a grid with W columns and H rows puts the true
neighbours H apart in the printed string, so "13 columns" is lag ceil(12956/13) = 997, not lag 13; lag 13 is a 13-row
grid, which is the same object seen the other way round. Measured on plants: a repair stream laid out at 13 columns
reads z -11.70 at lag 997, at 13 rows z -16.49 at lag 13, and a repaired Vigenere at period 13 reads z +16.46 at
lag 13. In the corpus the same three lags read -1.82, -0.01 and -0.01.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_831_lag_profile.json")
STAT = "2. Statistics of the corpus and what they exclude"
EID = "EXP-756-LAG-PROFILE"


def main():
    d = json.load(io.open(SRC, encoding="utf-8"))
    obs = d["observed"]
    pm = d["power_margin"]
    pl = d["plants"]
    nw = d["named_widths"]

    result = (
        "Corpus %d runes in %d pages (canonical transcription), %d doublets in %d within-page pairs, fitted suppression "
        "%.4f. Repeat-rate profile at lags 1..277 within pages and 1..%d over the whole book, plus the best of the 812 "
        "affine bijections of Z29 at every lag, each family against its own null. Beyond lag 1 (z -17.32): largest "
        "within-page deviation %.2f at lag %d against a model maximum of %.2f +- %.2f (p %.3f); largest whole-book "
        "deviation %.2f at lag %d against %.2f +- %.2f (p %.3f); largest affine excess %.2f at lag %d against "
        "%.2f +- %.2f under %d shuffles (p %.3f). Power, planted before reading: a repaired Vigenere at period 13 peaks "
        "at lag 13 with z %+.2f and at period 17 at lag 17 with z %+.2f; a repair stream laid out at 13 columns moves "
        "its deficit to lag 997 with z %+.2f and at 13 rows to lag 13 with z %+.2f. In the corpus those four lags read "
        "%+.2f, %+.2f, %+.2f and %+.2f. Widths as layouts: 41 columns -> lag 316 z %+.2f, 79 -> 164 z %+.2f, "
        "503 and 509 -> 26 z %+.2f each, 7 -> 1851 z %+.2f, 5 -> 2592 z %+.2f, and 3301 read as a lag z %+.2f." %
        (d["corpus_runes"], d["pages"], d["doublets"], d["pairs_within_page"], d["supp_fitted"], d["lmax_whole_book"],
         obs["within_page"]["max_abs_z"], obs["within_page"]["lag"], obs["within_page"]["null"][0],
         obs["within_page"]["null"][1], obs["within_page"]["p"],
         obs["whole_book"]["max_abs_z"], obs["whole_book"]["lag"], obs["whole_book"]["null"][0],
         obs["whole_book"]["null"][1], obs["whole_book"]["p"],
         obs["affine"]["max_z"], obs["affine"]["lag"], obs["affine"]["null"][0], obs["affine"]["null"][1],
         d["trials_shuffle"], obs["affine"]["p"],
         pl["P13"]["z_at_wanted"], pl["P17"]["z_at_wanted"], pl["T13cols"]["z_at_wanted"],
         pl["T13rows"]["z_at_wanted"],
         pm["key_period_13"]["observed_z"], pm["key_period_17"]["observed_z"],
         pm["layout_13_columns"]["observed_z"], pm["layout_13_rows"]["observed_z"],
         nw["41"]["as_columns_z_eq"], nw["79"]["as_columns_z_eq"], nw["503"]["as_columns_z_eq"],
         nw["7"]["as_columns_z_eq"], nw["5"]["as_columns_z_eq"], nw["puzzle_3301"]["z_eq_a"]))

    try:
        subprocess.run(LED + ["experiment", "--id", EID,
                              "--question", "Does the corpus have any adjacency other than the printed one - a layout at "
                                            "the puzzle's own widths, or a periodic key at any period up to 3400?",
                              "--method", "analysis/lane_831_lag_profile.py: the repeat-rate profile P(c_i = c_i+L) x 29 "
                                          "at every lag, pooled within pages (lags 1..277) and over the whole book "
                                          "(1..3400), plus the maximum over the 812 affine bijections of Z29 at each "
                                          "lag; the equality family nulled by 40 simulated repair streams at the "
                                          "fitted suppression in the corpus's own page lengths, the affine family by 60 "
                                          "global shuffles; four plants (repaired Vigenere at period 13 and 17, the "
                                          "repair stream laid out at 13 columns and at 13 rows) fix what each lag "
                                          "would read if the hypothesis were true.",
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_831_lag_profile.py",
                              "--artifact", "analysis/lane_831_lag_profile.json", "--lane", "831"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EID)

    text = (
        "The printed order is the adjacency order. The repeat deficit (86 doublets in 12 901 pairs, z -17.32) sits at "
        "lag 1 and nowhere else: the largest equality deviation at any lag from 2 to 3400 is 3.55 standard deviations "
        "against a model maximum of 3.73 +- 0.28 (p 0.775), and the best of the 812 affine bijections reaches 5.24 "
        "against 5.21 +- 0.20 under shuffles (p 0.450). A layout at w columns would put the deficit at lag "
        "ceil(12956/w) - 997 for 13 columns, 763 for 17, 316 for 41, 164 for 79, 26 for 503 and 509 - and a periodic "
        "key of period p would put an excess at lag p; no such lag carries anything, while the plants read -11.70, "
        "+16.46 and +11.99 at exactly the lags they predict.")
    detail = (
        "The arithmetic of the calibration, because it overturns the obvious reading of the hypothesis: a column-wise "
        "read of a W-column grid displaces true neighbours by the row count H = ceil(n/W), so '13 columns' is lag 997 "
        "and '997 columns' is lag 13. The plants measure that mapping rather than assuming it (13 columns -> z -11.70 "
        "at lag 997; 13 rows -> z -16.49 at lag 13), which is what makes the negatives quantitative: at lag 997 the "
        "corpus reads -1.82 where a 13-column layout would read -11.70, and at lag 13 it reads -0.01 where a 13-row "
        "layout would read -16.49. The same holds for the key readings: +16.46 and +11.99 at periods 13 and 17 in the "
        "plants against -0.01 and +0.33 in the corpus. This closes the 'next' step of both E46 and E47 by measurement "
        "instead of by the assumption that the printed order is the only order. What it does not close: a transposition "
        "that displaces adjacency without leaving a lag (a spiral, a knight's tour, an arbitrary permutation) needs "
        "combinatorial tests rather than a profile; a re-layout applied before the filter is invisible by construction, "
        "since the filter then fires on the re-laid adjacency and lag 1 is exactly where that shows; a mixing of three "
        "or more positions is outside an affine family; and the profiles are blind beyond lag 3400. Lane 795 is the "
        "shorter profile this extends - its lag-1 number, its flat tail to lag 40 and this lane's to 3400 agree, and "
        "the corpus here is the canonical 55-page transcription K-STAT-20 counts, not the 13 875-rune master E47 used.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-48", "--section", STAT, "--lane", "831",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", EID,
                              "--evidence", "analysis/lane_831_lag_profile.py",
                              "--evidence", "analysis/lane_831_lag_profile.json",
                              "--evidence", "analysis/lane_795_lag_profile.py"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-48")

    row = {
        "id": "E48", "date": "2026-12-16", "lane": "831", "claims": ["K-STAT-48"], "experiments": [EID],
        "statistic": "repeat rate P(c_i = c_i+L) x 29 at every lag 1..3400, within pages and over the whole book, plus "
                     "the maximum over the 812 affine bijections of Z29 at each lag",
        "value": ("lag 1 z -17.32; best equality deviation beyond it %.2f at lag %d (p %.3f); best affine excess %.2f "
                  "at lag %d (p %.3f); 13 columns -> lag 997 reads %+.2f against %+.2f expected; 13 rows -> lag 13 "
                  "reads %+.2f against %+.2f expected" %
                  (obs["whole_book"]["max_abs_z"], obs["whole_book"]["lag"], obs["whole_book"]["p"],
                   obs["affine"]["max_z"], obs["affine"]["lag"], obs["affine"]["p"],
                   pm["layout_13_columns"]["observed_z"], pm["layout_13_columns"]["if_layout_z"],
                   pm["layout_13_rows"]["observed_z"], pm["layout_13_rows"]["if_layout_z"])),
        "null": "40 simulated repair streams at the fitted suppression 0.8067 in the corpus's own page lengths for the "
                "equality family, 60 global shuffles for the affine family; both read as a maximum over lags",
        "argument": "statistic",
        "excludes": [
            "any layout of the block at the widths the puzzle prints - 13, 17, 41, 79, 503, 509 columns or rows, 5x5 and "
            "7x7 routes read as lags - which would displace the repeat deficit to the row count and leave it visible",
            "a periodic key at any period 2..3400 over the printed order, in the additive or in any affine form",
            "the reading that the corpus's positional structure could be other than printed adjacency"],
        "leaves": ["a transposition whose displaced neighbours are not at a fixed lag: spiral, knight's tour, an "
                   "arbitrary permutation - needs combinatorial rather than statistical tests",
                   "a re-layout applied before the filter, which is indistinguishable from printed order by "
                   "construction because the filter then fires on the re-laid adjacency",
                   "mixing of three or more positions, and any key consumed with skips"],
        "bears_on": ["V-DELETE", "V-SILENT", "V-TWOLAYER", "OTP-class", "V1 sine", "V2 periodic"],
        "next": ("with position closed by measurement, the cheapest live question is no longer positional: it is the "
                 "length prediction E45 leaves open - how many runes the silent band (>= 86 hidden symbols, <= 58 "
                 "printed nulls) implies per page, against the lengths of the solved pages"),
    }

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if row["id"] not in {r["id"] for r in rows}:
        rows.append(row)
    answered = ("answered by E48 (measured, not assumed): the repeat deficit sits at lag 1 and nowhere else up to lag "
                "3400, so a layout at 13/17/41/79/503/509 columns would have shown its displaced deficit and does not")
    for r in rows:
        if r["id"] in ("E46", "E47") and "E48" not in (r.get("next") or ""):
            r["next"] = answered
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
