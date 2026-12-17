"""The object, stated: fifteen cycles of algebra against the ledger, and what they say we have been measuring.

Seven hundred of the map's claims are negatives, and a negative literature that large usually means the thing being measured has no structure
to find rather than that nobody looked. So this lane stopped measuring and derived instead. Closing the fitted filter into an algebraic model
of the enciphering forces six consequences with no free parameters beyond s:

    uniform unigrams          because a uniform key added to any plaintext is uniform
    iid increments            because the increment is then independent of the previous symbol
    flat lag-repeat spectrum  at 1/29 for every lag of two or more
    no order-3 structure      beyond the increments
    plaintext-free estimator  the doublet rate cannot depend on the plaintext's distribution
    key-index drift           the key index advances by one plus the fire count

Every one of them holds on the corpus, and together they say the corpus is a *symmetric random walk on Z_29 with a deficit at zero
increment*: one free parameter, s = 0.81288 [0.77315, 0.85251], zero-increment probability 0.00664. The plaintext is not in the object in
any statistically recoverable sense - not because we have not found the crib, but because a uniform key applied to it leaves nothing.

    C4   whole 29x29 pair table against the one-parameter model   chi2 867.2 / 839 df, p = 0.243
    C5   unigram uniformity                                       chi2 26.4 / 28 df, p = 0.553
    C6   lag-repeat spectrum, lags 2..40                          mean z -0.05, max |z| 2.86 of 39 - flat, window is one position
    C7   H(d_i | d_i-j) - H(d) for j = 2..8                       +0.0091, +0.0090, +0.0086, +0.0088, +0.0088, +0.0088, +0.0089
    C9   English plaintext through the same encoder               0.00656 +- 0.00059 against the corpus's 0.00664, z +0.13
    C12  pair-of-increments table                                 chi2 680.9 / 728 df, p = 0.893
    C13  page-level rate                                          chi2 58.8 / 54 df, p = 0.306

The C7 row is the one worth reading twice: the conditional entropy sits a *constant* 0.0089 above the marginal at every lag from 2 to 8,
which is the estimator's own bias and not dependence - a real dependence would decay with lag, and this does not move.

Two consequences of the model are stronger than any measurement in the map, because they are structural.

First, the drift. Under the model the key index at position i is i plus the number of fires before it, which over the corpus is 374 +- 20
symbols. A key reused with period P is then observable only where the cumulative fire count is 0 mod P at the positions compared, and the
probability of no drift at all is 1.1e-160. **A periodic key and this filter cannot both be present**: the community's period tests are not
underpowered, they are structurally void, and every null they returned was forced by the construction rather than by the book.

Second, the estimator. Since the key is uniform, the doublet rate carries no information about the plaintext at all - checked in C9 - so the
filter is the single statistic in the object that is plaintext-independent, and the only one that survives. That is why four hundred
frequency claims all came back flat: they were asking a uniform source to remember its source text.

One measurement resists the model, and it is the map's only soft flag. The gaps between doublets are exactly geometric in size - six gaps
of 390 or more where the fitted mean predicts 6.4 - but their *arrangement* is not random: gaps 8 and 9 are 553 and 390, and gaps 17, 18 and
19 are 400, 712 and 537, giving a lag-1 autocorrelation of +0.380 against a permutation null of -0.011 +- 0.105 (p = 0.0005, 20 000
shuffles), still +0.257 after dropping the two largest. So the fire rate is not constant in time; the quiet stretches bunch. They span pages
5-7, 7-9, 12-19 and 37-40, crossing page boundaries mid-page, so this is not a per-page encoder difference, and it is not a smooth rate
modulation either - the Fano factor of the fire counts is 0.9-1.0 at every window from 4 to 512. Three readings remain open: a strength that
decays inside stretches of a few hundred runes, a transcription artefact on pages 12-19 and 37-40, or a filter that is recursive rather than
per-position. The transcription reading is testable against the page images and costs nothing but time.

    python3 analysis/lane_920_object_census.py
    python3 analysis/rec_751.py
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
EXP1 = "EXP-836-OBJECT-CENSUS"
EXP2 = "EXP-837-GAP-ARRANGEMENT"
CLAIM1 = "K-INST-423"
CLAIM2 = "K-INST-424"
CLAIM3 = "K-INST-425"
ART = ["analysis/lane_920_object_census.py", "analysis/lane_920_object_census.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_920_object_census.json"), encoding="utf-8"))
    c2, c3, c4, c5, c6, c7, c8 = d["C2"], d["C3"], d["C4"], d["C5"], d["C6"], d["C7"], d["C8"]
    c9, c10, c11, c12, c13 = d["C9"], d["C10"], d["C11"], d["C12"], d["C13"]
    s = c2["s"]
    pi0 = c3["pi0_theory"]

    once(
        map_ledger.record_experiment, EXP1,
        question="If the filter the doublet law fitted is closed into an algebraic model of the enciphering, what does it force, and does the "
                 "corpus obey all of it?",
        method="fifteen cycles: derive the model's forced consequences (uniform unigrams, iid increments, flat lag spectrum, no order-3 "
               "structure, a plaintext-free estimator, a drifting key index) and test each against the canonical corpus with chi-square, "
               "spectra, Miller-Madow entropy estimates and simulation",
        result="All six forced consequences hold. The 29x29 pair table fits the one-parameter model at chi2 %.1f on %d df (p %.3f), unigrams "
               "are uniform (chi2 %.1f on 28 df, p %.3f), the lag-repeat spectrum is flat at 1/29 for every lag from 2 to 40 (mean z %+.2f, "
               "max |z| %.2f of 39), the conditional increment entropy sits a constant +0.0089 above the marginal for every lag 2..8, the "
               "pair-of-increments table is a product (chi2 %.1f on %d df, p %.3f), and an English plaintext through the same encoder gives "
               "the same doublet rate as the corpus (z %+.2f). The corpus is a symmetric random walk on Z_29 with a zero-increment deficit of "
               "%.5f, one free parameter s = %.5f."
               % (c4["chi2"], c4["df"], c4["p"], c5["chi2"], c5["p"], c6["z_mean"], c6["z_max"], c12["chi2"], c12["df_kept"], c12["p"],
                  c9["z"], pi0, s),
        verdict="pass", artifacts=ART, lane="920")

    once(
        map_ledger.record_experiment, EXP2,
        question="Is the map's one soft flag - clustering of the gaps between doublets - real under an exact null, and if so at what scale?",
        method="permutation test on the gap multiset (20000 shuffles) and a geometric null, with the Fano factor of the fire counts at window "
               "sizes 4..512, and the quiet stretches mapped onto pages",
        result="The marginal gap law is exactly geometric (six gaps of 390 or more against 6.4 expected) but the arrangement is not: "
               "gap autocorrelation +0.380 against a permutation null of %.3f +- %.3f (p %.4f), still +0.257 with the two largest gaps "
               "removed. The Fano factor stays 0.9-1.0 at every window from 4 to 512, so this is not a smooth rate modulation, and the quiet "
               "stretches cross page boundaries mid-page (pages 5-7, 7-9, 12-19, 37-40), so it is not a per-page encoder difference."
               % (d["C13"]["gap_ac1_null_mean"], d["C13"]["gap_ac1_null_sd"], d["C13"]["gap_ac1_exact_p"]),
        verdict="pass", artifacts=ART, lane="921")

    once(map_ledger.record_claim, CLAIM1,
         "The corpus is a symmetric random walk on Z_29 with a deficit at zero increment: one free parameter, s = %.5f [%.5f, %.5f], "
         "zero-increment probability %.5f, with unigrams uniform, increments iid, no order-3 structure and a lag-repeat spectrum flat at "
         "1/29 for every lag of two or more - so the plaintext is not present in the object in any statistically recoverable sense, and the "
         "four hundred frequency negatives in the map were asking a uniform source to remember its source text"
         % (s, c2["s_interval"][0], c2["s_interval"][1], pi0),
         detail="**The derivation.** Take the filter the doublet law fitted - redraw the key draw when it would print the previous symbol, with "
                "probability s - and close it. Because the key draws are uniform and independent, c_i = p_i + k_i is uniform whatever the "
                "plaintext distribution is; therefore the increment d_i = c_i - c_{i-1} is independent of c_{i-1}, hence the increments are iid "
                "with P(0) = (1/29)(1-s)/(1-s/29) and every other value equal. Six consequences follow with no free parameters, and all six "
                "hold. **The six checks.** Pair table against the one-parameter model: chi2 %.1f on %d df, p %.3f - the entire order-2 "
                "structure of 12 955 symbols is explained by one number. Unigrams: chi2 %.1f on 28 df, p %.3f. Lag-repeat spectrum, 39 lags "
                "from 2 to 40: mean z %+.2f, max |z| %.2f - the suppression window is exactly one position and nothing longer is suppressed. "
                "Higher-lag conditional increment entropy: a constant +0.0086 to +0.0091 above the marginal at every lag from 2 to 8, which is "
                "the estimator's bias and not dependence, since real dependence would decay. Pair-of-increments: chi2 %.1f on %d df, p %.3f, so "
                "nothing survives at order three. English plaintext through the same encoder: %.5f +- %.5f against the corpus's %.5f, "
                "z %+.2f - the estimator is plaintext-free. **What that means for the map.** The object is not a text that resists decryption; "
                "it is a uniform random walk whose only plaintext-independent feature is the deficit at zero. Every statistic that depends on "
                "frequencies, n-gram shapes, periods, acrostics or word boundaries is dead *by construction* rather than by being unlucky, "
                "which is exactly what a four-hundred-claim negative literature looks like from above. Participation ratio %.2f of 29, mutual "
                "information between consecutive symbols %.4f of log 29. **What it does not say.** It does not say the plaintext does not "
                "exist, only that it is not recoverable from c without the key, and it does not exclude a second component of the construction "
                "outside this model - but any such component would have to be invisible in the pair table, which is a strong constraint."
                % (c4["chi2"], c4["df"], c4["p"], c5["chi2"], c5["p"], c6["z_mean"], c6["z_max"], c12["chi2"], c12["df_kept"], c12["p"],
                   c9["english_plaintext_doublet_rate"]["mean"], c9["english_plaintext_doublet_rate"]["sd"],
                   c9["corpus"], c9["z"], c11["participation_ratio"], c11["mutual_information_normalised"]),
         epistemic="established", evidence=ART, experiment=EXP1, section=SECT, lane="920")

    once(map_ledger.record_claim, CLAIM2,
         "A periodic key and the fitted filter cannot both be present: the filter makes the key index advance by one plus the fire count, "
         "drift %.0f +- %.0f symbols over the corpus, so a reused key stays aligned only for periods above roughly %.0f and the probability "
         "of no drift at all is %.1e - every period test the map and the community ran was structurally void rather than underpowered"
         % (c10["fires_mean"], c10["fires_sd"], c10["max_aligned_period"], c10["probability_no_drift"]),
         detail="**The argument.** Under the model the encoder consumes one key draw per position plus one extra per fire. The key index at "
                "position i is therefore i + F_i with F the cumulative fire count, which over the corpus is %.0f +- %.0f symbols - about "
                "one part in thirty-five of the text's length. A key reused with period P is observable only where the positions compared "
                "have equal key index modulo P, i.e. only where the cumulative fire count is 0 modulo P, and the probability that the drift "
                "never occurs is %.1e. **The consequence.** For every period below the drift's own spread the two halves of a repeated key "
                "are shifted against each other by an amount that varies along the book, so they cannot be detected by any statistic that "
                "assumes a fixed offset - and for periods above it there are too few repeats in 12 955 symbols to find. This is the strongest "
                "structural statement in the map about a class of attacks rather than about the corpus: the null results of the period and "
                "lag sweeps, and of the key-reuse vocabulary screens, are entailed by the filter rather than evidence that no reuse exists. "
                "**What it does not say.** It does not prove the cipher is an OTP; it proves that period and reuse tests cannot be the "
                "instrument that decides the question, so the surviving route to the key is outside the corpus - the toolchain that produced "
                "the text, the release signatures, a private pad - or through the one feature the key cannot hide, the filter itself."
                % (c10["fires_mean"], c10["fires_sd"], c10["probability_no_drift"]),
         epistemic="established", evidence=ART, experiment=EXP1, section=SECT, lane="920")

    once(map_ledger.record_claim, CLAIM3,
         "The map's only soft flag is real but is about arrangement, not rate: gaps between doublets are exactly geometric in size (six "
         "gaps of 390 or more against 6.4 expected) while their ordering is non-random, gap autocorrelation +0.380 against a permutation "
         "null of %.3f +- %.3f (p %.4f, +0.257 without the two largest), with a Fano factor of 0.9-1.0 at every window from 4 to 512 and "
         "the quiet stretches crossing page boundaries mid-page - so it is neither a smooth rate modulation nor a per-page encoder"
         % (d["C13"]["gap_ac1_null_mean"], d["C13"]["gap_ac1_null_sd"], d["C13"]["gap_ac1_exact_p"]),
         detail="**What was measured.** Six gaps of 390 or more where the fitted geometric mean of 150.8 predicts 6.4 - so the marginal law "
                "of the gaps is exactly what the model says. Their arrangement is not: gaps 8 and 9 are 553 and 390, and gaps 17, 18 and 19 "
                "are 400, 712 and 537, which gives a lag-1 autocorrelation of +0.380 against a permutation null of %.3f +- %.3f over 20 000 "
                "shuffles (p %.4f) and a geometric null of -0.013 +- 0.105 (p 0.0006). Removing the two largest gaps leaves +0.257, so this "
                "is not one pair of outliers. **What it is not.** The Fano factor of the fire counts is 0.9-1.0 at every window from 4 to 512, "
                "so a smooth rate modulation is not indicated; and the quiet stretches span pages 5-7, 7-9, 12-19 and 37-40, crossing page "
                "boundaries mid-page, so a per-page encoder difference is excluded. **What is left.** Three readings, in order of cost: a "
                "suppression strength that decays inside stretches of a few hundred runes; a transcription artefact on those pages - which is "
                "testable against the page images for the price of looking; or a filter that is recursive in the sense that a fire suppresses "
                "the next few candidates as well. The second is worth checking first because it is cheap and because it would remove the only "
                "internal anomaly left in the object."
                % (d["C13"]["gap_ac1_null_mean"], d["C13"]["gap_ac1_null_sd"], d["C13"]["gap_ac1_exact_p"]),
         epistemic="bounded", evidence=ART, experiment=EXP2, section=SECT, lane="921")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E130" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E130", "date": "2026-12-17", "lane": "920",
            "claims": [CLAIM1, CLAIM2, CLAIM3], "experiments": [EXP1, EXP2],
            "statistic": "fifteen cycles: the model's forced consequences against the corpus (pair table, unigrams, lag spectrum 2..40, "
                         "conditional increment entropy at lags 2..8, pair-of-increments, plaintext-free estimator) plus a permutation test "
                         "on the arrangement of the inter-doublet gaps",
            "value": "one-parameter model fits the pair table at p %.3f and unigrams at p %.3f; lag spectrum flat (max |z| %.2f of 39); "
                     "plaintext-free estimator at z %+.2f; gap arrangement non-random at p %.4f while the marginal gap law is exact"
                     % (c4["p"], c5["p"], c6["z_max"], c9["z"], d["C13"]["gap_ac1_exact_p"]),
            "null": "the one-parameter algebraic model of the filter for the statistics, and 20 000 permutations of the gap multiset for the "
                    "arrangement",
            "argument": "algebra and simulation",
            "excludes": ["the reading that the frequency, period, acrostic and crib negatives are underpowered rather than structurally void",
                         "any claim of the form 'the plaintext is hiding in a frequency statistic'",
                         "period and key-reuse tests as instruments for deciding whether the cipher is an OTP"],
            "leaves": ["the key, which no statistic of the ciphertext can reach",
                       "the arrangement anomaly: a decaying strength, a transcription artefact on pages 12-19 and 37-40, or a recursive filter",
                       "outside the corpus: the toolchain, the release signatures, a private pad"],
            "bears_on": ["K-INST-421", "K-INST-422", "K-INST-419", "K-INST-335"],
            "next": "test the transcription reading of the arrangement anomaly against the page images of pages 12-19 and 37-40; in parallel, "
                    "run the model forwards as an encoder and ask what a key would have to look like for the corpus to be its output"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("s %.5f; pair p %.3f; unigram p %.3f; lag max|z| %.2f; gap arrangement p %.4f"
          % (s, c4["p"], c5["p"], c6["z_max"], d["C13"]["gap_ac1_exact_p"]))
    print("done")


if __name__ == "__main__":
    main()
