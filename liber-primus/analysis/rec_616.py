"""Record the four lanes that close the arrangement question: the deficit is a uniform-rate phenomenon and the clustering was a fluctuation.

What this records, in the order the lanes established it:

  EXP-683  a suppression whose strength drifts block to block was tested as the source of the gap clustering, and is excluded: to reach ac1
           +0.118 needs a drift (sigma 0.10) whose per-window dispersion is already 1.72 against the corpus's 0.92, and the largest drift
           tested (sigma 0.30) reaches only +0.094 while over-dispersing to 4.1. Doublet positions were also tested for periodic residues over
           periods 2-40: the corpus's maximum chi-square is 42.9 against 49.3 +- 0.7 for homogeneous streams, i.e. below the null.
  EXP-684  the gap order was tested against a null that preserves the corpus's own 85 gaps and shuffles only their sequence: ac1 -0.010 +- 0.106
           against the observed +0.384, p 0.0004. So the ordering is not an artefact of the gap distribution, and the gap distribution itself is
           the filter's (KS p 0.77).
  EXP-685  the point process: gap autocorrelation clears the null at lag 1 only (+0.38, z +3.81; lag 2 +0.02, z +0.38), the pair correlation
           is *depleted* at short range (g 0.53 at 20 runes against 0.96), and the per-window count matches the filter's at 4, 8, 16, 32 and 64
           windows (max |z| 1.0). That shape - pairing without bunching - pointed at a few large gaps rather than at a process.
  EXP-686  the robustness test, which decides it: the outlier-free sign test over the same gaps gives p 0.16, and dropping four gaps lowers ac1
           from +0.384 (z 3.77) to +0.102 (z 1.06). The three consecutive large gaps at runes 2740-3140-3852-4389 carry the effect.
  EXP-687  the voids mapped onto the canon: 15 of 57 pages carry no doublet at all where 1.0-1.8 are expected, the rarest has p 0.16 and
           survives no correction over the 55 pages scanned, and the largest void straddles pages rather than sitting inside one.

Together these turn the previous turn's claim around, and the correction is recorded as one: K-INST-329 said the filter reproduces the rate but
not the arrangement. With four more lanes the arrangement clause does not hold - the corpus's gap *distribution* is the filter's, its per-window
dispersion is the filter's at every scale, and the one departure is a localised run of three large gaps whose collective rarity is a few
percent. So the doublet deficit is consistent with a uniform, memoryless suppression at supp 0.827 and carries no regime boundaries, no key
period, and no section structure. That closes the foothold the previous turn proposed, which is worth more than leaving it open: an exploitable
hypothesis measured away for four cheap lanes is the cheapest kind of negative result.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-683-FILTER-MODULATED", lane="770",
         question="Is the corpus's gap clustering produced by a suppression strength that varies by section, and are doublet positions "
                  "periodic in a way a key period would explain?",
         method="Streams of 12 956 runes from the soft filter on a KJV transliteration with supp drifting block to block at five spreads "
                "(sigma 0 to 0.30) over three block counts (8, 16, 32), 80 replications per cell - 1 200 streams; measured "
                "gap ac1, index of dispersion over 32 windows, and the maximum chi-square of doublet positions modulo periods 2-40.",
         result="Both excluded. The closest cell to the corpus's ac1 (+0.118 at sigma 0.10 over 8 blocks, z +2.20) already over-disperses to "
                "1.72 against the corpus's 0.92, and the largest drift tested reaches +0.094 at dispersion 4.11 - the direction of the "
                "trade-off is wrong, since reaching +0.384 would need dispersion near 4.5. Periodic residues are below the null: maximum "
                "chi-square 42.9 for the corpus against 49.3 +- 0.7 for homogeneous streams over periods 2-40.",
         verdict="negative", artifact="analysis/lane_770_doublet_regimes.json"),
    dict(id="EXP-684-GAP-ORDER-NULL", lane="771",
         question="Is the +0.384 gap autocorrelation a property of the order, or an artefact of the gap distribution's shape?",
         method="Permutation null on the corpus's own 85 gaps (20 000 shuffles), preserving mean and variance exactly and changing only the "
                "sequence; plus 200 filter streams on the corpus-length plaintext for a sample-size-matched band and a two-sample "
                "Kolmogorov-Smirnov comparison of the gap distributions.",
         result="Order, not shape. Shuffling gives ac1 -0.010 +- 0.106, so the observed +0.384 has p 0.0004 (z +3.72); the filter at supp 0.827 "
                "gives -0.005 +- 0.120 with 80 gaps against the corpus's 85, so the earlier band was not a variance artefact (z +3.25); and the "
                "gap distributions are indistinguishable (KS D 0.071, p 0.77, mean 150.8 against 157.2).",
         verdict="pass", artifact="analysis/lane_771_gap_order_null.json"),
    dict(id="EXP-685-DOUBLET-POINT-PROCESS", lane="772",
         question="At what scale are the doublets clustered - is the dependence a trend over several gaps, and does it bunch at short range?",
         method="The doublet positions as a point process on the 12 956-rune book: gap autocorrelation at lags 1-8 against a permutation null, "
                "pair correlation g(r) at twelve radii from 1 to 3 200 runes, and the index of dispersion at 4, 8, 16, 32 and 64 windows, "
                "against 120 filter streams of the same length.",
         result="Pairwise, not a trend, and depleted rather than bunched. Autocorrelation clears the null at lag 1 only (+0.38, z +3.81; lag 2 "
                "+0.02, z +0.38). Pair correlation is below the filter at every radius up to 100 runes (0.53 at 20 against 0.96, i.e. fewer "
                "close pairs than chance) and only mildly above one at 200-1 600 (1.04-1.06, z +0.7 to +0.9). Dispersion matches the filter at "
                "all five scales (max |z| 1.0).",
         verdict="inconclusive", artifact="analysis/lane_772_doublet_pointprocess.json"),
    dict(id="EXP-686-GAP-ORDER-ROBUST", lane="773",
         question="Does the gap ordering survive tests that no outlier can move?",
         method="A sign test on the 2x2 table of consecutive gaps above and below the median (outlier-free by construction), with a 20 000-"
                "shuffle null; the autocorrelation recomputed with the k largest gaps removed, k = 0 to 6; the positions of the six largest "
                "gaps; and a two-regime plant to measure the detector's power.",
         result="It does not. Long gaps follow long gaps 24 times against 20.3 +- 2.3 shuffled (z +1.60, p 0.16), and removing four gaps takes "
                "ac1 from +0.384 (z 3.77) to +0.102 (z 1.06) - the effect is the three consecutive large gaps at runes 2740-3140, 3140-3852 and "
                "3852-4389. The plant also shows the sign test is the weaker instrument against a two-regime modulation (ac1 +0.315 yet "
                "chi-square 1.29), so this lane's null is read together with EXP-683's dispersion exclusion, not instead of it.",
         verdict="negative", artifact="analysis/lane_773_gap_order_robust.json"),
    dict(id="EXP-687-DOUBLET-VOID-MAP", lane="774",
         question="Do the doublet voids align with the page structure of the canon?",
         method="Every gap of 300 runes or more mapped from rune index onto the 57 page segments, with the expected doublet count and the "
                "probability of an empty stretch; the per-page doublet counts with exact binomial tails, corrected over the 55 pages scanned.",
         result="Nothing page-aligned. Fifteen pages carry no doublet where 1.0-1.8 are expected, the rarest has p 0.16, and 55 times that is "
                "8.99 - no correction survives. The largest void (runes 1038-1591, 553 runes) straddles pages 4-6, and the 712-rune gap spans "
                "pages 12-16. The empty stretches therefore cross page boundaries rather than respecting them.",
         verdict="negative", artifact="analysis/lane_774_doublet_void_map.json"),
]

CLAIMS = [
    dict(id="K-INST-330", section=SEC, lane="770", epistemic="established",
         text="Neither mechanism that could order doublets inside one construction does: a suppression strength drifting block to block reaches "
              "gap ac1 +0.118 at a per-window dispersion of 1.72 (corpus 0.92) and +0.094 at 4.11, so the trade-off runs the wrong way, and "
              "doublet positions are not periodic - the maximum chi-square over periods 2-40 is 42.9 against 49.3 +- 0.7 for homogeneous "
              "streams.",
         detail="Why established. 1 200 streams across a 5x3 grid of drift and block count, every cell compared on two statistics at once, and "
                "the periodic test quoted as the maximum over the 39 periods searched so the search cannot manufacture a hit. What it settles: "
                "a section-varying suppression and a periodic key are both out as explanations of the arrangement, and they are out for "
                "measured reasons rather than for lack of trying. What it does not settle: on its own it says the clustering comes from "
                "somewhere else, which EXP-686 then answers by showing the clustering does not exist beyond one local event. related: EXP-683, "
                "EXP-686, K-INST-329, K-INST-331.",
         evidence=["analysis/lane_770_doublet_regimes.py", "analysis/lane_770_doublet_regimes.json"],
         exp="EXP-683-FILTER-MODULATED"),
    dict(id="K-INST-331", section=SEC, lane="774", epistemic="established",
         text="LP2's doublet deficit is a uniform-rate phenomenon: the gap distribution is indistinguishable from a constant soft filter's "
              "(KS p 0.77), the per-window doublet count matches it at 4, 8, 16, 32 and 64 windows (max |z| 1.0), no page is empty beyond chance "
              "(15 empty pages, rarest p 0.16, Bonferroni over 55 pages 8.99), and the apparent lag-1 clustering of the gaps is carried by three "
              "consecutive large gaps - removing four takes ac1 from +0.384 to +0.102 and the outlier-free sign test gives p 0.16.",
         detail="Why established. Five lanes, each with the null that can refute it: a permutation null that preserves the corpus's own gap "
               "multiset, a point process measured against filter streams of the same length, a sign test no outlier can move, a trim table "
               "showing the decay of the effect with each removed gap, and a page-level scan with the correction the scan needs. What it "
               "settles: the doublet anomaly carries no regime boundaries, no key period and no section structure, so it cannot be segmented "
               "into separately adjudicable parts and the foothold proposed on the strength of the autocorrelation is retired. What remains: "
               "the deficit itself (0.664 % against 3.45 %), which is still the only broken symmetry in the corpus, and which a memoryless "
               "suppression at supp 0.827 reproduces - orthogonally, K-INST-327 already excluded key structure as its source. related: EXP-684, "
               "EXP-685, EXP-686, EXP-687, K-INST-328, K-INST-329, K-INST-327.",
         evidence=["analysis/lane_771_gap_order_null.py", "analysis/lane_771_gap_order_null.json",
                   "analysis/lane_772_doublet_pointprocess.py", "analysis/lane_772_doublet_pointprocess.json",
                   "analysis/lane_773_gap_order_robust.py", "analysis/lane_773_gap_order_robust.json",
                   "analysis/lane_774_doublet_void_map.py", "analysis/lane_774_doublet_void_map.json"],
         exp="EXP-687-DOUBLET-VOID-MAP"),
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
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            print("already recorded: %s" % c["id"])
    subprocess.run(LED + ["promote", "--id", "K-INST-329", "--to", "bounded", "--reason",
                          "narrowed by EXP-684/685/686/687: the rate clause holds, the arrangement clause does not. The corpus's gap "
                          "distribution is the filter's (KS p 0.77) and the per-window dispersion matches it at every scale, so the "
                          "2.6-4.1 sigma mismatch in the clause came from a variance-weighted statistic dominated by three consecutive large "
                          "gaps - removing four drops ac1 from +0.384 to +0.102 and an outlier-free sign test gives p 0.16. The corrected "
                          "statement is K-INST-331.", "--evidence", "analysis/lane_773_gap_order_robust.json"], check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
