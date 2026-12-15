"""Record the shape of the corpus, the model it implies, and the instrument the shape killed.

Four measurements and four claims. The shape is the new fact: the corpus is flat at every lag except one, flat in its margins and flat in
its bigrams once the bigram statistic is compared with a proper null, and the surviving anomaly matches a memory-one process with a
suppressed self-transition to within a third of a sigma. The negative is the other half of the cycle: the screen an earlier draft proposed
was a tautology, and its own plant says so at -76 sigma, which is why it is recorded as a claim rather than deleted.
"""
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
PLAN = "analysis/plan-by-impact.jsonl"

EXPS = [
    dict(id="EXP-714-LAG-PROFILE", lane="795", section=SEC,
         question="At which lags does the corpus repeat itself more or less often than a uniform 29-ary stream, not just at lag one?",
         method="Counted adjacent equal symbols at every lag from 1 to 40, inside pages only, and compared each lag against 200 iid simulations of "
                "the same page lengths and against 40 simulations of the soft repair at the strength the deficit implies (s=0.807).",
         result="Lag 1 is 86/12 901 = 0.667 per cent, z = -16.2 against iid and -0.32 against the repair null. Lags 2 to 40 average 3.4371 per "
                "cent against an iid 3.4481 per cent, 41 per cent of them above the null, max |z| 2.89, none beyond 3 sigma. One spike and a "
                "flat tail: a local repair on an iid base, not a window and not a deletion.",
         verdict="pass", artifact="analysis/lane_795_lag_profile.py"),
    dict(id="EXP-715-SITE-SPLIT", lane="796", section=SEC,
         question="Is the doublet deficit a property of the stream, or of the word - do the pairs inside words behave like the pairs that span a "
                  "space?",
         method="Split every adjacent pair of the 12 956 runes into the 9 640 inside words and the 3 261 that span a word break, compared each with "
                "1/29, and compared the two proportions with a two-proportion test rather than by subtracting their z scores.",
         result="Inside words 60/9 640 = 0.622 per cent (z = -15.2, a factor 5.54 below uniform); across breaks 26/3 261 = 0.797 per cent "
                "(z = -8.3, factor 4.32); two-proportion z = -1.06. The deficit does not know where the spaces are, so it is not a word-level "
                "effect. The naive difference of the two z scores is 6.9 and is not a test at all.",
         verdict="pass", artifact="analysis/lane_796_doublet_site_split.py"),
    dict(id="EXP-716-MEMORY-ONE", lane="797", section=SEC,
         question="Is the printed stream a memory-one object - uniform margin, uniform transitions apart from the self-transition, nothing at "
                  "distance two - and could one model produce every statistic measured so far?",
         method="Chi-square on the 29-bin unigram table; chi-square on the 812 off-diagonal bigram cells against 40 iid and 40 repair simulations "
                "rather than against a theoretical p (the cells are a multinomial draw, not a structure); and a windowed test of the memory-one "
                "prediction R(2) = q^2 + (1-q)^2/28 in 16 overlapping 1 500-rune windows.",
         result="Unigram chi-square 26.36 on 28 df (p 0.55, bins 399-492 against 446.8 expected). Bigram chi-square 1 299 against a null of "
                "1 257.8 +- 42.8 iid and 1 263.2 +- 36.0 repair: z = +0.96 and +1.00, flat. Windowed parabola residual +-0.74 sigma. A first-order "
                "chain with q = 0.00667 predicts every measured statistic: the corpus is indistinguishable from an iid uniform 29-ary stream whose "
                "adjacent equalities are suppressed by a factor 5.17.",
         verdict="pass", artifact="analysis/lane_797_memory_one.py"),
    dict(id="EXP-717-REPAIR-SCREEN-PLANT", lane="798", section=INST,
         question="Does the relation a surviving doublet implies - p_i - p_(i-1) = k_(j-1) - k_j - identify the key, or is it vacuous?",
         method="Built the plant: 4 000 runes of English, a key of period 40, the soft filter at s = 0.807. Scored the implied plaintext "
                "difference at every doublet site against an English difference prior, for the true key and for 400 random keys, three ways: no "
                "filter, filtered with the true key-index trace supplied, and the analyst's case with the alignment assumed one index per position.",
         result="No filter, alignment free: the truth scores -76.4 sigma below random keys, because at a doublet site the implied difference is "
                "fixed by the key's own difference pattern and not by the plaintext. Filtered with the true alignment: +2.5 sigma, still short of "
                "3. Analyst's case: -1.5 sigma. The relation holds at every position by definition of the cipher, so stating it at the 86 doublets "
                "adds no information: the screen was never measuring the plaintext.",
         verdict="pass", artifact="analysis/lane_798_repair_screen.py"),
]

CLAIMS = [
    dict(id="K-STAT-21", section=SEC, lane="795", epistemic="established",
         text="The corpus is flat at every distance except one: repeat rate 0.667 per cent at lag 1 (z = -16.2 against iid) against a mean "
              "3.4371 per cent over lags 2-40 where iid gives 3.4481 per cent, with 41 per cent of those lags above the null, a maximum |z| of "
              "2.89 and none beyond 3 sigma. Within a third of a sigma, lag 1 matches the soft anti-repeat repair at strength 0.807, and no lag "
              "beyond 1 carries anything a uniform 29-ary stream would not.",
         detail="Why established. Every lag is counted exhaustively on the whole corpus inside pages, and each is compared with a simulation of "
                "the same page lengths rather than with an analytic error that ignores the dependence between overlapping pairs. What it settles: "
                "the anomaly is one scalar at one lag, and statistics at distance 2 or more are noise by construction - which explains why the "
                "lag-11 coincidence (K-COR-69), the isomorph counts and the long-range correlations came back flat. What it does not settle: the "
                "modulation of the strength along the book (gap ac1 +0.384 is not explained by a constant q), and whether the flat tail is a "
                "property of the pad or of the repair. related: EXP-714, K-STAT-20, EXP-716, K-INST-335.",
         evidence=["analysis/lane_795_lag_profile.py", "analysis/lane_795_lag_profile.json", "docs/ELEPHANT.md"],
         exp="EXP-714-LAG-PROFILE"),

    dict(id="K-INST-358", section=SEC, lane="796", epistemic="established",
         text="The doublet deficit is a property of the stream and not of the word: inside words 60 of 9 640 pairs are repeats (0.622 per cent, "
              "a factor 5.54 below uniform) and across word breaks 26 of 3 261 (0.797 per cent, a factor 4.32); the two proportions differ by "
              "1.06 sigma, so no mechanism has to see spaces to explain the deficit.",
         detail="Why established. Exhaustive counts on the canonical 55 pages, 12 956 runes, and a two-proportion test. The naive comparison of "
                "the two z scores gives 6.9 and is not a test - it double-counts the shared 1/29 baseline, and the first version of this lane made "
                "exactly that mistake before being corrected in the same run. What it settles: word-level explanations are not needed, which "
                "removes a family of codebook and word-substitution readings from the surviving set. What it does not settle: whether a word-level "
                "mechanism is excluded *given* a stream-level one that mimics it - nothing here can see that. related: EXP-715, K-STAT-21, K-INST-353.",
         evidence=["analysis/lane_796_doublet_site_split.py", "analysis/lane_796_doublet_site_split.json", "docs/ELEPHANT.md"],
         exp="EXP-715-SITE-SPLIT"),

    dict(id="K-INST-359", section=INST, lane="798", epistemic="established",
         text="The relation a surviving doublet implies, p_i - p_(i-1) = k_(a(i-1)) - k_(a(i)), is vacuous as a screen: it holds at every "
              "position by the definition of an additive print, so evaluating it at the 86 doublet sites adds no information about the plaintext. "
              "On a plant with a period-40 key the true key scores -76.4 sigma below random keys when the alignment is free and +2.5 sigma when "
              "the true key-index trace is supplied, i.e. the statistic measures the key's own difference pattern rather than the plaintext.",
         detail="Why established. It is a plant with a known answer, three controls in the same lane, and the mechanism of the failure is "
                "stated: at a doublet the implied difference is fixed by the key, which is why the truth scores worse than random on an unfiltered "
                "plant. What it settles: an instrument that looked exact and cheap has no power, and the repair leaves no per-site exact trace "
                "usable against an unknown plaintext. What it does not settle: whether some other function of the same sites has power - this "
                "tests one statistic, not the site set. Recorded rather than deleted so the next reader does not rediscover it as an idea. "
                "related: EXP-717, K-STAT-21, K-INST-360.",
         evidence=["analysis/lane_798_repair_screen.py", "analysis/lane_798_repair_screen.json", "docs/ELEPHANT.md"],
         exp="EXP-717-REPAIR-SCREEN-PLANT"),

    dict(id="K-INST-360", section=SEC, lane="798", epistemic="bounded",
         text="A pad of period L whose key advances on a fired suppression is a stepping wheel, not a periodic-key cipher with noise: the key "
              "index at position i is i plus the number of fires before i, so the phase drifts with the fire count. Periodic-key negatives that "
              "assume one key advance per printed position therefore do not cover the stepping family, and the clock space is priced at 1 742 "
              "hours as if they did.",
         detail="Why bounded. The reframing is an argument from the object in K-STAT-21 and the cipher definition, and it has not been measured: "
                "no plant yet shows that a phase-consistency test recovers a stepping key above chance. What it settles: the shape of the space "
                "the existing periodic negatives leave open, and the reason a sweep over 29^L key symbols is the wrong instrument for it - the "
                "constraint problem is over phases and step counts, which is small. What it does not settle: the power of that test, or whether "
                "the fires are frequent enough (about 359 in 12 901 positions) to make phases separately observable. related: EXP-717, K-STAT-21, "
                "K-INST-352, cycleSymbol_period.",
         evidence=["analysis/lane_798_repair_screen.py", "docs/ELEPHANT.md", "lean/lp2/LP2/Periodic.lean"],
         exp="EXP-717-REPAIR-SCREEN-PLANT"),
]

PLAN_ROW = {
    "id": "P12-STEPPING",
    "title": "Test whether a stepping key is recoverable by phase consistency, before the clock space is priced again",
    "buys": "If it works, the clock space - 1 742 hours of full decode - is reopened at the price of a constraint problem over phases, which is "
            "the kind of space a laptop finishes. If it fails, the repair is a lock with no handle and the OTP-class reading gains a measured "
            "argument rather than an intuition.",
    "yields_reading": "maybe",
    "weight": 3,
    "hours": 2.0,
    "hours_basis": "estimate: one plant with a known stepping key and a known crib, one phase-consistency statistic, one null battery",
    "optimization": [
        "plant first: the screen this replaces looked exact and died at -76 sigma on its own plant, so the plant is the deliverable",
        "use the corpus's own fire budget (359 +- 19) as the first filter, since it costs one pass and no existing adjudicator uses it",
        "keep the statistic local to a crib, so a candidate dies in a few positions rather than after a full decode",
        "reuse the pinned panel and the quadgram table instead of building a new scorer",
    ],
    "evidence": ["docs/ELEPHANT.md", "analysis/lane_798_repair_screen.json", "analysis/lane_797_memory_one.json"],
    "probe": "Generate a plant at s=0.807 with a period-24 stepping key and a 6-rune crib, and ask whether phase consistency ranks the true "
             "phase above random at 3 sigma. 30 min.",
    "probe_status": "pending",
    "probe_outcome": "",
}


def main():
    for e in EXPS:
        cmd = LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                     "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                     "--lane", e["lane"]]
        try:
            subprocess.run(cmd, check=True)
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

    rows = [json.loads(l) for l in open(PLAN, encoding="utf-8") if l.strip()]
    if not any(r["id"] == PLAN_ROW["id"] for r in rows):
        rows.append(PLAN_ROW)
        with open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print("plan: added %s" % PLAN_ROW["id"])

    for argv in (["build"], ["check"]):
        subprocess.run(LED + argv, check=(argv == ["build"]))
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)


if __name__ == "__main__":
    main()
