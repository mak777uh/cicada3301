"""The audits' findings are now a register with a gate, and four of them are closed by this commit.

The operator's rule: everything the audits established goes into the plan, everything needs fixing, and the same rule binds future audits.
That is what analysis/audit-findings.jsonl is - 25 rows across the three December passes and the two strategy notes, each with a status and
evidence that the gate resolves. Eighteen are fixed, five are open with a named next step and a cost, one is rejected with the reason it is
not a defect (greedy keyword parsing is the documented convention, not a bug), and one is by-policy (the K-OPEN-* questions legitimately
carry no evidence pin, and the control gate lists them).

Four rows were closed while building it, each by measurement rather than by editing prose:

  - score.py advertised "-2.2 per quadgram = solid English", a folklore constant 1.9 nats away from this model. Measured anchors now sit
    in the docstring: KJV -3.963, the oracle's own plaintext -4.075, the rune-transliterated corpus -7.440, uniform random runes -7.509.
    The last two are the flat-cipher statement as one number - the corpus is 0.07 nats per quadgram above random.
  - gematria.indices_to_runes wrapped out-of-range indices with `i % N`, so a decoder bug printed a plausible rune. It raises now, and the
    full preflight stays green, which is the evidence that no exercised caller passes such an index.
  - the root README's CI badge pointed at the upstream repository's workflow - the fork displayed someone else's build status - and its
    registry count was stale at 967 when the ledger held 995.
  - check_doc_numbers crashed with a bare KeyError on a present-but-malformed artifact instead of degrading.

The rule is written where an auditor will meet it: PROTOCOL.md 4a and AGENTS.md 5a say a finding is not addressed until it is a row here,
and preflight now fails on a `fixed` row whose evidence does not resolve, an `open` row with no next step or cost, or a `rejected` row
with no reason. That is the same shape as the project's other gates, and it exists for a specific reason: a critical import bug sat
unfixed for weeks while commit messages reported a green preflight, because the findings lived in prose.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-661-AUDIT-FINDINGS-REGISTER", lane="757",
        question="Did every finding of the three December audit passes, and of the two strategy notes, end up as a row with a status, and"
                 " can a gate tell an addressed finding from a forgotten one?",
        method="Each finding was transcribed into analysis/audit-findings.jsonl with an audit label, a severity, the finding, a status and"
               " evidence paths; analysis/check_audit_findings.py refuses a duplicate id, an unknown status or severity, a `fixed` row whose"
               " evidence does not resolve, an `open` row without a next step or cost, and a row with no resolution;"
               " analysis/build_audit_findings.py generates docs/AUDIT-FINDINGS.md from the register so the reader's view cannot drift. Four"
               " open rows were closed in the same pass and each closure was checked: the score anchors were measured on this model, the"
               " fail-closed index change was validated by a full green preflight, the README badge and count were read back, and the"
               " doc-number guard covers three exception classes.",
        result="25 rows: 18 fixed, 5 open, 1 rejected, 1 by-policy, 0 problems from the gate. The five open are the honest remainder and"
               " each carries a cost: the beam length confound (2-3 h, measure before changing a ranking that every pinned artifact"
               " depends on), the grind27 hit-counter patch (under 1 h, at resume, because a patch that has never run is not a fix), the six"
               " rounds without a SYNTHESIS plus a round index (2-3 h), the 922 unmentioned scripts index (1 h), and the Marsaglia coverage"
               " statement (minutes after the running sweep finishes). Measured while closing rows: solid English scores -3.963 on this model"
               " and -4.075 on the oracle's own plaintext, the rune-transliterated corpus -7.440 and uniform random runes -7.509 - so the"
               " corpus sits 0.07 nats per quadgram above random, and the docstring's folklore -2.2 was 1.9 nats away from this model.",
        verdict="pass", artifact="analysis/audit-findings.jsonl"),
    dict(
        id="EXP-662-SCORE-ANCHORS", lane="757",
        question="What do the instrument's own anchors actually read, rather than what the quadgram folklore says they read?",
        method="The project's scorer (src/lp/score.py, KJV-weighted quadgram model) was pointed at four texts: 200 000 characters of"
               " data/kjv.txt, the oracle's self-test plaintext, pages 0-54 transliterated rune by rune, and uniform random runes over the"
               " same length. Reported per quadgram, so the numbers are comparable across lengths.",
        result="KJV -3.963, the oracle's plaintext -4.075, the rune-transliterated corpus -7.440, uniform random runes -7.509. Two"
               " consequences. First, 'solid English' on this instrument is about -4.0, not the -2.2 the classical tables quote, and every"
               " bar calibrated on the folklore number was 1.9 nats away from the scale it was used on. Second, the unsolved corpus sits 0.07"
               " nats per quadgram above random - which is the flat-cipher claim as one number, and the reason the anchors are now in the"
               " docstring rather than in a paper.",
        verdict="pass", artifact="src/lp/score.py"),
]

CLAIMS = [
    dict(
        id="K-INST-310", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="757",
        epistemic="established",
        text="Every audit finding of December 2026 is a row in analysis/audit-findings.jsonl with a status and resolvable evidence - 25 rows,"
             " 18 fixed, 5 open with a next step and a cost, 1 rejected with its reason, 1 by-policy - and analysis/check_audit_findings.py"
             " fails preflight on a fixed row without evidence, an open row without a plan or a duplicate id, so a finding cannot be"
             " forgotten by being left in prose.",
        detail="Why a register rather than diligence. The project's characteristic failure is generation outrunning verification: a critical"
               " import bug (A1-F1) sat unfixed while commit messages said PREFLIGHT_GREEN, because the finding existed in a chat message and"
               " in no file the build touched. The register makes the finding a build input. The four statuses are chosen so that each has a"
               " checkable obligation: fixed needs evidence that resolves, open needs a next step and a cost, rejected needs the reason it is"
               " not a defect, by-policy needs the policy. What stays open and why is the plan: the beam length confound (measure before"
               " changing a ranking every pinned artifact depends on), the grind27 counter patch (apply at resume; a patch that never ran is"
               " not a fix), the six rounds without a SYNTHESIS and the round index, the 922 unmentioned scripts, and the Marsaglia coverage"
               " statement. Not covered: whether the register is complete - it contains every finding the audits reported, and one the audits"
               " did not report would still be invisible, which is why each external audit's findings must be transcribed on arrival rather"
               " than summarised.",
        evidence=["analysis/audit-findings.jsonl", "analysis/check_audit_findings.py", "analysis/build_audit_findings.py",
                  "docs/AUDIT-FINDINGS.md", "PROTOCOL.md", "AGENTS.md"],
        exp="EXP-661-AUDIT-FINDINGS-REGISTER"),
    dict(
        id="K-INST-311", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="757",
        epistemic="established",
        text="On this project's own scorer the anchors are: KJV -3.963 per quadgram, the oracle's self-test plaintext -4.075, pages 0-54"
             " rune-transliterated -7.440, uniform random runes -7.509. 'Solid English' is therefore about -4.0, not the -2.2 the classical"
             " quadgram tables quote, and the unsolved corpus sits 0.07 nats per quadgram above random.",
        detail="Why it matters beyond hygiene. A calibration constant that is 1.9 nats off is not cosmetic: every bar expressed in"
               " 'nats above English' inherits the error, and a reader comparing our numbers to a textbook would conclude the instrument was"
               " broken or the corpus was half-English. The random anchor is the sharper fact - the distance between the unsolved corpus and"
               " uniform noise is 0.07 nats per quadgram, which is the flat-cipher verdict stated as one measurement rather than as an"
               " argument. Not covered: the anchors are for this model (KJV-weighted, data/english_quadgrams.txt) and do not transfer to"
               " other quadgram tables, whose absolute scales differ; comparisons are meaningful within this instrument, which is the only"
               " way the project has ever used them.",
        evidence=["src/lp/score.py"],
        exp="EXP-662-SCORE-ANCHORS"),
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
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(["python3", "analysis/check_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
