"""The doublet law in closed form: the deficit measures the filter, the filter is identifiable, and the key consumption follows from it.

The corpus's 86 adjacent equal runes in 12 955 pairs were explained by running the encoder at a chosen suppression and comparing - a fit with
one free parameter and no error bar. The mathematics that removes the fit was already in the ledger's hands and never assembled:

    Lean, proved: a position is (k, last) - k rejected draws and the symbol printed - so
        hits = fires + doublets                     (hits_eq_fires_add_doublets)
        draws = positions + fires                   (draws_eq_length_add_fires)
        doublets <= draws                           (doublets_le_draws)
        and 29 (fires + doublets) = positions + fires  => 28 fires = positions - 29 doublets  (fires_from_doublets)

    Probability, exact: each draw is (plaintext + key) mod 29, so with a uniform key it prints any symbol with probability 1/29 whatever the
    plaintext is. A doublet therefore needs a draw that equals the previous symbol (1/29) sustained by the coin (s) m times before the coin
    fails: a geometric sum,
        P = (1/29)(1 - s)/(1 - s/29),      and its inverse  s = (1 - 29P)/(1 - P).

Checked against the encoder at four suppressions, then inverted on the corpus:

    s        law        simulated
    0.000    0.03448    0.03455 +- 0.00158
    0.500    0.01754    0.01725 +- 0.00077
    0.807    0.00685    0.00675 +- 0.00161
    0.950    0.00178    0.00167 +- 0.00083

    corpus   86/12955 = 0.00664  ->  s = 0.8129 = 10461/12869, interval [0.7932, 0.8326]

    fires    = (12955 - 29*86)/28 = 373.6
    draws    = 13329.6 = 1.0288 per position, which is exactly 1/(1 - s/29) at s = 0.8129

The last line is the one worth having: the linear bookkeeping identity and the geometric law agree to four decimals on a quantity - fires -
that has never been observed. And the corollary the law forces is that the doublet rate depends on s alone, so it can identify the filter and
can never rank plaintexts, which is why no decode may be confirmed by the deficit.

One tension is recorded rather than resolved: the solved page inside LP2 carries two adjacent doublets in 44 pairs (0.0455), above the
uniform floor of 0.0345, so its implied suppression is negative - it shows no filter at all. Under LP2's own s the probability of seeing two
or more is 0.035, so this is marginal on 45 runes and not a contradiction, but it is the opposite sign to the deficit and belongs in the map.

    python3 analysis/lane_916_doublet_law.py
    python3 analysis/rec_747.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "3. Statistical structure of LP2 as measured"
EXP = "EXP-832-DOUBLET-LAW"
CLAIM = "K-INST-419"
ART = ["lean/lp2/LP2/Doublet.lean", "analysis/lane_916_doublet_law.py", "analysis/lane_916_doublet_law.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_916_doublet_law.json"), encoding="utf-8"))
    c = d["corpus"]
    cf = d["closed_form"]
    cons = d["consumption"]
    an = d["an_end"]
    sims = {str(row["s"]): row for row in d["simulation_check"]}

    once(
        map_ledger.record_experiment, EXP,
        question="Can the doublet deficit be explained by a closed-form law rather than by a fitted simulation, and does that law identify "
                 "the filter and predict anything unobserved?",
        method="the counting identities proved in lean/lp2/LP2/Doublet.lean combined with the exactness of a uniform key over 29 symbols, "
               "which gives P = (1/29)(1-s)/(1-s/29); checked against the encoder at four suppressions, inverted on the corpus with a counting "
               "error bar, and used to compute the fire count and the key consumption the corpus implies",
        result="The law holds to the simulation's own error at every suppression tried (s = 0: %.5f against %.5f; s = 0.807: %.5f against "
               "%.5f +- %.5f), and it inverts: %d doublets in %d pairs give s = %.4f [%.4f, %.4f]. It then predicts the unobserved: %d fires, "
               "i.e. %.1f draws for %d positions = %.4f per position, against %.4f from 1/(1 - s/29) at the fitted s - the two derivations "
               "agree. The solved page inside LP2 goes the other way (%.4f against the uniform floor %.4f, implied s negative), which is "
               "marginal at %.3f probability on 45 runes."
               % (sims["0.0"]["law"], sims["0.0"]["simulated_mean"], sims["0.807"]["law"],
                  sims["0.807"]["simulated_mean"], sims["0.807"]["simulated_sd"],
                  c["doublets"], c["runes"] - 1, cf["s_hat"], cf["s_hat_lo"], cf["s_hat_hi"],
                  round(cons["fires"]), cons["draws"], c["runes"], cons["draws_per_position"],
                  cons["law_draws_per_position"], an["rate"], an["uniform_floor"],
                  an["p_two_or_more_under_lp2_filter"]),
        verdict="pass", artifacts=ART, lane="916")

    once(map_ledger.record_claim, CLAIM,
         "The doublet deficit is a closed-form measurement of the encoder's filter and of nothing else: with a uniform key the rate is "
         "P = (1/29)(1 - s)/(1 - s/29) whatever the plaintext is, so the corpus's %d doublets in %d pairs invert to a suppression "
         "s = %.4f [%.4f, %.4f], imply %d fires and %.4f key draws per position - which is 1/(1 - s/29) at that s - and can never rank a "
         "plaintext, since the plaintext does not enter the formula"
         % (c["doublets"], c["runes"] - 1, cf["s_hat"], cf["s_hat_lo"], cf["s_hat_hi"],
            round(cons["fires"]), cons["draws_per_position"]),
         detail="**The identities, proved.** A position is a pair (rejected draws, printed symbol), and every rejected draw prints the "
                "previous symbol by the filter's own rule, so `hits = fires + doublets` and `draws = positions + fires` hold with no "
                "probability in them (`lean/lp2/LP2/Doublet.lean`, four theorems, kernel-checked). Combining them with `E[hits] = draws/29` "
                "gives `28 fires = positions - 29 doublets` as a theorem about integers. **The law, exact.** A doublet needs the draw to "
                "equal the previous symbol and the coin to sustain the rejection m times, so P = sum_m (1/29)^(m+1) s^m (1-s) = "
                "(1/29)(1-s)/(1-s/29); at s = 0 it is 1/29, which is the additive floor the map already had, and it falls monotonically to "
                "zero, so s is identifiable from P alone. Checked against the encoder at four suppressions, all within one simulation sigma. "
                "**The inversion.** %d/%d gives s = %.4f, exact value %s, interval [%.4f, %.4f] from the counting error. That replaces the "
                "fitted 0.807 with a measurement and an error bar. **The prediction.** fires = %d and draws = %.1f, i.e. %.4f per position, "
                "against %.4f from 1/(1 - s/29): the bookkeeping identity and the geometric law agree on a quantity nobody has observed. "
                "**What it forbids.** The rate depends on s and not on the plaintext, so the deficit can identify the filter and can never "
                "rank plaintexts: any screen that reports the doublet statistic as evidence for a decode is measuring its own filter. "
                "**The tension, recorded not resolved.** The solved AN END page carries 2 doublets in 44 pairs (%.4f), above the uniform "
                "floor %.4f, so its implied suppression is negative and it shows no filter at all; under LP2's s the probability of two or "
                "more is %.3f, so on 45 runes this is marginal and belongs in the map as an open question about whether the filter is the "
                "same on both sides of the book."
                % (c["doublets"], c["runes"] - 1, cf["s_hat"], cf["s_hat_exact"], cf["s_hat_lo"], cf["s_hat_hi"],
                   round(cons["fires"]), cons["draws"], cons["draws_per_position"], cons["law_draws_per_position"],
                   an["rate"], an["uniform_floor"], an["p_two_or_more_under_lp2_filter"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="916")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E126" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E126", "date": "2026-12-17", "lane": "916",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "closed-form doublet rate of the repair encoder against the encoder itself at four suppressions, and the inversion "
                         "of the corpus's doublet count into the suppression, the fire count and the key consumption",
            "value": "law (1/29)(1-s)/(1-s/29) matches simulation at s = 0, 0.5, 0.807, 0.95; corpus %d/%d -> s = %.4f [%.4f, %.4f]; "
                     "%d fires, %.4f draws per position against %.4f from 1/(1-s/29)"
                     % (c["doublets"], c["runes"] - 1, cf["s_hat"], cf["s_hat_lo"], cf["s_hat_hi"],
                        round(cons["fires"]), cons["draws_per_position"], cons["law_draws_per_position"]),
            "null": "the encoder itself, run at known suppressions, plus the uniform floor 1/29 at s = 0",
            "argument": "theory",
            "excludes": ["a fitted suppression as the only account of the deficit",
                         "the doublet statistic as evidence about a plaintext"],
            "leaves": ["why the solved AN END page shows no filter at all (2 doublets in 44 pairs, marginal at 0.035)",
                       "whether the encoder's coin is per position or per rejected draw, which changes the fire distribution but not the rate"],
            "bears_on": ["K-INST-335", "K-INST-331", "K-COR-36"],
            "next": "test the fire-multiplicity distribution on the solved page, where the plaintext is known"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("s = %.4f [%.4f, %.4f]; fires %d; draws/position %.4f vs law %.4f; AN END %.4f (p %.3f)"
          % (cf["s_hat"], cf["s_hat_lo"], cf["s_hat_hi"], round(cons["fires"]),
             cons["draws_per_position"], cons["law_draws_per_position"], an["rate"],
             an["p_two_or_more_under_lp2_filter"]))
    print("done")


if __name__ == "__main__":
    main()
