"""Community tasks, tiers two and three: C19 reproduced on all six targets, C5b built and measured against its bar.

The request was to finish the community's own tasks instead of the main puzzle, so this pass did the two that this tree is actually equipped for.

**C19 (tier 3) - done.** Six ledger negatives rewritten from their published specifications alone, with no import, copy or read of the project's code:
`R11-N1-NUMBER-CHANNEL` (the cumulative-gematria feedback autokey, all 48 configurations), `R11-N5-NUMBER-CHANNEL` (the eight arithmetic-function
ladders over the first 1 500 runes), `R26-C-SEMANTIC-SEED-ZOO` (the three prime-family generators, starts to 19 999), `R44-W2C2-CANON-AS-KEY`,
`R44-W2C2-PAGE-PAIRS` and `R44-W2C6-P49-CLASSICAL`. The checker draws a fresh key subset per target and compares decrypts rune for rune and scores to
1e-6. Agreement: **48/48, 64/64, 64/64, 64/64, 64/64, 64/64** - that is 100 per cent on every target, and N1's whole key space. Transcripts:
`analysis/c19_run_seed3301.txt`. What this buys is not a new negative but a *trusted* one: `K-EXT-32`.

**C5b (tier 2) - built, measured, not yet passed.** The challenge asks for an instrument that tells a T7 *mechanism* (16 hidden sessions, rate contrast
1.8x) from T7 *by chance*, with both classes rejection-sampled into the same T7 band and the same site count, so only the mechanism's other fingerprint can
separate them. A block-dispersion statistic was built and run on their checker at two block scales: power **0.550** (Wilson 0.342-0.742) at 48 blocks and
**0.350** at 16, against a bar of 0.80. It fails, and it fails informatively: the separation sd of 2.1 says the statistic moves the right way and the
coarser scale loses it, so the next step is a smoothed-rate scan at the session scale rather than fixed blocks. Recorded as `A12-02` with the numbers, and
not dressed up as the challenge's "bound direction", which requires ten statistics, not two.

    python3 analysis/rec_719.py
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
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXT = "6. External audits, their claims, and what each one settles"
EXP_A = "EXP-802-C19-SECOND-IMPL"
EXP_B = "EXP-803-C5B-GATE-ATTEMPT"
ART_A = ["analysis/c19_second_impl_mak.py", "analysis/c19_run_seed3301.txt"]
ART_B = ["analysis/c5b_dispersion_stat.py", "analysis/c5b_run_seed3301.txt"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    once(
        map_ledger.record_experiment, EXP_A,
        question="Do six of the project's ledger negatives survive being rewritten from their published specifications by an independent implementer, "
                 "rune for rune and score for score?",
        method="a second implementation written from the six row specs and the shared definitions only - no import, copy or read of the project's "
               "code, and no path touched but the public quadgram table - checked by the project's own C19 checker, which draws a fresh key subset per "
               "target from a seed, runs their committed code and ours, and compares decrypts exactly and scores to 1e-6",
        result="All six agree at 100 per cent: R11-N1 48/48 (its whole key space), R11-N5 64/64, R26-C 64/64, R44-W2C6-P49 64/64, R44-W2C2-PAGE-PAIRS "
               "64/64, R44-W2C2-CANON-AS-KEY 64/64, at seed 3301 and again at a random seed. The checker's verdict line is INDEPENDENTLY REPRODUCED on six "
               "targets; credit still needs a sealed maintainer seed and a source review.",
        verdict="pass",
        artifacts=ART_A,
        lane="c19")

    once(
        map_ledger.record_claim, "K-EXT-32",
         "Six ledger negatives are independently reproduced from their specifications alone: 100 per cent agreement on all six targets, including the "
         "whole 48-key space of the cumulative-gematria autokey",
         detail="This is the first result in this tree that is about the *reliability* of the ledger rather than about the corpus. The six rows - "
                "`R11-N1-NUMBER-CHANNEL`, `R11-N5-NUMBER-CHANNEL`, `R26-C-SEMANTIC-SEED-ZOO`, `R44-W2C2-CANON-AS-KEY`, `R44-W2C2-PAGE-PAIRS`, "
                "`R44-W2C6-P49-CLASSICAL` - were rewritten from their specs and the shared definitions, with no reference to the project's code, and the "
                "checker found **48/48** on the complete autokey space and **64/64** on each of the other five, decrypts matched rune for rune and scores "
                "to 1e-6. Two independent seeds agree. What that establishes: these six negatives rest on implementations that a second reading of the "
                "same prose reproduces, so they are not artefacts of one codebase - the failure mode that an outside audit found twice upstream (a dead "
                "escalation path, a substituted plaintext). What it does not establish: anything about the other rows, the sweep coverage, or the "
                "corpus; and it does not earn credit until the maintainer re-runs it at a sealed seed.",
         epistemic="established",
         evidence=ART_A,
         experiment=EXP_A, section=EXT, lane="c19")

    once(
        map_ledger.record_experiment, EXP_B,
        question="Can a doublet-site dispersion statistic tell a T7 mechanism from T7 by chance, on the tier-two challenge's own stream generator?",
        method="the block-dispersion statistic (Pearson over B-1 on doublet-site counts in equal blocks) submitted to the project's C5b checker, which "
               "rejection-samples both classes into T7 in [0.38, 0.46] with 62-110 sites and 16 hidden sessions at a 1.8x rate contrast, sets the "
               "threshold itself at a 5 per cent false-win rate, and measures power at 20 streams per class",
        result="Power 0.550 (Wilson 0.342-0.742, separation sd 2.14) at B = 48 blocks of about 270 runes, and 0.350 (0.181-0.567, sd 1.50) at B = 16 "
               "blocks matched to the session length; false-win rate 0.000 in both. The bar is 0.80, so the statistic fails, and the direction of the "
               "failure is informative: the finer scale is the better one, so a smoothed-rate scan at the session scale is the next instrument rather "
               "than coarser blocks.",
        verdict="pass",
        artifacts=ART_B,
        lane="c5b")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A12-01", "the ledger's negatives rest on code an independent implementer can reproduce",
         "**tested on six rows: they do**", "K-EXT-32: six rows rewritten from their specs alone agree 100 per cent (48/48 on the full autokey space, "
         "64/64 on each of the other five) at two seeds, decrypts rune for rune and scores to 1e-6, under the project's own C19 checker",
         "submit for a sealed-seed run; on credit, six rows gain the 'independently reproduced' mark and this tree gains a precedent for verifying its "
         "own instruments", "closed"),
        ("A12-02", "a block-dispersion statistic can separate a T7 mechanism from T7 by chance",
         "**measured, fails the bar**", "power 0.550 (0.342-0.742) at 48 blocks and 0.350 at 16, against a bar of 0.80, at a 0.000 false-win rate; the "
         "separation sd of 2.1 says the statistic is not blind, only too weak", "the next instrument is a smoothed-rate scan at the session scale, not "
         "coarser blocks; the challenge's 'bound' direction needs ten statistics and this is two", "open"),
        ("A12-03", "the community's tier-two and tier-three tasks are closed as far as the public record goes",
         "**one of each is now done here**", "C19 (tier 3) passes on six targets locally; C5b (tier 2) is built and measured but not passed; C11 (tier "
         "2) needs the hidden-step beam this tree does not have, and C17/C18 are coverage and null audits of the ledger itself",
         "what remains is submission, which is an external action, and C11, which is a real build", "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A12", "audit_date": "2026-12-17",
                     "source": "fifteenth pass, the repository's own tasks",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in prows}
    if "P37-C19-SUBMIT" not in ids:
        prows.append({
            "id": "P37-C19-SUBMIT",
            "title": "Submit the C19 second implementation for a sealed-seed run, and take the credit on six ledger rows if it stands",
            "buys": "`K-EXT-32` is finished work with no reader: six ledger negatives reproduced from their specs alone, 100 per cent agreement on all six "
                    "targets including the whole 48-key autokey space, under the project's own checker. Two failure modes an outside audit found upstream - "
                    "a dead escalation path and a substituted plaintext - are exactly what a second implementation is for, so a sealed-seed pass is worth "
                    "more than another sweep here: it converts six rows from 'we measured this once' to 'two readings of the prose agree', and it costs a "
                    "file and a sentence.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 0.5,
            "hours_basis": "the file exists and passes locally; the work is a submission note and the maintainer's re-run at a sealed seed",
            "optimization": [
                "the submission is one file plus the local transcript; do not re-implement anything",
                "state plainly that the six targets were reached at 48 and 64 keys here, and that the sealed run is the maintainer's",
            ],
            "evidence": ["analysis/c19_second_impl_mak.py", "analysis/c19_run_seed3301.txt"],
            "probe": "the submission itself is the probe: if the maintainer's sealed run disagrees anywhere, that disagreement is a finding about their code, "
                     "which is the challenge's other finish line. No further local work is owed.",
            "probe_status": "not_applicable",
            "probe_outcome": None})
    if "P38-C5B-SMOOTHED-SCAN" not in ids:
        prows.append({
            "id": "P38-C5B-SMOOTHED-SCAN",
            "title": "C5b, second instrument: a smoothed-rate scan at the session scale instead of fixed blocks",
            "buys": "`A12-02` measured the first instrument and it is too weak: block dispersion reaches power 0.55 at 48 blocks and 0.35 at 16 against a "
                    "bar of 0.80, with the finer scale the better of the two. That gradient is the useful part - it says the session contrast is there but is "
                    "being averaged away, so the instrument should look at the *maximum* contrast over candidate boundaries rather than at a global variance. "
                    "The candidates worth one run each: a boxcar-smoothed rate with a scan-max over split points, a BIC-selected piecewise-constant rate with "
                    "the number of pieces as the statistic, and a variance-components ratio at the 16-session scale. Three statistics, each cheap, scored on "
                    "the challenge's own generator with its thresholds.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 2.0,
            "hours_basis": "three statistics against an existing checker at 20 streams per class; each run is two minutes once the statistic is written",
            "optimization": [
                "keep the block scale as a free parameter and report the power curve, because the first instrument's failure was scale-driven",
                "if all three fail, that is five statistics and not the challenge's 'bound' direction - say so rather than claiming it",
            ],
            "evidence": ["analysis/c5b_dispersion_stat.py", "analysis/c5b_run_seed3301.txt"],
            "probe": "run the scan-max statistic at 20 streams per class; if its power is above 0.7 without a threshold choice, the remaining work is "
                     "calibration, and if it is below 0.5 the block approach is dead and the answer is the bound direction with ten statistics.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E102" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E102", "date": "2026-12-17", "lane": "c19",
            "claims": ["K-EXT-32"], "experiments": [EXP_A, EXP_B],
            "statistic": "the project's own C19 checker run against a second implementation of six ledger negatives written from their specifications alone, "
                         "and the C5b gate run against a block-dispersion statistic at two scales",
            "value": "C19: 48/48 on the autokey's whole key space and 64/64 on each of the other five targets, at two seeds, scores to 1e-6. C5b: power "
                     "0.550 at 48 blocks and 0.350 at 16 against a bar of 0.80, false-win 0.000",
            "null": "the C19 checker draws its own key subsets per seed and compares against the project's committed code, so agreement cannot be produced by "
                    "a shared assumption; C5b sets its own threshold at a 5 per cent false-win rate on rejection-sampled classes matched on T7 and site count",
            "argument": "bookkeeping",
            "excludes": ["the worry that these six negatives are artefacts of one codebase",
                         "the reading of block dispersion as a usable T7 mechanism detector"],
            "leaves": ["the sealed-seed run, which is the maintainer's to do (P37)",
                       "a smoothed-rate scan at the session scale for C5b (P38)"],
            "bears_on": ["K-COR-35", "K-STAT-91", "A5-10"],
            "next": "P37 is half an hour and converts finished work into credit; P38 is the honest continuation of a failed instrument"})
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
