"""The 2026-12 external audit: what held, what did not, and what changed because of it.

An outside reader audited HEAD e4e5087 and filed eight findings with patches. Six were checked here by measurement rather than by
reading the report, and the result splits three ways.

Refuted: F1's diagnosis. The audit reported that analysis/gate_probes.py cannot be imported at HEAD (a foreign function with a
`pathlib.Path` annotation and no import), that preflight is therefore RED, and that the commit messages claiming PREFLIGHT_GREEN
were stale. On this image the interpreter is Python 3.14, where PEP 649 makes annotations lazy: the module imports, the gate exits
0, and preflight was green - measured, not assumed. The *substance* of the finding was still real and worse than reported: the same
dead function, copied from another project, sat in two gate scripts (gate_probes.py, which the audit named, and control_gate.py,
which it did not), and would have raised NameError the moment anything called it or ran under 3.13. Both copies are gone and
analysis/check_imports.py now fails on the pattern with a planted-defect proof (EXP-640).

Confirmed and fixed: F2, the length-blind null. `threshold_for(segment_len=...)` accepted its argument and ignored it. It now scales
the Gumbel spread by the law the bench's own L7-C measured, and the direction is worth stating because it is not the obvious one:
short segments were being let off (bar -5.416 when it should be -3.640 at L=31, N=1e9), long segments were being over-charged until
the -5.5 floor hid it (EXP-641). Also confirmed and fixed: F3, the oracle's null taking one draw where the candidate took four, now
matched, worth +0.144 nats of null mean on page 0 (EXP-642); F4, a submitted key module imported into the oracle's own process,
now run in a separate interpreter under resource limits with its boundary measured rather than claimed (EXP-643); F5, preflight
certifying only the fork's bookkeeping and not the inherited rig, now twelve checks including the solved pages, the oracle
self-test, the plant-and-recover gates and the null's own doctests (EXP-644); F6, a fork 547 commits ahead of upstream with no
dated divergence notice, now FORK-DELTA.md plus a banner at the top of the stale README (EXP-645).

Not addressed here, and left open on purpose: F7 (the beam's cumulative-score length confound, which the audit itself scoped to
short and marginal heads) and the report's suggestion to re-read the lag-2 bleed as a prediction of the rejection sampler rather
than as a null. Both are recorded as open in K-INST-296's detail rather than quietly dropped.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-640-C20-AUDIT-F1-GATE-CONTAMINATION", lane="739",
        question="Is analysis/gate_probes.py unimportable at HEAD, as the 2026-12 external audit reports, and how far did the "
                 "foreign code spread?",
        method="The module was executed three ways on this image: as a script (exit code), through importlib (exec_module), and by "
               "a name-resolution pass over every gate script that flags names a function body uses but the module never imports. "
               "The last is analysis/check_imports.py, whose detection was then proved by planting the same function in a temporary "
               "module and watching it go red.",
        result="The audit's diagnosis does not hold on this interpreter: Python 3.14 defers annotations (PEP 649), so the module "
               "imports and gate_probes.py exits 0 - preflight was green, not stale. The substance does hold and is larger than "
               "reported: the same dead `_add_scope_reference` sat in gate_probes.py AND in control_gate.py (not named by the "
               "audit), both referencing pathlib and sqlite3 that neither file imports, which would raise NameError on 3.13 or on "
               "any call. Both copies removed; the probe now flags the planted pattern (pathlib line 4, sqlite3 line 6), passes the "
               "healed version, and reports the repository's own gates clean.",
        verdict="pass", artifact="analysis/lane_739_contamination_probe.json"),
    dict(
        id="EXP-641-C20-NULL-LENGTH-LAW", lane="737",
        question="Does the bench's threshold actually depend on segment length, as its signature claims?",
        method="benchmark/null.py's threshold_for accepted segment_len and never used it. The beta measured on L~120 segments was "
               "made length-aware by the law this bench's own L7-C audit measured (beta proportional to 1/sqrt(L), ratio 2.00 "
               "between L=31 and L=120 against 1.97 predicted), and the resulting family-wise bars were computed at N=1e9 for "
               "L in {31, 60, 120, 240, 400, 800}, with doctests added to the module.",
        result="beta(400) = 0.0397 and the ratio 31/120 = 1.967 - both as predicted, and the module's four doctests pass. The bars "
               "move the way the law says and not the way a casual reading would: short segments become stricter (L=31: -3.640 "
               "against -5.416 before, at N=1e9), long segments are unchanged in practice because the historical -5.5 floor binds "
               "from L~240 upward. The location mu is still the L~120 value and is NOT refitted, so this is the half of the "
               "discharge that arithmetic can do.",
        verdict="pass", artifact="analysis/lane_737_null_bars.json"),
    dict(
        id="EXP-642-C20-ORACLE-NULL-SYMMETRY", lane="738",
        question="What did the oracle's null lose by scoring one decoder variant where the candidate was scored on four?",
        method="On the first unsolved page (a 120-rune window, a deliberately wrong key), 60 shuffles were scored twice: with the "
               "old single variant (beam, sign -1) and with the candidate's four (rigid and beam, both signs). Means and maxima are "
               "reported. verify_solution.py now uses one named CANDIDATE_VARIANTS tuple for both, so the two cannot drift apart.",
        result="The matched null is higher, as the audit said, and by less than its framing suggested: mean -7.365 -> -7.222, a "
               "shift of +0.144 nats, with the maximum unchanged at -6.820 because the shuffles already reached the ceiling of the "
               "cheapest decoder. No verdict on this page changes - both values sit far below the -5.5 floor - but the asymmetry was "
               "real and would matter for a candidate close to the bar.",
        verdict="pass", artifact="analysis/lane_738_oracle_symmetry.json"),
    dict(
        id="EXP-643-C20-KEY-MODULE-ISOLATION", lane="740",
        question="Can a submitted key module still execute arbitrary code inside the oracle, and what does process isolation actually "
                 "buy?",
        method="verify_solution.py imported submissions with exec_module in its own process. It now runs them in a separate "
               "interpreter started with -I (no PYTHONPATH, no user site, no cwd), in a scratch directory, under CPU, address-space, "
               "file-size and process limits, and reads only the keystream from a file. Three modules were run through it: a good "
               "one, one that prints debugging to stdout, and one that tries to write to an absolute path outside its working "
               "directory.",
        result="All three return a valid 13 468-value keystream without disturbing the oracle, and the noisy one no longer breaks "
               "parsing because the keystream travels by file rather than stdout. The boundary is measured, not claimed: the third "
               "module DID create its file outside the scratch directory, because process isolation is not a kernel sandbox. What is "
               "closed is execution inside the oracle's address space and runaway resource use; what remains open is filesystem "
               "access as this user, which the docstring now says in as many words.",
        verdict="pass", artifact="analysis/lane_739_contamination_probe.json"),
    dict(
        id="EXP-644-C20-PREFLIGHT-RIG-COVERAGE", lane="735",
        question="Does the fork's preflight certify the inherited rig, or only the fork's own bookkeeping?",
        method="preflight.sh was audited section by section: the six checks covered the ledger, its probes, the control gate, the "
               "citation lint, the tier-1 reader and the documented numbers - all fork-side. Four instruments were added: the import "
               "cleanliness pass, the inherited rig's five solved pages (tests/validate.py), the oracle's self-test, the "
               "plant-and-recover gates (run through analysis/run_bench.py, because pytest is not installed in this image) and the "
               "null's own doctests.",
        result="Preflight goes from six checks to twelve, all green, in 67 seconds: ledger strict, nine planted defects, control "
               "gate, citations, tier-1 hash, documented numbers, runtime rule, import cleanliness, inherited solved pages, oracle "
               "self-test, 8/8 plant-and-recover gates, and null doctests. The claim 'this fork's gates are green' now includes the "
               "instruments it inherited rather than only the records it wrote.",
        verdict="pass", artifact="analysis/preflight.sh"),
    dict(
        id="EXP-645-C20-FORK-DELTA", lane="741",
        question="Does the fork say, in a dated file, how far it has diverged from upstream - as PROVENANCE.md requires of a fork "
                 "that has diverged?",
        method="git rev-list --left-right --count upstream/master...HEAD after a fetch, plus the first commit not in upstream, the "
               "latest upstream commit and the base's date, written up in FORK-DELTA.md with an explicit list of what the fork adds, "
               "what is running, and which inherited front doors are stale.",
        result="547 commits ahead, 35 behind upstream (latest upstream a571a66, 2026-12-13; base f08b20b, 2026-10-07). FORK-DELTA.md "
               "adds the dated notice, and README.md carries a one-line banner saying that its own body, PROBLEM.json and "
               "KNOWLEDGE.json are inherited, stale, and superseded by docs/MAP-STATE.md.",
        verdict="pass", artifact="FORK-DELTA.md"),
]

CLAIMS = [
    dict(
        id="K-INST-294", section="9. Instruments and discipline", lane="739", epistemic="established",
        text="The external audit of 2026-12 was right that dead foreign code sat in the gate scripts and wrong about why it mattered: on "
             "Python 3.14 the annotations are lazy, so gate_probes.py imported and preflight was green. The code was nevertheless in two "
             "files, referenced two modules neither imported, and would have raised NameError under 3.13 or on any call. Both copies are "
             "removed and every gate is now checked for names it never binds.",
        detail="What changed in the tree, and what it cost the audit's credibility. Changed: check_imports.py (a name-resolution pass over "
               "eight gate scripts), a preflight section that runs it, and a planted-defect proof that the probe goes red on exactly the "
               "pattern that was there (analysis/lane_739_contamination_probe.py). Cost: a finding that reported a red gate was itself "
               "unverified on the interpreter it was reported against - the second time in this collaboration that a failure to measure "
               "the instrument produced a confident wrong conclusion, which is why LESSONS 2 applies to auditors as much as to us. Reopens "
               "if: a gate script gains a name it does not bind, which the probe now catches.",
        evidence=["analysis/check_imports.py", "analysis/lane_739_contamination_probe.json", "analysis/preflight.sh"],
        exp="EXP-640-C20-AUDIT-F1-GATE-CONTAMINATION"),
    dict(
        id="K-INST-295", section="9. Instruments and discipline", lane="737", epistemic="established",
        text="The bench's threshold now depends on segment length: the Gumbel spread scales as 1/sqrt(L) from the L~120 calibration, "
             "which makes the family-wise bar stricter on short segments (L=31: -3.640 against -5.416 at N=1e9) and leaves long ones "
             "at the -5.5 floor. The location is still length-blind, and that half needs a null run per length.",
        detail="Measured, not assumed: beta(400)=0.0397 and beta(31)/beta(120)=1.967 reproduce the L7-C audit's numbers (0.0397 "
               "predicted; 2.00 measured). The direction deserves a sentence because it inverts intuitions: a short segment has a "
               "wider null, so a bar calibrated on 120-rune segments let short segments pass too easily - the defect was permission, "
               "not strictness. Boundary: mu is not refit, so bars for L far from 120 carry a location error this patch does not "
               "remove; the honest description is half a discharge, and it says so in the module.",
        evidence=["benchmark/null.py", "analysis/lane_737_null_bars.json", "analysis/lane_737_null_bars.py"],
        exp="EXP-641-C20-NULL-LENGTH-LAW"),
    dict(
        id="K-INST-296", section="9. Instruments and discipline", lane="738", epistemic="established",
        text="The oracle's null now has the same freedom as its candidate, and a submitted key module runs in its own process rather "
             "than inside the oracle. The measured cost of the old asymmetry is +0.144 nats of null mean on page 0; the measured limit "
             "of the isolation is that a submission can still write to an absolute path, which process isolation does not prevent.",
        detail="Two fixes, both with their size written down. The null: judge_keystream used four decoder variants and null_band one, "
               "so a candidate had a selection advantage; both now share CANDIDATE_VARIANTS, and the mean null rose from -7.365 to "
               "-7.222 while the maximum did not move (-6.820). The isolation: exec_module in-process became a child interpreter with -I, "
               "a scratch cwd, RLIMIT_CPU/AS/FSIZE/NPROC, and a keystream passed by file, verified with three modules including one that "
               "prints and one that writes outside its cwd. Left open on purpose, not dropped: F7 of the audit (cumulative-score length "
               "confound in beam_decode, scoped by the audit itself to short or marginal heads) and its suggestion to read the lag-2 "
               "bleed as a prediction of the rejection sampler - both are worth doing and neither was done here.",
        evidence=["verify_solution.py", "analysis/lane_738_oracle_symmetry.json", "analysis/run_bench.py"],
        exp="EXP-642-C20-ORACLE-NULL-SYMMETRY"),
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
