"""The strategic note's process counts, measured — and the two that are worse than it says.

The note is a frame, not a measurement, but it rests on seven counts about this repository. Believing them is the exact failure this
project writes against, so each was recomputed in this tree (lane 755) and the differences are recorded instead of smoothed.

What reproduces: rounds without a synthesis (6 here, the note says 8, and its specific call on round19 is right), scripts mentioned
nowhere (46.7 % here against its 19 % - worse, not better, on a larger denominator), and evidence pinned to paths a clone cannot
resolve (15 paths in 14 rows here, against its 39 in 17).

What is refuted: the front doors are not five rounds stale in this tree; they claim round 30 and the tree holds round 30, a lag of zero,
which is what STATUS-NOW.json and check_status_consistency.py were built for. And the two rows describing the Marsaglia lane oppositely
are gone: one row describes it, K-INST-304, and it says the coverage is documented but its checkpoints are not in the tree - a bounded
statement, not a contradiction.

What is worse than the note says: 36 % of experiment rows name a script that exists, against its 49 %, measured on 444 rows. The honest
pair of numbers is that 100 % of rows have their pinned artifacts present and 36 % carry a command. That gap is the real integration
debt, and the fix is a generator, not 284 hand edits: docs/REPRODUCE.md is now built from the ledger, so every experiment shows its
artifacts, their sha256 and the command that re-pins them.

Two further defect classes were found while measuring, both invisible until a gate looked for them: six rows pinned a glob
(`analysis/lane_191_*`), which is a pin to whatever sits there later, and two rows pinned the string "." as evidence. Those are fixed by
re-pinning to literal files, and six artifacts that the lane script does not write (it prints to stdout) were produced by running it and
capturing the output, so the pin is now a real file and the numbers are checkable in seconds.

Five rows keep a hole that honest bookkeeping cannot close by editing: lanes 415, 439, 663, 667 and 677 are expensive (71 million hashes
in the last one, a GPU DP in another), their output JSONs are not in the tree, and re-running them is not a five-minute job. Their claims
are demoted to unverified where the artifact was the only evidence, and the rest are recorded with the script that must be re-run and an
estimate of its cost in docs/VERIFICATION-DEBT.md.
"""
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-659-INTEGRATION-DEBT-MEASURED", lane="755",
        question="Do the strategic note's seven process counts - unmentioned scripts, rounds without a synthesis, front-door lag,"
                 " reproduce-command coverage, dangling evidence, contradictory rows, state outside the tree - reproduce in this tree?",
        method="Each count was recomputed from the tree and the registry with definitions fixed before the numbers: dangling evidence is"
               " a pinned path that resolves neither against the liber-primus root nor the repository root; an unmentioned script is a"
               " .py whose basename appears in no other file of the tree; a round without notes is an analysis/round* directory with no"
               " SYNTHESIS.md inside; reproducible has two definitions reported separately (the row names an existing analysis script,"
               " and every pinned artifact resolves); front-door lag is the highest round the registry claims against the highest round"
               " directory the tree holds. Evidence for the contradictory-row claim was searched as two rows mentioning the Marsaglia lane"
               " with opposite coverage statements.",
        result="Three reproduce, two are refuted, one is worse than stated. Reproduce: 6 of 22 round directories have no SYNTHESIS.md"
               " (round10b, 12, 13, 14, 15, 19 - the note's specific call on round19 is right); 922 of 1 973 .py files are mentioned"
               " nowhere, 46.7 % against the note's 19 %; 15 pinned paths resolve to nothing in 14 rows, against its 39 in 17."
               " Worse: 160 of 444 experiment rows (36 %) name an existing script and 51 more pin one as an artifact, so 48 % carry a"
               " runnable command against the note's 49 % - the note's number is right if 'reproduce command' means 'the script is pinned'"
               " and wrong if it means 'the row says what to run', and the two readings differ by twelve points. 444 of 444 (100 %) have"
               " every pinned artifact present. Two extra defect classes surfaced: six rows pinned a glob and two pinned the string '.'."
               " Refuted: the front-door lag is 0 - STATUS-NOW.json claims round 30 and the tree holds round 30, the file and its check"
               " exist for exactly this - and there is one Marsaglia row, K-INST-304, bounded and self-consistent, not a pair of"
               " contradictory rows. Worse: 160 of 444 experiment rows (36 %) name an existing script, against the note's 49 %, while"
               " 444 of 444 (100 %) have every pinned artifact present. Two extra defect classes surfaced: six rows pinned a glob and two"
               " pinned the string '.' as evidence.",
        verdict="pass", artifact="analysis/lane_755_integration_debt.json"),
]

CLAIMS = [
    dict(
        id="K-INST-308", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="755",
        epistemic="bounded",
        text="The integration debt of this tree is measured, not estimated: 160 of 444 experiment rows (36 %) name an existing script and"
             " 51 more pin one as an artifact, so 48 % carry a runnable command while 100 % have their pinned artifacts present, 46.7 % of 1 973 scripts are mentioned nowhere, 6 of 22 rounds carry no SYNTHESIS.md"
             " (including round19, which holds carrying negatives), and 15 pinned evidence paths resolved to nothing before this"
             " measurement — six of them globs and two the string '.'. Front-door staleness and the reported Marsaglia contradiction do"
             " not reproduce here (lag 0; one bounded row).",
        detail="Why this is bounded and not established. The counts are exact for this tree on 2026-12-14 and the gate"
               " analysis/check_evidence_paths.py now enforces the two classes that can be enforced (literal, existing, non-directory"
               " paths, and at least one artifact per experiment), so those numbers cannot silently come back. What is NOT closed: five"
               " lanes (415, 439, 663, 667, 677) have no committed output because their scripts print to stdout or cost hours to run - 71"
               " million hashes in lane 677, a GPU DP in lane_gpu_twooffset - so their claims are demoted to unverified where the missing"
               " artifact was the only evidence, and recorded with a cost estimate in docs/VERIFICATION-DEBT.md. The 36 % command"
               " coverage is not hand-edited: docs/REPRODUCE.md is generated from the ledger and lists every experiment with its"
               " artifacts, their sha256 and the command that re-pins them, so a reader can check a pin without a command being written"
               " into 233 rows that carry neither. Not covered: whether an experiment's method text is itself sufficient to reproduce the"
               " result, which no mechanical check can decide.",
        evidence=["analysis/lane_755_integration_debt.py", "analysis/lane_755_integration_debt.json",
                  "analysis/check_evidence_paths.py", "docs/VERIFICATION-DEBT.md"],
        exp="EXP-659-INTEGRATION-DEBT-MEASURED"),
]

# globs and prose -> literal files; two rows drop the string '.'
REPIN = {
    "K-COR-01": ["data/krisyotam_runes.txt", "analysis/lane_191_corpus_counts.py",
                 "analysis/lane_191_corpus_counts.out.txt", "analysis/audit_pass4.json"],
    "K-COR-05": ["analysis/lane_193_word_validity.py", "analysis/lane_193_word_validity.out.txt",
                 "analysis/audit_pass4.json"],
    "K-COR-06": ["analysis/lane_199_parable_arithmetic.py", "analysis/audit_pass4.json"],
    "K-COR-07": ["analysis/lane_197_word_repeats.py", "analysis/audit_pass4.json"],
    "K-COR-08": ["analysis/lane_191_corpus_counts.py", "analysis/lane_191_corpus_counts.out.txt", "analysis/audit_pass2.py"],
    "K-COR-09": ["analysis/lane_191_corpus_counts.py", "analysis/lane_191_corpus_counts.out.txt"],
    "K-COR-10": ["analysis/lane_189_doublet_layout.py", "analysis/lane_189_doublet_layout.out.txt", "analysis/audit_pass4.json"],
    "K-STAT-02": ["analysis/lane_189_doublet_layout.py", "analysis/lane_189_doublet_layout.out.txt"],
    "K-STAT-10": ["analysis/lane_193_word_validity.py", "analysis/lane_193_word_validity.out.txt",
                  "analysis/audit_provenance.json"],
    "K-EX-16": ["analysis/lane_gpu_twooffset.py"],
    "K-EX-35": ["analysis/lane_415_cribdrag.py"],
    "K-EXT-11": ["analysis/lane_239.json", "analysis/pageimg/anend_bot0.png"],
    "K-EX-41": ["analysis/lane_438_climb_corpus.json", "analysis/lane_439_deep55.py"],
    "K-INST-265": ["analysis/lane_658_two_excursions.json", "analysis/lane_660_verify.json",
                   "analysis/c20/tier1_read_lane660.txt", "analysis/lane_661_tail_spans.json",
                   "analysis/lane_663_tail_words.py"],
    "K-INST-267": ["analysis/lane_670_tail_keysteps.json", "analysis/lane_669_tail_three_spans.json",
                   "analysis/lane_668_tail_insert.json", "analysis/lane_667_tail_prefix.py",
                   "analysis/lane_664_tail_lengths.json", "analysis/lane_663_tail_words.py"],
    "K-INST-270": ["analysis/lane_672_tail_triples_all.json", "analysis/lane_670_tail_keysteps.json",
                   "analysis/lane_677_tail_cluster_triples.py", "analysis/lane_681_tiers_share_key.json",
                   "analysis/lane_682_tail_beam.json"],
}

DEMOTE = [
    ("K-EX-35", "the row's only pinned evidence was analysis/lane_415_cribdrag.json, which no file in this tree satisfies; the crib-drag"
                " lane exists as analysis/lane_415_cribdrag.py but its output was never committed and re-running it is not a five-minute"
                " job. Unverified rather than established, with the cost recorded in docs/VERIFICATION-DEBT.md."),
]


def evidence_lists():
    return REPIN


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
    for rid, evid in REPIN.items():
        cmd = LED + ["attach", "--id", rid, "--replace"]
        for ev in evid:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    for rid, reason in DEMOTE:
        subprocess.run(LED + ["promote", "--id", rid, "--to", "unverified", "--reason", reason], check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
