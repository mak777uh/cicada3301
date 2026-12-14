"""The impact note's doublet-ordering claim: what reproduces, what does not, and what the proposed decisive test can actually see.

The note reports that the gaps between doublets are serially autocorrelated (+0.384 Pearson, +0.272 Spearman, z=+3.86 against 600 chains
of a constant rejection coin, 0 of 600 reaching it) and concludes that a constant global coin is excluded as a complete mechanism, that
the signal leans towards key structure, and that the decisive next step is change-point segmentation with plant-calibrated power.

Three separate answers were computed here from this tree's corpus.

First, the headline number reproduces: +0.384 / +0.270, z = +3.97, 0 of 300 chains. But the exclusion of a constant coin is not news in
this registry - K-INST-142 measured per-block doublet rates of 0.232 % to 1.004 % with chi-square 301 on 9 df, which is the same fact
stated directly and more strongly. What the note actually adds is the ORDERING, and that is where the measurement gets thinner.

Second, the ordering does not survive honest controls. Capping the largest gaps (which keeps all 85 gaps and their order and only removes
their leverage) takes the excess from +3.97 to +3.11 at the 95th percentile and +2.69 at 300 runes; fitting the null per page instead of
per 10-block section - the most natural fixed heterogeneity for a book of 57 pages with different content - takes it to +3.14, +2.43 and
+1.94 on the same caps. The model-free ordinal test, which needs no generative model at all, is not significant: 49 of 84 consecutive
pairs land on the same side of the median against 41.5 expected, permutation p = 0.063. And the excess is not book-wide: the first half
gives ac1 +0.514 (z = +3.82) and the second +0.173 (z = +1.36).

Third, the proposed decisive test cannot decide anything at this data volume, and that is measurable rather than rhetorical. With a
planted five-section contrast of 0.06/0.34/0.10/0.40/0.16 rejection strength, a Poisson binary-segmentation detector recovers 32 % of
the four implanted boundaries at 86 doublets, invents 1.8 boundaries per constant-rate chain, and therefore landing zero boundaries in
the corpus means nothing at all. The power curve over stream lengths gives 0.32 / 0.62 / 0.94 / 1.00 at 1x, 2x, 4x, 8x, so 80 % power
needs about 344 doublets - roughly 51 800 runes of the same statistics. LP2 has 87, and the whole book with the solved pages added is
about 98. The route is closed for this corpus, not queued.

The note was right about the discipline - it asked for plant-calibrated power before believing a boundary - and that discipline is what
falsifies its own proposal. What is left standing is K-INST-142's statement plus a weak ordering residue, filed bounded.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-656-DOUBLET-ORDERING-ROBUSTNESS", lane="751",
        question="Does the reported serial autocorrelation of doublet gaps survive honest site heterogeneity, outlier-robust statistics, a"
                 " model-free ordinal test, and a split-half check - or is it one local cluster plus the outlier leverage of a few long"
                 " gaps?",
        method="The corpus stream nc.unsolved() gives 86 doublets and 85 gaps. Pearson and Spearman lag-1 autocorrelation of the gaps were"
               " compared against four nulls: a single global rejection coin (p_keep-equivalent 0.194), one coin per 10-block section"
               " fitted to the observed per-block counts, one coin per page fitted to the observed per-page counts with 0.5-event"
               " smoothing over 57 pages, and an in-place permutation of the observed gaps (20 000 shuffles, marginals exact). The"
               " statistic was then recomputed with gaps winsorised at the 95th percentile (400 runes) and at 300 runes, on a model-free"
               " ordinal test (consecutive pairs on the same side of the median, permutation p), and separately on the first and second"
               " halves of the stream.",
        result="The note's headline reproduces and then degrades under controls. Corpus ac1 is +0.384 Pearson / +0.270 Spearman. Global"
               " coin: -0.014 +- 0.100, z = +3.97, 0 of 300 chains reach it (p = 0.0033) - consistent with the note's +3.86, 0 of 600."
               " Ten-block null: z = +2.50 Pearson / +1.94 Spearman. Page-fitted null: z = +3.14 / +1.81. Winsorising at the 95th"
               " percentile gives z = +3.11 against the global coin and +2.43 against the page null; capping at 300 runes gives +2.69"
               " and +1.94. The ordinal test is not significant: 49 of 84 adjacent pairs on the same side of the median against 41.5"
               " expected, permutation p = 0.063. Split halves: first +0.514 (z = +3.82 global, +2.85 page), second +0.173"
               " (z = +1.36, +0.99). Conclusion: exclusion of a constant coin is already on record as K-INST-142 (per-block chi-square"
               " 301 on 9 df); the ordering residue that the note adds is 1.9-2.4 sigma under robust statistics and page-level"
               " heterogeneity, with a model-free p of 0.063 and a first-half concentration - suggestive, not established.",
        verdict="inconclusive", artifact="analysis/lane_751_doublet_ordering_controls.json"),
    dict(
        id="EXP-657-DOUBLET-CHANGE-POINT-POWER", lane="753",
        question="Can a change-point detector see a doublet-density regime at all in a 12 956-rune stream with 86 doublets, and how much"
                 " data would it take before a null result on the corpus means anything?",
        method="Doublets were treated as events of an inhomogeneous Poisson process over the rune index. Binary segmentation maximises the"
               " log-likelihood ratio of two rates against one, recursive to depth 6-10. The acceptance bar was set to the 95th percentile"
               " of the largest LLR produced by constant-rate chains of the same length (the false-boundary control). Power was measured on"
               " chains whose rejection strength changes across five known sections (0.06 / 0.34 / 0.10 / 0.40 / 0.16), counting a"
               " boundary as recovered within 3 % of stream length. The same procedure was then run on the corpus, and the whole power"
               " curve was recomputed at 1x, 2x, 4x and 8x the stream length. The sampler was replaced by its exact O(1) transition so the"
               " curve fits a budget: the run went from over 290 s to 7.7 s.",
        result="The test cannot decide. At 86 doublets the bar is LLR 5.3, power to recover the four implanted boundaries is 0.32"
               " (sd 0.26), and 1.8 boundaries are invented per constant-rate chain; the corpus yields 0 boundaries at that bar, which"
               " carries no information either way. Power over length: 0.32 at 12 956 runes (86 doublets), 0.62 at 25 912 (172), 0.94 at"
               " 51 824 (344), 1.00 at 103 648 (688), with invented boundaries rising 1.8 -> 3.4 -> 4.4 -> 5.4. Eighty percent power"
               " needs about 344 doublets, i.e. roughly 51 800 runes of the same statistics; LP2 holds 87 and the whole book with solved"
               " pages added holds about 98. Regime segmentation by doublet density is therefore not a live route for this corpus and is"
               " closed here rather than queued.",
        verdict="negative", artifact="analysis/lane_753_change_point_power_curve.json"),
]

CLAIMS = [
    dict(
        id="K-INST-305", section="9. Audit flags — where a claim in circulation does not survive our measurements", lane="751", epistemic="bounded",
        text="Doublet gaps in LP2 are serially ordered beyond a constant rejection coin (Pearson ac1 +0.384, Spearman +0.270; z = +3.97"
             " against 300 constant-coin chains, 0 reach, p = 0.0033), but the ordering residue is not established: winsorising the gaps"
             " and fitting the null per page rather than per 10-block section leave 1.9-2.4 sigma, the model-free ordinal test is not"
             " significant (49 of 84 pairs against 41.5 expected, permutation p = 0.063), and the excess sits in the first half"
             " (z = +3.82) rather than the second (z = +1.36).",
        detail="What is new here and what is not. Not new: that a single global coin is excluded as a complete mechanism - K-INST-142"
               " measured per-block doublet rates from 0.232 % to 1.004 % with chi-square 301 on 9 df, which states the same fact"
               " directly and more strongly, so the 2026-12 impact note's headline is a second statistic on an established fact, not a"
               " new exclusion. New: the ordering of the gaps, measured against four nested nulls (global coin, 10-block coin, page-fitted"
               " coin, in-place permutation) with outlier-robust and model-free statistics. What that measurement supports: a residual"
               " that is suggestive at 2.4-3.1 sigma depending on the null and disappears under the combination of honest page"
               " heterogeneity and capping, plus a first-half concentration that is more consistent with one dense region than with a"
               " book-wide regime. Not covered: rejection strength varying within a page, modulation by key or plaintext structure, and"
               " regional transcription quality. In particular the note's inference that this 'leans towards key structure rather than an"
               " output filter' is not supported by anything measured here: a page-level rate difference is equally consistent with pages"
               " carrying different content. Reopens to established if a longer stream of the same statistics is available (EXP-657 puts"
               " the requirement at about 344 doublets) or if a fixed covariate predicts the local rate with one degree of freedom.",
        evidence=["analysis/lane_751_doublet_ordering_controls.py", "analysis/lane_751_doublet_ordering_controls.json",
                  "analysis/lane_752_doublet_ordering_robustness.json", "analysis/lane_750_doublet_change_points.json"],
        exp="EXP-656-DOUBLET-ORDERING-ROBUSTNESS"),
    dict(
        id="K-INST-306", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="753", epistemic="established",
        text="Regime segmentation by doublet density is not decidable on LP2 at its current data volume. A Poisson change-point detector"
             " calibrated against constant-rate chains recovers 32 % of four implanted boundaries at 86 doublets and invents 1.8"
             " boundaries per chain, so neither the presence nor the absence of a boundary in the corpus means anything; 80 % power"
             " needs about 344 doublets, roughly 51 800 runes, where LP2 holds 87 and the whole book holds about 98.",
        detail="This is a measured property of the instrument, not a result about the cipher, which is why it is filed as established: it"
               " says what our own tests can and cannot see. The power curve is 0.32 / 0.62 / 0.94 / 1.00 at 12 956 / 25 912 / 51 824 /"
               " 103 648 runes, with invented boundaries per constant-rate chain rising 1.8 / 3.4 / 4.4 / 5.4 - so at 4x the detector"
               " detects but does not localise. Consequence for the record: any future statement that the doublet rate has or lacks a"
               " regime boundary in these 12 956 runes is uninformative by measurement, and the 2026-12 impact note's proposed decisive"
               " experiment is closed on this corpus rather than pending. The bar and the plant contrast are in the artifact, so a future"
               " lane with more data can rerun the same calibration instead of re-deriving it.",
        evidence=["analysis/lane_750_doublet_change_points.py", "analysis/lane_750_doublet_change_points.json",
                  "analysis/lane_753_change_point_power_curve.py", "analysis/lane_753_change_point_power_curve.json"],
        exp="EXP-657-DOUBLET-CHANGE-POINT-POWER"),
]


def main():
    for e in EXPS:
        try:
            subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                                  "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                                  "--lane", e["lane"]], check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % e["id"])
    for c in CLAIMS:
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
