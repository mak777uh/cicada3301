"""The boundary question: is the ciphertext one object, and if not, where are its seams?

Asked directly this session, and answered by construction rather than by eye. Six lanes: a scan statistic on windows (867), a calibrated
change-point scan on three channels with plants at four amplitudes (868), a mechanism test on the dispersion of the gaps (869), page-level and
region-level marginal tests with matched nulls (870, 871), the evenness spectrum against two concrete keystream models (873), and the robustness
and localization of the one live anomaly (874) plus the audit item that pointed at the same place (875).

The answer, in one line: **no seam is visible in any channel the ciphertext exposes, and the one real heterogeneity is not a seam** - the spacing
of doublets is uneven in the front of the book while their rate is flat everywhere.

Recorded here:

  * `K-STAT-79` - no intensity edge in the doublet, F or step channel, with the amplitude that would have been seen;
  * `K-STAT-80` - no page and no 1 000-3 000 rune stretch has a rune distribution of its own, and the apparent excess evenness is the repair seen
    through a marginal fitted on the same runes;
  * `K-STAT-81` - the gap clustering is concentrated in the first half and carried by the 3 140-3 852 stretch;
  * `K-INST-399` / `K-INST-400` - two instrument facts that a later reader needs: a dispersion test that failed its own plant is not a negative,
    and with 86 events the localization of any boundary is bounded;
  * `E87`-`E89` on the map, `P24-SEGMENT-PREREG` in the plan, and `A5-09` closed in the register.

    python3 analysis/rec_703.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-792-SEGMENT-BOUNDARIES"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def load(name):
    return json.load(io.open(os.path.join(HERE, name), encoding="utf-8"))


def main():
    s7 = load("lane_867_segment_boundaries.json")
    s8 = load("lane_868_doublet_boundary_scan.json")
    s9 = load("lane_869_mechanism_edges.json")
    s70 = load("lane_870_page_alphabet.json")
    s71 = load("lane_871_region_alphabet.json")
    s73 = load("lane_873_balance_matched.json")
    s74 = load("lane_874_gap_robust.json")
    s75 = load("lane_875_a5_09_edges.json")

    ch = s8["channels"]
    pl = s8["power"]["plants"]
    once(
        map_ledger.record_experiment, EXP,
        question="Is the 12 956-rune ciphertext a single homogeneous object, or are there seams where the enciphering changed?",
        method="a window scan statistic (widths 200-800) and a longest-desert statistic on the doublet positions; a Poisson LLR change-point scan "
               "at every 25 runes on three channels (doublet positions, the F rune, positions where the step stream repeats) against 2 000 "
               "filtered-iid draws, with plants at four amplitudes and two locations; a BIC-penalised piecewise-Poisson fit; a dispersion and "
               "serial-correlation test on the 85 gaps with a permutation of the gap order; per-page and per-region monogram chi-square against "
               "matched nulls; an evenness spectrum with the marginal fitted separately on each sample, against an OTP-class plant and a "
               "shuffled-deck-keystream plant; and the robustness of the gap autocorrelation",
        result="Edges: max LLR %s (doublets, at %d), %s (F, at %d), %s (step, at %d) against null maxima %s / %s / %s - nothing. A planted "
               "repair-off boundary reads LLR %s at 3000 and %s at 6025, so the scan has power to within 25 runes for that kind of edge; a plant "
               "that moves s to 0.95 reads %s / %s, and plants at 0.90 and 0.88 read %s-%s, below the bar. Marginals: worst page chi-square %s "
               "against a null p99 of %s; region maxima %s / %s / %s against null maxima %s / %s / %s. Evenness: corpus reads %s / %s / %s / %s / "
               "%s at 250-3000 runes, inside both the OTP plant (%s) and the deck plant (%s). Clustering: ac(1) %s overall (z %s), %s in the first "
               "half (z %s) against %s in the second, and %s once the 3 140-3 852 stretch is collapsed. Deserts: longest %d runes, null mean %s, "
               "p %s. Page-local doublets: %d of %d in the first twenty runes (null %s +- %s, p %s)."
               % (ch["doublets"]["max_llr"], ch["doublets"]["at"], ch["F"]["max_llr"], ch["F"]["at"],
                  ch["step_equal"]["max_llr"], ch["step_equal"]["at"],
                  ch["doublets"]["null_max"], ch["F"]["null_max"], ch["step_equal"]["null_max"],
                  pl[6]["max_llr"], pl[7]["max_llr"], pl[0]["max_llr"], pl[1]["max_llr"],
                  pl[2]["max_llr"], pl[5]["max_llr"],
                  s70["worst_pages"][0]["chi2"], s70["bar99_max_page_chi2"],
                  s71["1000"]["max_chi2"], s71["2000"]["max_chi2"], s71["3000"]["max_chi2"],
                  s71["1000"]["null_max_mean"], s71["2000"]["null_max_mean"], s71["3000"]["null_max_mean"],
                  s73["observed"]["250"], s73["observed"]["500"], s73["observed"]["1000"], s73["observed"]["2000"], s73["observed"]["3000"],
                  [s73["models"]["otp"][k]["mean"] for k in ("250", "500", "1000", "2000", "3000")],
                  [s73["models"]["deck"][k]["mean"] for k in ("250", "500", "1000", "2000", "3000")],
                  s74["variants"]["all"]["observed"], s74["variants"]["all"]["z"],
                  s74["variants"]["first_half"]["observed"], s74["variants"]["first_half"]["z"],
                  s74["variants"]["second_half"]["observed"], s74["variants"]["desert_collapsed"]["observed"],
                  s7["A_scan"]["longest_desert"]["observed"]["length"], s7["A_scan"]["longest_desert"]["null_mean"],
                  s7["A_scan"]["longest_desert"]["p_upper"],
                  s75["first20"]["observed"], s75["page_slots_of_20"], s75["first20"]["null_mean"],
                  s75["first20"]["null_sd"], s75["first20"]["p_two_sided"]),
        verdict="pass",
        artifacts=["analysis/lane_867_segment_boundaries.py", "analysis/lane_867_segment_boundaries.json",
                   "analysis/lane_868_doublet_boundary_scan.py", "analysis/lane_868_doublet_boundary_scan.json",
                   "analysis/lane_869_mechanism_edges.py", "analysis/lane_869_mechanism_edges.json",
                   "analysis/lane_870_page_alphabet.py", "analysis/lane_870_page_alphabet.json",
                   "analysis/lane_871_region_alphabet.py", "analysis/lane_871_region_alphabet.json",
                   "analysis/lane_873_balance_matched.py", "analysis/lane_873_balance_matched.json",
                   "analysis/lane_874_gap_robust.py", "analysis/lane_874_gap_robust.json",
                   "analysis/lane_875_a5_09_edges.py", "analysis/lane_875_a5_09_edges.json"],
        lane="867")

    once(map_ledger.record_claim, "K-STAT-79",
         "There is no seam in the ciphertext's intensity: the doublet, F and step rates are constant over all 12 956 runes, and an edge that "
         "switched the repair off would have been found to within 25 runes wherever it sat",
         detail="The direct test of whether the book is one object. A Poisson likelihood-ratio scan over every split point at 25-rune spacing, on "
                "three channels, against 2 000 filtered-iid corpora of the same page structure. **Corpus.** Doublets: max LLR **2.37** at 4575, "
                "null mean 2.63 with p99 6.63 and maximum 8.82 over 2 000 draws, p 0.51. The F rune, the interrupter candidate: **2.04** at 650, "
                "null p99 6.45, maximum 10.83, p 0.65. Positions where the step stream repeats: **1.49** at 10 725, null p99 7.00, maximum 9.11, "
                "p 0.86. No channel reaches its null's median. **Power, which is the part that makes this a measurement rather than an absence.** "
                "A planted boundary that stops repairing at 3 000 reads LLR 45.2 and locates it at 3 000 exactly; at 6 000 it reads 55.1 and "
                "locates it at 6 025. A plant that moves s to 0.95 - a fourfold drop in doublet rate - reads 14.1 and 16.0, above the bar but "
                "with a location error of 75 and 975 runes. Plants at s 0.90 and 0.88, rate changes of 1.6x and 1.35x, read 1.7 to 6.4 and are "
                "invisible. So: an intensity edge of the kind that switches the repair off is excluded at every position; an edge that modulates "
                "s by less than about half could hide anywhere. **A negative that is not used.** The BIC-penalised piecewise-Poisson fit "
                "(`lane_867`) prefers four breaks on the corpus, but 74 of 200 null streams also prefer four and the corpus's likelihood gain of "
                "10.42 sits below the null's maximum of 17.68, so the penalty is simply too weak to be evidence either way and no claim rests on it.",
         epistemic="established",
         evidence=["analysis/lane_868_doublet_boundary_scan.py", "analysis/lane_868_doublet_boundary_scan.json",
                   "analysis/lane_867_segment_boundaries.py", "analysis/lane_867_segment_boundaries.json"],
         experiment=EXP, section=STAT, lane="868")

    once(map_ledger.record_claim, "K-STAT-80",
         "No page and no 1 000-3 000-rune stretch of the book has a rune distribution of its own, and the apparent excess evenness is the repair "
         "seen through a marginal fitted on the same runes",
         detail="If the book were assembled from pieces enciphered under different alphabets, a piece would carry its own frequencies. It does not. "
                "**Per page** (55 pages, 66 to 277 runes): worst chi-square 38.3 on 28 df, against a null maximum whose 95th and 99th percentiles "
                "over 500 matched draws are 55.2 and 60.6 - no page flags. **Per region**, windows of 1 000 / 2 000 / 3 000 runes at a quarter-"
                "length stride: maxima 34.9 / 31.3 / 28.5 against null maxima 47.9 / 46.8 / 47.5, p 1.00 at every scale. **The trap I walked into "
                "and out of.** `lane_871` first read as if every stretch were far too even (mean chi-square 22.8 / 20.3 / 18.9 against 28 df, z "
                "-3.3 to -3.7), which would have been a strong statement about a balanced keystream. Two artefacts produced it: the reference "
                "marginal was fitted on the same runes being tested, which deflates the statistic by about 1 - L/n, and the plants were scored "
                "against the corpus's marginal while carrying their own. With the marginal fitted separately on each sample the corpus reads "
                "25.19 / 24.35 / 22.73 / 21.36 / 17.68 at 250-3 000 runes, inside an OTP-class plant at 25.91 / 25.25 / 23.81 / 21.69 / 20.04 (z "
                "between -0.92 and -0.14) and inside a shuffled-deck-keystream plant at 25.05 / 24.48 / 23.60 / 21.95 / 20.28 (z between -0.59 "
                "and +0.13). A permutation null that holds the multiset exactly fixed gives z -2.32 at 250 runes, and that deficit is the repair "
                "itself: forbidding repeats spreads symbols. So the evenness carries no signal, and the statistic has no power to separate the two "
                "keystream models either - both cover the corpus.",
         epistemic="established",
         evidence=["analysis/lane_870_page_alphabet.py", "analysis/lane_870_page_alphabet.json",
                   "analysis/lane_871_region_alphabet.py", "analysis/lane_871_region_alphabet.json",
                   "analysis/lane_873_balance_matched.py", "analysis/lane_873_balance_matched.json"],
         experiment=EXP, section=STAT, lane="873")

    once(map_ledger.record_claim, "K-STAT-81",
         "The uneven spacing of doublets is not a seam but a front-of-book effect: ac(1) 0.5069 in the first half against 0.1933 in the second, "
         "and collapsing the 3 140-3 852 stretch drops the whole-book figure from 0.3778 to 0.1748",
         detail="`K-STAT-62`'s anomaly is the only live signal the boundary hunt produced, so it matters where it lives. Against 2 000 filtered-iid "
                "draws: all 85 gaps ac(1) **0.3778** (null -0.0127 +- 0.1006, z 3.88, p 0.0005); drop the largest gap 0.2766 (z 2.83); drop the two "
                "largest 0.2549 (z 2.57); first half **0.5069** (z 3.85); second half 0.1933 (z 1.56); with the 712-rune desert collapsed to a "
                "single gap, 0.1748 (z 1.81, p 0.043). So the clustering is real, survives every leave-one-out, and sits mostly in the front half - "
                "it is not the fingerprint of a single outlier. But the *rate* is flat there (`K-STAT-79`), so this is not a piece of different "
                "intensity: it is the timing of the repairs inside one intensity. The three branches a fifth audit proposed for this - episodic s, "
                "far structure in the keystream steps, transcription - remain open, and `P24-SEGMENT-PREREG` is the instrument to separate them.",
         epistemic="bounded",
         evidence=["analysis/lane_874_gap_robust.py", "analysis/lane_874_gap_robust.json"],
         experiment=EXP, section=STAT, lane="874")

    once(map_ledger.record_claim, "K-INST-399",
         "A dispersion test on the gaps between doublets cannot localize a mechanism boundary: it failed to see its own plant, so its empty "
         "result is not a negative",
         detail="The idea was to find a seam in the *mechanism* rather than the rate: split the book at every candidate point and compare the "
                "two halves on the index of dispersion of the gaps and on their serial correlation, with the gap order permuted for the null so "
                "that each side keeps its own multiset. With 85 gaps the dispersion is dominated by one or two long gaps: the null's 99th "
                "percentile of the maximum split difference is 478.3, and a plant built with genuinely bursty repair - s alternating between "
                "0.7365 and 0.8785 every 500 runes, same mean rate, real memory - reads 334.7, under the bar. Only a plant that replaces a whole "
                "half with a lower rate flags (475.8). An instrument that cannot detect the effect it was built for cannot report its absence, so "
                "this lane supports no claim about mechanism seams; the mechanism question is carried by `K-STAT-81` and `P24` instead.",
         epistemic="bounded",
         evidence=["analysis/lane_869_mechanism_edges.py", "analysis/lane_869_mechanism_edges.json"],
         experiment=EXP, section=INST, lane="869")

    once(map_ledger.record_claim, "K-INST-400",
         "With 86 doublets the localization of any boundary is bounded: a rate edge that removes the repair is excluded anywhere, one that changes "
         "the rate by less than about 2x is invisible, and 2 000 runes is the shortest segment this data can resolve",
         detail="The resolution limit, stated so that later negatives inherit it rather than rediscovering it. Detection (LLR above the null "
                "maximum of 8.82) and location error, from the plants of `lane_868`: s to 0.0 at 3 000 - LLR 45.2, error 0; at 6 000 - 55.1, error "
                "25; s to 0.95 (4x fewer doublets) at 3 000 - 14.1, error 75; at 6 000 - 16.0, error 975; s to 0.90 (1.6x) - 2.9 and 1.7, not "
                "detected; s to 0.88 (1.35x) - 6.4 and 4.5, not detected. So the amplitude threshold sits between a 1.6x and a 4x change in the "
                "doublet rate, and the location of a marginal detection is worth only a few hundred runes. Since the doublet is the *only* trace "
                "the repair leaves, no amount of further work on this corpus raises that resolution - only a key can.",
         epistemic="bounded",
         evidence=["analysis/lane_868_doublet_boundary_scan.json", "analysis/lane_867_segment_boundaries.json"],
         experiment=EXP, section=INST, lane="868")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "A5-09" in have:
        for r in rows:
            if r["id"] == "A5-09":
                r["verdict"] = "count reproduces, signal does not; and the desert-offset part does not reproduce at all"
                r["evidence"] = ("K-STAT-79 and lane_875: first twenty runes of each page carry 3 doublets against a filtered-iid null of 7.11 +- "
                                 "2.63 (p 0.14 two-sided), last twenty 10 against 7.6 +- 2.79 (p 0.47). The audit's expectation of 7.3 is right and its "
                                 "observation is right; neither reaches significance against a null that keeps the page structure. Its second half - "
                                 "'7 of 10 deserts begin 54-92 runes after a page opening' - does not reproduce: the ten longest gaps start at "
                                 "offsets 207, 228, 92, 90, 80, 121, 229, 22, 196, 212 inside their pages, two of ten in that window.")
                r["action"] = "closed as a null-typical fluctuation; the boundary question is carried by K-STAT-79 to K-STAT-81"
                r["state"] = "closed"
    new = [
        ("A5-15", "the doublet gaps cluster: ac(1) +0.3795 over all 85 gaps, z 3.7, against +0.083 within pages",
         "confirmed, and localized", "K-STAT-81: 0.3778 with a null of -0.0127 +- 0.1006 (z 3.88, p 0.0005), first half 0.5069 (z 3.85) "
         "against 0.1933 in the second, 0.1748 with the 3 140-3 852 stretch collapsed", "recorded; P24-SEGMENT-PREREG is the instrument that "
         "would separate episodic s from far structure from transcription", "closed"),
        ("A5-16", "the clustering is a hot zone around pages 23-28 and cold zones around pages 14-18 and 38-42",
         "half confirmed: the cold stretch is real, its significance is not, and the hot zone is not where the clustering is",
         "lane_867: the 3 140-3 852 desert is 712 runes, the longest in the book, but a filtered-iid null produces a desert of 721 +- and up to "
         "1 398, so on its own it is p 0.45; lane_874 puts the clustering in the *first* half, not at pages 23-28", "the localization is "
         "recorded in K-STAT-81 and no hot zone is claimed", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A5", "audit_date": "2026-12-17",
                     "source": "fifth external audit, attack session", "claim": claim, "verdict": verdict,
                     "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in erows}
    if "E87" not in ids:
        erows.append({
            "id": "E87", "date": "2026-12-17", "lane": "868",
            "claims": ["K-STAT-79", "K-INST-400"], "experiments": [EXP],
            "statistic": "a Poisson likelihood-ratio scan over every 25-rune split point, on three channels - doublet positions, the F rune, and "
                         "positions where the step stream repeats - against 2 000 filtered-iid corpora with the same page structure, with plants "
                         "at four amplitudes and two locations",
            "value": "doublets 2.37 at 4575, F 2.04 at 650, step 1.49 at 10725, against null maxima 8.82 / 10.83 / 9.11 and null p99 6.63 / "
                     "6.45 / 7.00; plants: s to 0.0 gives LLR 45.2 at exactly 3000 and 55.1 at 6025, s to 0.95 gives 14.1 / 16.0 with a location "
                     "error of 75 / 975, s to 0.90 and 0.88 give 1.7 to 6.4 and are invisible",
            "null": "2 000 filtered-iid streams of 12 956 runes through the identical scan, plus the planted corpus for power",
            "argument": "statistics",
            "excludes": ["a change in the repair rate anywhere in the book, of the amplitude that removes the repair or halves s",
                         "a step in the interrupter F's density, and a step in the step stream's repeat rate"],
            "leaves": ["an intensity edge that changes s by less than about a factor of two, which 86 events cannot resolve",
                       "any seam that leaves the rate unchanged - a key realignment, a change of alphabet with the same marginal"],
            "bears_on": ["K-STAT-34", "K-STAT-62", "K-STAT-78", "K-INST-400"],
            "next": "stop scanning the rate: the channel is closed to its own resolution, and P24 asks the question as a model instead"})
    if "E88" not in ids:
        erows.append({
            "id": "E88", "date": "2026-12-17", "lane": "873",
            "claims": ["K-STAT-80"], "experiments": [EXP],
            "statistic": "per-page and per-region monogram chi-square against matched nulls; and the mean chi-square over non-overlapping windows "
                         "of 250 to 3 000 runes with the marginal fitted separately on each sample, against an OTP-class plant and a "
                         "shuffled-deck-keystream plant",
            "value": "worst page 38.3 against a null p99 of 60.6; region maxima 34.9 / 31.3 / 28.5 against 47.9 / 46.8 / 47.5; corpus evenness "
                     "25.19 / 24.35 / 22.73 / 21.36 / 17.68 inside OTP 25.91 / 25.25 / 23.81 / 21.69 / 20.04 (z -0.92 to -0.14) and inside deck "
                     "25.05 / 24.48 / 23.60 / 21.95 / 20.28 (z -0.59 to +0.13); a fixed-multiset permutation null gives z -2.32 at 250 runes",
            "null": "matched filtered-iid draws for the page and region tests; the sample's own fitted marginal for the evenness spectrum; the "
                    "multiset-preserving permutation for the arrangement test",
            "argument": "statistics",
            "excludes": ["a piece of the book written under a different alphabet order or a different reduction, at page or multi-page scale",
                         "reading the local evenness of the ciphertext as evidence of a balanced keystream"],
            "leaves": ["whether any statistic of this corpus can separate a deck keystream from an independent uniform one - this one cannot",
                       "a piece whose marginal matches the book's by construction"],
            "bears_on": ["K-STAT-76", "K-STAT-68", "K-INST-400"],
            "next": "no further marginal scan; the evenness deficit is the repair, and it is already inside the law's own model"})
    if "E89" not in ids:
        erows.append({
            "id": "E89", "date": "2026-12-17", "lane": "874",
            "claims": ["K-STAT-81", "K-INST-399"], "experiments": [EXP],
            "statistic": "the lag-1 autocorrelation of the 85 gaps between doublets, under four perturbations - drop the largest gap, drop the "
                         "two largest, split the book in halves, collapse the 3 140-3 852 stretch - each against 2 000 filtered-iid draws; plus a "
                         "dispersion-based mechanism scan whose plant is reported as well",
            "value": "all 0.3778 (z 3.88, p 0.0005); drop largest 0.2766 (z 2.83); drop two 0.2549 (z 2.57); first half 0.5069 (z 3.85); second "
                     "half 0.1933 (z 1.56); desert collapsed 0.1748 (z 1.81, p 0.043); the dispersion scan read 121.3 against a null p99 of 478.3 "
                     "while its own bursty plant read 334.7",
            "null": "2 000 filtered-iid streams of the same length with the same page structure, and 4 000 permutations of the gap order for the "
                    "mechanism scan",
            "argument": "statistics",
            "excludes": ["reading the gap clustering as the fingerprint of one outlier region",
                         "using a dispersion test on 85 gaps to claim the absence of a mechanism seam"],
            "leaves": ["episodic s, far structure in the keystream steps, and transcription as three separable causes of the front-half clustering",
                       "the desert structure itself, which is the weakest part of the anomaly: 712 runes against a null that reaches 1 398"],
            "bears_on": ["K-STAT-62", "K-STAT-79", "K-INST-399"],
            "next": "P24-SEGMENT-PREREG: declare K regions and the amplitude, and score the fit against plants that put a boundary in"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    pids = {r["id"] for r in prows}
    if "P24-SEGMENT-PREREG" not in pids:
        prows.append({
            "id": "P24-SEGMENT-PREREG",
            "title": "Ask the segmentation as a declared model with K regions and an amplitude, and score it against plants that put a boundary in",
            "buys": "The rate channels are closed (`K-STAT-79`) and so are the marginal channels (`K-STAT-80`), but the timing of the repairs is "
                    "not uniform (`K-STAT-62`, `K-STAT-81`: ac(1) 0.5069 in the first half against 0.1933 in the second). Scanning for an edge "
                    "cannot use that, because a scan has no model and 86 events give it no resolution down to a few hundred runes. The "
                    "discriminating question is a likelihood ratio between two declared models - one constant s, and s piecewise constant over K "
                    "regions at a stated amplitude - with the boundaries estimated, the ratio calibrated on plants that really do have a boundary, "
                    "and the three candidate causes (episodic s, far structure in the keystream steps, transcription) entered as separate "
                    "predictions about where the boundaries should fall. It is cheap because the events are 85 numbers.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 2.0,
            "hours_basis": "one lane: 85 event positions, a two-model likelihood with unknown boundaries, 2 000 calibrated draws, three plants",
            "optimization": [
                "reuse lane_868's filtered-iid generator and its plant builder, which already produce the four amplitudes",
                "score with the empirical null of the likelihood ratio rather than a theoretical quantile, since 85 events are far from asymptotic",
                "state the predicted boundary locations for each of the three causes before looking at the fitted ones",
            ],
            "evidence": ["analysis/lane_868_doublet_boundary_scan.py", "analysis/lane_874_gap_robust.py",
                         "analysis/lane_869_mechanism_edges.py", "analysis/lane_867_segment_boundaries.json"],
            "probe": "fit K = 2 with the boundary free and report the profile likelihood over positions 500..12 456, against the same profile on 200 "
                     "null streams. If the corpus curve is inside the null's envelope everywhere, the anomaly is not a boundary and the three "
                     "causes shrink to transcription. 40 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
