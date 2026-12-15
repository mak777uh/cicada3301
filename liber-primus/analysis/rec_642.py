"""Two order statistics that cannot both be face-value right, and the map records the conflict instead of picking a side.

Chain of three measurements this cycle:

  1  E23 - plants: a strength driven by the plaintext at word scale and one driven by the key, both at the corpus's own doublet rate, give
     ac(1) of +0.009 and -0.013. Neither reproduces the corpus's +0.380, because a modulation that changes inside a word averages out over the
     ~150 sites between two doublets.
  2  E24 - variance-time: the counts of doublets in windows of 50 to 1600 sites have an index of dispersion at or below one, z between -1.4
     and +1.7. The counts are Poisson at every scale.
  3  E25 - permutation: ac(1) = +0.3795 against a null that shuffles the observed gaps among themselves (which assumes nothing about their
     distribution): mean -0.012, sd 0.104, p = 0.0004. The correlation is not an artefact of a geometric null.

2 and 3 cannot both be face value. An event process with ac(1) = 0.38 has its window counts inflated by roughly 1 + 2(1 - gap/w) 0.38, i.e. by
70 per cent at w = 1600 - and the corpus shows no inflation anywhere. So either the gap correlation is carried by a few adjacent long gaps in
a way that does not move the counts (which the permutation test cannot separate from a pervasive correlation), or the gap series is not a
stationary event process because page breaks interrupt it.

Recording it as a conflict is the honest move: both numbers were measured with stated nulls, and picking the convenient one is how the prose
this project keeps auditing gets written.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SEC = "2. Statistics of the corpus and what they exclude"

EXPS = [
    dict(id="EXP-723-STRENGTH-SOURCE", lane="803",
         question="Can the observable tell a text-driven repair from a key-driven one, and does either reproduce the corpus's lag-1 gap "
                  "clustering?",
         method="Three plants at the corpus's own doublet rate (the base strength calibrated per plant, so the plants differ only in where the "
                "strength varies): constant, modulated by a plaintext property (high-frequency letters), modulated by a key property. 60 runs "
                "each, reporting the rate, ac(1) of the gaps and lags 1 to 6.",
         result="Constant ac(1) = -0.016, text-driven +0.009, key-driven -0.013, all with an estimator sd of about 0.10, against the corpus's "
                "+0.380. Neither member of either family reproduces the signature: a modulation that changes within a word averages out over "
                "the ~150 sites between two doublets, so word-scale and key-scale strength variation cannot be the cause.",
         verdict="pass", artifact="analysis/lane_803_strength_source.py"),
    dict(id="EXP-724-VARIANCE-TIME", lane="804",
         question="At what scale, if any, is the doublet count overdispersed - i.e. where does the clustering live?",
         method="Counts of doublets in consecutive windows of 50, 100, 200, 400, 800 and 1600 sites; index of dispersion per width; compared "
                "with 200 memory-one chains at the corpus's rate cut into the corpus's own page lengths.",
         result="Dispersion is at or below Poisson at every width: z = -1.42, -1.41, -0.42, +0.89, +1.72, -0.76. No scale shows an excess "
                "beyond three sigma, and the counts are therefore Poisson from 50 to 1600 sites.",
         verdict="pass", artifact="analysis/lane_804_variance_time.py"),
    dict(id="EXP-725-GAP-PERMUTATION", lane="805",
         question="Does the gap autocorrelation survive a null that assumes nothing about the gap distribution, or was it the geometric null "
                  "that produced it?",
         method="20 000 permutations of the 85 observed inter-doublet gaps, which preserve their distribution exactly and destroy only their "
                "order; one-sided p for the observed ac(1).",
         result="Observed ac(1) = 0.3795 against a permutation null of -0.0115 +- 0.1038 (p95 0.171, p99 0.251, max 0.518): p = 0.0004. The "
                "correlation is not an artefact of the model null, and it is not the geometric assumption.",
         verdict="pass", artifact="analysis/lane_805_gap_permutation.py"),
]

CLAIMS = [
    dict(id="K-STAT-37", section=SEC, lane="805", epistemic="established",
         text="The lag-1 autocorrelation of the inter-doublet gaps, +0.3795, survives a distribution-free null: 20 000 permutations of the 85 "
              "observed gaps give -0.0115 +- 0.1038 (p95 0.171, p99 0.251, maximum 0.518), so p = 0.0004. The correlation is a property of the "
              "order of the gaps, not of a geometric model imposed on them.",
         detail="Why established. A permutation null assumes nothing about the marginal, so it covers the failure mode the model null could not: "
                "three gaps carry 15 per cent of the total, and a heavy tail inflates the estimator's variance. What it settles: the correlation "
                "is real as an ordering statistic. What it does not settle: its *shape*. A permutation test cannot separate a pervasive mild "
                "correlation from a handful of adjacent long gaps, and the dispersion measurement says it is not pervasive - so the two have to "
                "be reconciled before either is used as evidence about the cipher. related: EXP-725, K-STAT-36, K-STAT-38.",
         evidence=["analysis/lane_805_gap_permutation.py", "analysis/lane_805_gap_permutation.json", "docs/ELEPHANT-MAP.md"],
         exp="EXP-725-GAP-PERMUTATION"),

    dict(id="K-STAT-38", section=SEC, lane="804", epistemic="bounded",
         text="The doublet count is Poisson at every scale from 50 to 1600 sites (index of dispersion z between -1.42 and +1.72 against 200 "
              "memory-one chains), which is incompatible with a pervasive lag-1 gap correlation of +0.38: such a correlation would inflate the "
              "window counts by about 70 per cent at w = 1600. Both numbers have stated nulls, so the conflict is recorded rather than resolved "
              "in favour of either.",
         detail="Why bounded. Each of the two measurements is sound on its own terms - permutation p = 0.0004 for the correlation, six widths "
                "with calibrated nulls for the dispersion - and the arithmetic that relates them (dispersion = 1 + 2 sum over lags of the gap "
                "autocorrelation, weighted by window length) is standard for a stationary event process. So at least one of the process's "
                "assumptions is violated: either the correlation is carried by a few adjacent long gaps rather than being pervasive, or the gap "
                "series is not stationary because page breaks interrupt it and a doublet cannot span a page. What it settles: the map has an "
                "internal conflict on its only residual anomaly, and it is written down. What it does not settle: which way it breaks - that "
                "needs both statistics recomputed with page breaks treated explicitly, which is the next measurement. related: EXP-724, "
                "K-STAT-37, K-STAT-36, K-STAT-34.",
         evidence=["analysis/lane_804_variance_time.py", "analysis/lane_804_variance_time.json", "docs/ELEPHANT-MAP.md"],
         exp="EXP-724-VARIANCE-TIME"),
]

ROWS = [
    {"id": "E23", "date": "2026-12-15", "lane": "803", "claims": [], "experiments": ["EXP-723-STRENGTH-SOURCE"],
     "statistic": "ac(1) of the gaps for three planted strengths at the corpus's own rate",
     "value": "constant -0.016, plaintext-driven +0.009, key-driven -0.013, estimator sd about 0.10, against the corpus's +0.380",
     "null": "each plant's own 60 runs, so the estimator's noise is measured rather than assumed",
     "argument": "statistic",
     "excludes": ["a strength that varies at word scale or at key scale as the cause of the clustering"],
     "leaves": "variation at the scale of the events themselves (~150 sites), or a cause that is not a varying strength at all",
     "bears_on": ["V-DELETE", "V-SILENT", "autokey"],
     "next": "a plant whose strength varies at the event scale, since that is the only scale the two failed plants did not cover"},
    {"id": "E24", "date": "2026-12-15", "lane": "804", "claims": ["K-STAT-38"], "experiments": ["EXP-724-VARIANCE-TIME"],
     "statistic": "index of dispersion of the doublet count at six window widths",
     "value": "z = -1.42, -1.41, -0.42, +0.89, +1.72, -0.76 for w = 50 to 1600; the counts are Poisson at every scale",
     "null": "200 memory-one chains at the corpus's rate and page lengths",
     "argument": "statistic",
     "excludes": ["a rate that drifts slowly enough to clump events at any scale from 50 to 1600 sites",
                  "any rate modulation as the cause of the gap clustering, at the scales measured"],
     "leaves": "a conflict: the gap correlation is real by permutation (p = 0.0004) and predicts a dispersion excess that is not there",
     "bears_on": ["V-DELETE", "V-SILENT", "autokey"],
     "next": "recompute both statistics with page breaks treated explicitly, since a doublet cannot span a page and the gap series is therefore "
             "not stationary"},
    {"id": "E25", "date": "2026-12-15", "lane": "805", "claims": ["K-STAT-37"], "experiments": ["EXP-725-GAP-PERMUTATION"],
     "statistic": "ac(1) of the gaps against a permutation null",
     "value": "+0.3795 against -0.0115 +- 0.1038 over 20 000 shuffles, p = 0.0004",
     "null": "the observed 85 gaps shuffled among themselves, which assumes nothing about their distribution",
     "argument": "statistic",
     "excludes": ["the explanation that the +0.38 was an artefact of the geometric null or of the estimator's variance"],
     "leaves": "the shape question: pervasive correlation or a few adjacent long gaps - a permutation test cannot separate them",
     "bears_on": ["V-DELETE", "V-SILENT", "autokey"],
     "next": "a shape statistic that is not an average of products: the run lengths of above- and below-median gaps, which distinguishes "
             "clumping from a heavy tail without any model"},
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

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    for nr in ROWS:
        if nr["id"] not in have:
            rows.append(nr)
    for r in rows:
        if r["id"] == "E22":
            r["next"] = ("answered as far as it goes: E23 shows neither word-scale nor key-scale strength variation reproduces the signature, "
                         "E24 finds no dispersion at any scale, and E25 confirms the correlation against a distribution-free null - so the shape "
                         "question is next (E25)")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
