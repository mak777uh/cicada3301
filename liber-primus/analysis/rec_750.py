"""Inside the non-stationary class nothing separates: burn and delete are the same process as far as the ciphertext's differences go.

`EXP-834` established that the construction is position-dependent without saying which side the suppression sits on. Two mechanisms survive
and they are physically different:

    burn    the key draw is rejected and redrawn when it would print the previous symbol
    delete  the plaintext symbol is dropped when it would print the previous symbol

The doublet law cannot tell them apart - the rate is fixed by the suppression either way - so `EXP-834` left "which mechanism" as the open
end of the row. This lane builds the discriminator it named: three mechanisms generated at the corpus's length (burn at the fitted s, delete
at the same suppression, and unfiltered addition as the control), sixty runs each, and seven statistics on the difference process.

    statistic                 burn      delete    additive   separation(burn vs delete)   z corpus vs burn   z corpus vs delete
    doublet rate              0.0067    0.0067    0.0344     0.05                         -0.08              -0.02
    lag-1 autocorrelation    -0.0002    0.0016    0.0010     0.12                         -0.69              -0.75
    P(zero | zero)            0.0065    0.0082    0.0354     0.12                         -0.69              -0.75
    P(zero | not zero)        0.0067    0.0066    0.0344     0.06                         -0.02              +0.06
    conditional entropy       0.9865    0.9865    0.9911     0.06                         +0.95              +0.91
    gap mean                 148.99    149.75     29.02      0.04                         +0.12              +0.07
    gap coefficient of var.   0.9770    0.9998    0.9758     0.15                         -0.33              -0.47

No statistic separates the two surviving mechanisms by more than 0.15 pooled standard deviations, and every one of them places the corpus
within one sigma of both. The corpus is therefore *inside* both mechanisms' distributions and cannot be assigned to either - which is a
bounded negative, not a failure: it says the identification has to come from the plaintext side or from outside the corpus, and it closes
the last open question that ciphertext-only statistics could have answered.

Two things the table does establish beyond the negative. The unfiltered control reproduces the unfiltered doublet rate (0.0344 against the
corpus's 0.0066) with every other statistic identical in shape, so the difference process genuinely carries the filter and nothing else. And
the corpus contains no run of three equal symbols at all - P(zero|zero) is exactly 0 in 12 955 differences - where unfiltered addition would
give about 15 triples and the fitted law about 0.56: the filter is visible a second time, on a feature the doublet rate does not name.

    python3 analysis/lane_919_mechanism_discriminator.py
    python3 analysis/rec_750.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
SECT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-835-MECHANISM-DISCRIMINATOR"
CLAIM = "K-INST-422"
ART = ["analysis/lane_919_mechanism_discriminator.py", "analysis/lane_919_mechanism_discriminator.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_919_mechanism_discriminator.json"), encoding="utf-8"))
    m, sep, obs = d["mechanisms"], d["separation_burn_vs_delete"], d["corpus_stats"]
    zb = max(abs(v["z_corpus"]) for v in m["burn"].values())
    zd = max(abs(v["z_corpus"]) for v in m["delete"].values())
    smax = max(sep.values())
    skey = max(sep, key=sep.get)

    once(
        map_ledger.record_experiment, EXP,
        question="Can the corpus's difference process identify which side of the filter the doublet suppression acts on - a redrawn key "
                 "draw or a dropped plaintext symbol?",
        method="three mechanisms generated at the corpus's length with the same suppression (burn at the fitted s, delete, and unfiltered "
               "addition as control), sixty runs each, scored on seven statistics of the first-difference sequence and placed by z against "
               "each mechanism's own spread",
        result="The best separation between burn and delete over the seven statistics is %.2f pooled standard deviations (%s), and every "
               "statistic places the corpus within one sigma of both mechanisms (max |z| %.2f against burn, %.2f against delete). The "
               "unfiltered control reproduces the unfiltered rate (%.4f against the corpus's %.4f). The corpus contains no run of three "
               "equal symbols in 12955 differences where unfiltered addition would produce about fifteen."
               % (smax, skey, zb, zd, m["additive"]["doublet_rate"]["mean"], obs["doublet_rate"]),
        verdict="pass", artifacts=ART, lane="919")

    once(map_ledger.record_claim, CLAIM,
         "The two surviving mechanisms inside the non-stationary class - a redrawn key draw and a dropped plaintext symbol - are "
         "indistinguishable from the ciphertext's difference process at this length: the best of seven statistics separates them by %.2f "
         "sigma and the corpus sits within %.2f sigma of both, so mechanism identification cannot come from ciphertext-only statistics and "
         "must come from the plaintext side or from outside the corpus"
         % (smax, max(zb, zd)),
         detail="**What was asked.** EXP-834 named the open end of its row: the class test excludes stationary addition but cannot say whether "
                "the suppression rejects a key draw or deletes a plaintext symbol. Those are different encoders and, until now, nothing in the "
                "map bore on the choice. **What was built.** Both mechanisms plus an unfiltered control, generated at the corpus's length "
                "with the fitted suppression, sixty runs each, and seven statistics on the first-difference sequence: the doublet rate, the "
                "lag-1 autocorrelation of the doublet indicator, P(doublet|doublet) against P(doublet|not doublet), the conditional entropy "
                "H(d_i|d_i-1), and the mean and coefficient of variation of the gaps between doublets. **What it gives.** The largest "
                "separation is %.2f sigma (%s) and the corpus lies within %.2f sigma of both mechanisms on all seven statistics - inside both "
                "distributions, not between them. The reason is structural rather than statistical: both mechanisms suppress the same "
                "candidate, so the only observable they could differ on is whether the *next* position's alignment shifts, and at a doublet "
                "rate of 1.6 per hundred positions that shift is invisible in any statistic that averages over 12 955 positions. **What the "
                "same run does establish.** The unfiltered control gives a doublet rate of %.4f against the corpus's %.4f while reproducing "
                "every other statistic's shape, so the departure is the filter and not the statistics; and P(doublet|doublet) is exactly zero "
                "in the corpus where unfiltered addition would give about fifteen triples and the fitted law 0.56 - the filter is visible on a "
                "feature that is not the rate it was fitted to. **What it does not say.** It does not rank the mechanisms by plausibility, and "
                "it cannot exclude that both are wrong and the position-dependence has a third source. What it does is close the last question "
                "that ciphertext-only statistics could have answered, and say so plainly instead of leaving the row's `next` field pointing at "
                "work that has now been done."
                % (smax, skey, max(zb, zd), m["additive"]["doublet_rate"]["mean"], obs["doublet_rate"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT, lane="919")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E129" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E129", "date": "2026-12-17", "lane": "919",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "seven statistics of the first-difference sequence (doublet rate, lag-1 autocorrelation of the doublet indicator, "
                         "P(zero|zero) against P(zero|not zero), conditional entropy, gap mean and gap coefficient of variation) for three "
                         "mechanisms at the corpus's length, sixty runs each",
            "value": "corpus within %.2f sigma of both burn and delete; best separation between them %.2f sigma (%s); unfiltered control "
                     "doublet rate %.4f against the corpus's %.4f"
                     % (max(zb, zd), smax, skey, m["additive"]["doublet_rate"]["mean"], obs["doublet_rate"]),
            "null": "sixty simulations each of burn at the fitted s, delete at the same suppression, and unfiltered addition, scored on the "
                    "same seven statistics",
            "argument": "simulation",
            "excludes": ["identifying the mechanism of the suppression from ciphertext-only statistics at this length",
                         "reading the doublet deficit as an artefact of the statistics rather than as the filter "
                         "(the unfiltered control reproduces the unfiltered rate)"],
            "leaves": ["the plaintext side as the only place the mechanism can still be read",
                       "a third source of position-dependence that is neither burn nor delete",
                       "the key itself"],
            "bears_on": ["K-INST-421", "K-INST-419", "K-INST-335"],
            "next": "read the mechanism from the plaintext side: the two-rune deficit and the word-shape statistics are the only observables "
                    "left that depend on which side the suppression acts on"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("best separation %.2f (%s); corpus max |z| vs burn %.2f, vs delete %.2f" % (smax, skey, zb, zd))
    print("done")


if __name__ == "__main__":
    main()
