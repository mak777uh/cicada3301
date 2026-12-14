"""The audit's beam finding, measured: the confound is real in principle and immaterial where this project operates.

The finding (A1-F7) said the beam ranks paths by a cumulative quadgram sum over a transliteration whose length varies with the skip pattern,
so at equal cipher depth a digraph-rich path is penalised, and it estimated the effect at roughly an order of magnitude below the true-versus-
wrong gap while marking that as an estimate. The plan costed a measurement at three hours and put it second in the queue.

Two hours became two minutes. A length-neutral variant was written - the same beam, the same search, the same plants, differing only in that
its pruning key divides the running sum by the number of completed quadgrams - and the two were run against 24 plants at depths 12, 20 and
30 runes. To make the ranking contested the beam was narrowed to 20 and the skip budget widened to 8, which is the width the pair relation
actually uses.

The answer is that nothing changes: recovery 0.997 / 1.000 / 0.997 for both rankings at the three depths, and identical average scores. The
true path wins regardless of how the beam orders, because the gap between the true and a wrong path dwarfs the length penalty. That converts
the audit's estimate into a measurement, and it retires the rework: no decoder change, and no need to re-derive the pinned beam artifacts.

The limitation is stated with the result rather than after it: this measures the ranking as immaterial in the operating regime (correct
keystream, English plaintext, beam of 20 or more). It is not a proof that no plant could be built where ordering decides, only that the
plants this instrument faces do not present one.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-666-BEAM-RANKING-MEASURED", lane="757",
        question="Does the beam decoder's cumulative scored ranking actually lose heads to the transliteration's variable length, enough to"
                 " justify changing a ranking that every pinned beam artifact depends on?",
        method="A length-neutral variant of the shipped beam was written with an identical search and a different pruning key (running sum"
               " divided by completed quadgrams). Both were run on 24 plants at cipher depths 12, 20 and 30 runes, with the beam narrowed to"
               " 20 and the skip budget widened to 8 so the ranking would be contested if it ever is. Recovery is the fraction of plaintext"
               " runes the beam returns correctly, compared against the plant's known answer.",
        result="No measurable difference: recovery 0.997 / 1.000 / 0.997 for both rankings at depths 12 / 20 / 30, with identical average"
               " scores. The true path wins regardless of ordering, because the signal gap between the true and a wrong path dwarfs the"
               " length penalty - the audit's estimate, now measured. The finding closes as rejected-by-measurement rather than fixed-by-rewrite,"
               " the plan row P3-BEAM is retired, and the pinned beam artifacts do not need re-deriving. Honest limit: this establishes"
               " immateriality in the operating regime (correct keystream, English plaintext, beam width 20 or more), not that no plant could"
               " be constructed where ordering decides.",
        verdict="negative", artifact="analysis/lane_757_beam_ranking.json"),
]

CLAIMS = [
    dict(
        id="K-INST-314", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="757",
        epistemic="bounded",
        text="The beam decoder's cumulative ranking is length-neutral in practice: a variant that divides the running quadgram sum by the"
             " number of completed quadgrams recovers exactly the same plaintext (0.997 / 1.000 / 0.997 at depths 12 / 20 / 30 runes, 24"
             " plants, beam width 20, skip budget 8), so the variable-length confound the audit raised does not decide any head in this"
             " instrument's operating regime and no ranking change is warranted.",
        detail="Why bounded. The measurement covers the regime the project uses - a correct keystream, English plaintext, and a beam wide"
               " enough to keep the true path. It does not show that no plant could be built where ordering decides: the plants this lane"
               " can construct are all won by the true path on score, which is why the two rankings agree to three decimals. What it does"
               " establish is the practical question that mattered: whether a decoder change was owed, and whether the pinned beam artifacts"
               " had to be re-derived. Neither was, and the row that asked is closed by measurement rather than by estimate - two minutes of"
               " work replacing three estimated hours, which is the plan's own optimisation rule applied to the plan.",
        evidence=["analysis/lane_757_beam_ranking.py", "analysis/lane_757_beam_ranking.json", "analysis/campaign18_skip/skipdecode.py",
                  "analysis/audit-findings.jsonl"],
        exp="EXP-666-BEAM-RANKING-MEASURED"),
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
    subprocess.run(["python3", "analysis/check_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
