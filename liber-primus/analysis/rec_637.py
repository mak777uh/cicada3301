"""Record the shape on the ledger's own corpus, reconcile it with the claim that already existed, and name the corpus problem.

Two things happened while writing this up. First, the shape claim I was about to record already existed in a different form - K-STAT-21,
measured in December on 58 unsolved pages and 13 556 runes, concluding the same thing on lags 2 to 25 with a page-shuffle null. Two
independent measurements on different loaders agreeing is worth more than either, so the new claim says so rather than replacing it.
Second, they do not agree to the digit, and the reason is not noise: the two corpora are different sizes. That is a defect in the record
that every statistic here is exposed to, and it gets its own claim.
"""
import json
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "2. Statistics of the corpus and what they exclude"

CLAIMS = [
    dict(id="K-STAT-31", section=SEC, lane="795", epistemic="established",
         text="On the ledger's own unsolved corpus - 55 pages, 12 956 runes, 12 901 adjacent pairs inside pages - the repeat suppression is "
              "a lag-1 rule and nothing else, and the whole corpus is indistinguishable from a memory-one uniform 29-ary process: 86 repeats "
              "at lag 1 (0.667 per cent, z -16.2 against an iid null of the same page lengths, and z -0.32 against the soft repair at s = "
              "0.807), lags 2-40 averaging 3.4371 per cent against an iid 3.4481 per cent with max |z| 2.89 and none beyond 3 sigma, "
              "unigram chi-square 26.36 on 28 df, and bigram chi-square 1 299 against a null of 1 258 +- 43 (z +0.96).",
         detail="Why established. Exhaustive counts, and every null is a simulation at the corpus's own page lengths rather than an analytic "
                "error that ignores the dependence between overlapping pairs - which is what makes the 39 flat lags a statement rather than a "
                "coincidence. Convergence: K-STAT-21 reached the same conclusion in December on 58 pages and 13 556 runes with a page-shuffle "
                "null, over lags 2-25; two loaders, two nulls, one answer. What it adds to K-STAT-21: lags 26-40, the uniform margins and the "
                "bigrams against their own nulls, and the memory-one reading that makes every statistic at distance >= 2 noise by construction. "
                "What it does not settle: the drift of the strength along the book (gap ac1 +0.384), and whether a flat tail is a property of "
                "the pad or of the repair. related: EXP-714, EXP-716, K-STAT-21, K-INST-358, K-INST-361.",
         evidence=["analysis/lane_795_lag_profile.py", "analysis/lane_795_lag_profile.json", "analysis/lane_797_memory_one.py",
                   "analysis/lane_797_memory_one.json", "docs/ELEPHANT.md"],
         exp="EXP-716-MEMORY-ONE"),

    dict(id="K-INST-361", section=SEC, lane="795", epistemic="bounded",
         text="The tree carries two different definitions of the unsolved corpus and statistics do not always say which one they use: 55 "
              "pages and 12 956 runes (the one the sweeps and the ledger's round numbers use) and 58 pages and 13 556 runes (the one "
              "EXP-297 measured). The same lag-1 statistic reads 86 of 12 901 = 0.193 of expectation on the first and 104 of 13 556 = 0.225 "
              "on the second - a 16 per cent difference in the headline ratio, produced by the corpus rather than by the measurement.",
         detail="Why bounded. The two counts are both correct on their own corpus; what is unresolved is which corpus the project means, and "
                "nothing in the tree says. What it settles: a ratio quoted from one definition cannot be compared with a z computed on the "
                "other, and the difference is large enough to move a conclusion that turns on a factor. What it does not settle: which "
                "definition is right - that is a decision about what the 55 pages are, and it belongs to the map, not to a lane. Until it is "
                "decided, every statistic should name its corpus in the claim text, which is why K-STAT-31 names its runes. related: K-STAT-21, "
                "K-STAT-31, EXP-714.",
         evidence=["analysis/lane_795_lag_profile.json", "analysis/lane_796_doublet_site_split.json", "docs/ELEPHANT.md"],
         exp="EXP-714-LAG-PROFILE"),
]


def main():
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
    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/three_lanes.py",
                 "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
