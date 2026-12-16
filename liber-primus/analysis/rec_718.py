"""The filter-semantics discriminator, run: no transition model produces the clustering, so T7 is modulation or fluctuation.

The paste's one new argument was that all four standard filter semantics give a doublet-gap autocorrelation near zero, because a doublet is a refusal on an
i.i.d. would-be repeat and refusals do not remember each other. That would mean the corpus's +0.3795 cannot be a property of the transition model, and the
live class narrows to a position-dependent filter strength or to a fluctuation. The argument is cheap to test and it is the discriminator the ledger priced,
so it was tested instead of accepted: four semantics, 40 plants each, the same plaintext and the same suppression rate, the corpus value placed in each
semantics' own distribution.

    python3 analysis/rec_718.py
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
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
EXP = "EXP-801-FILTER-SEMANTICS-GAP"
ART = ["analysis/lane_887_filter_semantics_gap.py", "analysis/lane_887_filter_semantics_gap.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_887_filter_semantics_gap.json"), encoding="utf-8"))
    cor, sem = d["corpus"], d["semantics"]
    names = list(sem)
    worst = max(names, key=lambda k: sem[k]["ac1_max"])

    once(
        map_ledger.record_experiment, EXP,
        question="Does any standard anti-doublet filter semantics - single-shot, recursive, skip-by-two, rewrite - itself produce the doublet-gap "
                 "clustering the corpus shows, or is the clustering outside the transition model?",
        method="four semantics, 40 plants each over the same 12 956-rune block with the same solved plaintext tiled and a fresh uniform key per trial at "
               "the suppression rate that reproduces the corpus's doublet rate; the gap autocorrelation of each plant, the corpus value placed in each "
               "semantics' distribution, and a 2 000-draw permutation null at the observed gap count to fix the statistic's scale",
        result="The corpus sits at ac1 %+.4f over %d gaps, permutation null %+.3f +- %.3f (z %+.2f). The semantics produce %+.3f +- %.3f (single), %+.3f "
               "+- %.3f (recursive), %+.3f +- %.3f (skip-two) and %+.3f +- %.3f (rewrite); the largest single plant reaches %+.3f, and no semantics "
               "reaches the corpus value in any of its 40 trials."
               % (cor["ac1"], cor["gaps"], cor["null"]["mean"], cor["null"]["sd"], cor["z_vs_permutation"],
                  sem["single"]["ac1_mean"], sem["single"]["ac1_sd"], sem["recursive"]["ac1_mean"], sem["recursive"]["ac1_sd"],
                  sem["skip2"]["ac1_mean"], sem["skip2"]["ac1_sd"], sem["rewrite"]["ac1_mean"], sem["rewrite"]["ac1_sd"],
                  sem[worst]["ac1_max"]),
        verdict="pass",
        artifacts=ART,
        lane="887")

    once(map_ledger.record_claim, "K-STAT-91",
         "No standard filter semantics produces the doublet-gap clustering: over 160 plants the largest gap autocorrelation any of the four reaches is "
         "+0.27 against the corpus's +0.3795, so T7 is either a position-dependent suppression rate or a fluctuation - not a transition model",
         detail="A doublet is a refusal, and the four candidate refusals - **single-shot** (redraw once), **recursive** (redraw until it differs), "
                "**skip-by-two** (advance the key by two) and **rewrite** (redraw from far ahead in the key) - were each given 40 plants at the "
                "suppression rate that reproduces the corpus's doublet rate (0.68-0.77 per cent against the corpus's 0.66), on the same plaintext and "
                "with a fresh uniform key per trial. Their gap autocorrelations are **%+.3f, %+.3f, %+.3f and %+.3f** with spreads near **0.10**, which "
                "is the spread a permutation null of the corpus's own 85 gaps has (%+.3f +- %.3f). The corpus's **+0.3795** is above every one of the 160 "
                "plants, and above each semantics' 40-trial maximum (**%+.3f** at the worst). So the paste is right for once and the consequence is "
                "large: the clustering cannot be repaired by choosing a different transition rule, and the class it leaves is narrow - a suppression "
                "rate that varies along the book, or a fluctuation that survived one multiplicity correction by a hair. The value already in the ledger "
                "reproduces here independently: +0.3795 with a permutation z of %+.2f."
                % (sem["single"]["ac1_mean"], sem["recursive"]["ac1_mean"], sem["skip2"]["ac1_mean"], sem["rewrite"]["ac1_mean"],
                   cor["null"]["mean"], cor["null"]["sd"], sem[worst]["ac1_max"], cor["z_vs_permutation"]),
         epistemic="established",
         evidence=ART,
         experiment=EXP, section=STAT, lane="887")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A11-01", "the doublet clustering can be explained by choosing the right filter semantics",
         "**refuted, with power**", "K-STAT-91: 160 plants across the four semantics reach at most +0.27 while the corpus sits at +0.3795; the spreads "
         "(about 0.10) match a permutation null of the corpus's own gaps", "the filter-semantics discriminator is closed; T7 is now a question about a "
         "position-dependent rate or about fluctuation, and that is priced as P36", "closed"),
        ("A11-02", "the XOR combine with sacred and gematria-sum seeds is the one route the register has never run",
         "**stale by two passes**", "K-STAT-86 screened 664 such keys under two combines, and lane_886 ran the paste's own battery over all four "
         "combines with 550 keys each and powered plants (+0.59, +0.63, +0.67, +0.95)", "no action beyond pointing the next reader at lane_886's JSON, "
         "which is the run the paste asks for", "closed"),
        ("A11-03", "a pasted instrument's filename is a free choice",
         "**no**", "this one is the third to propose lane_854, which this tree uses; the previous two were lane_854_semantic_keys.py and "
         "lane_854_xor_semantic.py", "cosmetic, but it is the cheapest available signal that a pasted artifact was written without the tree in front of "
         "it, and it is why A10-06 exists", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A11", "audit_date": "2026-12-17",
                     "source": "fourteenth pass, the filter-semantics argument tested",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if "P36-T7-MODULATED-S" not in {r["id"] for r in prows}:
        prows.append({
            "id": "P36-T7-MODULATED-S",
            "title": "Is T7 a suppression rate that varies along the book, or a fluctuation? A pre-registered piecewise-constant s(i) against a constant",
            "buys": "`K-STAT-91` removes the transition models from the field: no single-shot, recursive, skip-two or rewrite filter produces the corpus's "
                    "+0.3795 gap autocorrelation, and 160 plants put the ceiling at +0.27. What survives is one hypothesis with a testable shape - the "
                    "encoder's suppression rate varying along the book, on a scale of hundreds of runes rather than pages - against the alternative that "
                    "T7 is a fluctuation that survived one multiplicity correction by a hair. The test is a likelihood ratio between a piecewise-constant "
                    "s(i) and a constant s, with the number of pieces chosen by BIC so the extra parameters are paid for, on the doublet positions only: "
                    "86 events, so it is a small-model problem, not a search. Two outcomes and both are worth having: a piecewise structure with a "
                    "defensible number of breaks gives the encoder an episodic property that any key schedule must reproduce, and a flat answer demotes "
                    "the last live structure in the corpus to noise and lets the ledger say so.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 3.0,
            "hours_basis": "fit a piecewise-constant Bernoulli rate to 86 doublet positions with 12 955 draws, BIC over the number of pieces, and a "
                           "parametric-bootstrap null; no key work",
            "optimization": [
                "work on the event indicator, not on the gap list, so the likelihood is exact rather than a gap approximation",
                "fix the minimum segment length before seeing the fit, or the breaks can be placed anywhere",
                "bootstrap the null from the fitted constant model, because the doublets are 86 events and the asymptotics do not apply",
            ],
            "evidence": ["analysis/lane_887_filter_semantics_gap.json", "analysis/lane_880_lag5_echo.py", "analysis/reference-audit.json"],
            "probe": "fit a two-piece model with the break at the best of 12 000 candidate positions and report the gain in log-likelihood against its "
                     "bootstrap distribution under a constant rate. 40 minutes, and it decides whether three hours are owed.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E101" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E101", "date": "2026-12-17", "lane": "887",
            "claims": ["K-STAT-91"], "experiments": [EXP],
            "statistic": "doublet-gap lag-1 autocorrelation under four anti-doublet filter semantics, 40 plants each on the 12 956-rune block at the "
                         "corpus's own doublet rate, with a 2 000-draw permutation null at the observed gap count",
            "value": "corpus ac1 +0.3795 over 85 gaps (permutation z +3.74); semantics -0.014, -0.021, -0.017, -0.032 with spreads about 0.10; the "
                     "largest single plant +0.271; no semantics reaches the corpus value in any trial",
            "null": "permutation of the corpus's own gaps for the scale of the statistic, and 40 independent plants per semantics for the distribution the "
                    "semantics itself produces",
            "argument": "statistics",
            "excludes": ["every transition-model explanation of T7: single-shot, recursive, skip-by-two and rewrite",
                         "the hope that the doublet clustering can be repaired by choosing a different repair rule"],
            "leaves": ["a suppression rate that varies along the book, which is P36",
                       "the reading of T7 as a fluctuation that survived one multiplicity correction"],
            "bears_on": ["K-STAT-88", "K-STAT-83", "A5-12"],
            "next": "P36 is now the only live structure test in the corpus: 86 events, a piecewise-constant rate, and BIC to pay for the breaks"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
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
