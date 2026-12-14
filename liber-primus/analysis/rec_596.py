"""The third 2026-12 audit: one finding refuted by measurement, three corrected on the front doors, one gated.

The audit was written against upstream `a571a66` and this fork's branch. Nine of its findings concern upstream's own
material (`LEDGER.json`, `validate_ledger.py`, rounds 31-49, orphan scripts), which this tree does not hold; four bear on this fork's
front doors, and one of those turned out to be false here.

Refuted: F-12. The audit reports that the fork's default branch stands at Round 30 with a 172-row ledger while work happens on
`vibe/lp-audit-2026-12`. Measured with `git ls-remote` and `git log origin/master`: `origin/master` is `cbaa740`, identical to this
checkout's HEAD, because every increment in this session is pushed to both refs. The claim was true of an older snapshot and is not
true now.

Corrected and gated:

  * F-3, the round/date drift. This tree holds `round1`-`round30`; upstream has filed 31-49 since the fork's base and those
    directories are not here, so the honest statement is not "Round 49 is current" but "latest round in this tree: 30, and upstream
    is ahead with rounds we do not speak for". Every front door now carries that generated phrase, `STATUS-NOW.json` records it, and
    `analysis/check_status_consistency.py` fails if the phrase disagrees with the directories that actually exist. The guard was
    seen red: flipping `llms.txt` to "31" made it fail with exactly that message.
  * F-5 and F-11, the two claims on the main page that its own artifacts contradict - the anti-repeat filter described as "by hand"
    one page after Round 17 measured it as by machine at >=0.99 power, and "un-attributable" where what was measured is "below our
    floor". Both are now split into **measured** and **profile**, with the non-identifiability (`K-STR-07`: four mechanisms reproduce
    the doublet statistic equally, none preferred) cited as the reason the creator cannot be read off the ciphertext.
  * F-7, the doublet channel's ceiling. The audit's figure (MDE k~4.3) comes from upstream's R44/C5, which is not in this tree, so it
    is quoted as theirs. What is measured here is the pooled test the corpus verdict actually uses: +30 doublets to reach 0.8 power
    at alpha=0.01, which is 0.232 % of the corpus or ~0.56 doubles per page over 54 - and a five-page excess is invisible at power
    0.04. That number now sits on the main page with its lane.
  * F-1's caveats about tier 1 are recorded as non-claims rather than as corrections, because the result stands: period 8 with free
    duplications is far weaker than LP2, the plaintext is public Wells (so a classics sweep is a legitimate second path), and the
    grade is on the plaintext, not on the mechanism.

Everything is listed with dates in `docs/FRONT-DOOR-CORRECTIONS.md`, which is the page this archive's own superseded-culture requires
and did not have.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-650-FORK-DEFAULT-BRANCH-CURRENT", lane="747",
        question="Does this fork's default branch really sit at an old snapshot, as the third audit reports?",
        method="`git ls-remote --heads origin` for the remote state, then `git log -1 origin/master` compared with the local HEAD and"
               " with the branch the session pushes alongside it.",
        result="Not any more. `origin/master` is cbaa740 - this checkout's HEAD - because every increment in this session is pushed to"
               " `HEAD:master` and `HEAD:vibe/lp-audit-2026-12` together. The audit read a snapshot from before those pushes; the"
               " distinction it draws (default branch stale, work on a side branch) does not hold for this repository now.",
        verdict="negative", artifact="FORK-DELTA.md"),
    dict(
        id="EXP-651-FRONT-DOOR-ROUND-AND-CLAIM-CORRECTIONS", lane="748",
        question="Do the front doors name a round and a set of claims that the tree actually supports?",
        method="The tree's round directories were enumerated (round1-round30; upstream's 31-49 are absent because the fork is 35"
               " commits behind). Every front door was given a generated line 'latest round in this tree: 30' sourced from"
               " STATUS-NOW.json, and analysis/check_status_consistency.py was extended to compare that number against the"
               " directories on disk and to require the phrase in each door. The main page's 'creator' section was rewritten to"
               " separate measured facts from profile, and a dated corrections page was added.",
        result="The guard fails when a door disagrees: setting llms.txt to 'latest round in this tree: 31' produced"
               " \"llms.txt: does not carry 'latest round in this tree: 30'\" and exit 1, and restoring it went green. The main page"
               " now states the machine finding with its power, the 'below our floor' wording for attribution, the"
               " non-identifiability (K-STR-07), and the doublet channel's measured ceiling; the round drift is corrected with"
               " upstream's 31-49 named as not in this tree rather than silently claimed.",
        verdict="pass", artifact="liber-primus/docs/FRONT-DOOR-CORRECTIONS.md"),
    dict(
        id="EXP-652-DOUBLET-CHANNEL-MDE", lane="747",
        question="How large an excess of doublets could this archive's pooled test actually detect?",
        method="The corpus's own numbers (12 956 adjacent pairs, 86 doublets, p0 = 0.00664) define the null. An excess of k doubles was"
               " planted in 2 000 simulated draws for each k in 0..60, and a one-sided binomial test at alpha = 0.01 was applied; the"
               " smallest k reaching 0.8 power is the minimum detectable effect. This measures the pooled test the corpus verdict"
               " uses, not upstream's per-page stationarity statistic (R44/C5, k~4.3), which is not in this tree.",
        result="MDE = +30 doublets (0.232 % of the corpus, ~0.56 doubles per page spread over 54). Power at +5 is 0.041 and at +30 is"
               " 0.819; the null's own false-positive rate measures 0.013 against the nominal 0.01. So a handful of pages carrying one"
               " extra double each cannot move this instrument, which is the measured form of the audit's claim that the channel is"
               " exhausted.",
        verdict="pass", artifact="analysis/lane_747_doublet_mde.json"),
]

CLAIMS = [
    dict(
        id="K-INST-301", section="9. Instruments and discipline", lane="748", epistemic="established",
        text="The front doors now state the round the tree holds, and a gate enforces it: every door carries 'latest round in this tree: "
             "30' generated from STATUS-NOW.json, the number is checked against the round directories that exist, and the same guard "
             "already covers what is running and the status date. The main page's creator section separates measured facts from profile "
             "and cites the non-identifiability rather than asserting a calligrapher.",
        detail="What the audit was right about and what it missed. Right: the doors had drifted (October dates, rounds 28/44/45/48 named "
               "as current) and no existing check compared a round or a status date - the drift class the project had already written up "
               "in PARKED-SWEEPS, mirrored. Missed: this fork holds only rounds 1-30 because it is 35 commits behind upstream, so the "
               "honest fix is not to name Round 49 but to name 30 and say who has the rest; and the fork's default branch was current, "
               "not stale (EXP-650). Left deliberately: upstream's own LEDGER.json reproduce-command gap and its strict-mode errors are "
               "upstream's files, not this fork's registry, and are not touched here.",
        evidence=["analysis/check_status_consistency.py", "STATUS-NOW.json", "liber-primus/docs/FRONT-DOOR-CORRECTIONS.md"],
        exp="EXP-651-FRONT-DOOR-ROUND-AND-CLAIM-CORRECTIONS"),
    dict(
        id="K-INST-302", section="2. C20, the sealed benchmark", lane="747", epistemic="established",
        text="The doublet channel is at its power ceiling, measured on this corpus: the pooled one-sided test the verdict uses needs an "
             "excess of +30 doublets to reach 0.8 power at alpha=0.01 - 0.232 % of the corpus, ~0.56 doubles per page over 54 - while a "
             "five-page excess of one double each is invisible at power 0.04. Further ciphertext statistics cannot move the verdict.",
        detail="Why this is worth a claim rather than a sentence. It converts 'the doublet channel is exhausted' from an opinion into a "
               "number attached to the instrument that is actually in use, and it makes the boundary explicit: upstream's per-page "
               "stationarity statistic reports a sharper floor (R44/C5, k~4.3) which is NOT what this number measures and cannot be "
               "checked here because rounds 31-49 are not in this tree. It also explains why the remaining probability mass is named "
               "elsewhere - public pads, artefact provenance, external evidence - instead of in more statistics over these 12 956 runes.",
        evidence=["analysis/lane_747_doublet_mde.json", "analysis/lane_747_doublet_mde.py"],
        exp="EXP-652-DOUBLET-CHANNEL-MDE"),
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
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
