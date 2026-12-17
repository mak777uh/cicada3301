"""The difference spectrum: two spectra multiply, prose cannot pair with a stationary key, and the residual structure is the filter.

`lean/lp2/LP2/Doublet.lean` now carries the bridge - two printed symbols coincide exactly when the plaintext difference equals the negated key
difference (`doublet_iff_difference_match`, `doublet_forces_difference`) - so the doublet count is the number of positions where two
difference spectra agree, and circulant algebra applies to the whole spectrum instead of to one statistic.

    d_c = d_p * d_k         on Z/29,  d the empirical distribution of x_i - x_{i-1}

Three things follow, and all three are measured here.

**The structure of the spectrum is the filter and nothing else.** The corpus's differences give chi-square 344.3 over 28 bins, which reads
like structure - but chi-square is not calibrated on overlapping differences (`d_i` and `d_{i+1}` share `c_{i+1}`), so the null is simulated:
twenty corpora of the same length under the fitted law (uniform stream, repair at s = 0.8129). The null gives 331.1 +- 17.4, i.e. z = +0.75;
without the doublet bin, 53.0 observed against 42.6 +- 9.7, z = +1.07. So the whole of the apparent structure is the filter the law already
describes, and no new lead is opened.

**Prose cannot pair with a stationary key.** Deconvolving the corpus's spectrum by the KJV transliteration's gives an implied key distribution
with a negative entry (-0.2244, L1 deviation 1.96), i.e. not a distribution at all. The filter is not representable as a fixed key-difference
distribution, so the construction *must* be position-dependent - the same conclusion `K-INST-335` reached from the doublet rate, derived here
without using the doublet rate.

**The bound is honest about its own weakness.** Since uniform is an eigenvector of every circulant operator, the key's deviation from uniform
is bounded by the corpus's flatness times the operator norm of the inverse, which is 1/min|lambda(d_p)| = 28.0 for prose - giving a bound of
0.847. That excludes `n` and `pi(n)` among the arithmetic streams and leaves fourteen inside it, so the bound is *not* a replacement for the
sweep of `EXP-831`; it is an exact criterion where it bites and silent where it does not.

    python3 analysis/lane_917_difference_spectrum.py
    python3 analysis/rec_748.py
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
EXP = "EXP-833-DIFFERENCE-SPECTRUM"
CLAIM = "K-INST-420"
ART = ["lean/lp2/LP2/Doublet.lean", "analysis/lane_917_difference_spectrum.py",
       "analysis/lane_917_difference_spectrum.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_917_difference_spectrum.json"), encoding="utf-8"))
    c, sim, imp, circ = d["corpus"], d["simulated_null"], d["implied_key"], d["circulant"]
    ex, ins = d["excluded_by_bound"], d["inside_bound"]

    once(
        map_ledger.record_experiment, EXP,
        question="Does the corpus's difference spectrum carry structure beyond the filter the doublet law already describes, and does the "
                 "circulant algebra exclude any keystream family without a sweep?",
        method="the difference distribution of the corpus against a simulated null of twenty corpora under the fitted repair law (the "
               "chi-square of a difference histogram is not calibrated on overlapping differences); deconvolution of the corpus's spectrum "
               "by a transliterated prose reference; and the operator-norm bound on the key's deviation from uniform",
        result="The structure is the filter. chi-square %.1f (28 bins) against a null of %.1f +- %.1f, z %+.2f; without the doublet bin "
               "%.1f against %.1f +- %.1f, z %+.2f. Deconvolution by prose gives an implied key with minimum entry %+.4f - not a "
               "distribution - so no stationary key pairs with prose to produce this spectrum. The norm bound is %.4f, which excludes %s "
               "and leaves %d of the sixteen arithmetic streams inside it."
               % (c["flat_chi2_all_bins"], sim["chi2_all_mean"], sim["chi2_all_sd"], sim["z_all"],
                  c["flat_chi2_without_doublet_bin"], sim["chi2_nz_mean"], sim["chi2_nz_sd"], sim["z_nz"],
                  imp["min_entry"], d["bound"]["l2_bound_on_key_deviation"], ", ".join("`%s`" % g for g in ex), len(ins)),
        verdict="pass", artifacts=ART, lane="917")

    once(map_ledger.record_claim, CLAIM,
         "The corpus's difference spectrum is what the fitted repair law produces and nothing more (chi-square %.1f against a simulated "
         "null of %.1f +- %.1f, z %+.2f), and deconvolving it by prose yields an object with a negative entry (%+.4f) - so no stationary "
         "keystream pairs with a prose plaintext to give this spectrum, which re-derives the output-feedback requirement from circulant "
         "algebra instead of from the doublet rate"
         % (c["flat_chi2_all_bins"], sim["chi2_all_mean"], sim["chi2_all_sd"], sim["z_all"], imp["min_entry"]),
         detail="**The bridge, proved.** `doublet_iff_difference_match` and `doublet_forces_difference` in `lean/lp2/LP2/Doublet.lean`: two "
                "printed symbols coincide exactly when the plaintext difference equals the negated key difference. So the doublet count is a "
                "count of agreements between two spectra on Z/29, and convolution is the right language. **The structure.** Chi-square over "
                "28 difference bins is %.1f, which looks like structure until it is calibrated: `d_i` and `d_{i+1}` share a rune, so the "
                "statistic is not chi-square distributed and the null has to be simulated. Twenty corpora under the fitted law give "
                "%.1f +- %.1f (z %+.2f); excluding the doublet bin, %.1f against %.1f +- %.1f (z %+.2f). Both are inside the noise, so the "
                "apparent structure is the filter. **The deconvolution.** Convolution by `d_p` is a circulant operator whose eigenvalues are "
                "the DFT of `d_p`; inverting it on the corpus gives an implied key spectrum with minimum entry %+.4f and L1 deviation "
                "%.3f from uniform - negative entries, so no distribution. A stationary key therefore cannot pair with prose here, and the "
                "requirement for output feedback is re-derived without using a doublet count. **The bound and its limit.** Uniform is an "
                "eigenvector of every circulant operator, so the key's deviation is bounded by the corpus's flatness times 1/min|lambda|; "
                "for prose min|lambda| is %.4f, giving the loose bound %.4f that excludes %s and leaves the other %d streams inside it. It "
                "is an exact criterion where it bites, and it makes no claim where it does not - which is why `EXP-831` swept the family "
                "rather than resting on this. **What it leaves.** A plaintext whose difference spectrum is flatter than prose's makes the "
                "bound tight (uniform plaintext gives `T = I` and the bound is the corpus's own %.4f), so the criterion could become sharp "
                "against a plaintext class we do not have a sample of."
                % (c["flat_chi2_all_bins"], sim["chi2_all_mean"], sim["chi2_all_sd"], sim["z_all"],
                   c["flat_chi2_without_doublet_bin"], sim["chi2_nz_mean"], sim["chi2_nz_sd"], sim["z_nz"],
                   imp["min_entry"], imp["dev_l1"], circ["min_abs_lambda"],
                   d["bound"]["l2_bound_on_key_deviation"], ", ".join("`%s`" % g for g in ex), len(ins), c["dev_l2"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="917")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E127" not in {e["id"] for e in erows}:
        erows.append({
            "id": "E127", "date": "2026-12-17", "lane": "917",
            "claims": [CLAIM], "experiments": [EXP],
            "statistic": "chi-square of the corpus's difference distribution against a simulated repair null, deconvolution of that spectrum "
                         "by prose, and the circulant operator-norm bound on the key's deviation from uniform",
            "value": "chi2 %.1f vs null %.1f +- %.1f (z %+.2f); deconvolved key minimum entry %+.4f, L1 %.3f (not a distribution); bound "
                     "%.4f excludes %d of 16 arithmetic streams"
                     % (c["flat_chi2_all_bins"], sim["chi2_all_mean"], sim["chi2_all_sd"], sim["z_all"],
                        imp["min_entry"], imp["dev_l1"], d["bound"]["l2_bound_on_key_deviation"], len(ex)),
            "null": "twenty corpora of the corpus's length generated by the fitted repair law, statistic recomputed on each",
            "argument": "theory",
            "excludes": ["structure in the difference spectrum beyond the filter",
                         "a stationary keystream paired with a prose plaintext",
                         "the arithmetic streams n and pi(n), by the bound alone"],
            "leaves": ["a plaintext class whose difference spectrum is flatter than prose's, where the bound becomes sharp",
                       "position-dependent structure of the filter, which is what the deconvolution says must be there"],
            "bears_on": ["K-INST-335", "K-INST-419", "K-EX-13"],
            "next": "make the bound sharp by inverting the operator on a flatter plaintext class, or drop it and rely on sweeps"})
        with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
            for row in erows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("chi2 %.1f vs null %.1f+-%.1f (z %+.2f); implied key min %+.4f; bound %.4f excludes %s"
          % (c["flat_chi2_all_bins"], sim["chi2_all_mean"], sim["chi2_all_sd"], sim["z_all"], imp["min_entry"],
             d["bound"]["l2_bound_on_key_deviation"], ex))
    print("done")


if __name__ == "__main__":
    main()
