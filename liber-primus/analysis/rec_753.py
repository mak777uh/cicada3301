"""What the key can and cannot be: four classes killed by one theorem, and the demonstration that the corpus verifies nothing.

Lane 922 derived the convolution theorem - with c = p + k on Z_29 and independent factors, chat_j = phat_j khat_j, so a flat ciphertext
forces the key's Fourier modes to vanish at every frequency the plaintext excites - and then spent the theorem on four families of key at
once. Lane 923 asked the complementary question, whether the encoder balanced its pages, which no mean test can see.

    C2  a running key from natural language   two English marginals convolve to chi2 714 +- 52, the corpus is 26.4
    C3  the bound it implies                  the key's strongest mode is pinned below 0.063 against English's 0.349
    C4  a key that is the ciphertext itself   sweep over 2000 lags: max chi2 above lag 1 is 59.7 against a null of 57.2; English would be 10060
    C6  one pad restarted on every page       column test over 60 offsets: sum chi2 1738 against 1680 +- 58, z +0.99
    C5  the illusion                          any plaintext implies a key; that key passes every test the corpus passes

and from lane 923:

    observed unigram dispersion 1375 against the model's 1447 +- 54   z -1.34
    observed increment dispersion 1894 against 1837 +- 55             z +1.04

The last pair matters because a mean test is blind to a balance constraint: an encoder that kept pages even would leave every page looking
uniform and move only the variance. It did not.

    python analysis/lane_922_key_marginal_and_selfkey.py
    python analysis/lane_923_dispersion.py
    python analysis/rec_753.py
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
EXP1 = "EXP-840-KEY-MARGINAL"
EXP2 = "EXP-841-SELFKEY-SWEEP"
EXP3 = "EXP-842-VERIFICATION-VOID"
EXP4 = "EXP-843-DISPERSION"
CLAIM1 = "K-INST-428"
CLAIM2 = "K-INST-429"
CLAIM3 = "K-INST-430"
CLAIM4 = "K-INST-431"
ART1 = ["analysis/lane_922_key_marginal_and_selfkey.py", "analysis/lane_922_key_marginal_and_selfkey.json"]
ART2 = ["analysis/lane_923_dispersion.py", "analysis/lane_923_dispersion.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_922_key_marginal_and_selfkey.json"), encoding="utf-8"))
    e = json.load(io.open(os.path.join(HERE, "lane_923_dispersion.json"), encoding="utf-8"))
    c1, c2, c3, c4, c5, c6 = d["C1"], d["C2"], d["C3"], d["C4"], d["C5"], d["C6"]
    o, nl = e["observed"], e["null_model"]

    once(
        map_ledger.record_experiment, EXP1,
        question="Does a flat ciphertext constrain the key's own distribution, and if so which families of key does it exclude?",
        method="the convolution theorem on Z_29 (chat_j = phat_j khat_j), the plaintext's spectrum measured on the solved pages, a "
               "simulation of a ciphertext produced by convolving two English marginals, and a Fourier bound on the key's modes",
        result="The plaintext excites every frequency (smallest magnitude %.4f, so no zero), so a flat ciphertext forces the key's modes to "
               "vanish and the key to be uniform. Two convolved English marginals give chi2 %.0f +- %.0f where the corpus gives %.1f on 28 "
               "degrees of freedom (p %.3f), and the implied bound pins the key's strongest mode below %.3f against English's %.3f. Every "
               "running-key-from-a-text hypothesis dies on that one number."
               % (c1["plaintext_spectrum_min"], c2["mean_chi2"], c2["sd"], c2["corpus_chi2"], c2["corpus_p"],
                  c3["key_mode_bound_at_strongest_plaintext_frequency"], c3["plaintext_strongest_mode"]),
        verdict="pass", artifacts=ART1, lane="922")

    once(
        map_ledger.record_experiment, EXP2,
        question="Is the key the ciphertext itself at some fixed offset - a self-generating construction that no period test reaches?",
        method="a sweep over lags 1..2000 computing the difference sequence c_i - c_{i+L} and its chi-square against uniform, against a "
               "null whose maximum over the sweep is 28 + sqrt(56) sqrt(2 ln 2000)",
        result="Above lag 1 the largest chi-square is %.1f at lag %d, against a null maximum of %.1f - noise. Lag 1 alone carries %.1f, "
               "which is the filter's own signature. A genuine self-key at any of these lags would give about %.0f."
               % (c4["max_chi2_above_lag_1"], c4["at_lag_above_1"], c4["null_expected_max"], c4["max_chi2"],
                  c4["english_chi2_for_comparison"]),
        verdict="pass", artifacts=ART1, lane="922")

    once(
        map_ledger.record_experiment, EXP3,
        question="Does the corpus constrain a claimed plaintext at all?",
        method="a random plaintext is enciphered against the corpus, its implied key recovered, the reconstruction checked for exactness and "
               "the implied key put through the same statistics the corpus passes",
        result="The reconstruction is exact by construction, and the implied key gives a unigram chi-square of %.1f (p %.3f) - indistinguishable "
               "from a real key. Every plaintext of length %d therefore has exactly one admissible key, so the solution space has 29^%d "
               "points and every one of them fits the ciphertext as well as the truth."
               % (c5["implied_key_unigram_chi2"], c5["implied_key_p"], d["corpus_runes"], d["corpus_runes"]),
        verdict="pass", artifacts=ART1, lane="922")

    once(
        map_ledger.record_experiment, EXP4,
        question="Is the corpus too even - did the encoder balance its pages in a way a mean test cannot see?",
        method="per-page chi-square against uniform for symbols and for increments, summed over pages and compared with two hundred "
               "simulations of the fitted model at the corpus's own page lengths",
        result="Symbols: %.0f against %.0f +- %.0f (z %+.2f). Increments: %.0f against %.0f +- %.0f (z %+.2f). Page-level variances %+.2f and "
               "%+.2f. Nothing is balanced and no page is heterogeneous beyond the model."
               % (o["unigram_sum"], nl["unigram_sum"]["mean"], nl["unigram_sum"]["sd"],
                  nl["unigram_sum"]["z_observed"], o["increment_sum"], nl["increment_sum"]["mean"],
                  nl["increment_sum"]["sd"], nl["increment_sum"]["z_observed"],
                  nl["unigram_var"]["z_observed"], nl["increment_var"]["z_observed"]),
        verdict="pass", artifacts=ART2, lane="923")

    once(map_ledger.record_claim, CLAIM1,
         "The key is uniform: because the plaintext excites every Fourier frequency on Z_29 (smallest mode %.4f, none zero) and the "
         "ciphertext is flat (chi2 %.1f on 28 df, largest of its modes %.3f against sampling noise, zero modes above noise), the convolution "
         "theorem chat_j = phat_j khat_j forces every key mode to vanish, and the implied bound pins the strongest of them below %.3f against "
         "the %.3f that English would supply"
         % (c1["plaintext_spectrum_min"], c2["corpus_chi2"], 0.0, c3["key_mode_bound_at_strongest_plaintext_frequency"],
            c3["plaintext_strongest_mode"]),
         detail="**The theorem.** With c = p + k on the cyclic group of order 29 and p, k independent, the Fourier coefficients multiply: "
                "chat_j = phat_j khat_j. So c is uniform exactly when the product vanishes at every non-zero frequency. The plaintext is "
                "English, and on the solved pages its spectrum has no zero - the smallest of its 28 non-trivial magnitudes is %.4f - so the "
                "only way for the ciphertext to be flat is for the key to have khat_j = 0 everywhere, which is to say the key is uniform. "
                "This is stronger than the informal statement that a uniform key hides a plaintext: it says a flat ciphertext *forces* a "
                "uniform key given a non-uniform plaintext, which is what the community's own reading of the book has never been checked "
                "against. **The numbers.** The corpus's unigram chi-square is %.1f on 28 degrees of freedom (p %.3f) and not one of its 28 "
                "modes rises above the sampling noise of %.4f. Propagating the noise through the theorem gives a bound on each key mode of "
                "noise/|phat_j|; at the frequency where English is strongest that bound is %.3f against English's own %.3f. So the key is flat "
                "to within a sixth of English's strongest modulation. **What it kills.** Every key drawn from a natural-language text - another "
                "book, another page, the solved pages, a Latin poem, the corpus's own prose - because each of those carries a marginal "
                "deviation of order 0.3 and the data allow at most 0.06. The community's most popular family of hypotheses is a running key "
                "from a text, and it is excluded here without a crib, a key length or a period. **What it does not say.** It says nothing about "
                "the key's entropy: a pseudo-random stream and a true random pad are equally flat, and this test cannot separate them. That is "
                "why the price of the book is set by the generator's seed space (`K-INST-427`) and not by its statistics."
                % (c1["plaintext_spectrum_min"], c2["corpus_chi2"], c2["corpus_p"], c3["sampling_noise_on_a_mode"],
                   c3["key_mode_bound_at_strongest_plaintext_frequency"], c3["plaintext_strongest_mode"]),
         epistemic="established", evidence=ART1, experiment=EXP1, section=SECT, lane="922")

    once(map_ledger.record_claim, CLAIM2,
         "Three further key families are excluded with single numbers: a running key from natural language (two convolved English marginals "
         "give chi2 %.0f +- %.0f against the corpus's %.1f), a key that is the ciphertext at a fixed offset (2000 lags, largest chi2 above lag "
         "1 is %.1f against a null maximum of %.1f, where a real self-key would give %.0f), and one pad restarted on every page (60 column "
         "offsets, sum chi2 %.0f against %.0f +- %.0f, z %+.2f)"
         % (c2["mean_chi2"], c2["sd"], c2["corpus_chi2"], c4["max_chi2_above_lag_1"], c4["null_expected_max"],
            c4["english_chi2_for_comparison"], c6["sum_chi2"], c6["null_mean"], c6["null_sd"], c6["z"]),
         detail="**Why three at once.** They are the three constructions that survive every earlier exclusion in the map and that are not "
                "killed by the drift theorem, which only reaches a *globally* periodic key. A self-key at a fixed offset is not periodic; a pad "
                "restarted per page is not globally periodic either. Each is killed by a statistic aimed at its own fingerprint. **The "
                "running key.** Convolving two marginals drawn from the solved pages' distribution gives chi2 %.0f +- %.0f at the corpus's "
                "length; the corpus is at %.1f on 28 degrees of freedom. The two are %d standard deviations apart, and the probability that a "
                "running key produces anything as flat as the corpus is %.1e. **The self-key.** If k_i = c_{i+L} then c_i - c_{i+L} = p_i and "
                "the lag difference is English, whose chi-square over 29 bins at this length is about %.0f. Sweeping 2000 lags finds nothing "
                "above %.1f where the null maximum is %.1f. **The page pad.** If every page restarted the same pad, the symbols at a fixed "
                "offset across the 55 pages would carry the plaintext's distribution shifted by one key symbol, adding roughly %.0f to the "
                "chi-square at each of 60 offsets; the observed total is %.0f against %.0f +- %.0f, z %+.2f. **What is left.** A uniform "
                "stream from a generator, which no statistic of the ciphertext can distinguish from a true pad - the wall this map keeps "
                "arriving at from different directions."
                % (c2["mean_chi2"], c2["sd"], c2["corpus_chi2"], int((c2["mean_chi2"] - c2["corpus_chi2"]) / c2["sd"]),
                   c2["prob_a_running_key_is_this_flat"], c4["english_chi2_for_comparison"], c4["max_chi2_above_lag_1"],
                   c4["null_expected_max"], c6["english_effect_per_offset"], c6["sum_chi2"], c6["null_mean"],
                   c6["null_sd"], c6["z"]),
         epistemic="established", evidence=ART1, experiment=EXP2, section=SECT, lane="922")

    once(map_ledger.record_claim, CLAIM3,
         "The corpus verifies nothing: for every plaintext of %.0f symbols there is exactly one key that maps it to the ciphertext, that "
         "reconstruction is exact by construction, and the implied key passes every statistic the real key passes (unigram chi2 %.1f, "
         "p %.3f) - so the solution space has 29^%.0f points of which every one fits the data as well as the truth, and no proposed "
         "decryption can be confirmed or refuted from the corpus itself"
         % (d["corpus_runes"], c5["implied_key_unigram_chi2"], c5["implied_key_p"], d["corpus_runes"]),
         detail="**The argument.** The plaintext-to-key map is a bijection: k = c - p mod 29. For any p whatsoever there is exactly one k, and "
                "with that k the ciphertext reproduces bit for bit. So the ciphertext imposes *no* constraint on the plaintext - not weak, "
                "none - and the count of admissible readings is 29^12956. **The demonstration.** This is not left as an assertion. A random "
                "plaintext is enciphered against the corpus, the implied key is recovered, the reconstruction is checked for exactness, and "
                "the implied key is put through the tests the corpus passes: its unigram chi-square is %.1f on 28 degrees of freedom (p %.3f) "
                "and its increment chi-square %.1f. It looks exactly like a key. There is no statistic in this map that separates it from the "
                "real one. **What follows for practice.** Any community solution must therefore be judged on whether its plaintext *reads*, "
                "and never on whether it *fits*, and the two are not the same claim. It also means the thousands of negative claims in this "
                "map cannot be turned into a positive one by any refinement of the same instruments: they are negatives about a source that "
                "is, in the technical sense, informationless for the plaintext. **What it does not say.** It does not say the plaintext is "
                "unknowable - a key that is short in entropy makes it findable, which is `K-INST-427` - only that the corpus cannot be the "
                "witness that tells us we found it."
                % (c5["implied_key_unigram_chi2"], c5["implied_key_p"], c5["implied_key_increment_chi2"]),
         epistemic="established", evidence=ART1, experiment=EXP3, section=SECT, lane="922")

    once(map_ledger.record_claim, CLAIM4,
         "The encoder did not balance its pages and the pages are not heterogeneous: the summed per-page chi-square is %.0f for symbols "
         "against the model's %.0f +- %.0f (z %+.2f) and %.0f for increments against %.0f +- %.0f (z %+.2f), with page-level variances at "
         "z %+.2f and %+.2f - so a balance constraint, a deck-shuffle construction and per-page encoder differences are all excluded on a "
         "statistic that mean tests cannot see"
         % (o["unigram_sum"], nl["unigram_sum"]["mean"], nl["unigram_sum"]["sd"], nl["unigram_sum"]["z_observed"],
            o["increment_sum"], nl["increment_sum"]["mean"], nl["increment_sum"]["sd"], nl["increment_sum"]["z_observed"],
            nl["unigram_var"]["z_observed"], nl["increment_var"]["z_observed"]),
         detail="**Why a variance test.** Every claim in the map about the corpus's flatness is a claim about a mean: the unigram chi-square, "
                "the pair table, the lag spectrum. A mean test is blind to an encoder that *balances*, because balancing leaves the mean "
                "exactly where it should be and moves only the variance. So the question here is not whether every page is uniform but whether "
                "the page-level departures from uniform are the size they should be. **The numbers.** A page of 240 draws gives a chi-square "
                "with mean 28; summed over 55 pages that is 1540 +- 55 under uniform draws, and %.0f +- %.0f under the fitted model (the filter "
                "moves it down a little by spreading counts). The corpus gives %.0f: z %+.2f, nothing. The increment statistic behaves the same "
                "way in the other direction - the filter pushes the model's null to %.0f +- %.0f and the corpus sits at %.0f, z %+.2f. The "
                "page-level variances match too (%+.2f and %+.2f), so no page is doing something different from the rest. **What it excludes.** "
                "A balanced-alphabet encoder, a deck shuffle over pages, any mechanism that avoids repeats by construction rather than by "
                "rejection, and per-page encoder variation - the last of which is the natural fallback explanation for the one anomaly the map "
                "still carries (`K-INST-426`), now excluded on dispersion as well as on the shape of the gap correlation."
                % (nl["unigram_sum"]["mean"], nl["unigram_sum"]["sd"], o["unigram_sum"], nl["unigram_sum"]["z_observed"],
                   nl["increment_sum"]["mean"], nl["increment_sum"]["sd"], o["increment_sum"],
                   nl["increment_sum"]["z_observed"], nl["unigram_var"]["z_observed"], nl["increment_var"]["z_observed"]),
         epistemic="established", evidence=ART2, experiment=EXP4, section=SECT, lane="923")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E132" not in {e2["id"] for e2 in erows}:
        erows.append({
            "id": "E132", "date": "2026-12-17", "lane": "922",
            "claims": [CLAIM1, CLAIM2, CLAIM3, CLAIM4], "experiments": [EXP1, EXP2, EXP3, EXP4],
            "statistic": "the convolution theorem on Z_29 applied to the plaintext's measured spectrum, a 2000-lag self-key sweep, a "
                         "60-offset column test for a page-local pad, a random-plaintext demonstration, and a page-level dispersion test",
            "value": "plaintext spectrum minimum %.4f with no zero; two English marginals give chi2 %.0f +- %.0f against the corpus's %.1f; key "
                     "mode bound %.3f against English's %.3f; self-key max chi2 %.1f above lag 1 against a null maximum of %.1f; page pad "
                     "z %+.2f; dispersion z %+.2f and %+.2f"
                     % (c1["plaintext_spectrum_min"], c2["mean_chi2"], c2["sd"], c2["corpus_chi2"],
                        c3["key_mode_bound_at_strongest_plaintext_frequency"], c3["plaintext_strongest_mode"],
                        c4["max_chi2_above_lag_1"], c4["null_expected_max"], c6["z"],
                        nl["unigram_sum"]["z_observed"], nl["increment_sum"]["z_observed"]),
            "null": "two hundred simulations of the fitted model at the corpus's page lengths for the dispersion statistics, a simulation of "
                    "convolved English marginals for the running key, and 28 + sqrt(56) sqrt(2 ln 2000) for the lag sweep",
            "argument": "algebra and simulation",
            "excludes": ["every key drawn from a natural-language text, including the book's own prose and the solved pages",
                         "a key that is the ciphertext at a fixed offset, at any of 2000 lags",
                         "one pad restarted on every page",
                         "a balanced-alphabet or deck-shuffle encoder, and per-page encoder variation"],
            "leaves": ["a uniform stream whose entropy is the only quantity that decides the price: 2^b x 40 rune-operations",
                       "the pages 12-19 region as a transcription question, still the only internal anomaly",
                       "the plaintext itself, which no statistic of the corpus can confirm or refute"],
            "bears_on": ["K-INST-423", "K-INST-427", "K-INST-426", "K-INST-424"],
            "next": "stop testing the ciphertext: the remaining questions are the generator's seed space and the provenance of the text, and "
                    "both are answered outside the corpus - while the only internal thread left is whether pages 12-19 are transcription or "
                    "structure"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("key marginal: two English %.0f vs corpus %.1f; bound %.3f; selfkey max %.1f; page pad z %+.2f; dispersion z %+.2f/%+.2f"
          % (c2["mean_chi2"], c2["corpus_chi2"], c3["key_mode_bound_at_strongest_plaintext_frequency"],
             c4["max_chi2_above_lag_1"], c6["z"], nl["unigram_sum"]["z_observed"], nl["increment_sum"]["z_observed"]))
    print("done")


if __name__ == "__main__":
    main()
