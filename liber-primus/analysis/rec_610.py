"""Upstream adjudication of C20 tier 1, recorded with its boundary rather than as a win.

Dukotah ran our plaintext through the committed checker from a fresh clone of his tree: 1 881 runes, 19 blocks, sha256 132773a4419afcc8...,
FULL MATCH, exit 0 - so the result does not depend on our rune table, our serialization or our hashing. He will reveal tier 1 and record the
crossing with credit to this fork; it is the second after #39.

The part worth recording carefully is not the crossing but the line he drew and we are adopting: the plaintext is certain, the *phase path* is
a description of how the plaintext sits against the key cycle, and the strict-filter walk is the mechanism. That distinction is now a dated
constraint in the documentation, because a later reader who mistakes a shift table for a recovered generator rule has been misled by us.

Two facts about the recovered text went into the reply and are worth pinning here as well: the key stream spells MARIGOLD repeated, rotated to
start on L; and the tier carries no doublet filter in either direction - 0 of its 51 double advances satisfy the strict condition, and 16 of 16
positions where a single step would have printed a doublet printed it. The open question left with the maintainer is which serialization the
reveal should quote, 1 881 digraph-aware or the earlier 1 882.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-675-UPSTREAM-TIER1-ADJUDICATION", lane="764",
        question="Does the C20 tier-1 reading survive an independent run of the committed checker on a fresh clone of the upstream tree, and"
                 " which part of our write-up is a mechanism rather than a description?",
        method="The maintainer cloned Dukotah/cicada3301, took analysis/c20/tier1_read_full.txt from our tree as the plaintext input, and ran"
               " challenges/c20_mock_book.py --tier 1 against the committed block hashes and the committed whole-text digest. The adjudication"
               " text was then read for what it accepts and what it corrects, and the correction was propagated into our own documentation.",
        result="Crossed: 1 881 runes, 19 blocks, sha256 132773a4419afcc850448b8e470537ff837a10b7a666542403642f919a8eecdd, FULL MATCH, exit 0,"
               " with the reveal and the credit to this fork announced (second crossing after #39). The correction accepted: the plaintext is"
               " certain, the phase path is a description rather than a mechanism, and the strict-filter walk is the mechanism - it permits at"
               " most three moves per printed rune and exactly one of the fifty-two walks from the fixed state hashes. Recorded in"
               " docs/C20-TIER1-ISSUE.md as a dated constraint; the open question put back to the maintainer is which serialization the reveal"
               " quotes, 1 881 digraph-aware or the earlier 1 882.",
        verdict="pass", artifact="docs/C20-TIER1-ISSUE.md"),
]

CLAIMS = [
    dict(
        id="K-INST-322", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="764",
        epistemic="established",
        text="C20 tier 1 is externally verified: the maintainer's committed checker, run from a fresh clone on our tier1_read_full.txt, returns"
             " 1 881 runes, 19 blocks and the committed whole-text digest 132773a4419afcc8... with FULL MATCH and exit 0, so the reading does"
             " not depend on our rune table, serialization or hashing. The adjudication also fixes the boundary this page must respect: the"
             " plaintext is certain, the phase path is a description of how it sits against the key cycle, and the strict-filter walk is the"
             " mechanism.",
        detail="Why established. The check was run on the maintainer's tree with his script, which is the strongest form of external"
               " verification this project can obtain short of replication from scratch, and the digest is committed rather than asserted."
               " Why this is not unlimited: only tier 1 is crossed. Tiers 2 and 3 were not submitted - the word sweep we ran fails its own"
               " plant control, so it is a weak null rather than evidence, and filing it would be the failure the upstream doctrine"
               " warns against. The phase path is kept in the record as a description with this dated attribution, and the 1 881 against"
               " 1 882 serialization question is left open with the maintainer. related: EXP-675, K-INST-265, K-INST-280, K-INST-282.",
        evidence=["docs/C20-TIER1-ISSUE.md", "analysis/c20/tier1_read_full.txt", "analysis/c20/read_tier1.py",
                  "analysis/c20/tier1_spec.json"],
        exp="EXP-675-UPSTREAM-TIER1-ADJUDICATION"),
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
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_reproduce.py"], check=True)
    subprocess.run(["python3", "analysis/build_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/build_plan.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
