"""The formal core, re-checked by machine: build, axiom footprint, no sorry.

The Lean library was reported with "no sorry, minimum axioms" and that sentence was prose. Lean 4.36.0-rc2 turns out to be installed on
this host, so the whole core was rebuilt in 2.5 s and Lean was asked directly what each theorem depends on. Eight theorems, twenty-one
axioms, all of them ordinary: `propext`, `Classical.choice`, `Quot.sound`, plus four `native_decide` auxiliaries that stand for closed
computations - the corpus length, the corpus's having a doublet, `corpus.all (< 29)`, and the skip-value shift.

That last part is the honest limit and it is now recorded as such rather than as a qualifier in prose: the corpus facts enter the proofs
as compiled-computation auxiliaries, so `strict_keyskip_cannot_print_corpus` is kernel-checked *conditional on* the doublet fact being
computed correctly, and `any_plaintext_fits_corpus` is conditional on the length and range facts. That is the correct reading of
"corpus facts by native_decide, honestly declared" - and pinning the auxiliaries by name is what keeps a future edit from widening the
declaration into a blanket axiom.

The gate was seen red before it was trusted: injecting `theorem probe_sorry : True := by sorry` turns it RED, and removing the probe
turns it green again. From now on a `sorry`, an `admit`, or any drift in the axiom footprint fails `analysis/preflight.sh` instead of
being noticed by a careful reader.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-660-LEAN-CORE-RECHECK", lane="756",
        question="Does the formal core still build with the toolchain it names, and does each theorem still depend only on the axioms the"
                 " registry claims - or was 'no sorry, minimum axioms' only prose?",
        method="Lean 4.36.0-rc2 was found installed at /root/.elan and the library rebuilt with `lake build`; Lean's own `#print axioms`"
               " output was parsed per theorem and pinned in lean/lp2/AXIOMS.txt. The gate rejects `sorryAx` in any footprint and"
               " scans the sources for `sorry`/`admit`. A red test was performed by injecting a theorem proved by `sorry` and removing"
               " it after the gate fired.",
        result="The core is real and cheap to re-check: `lake build` succeeds in 2.5 s (16 jobs), 8 theorems carry 21 axioms total and"
               " every one is ordinary - `propext`, `Classical.choice`, `Quot.sound`, plus four `native_decide` auxiliaries standing for"
               " closed computations (corpus length, corpus has a doublet, all runes < 29, the skip-value shift). No `sorry`, no"
               " `admit`. The injected probe turned the gate RED and its removal turned it GREEN, so the gate has been seen failing."
               " Honest limit, now stated at the artifact: the corpus facts enter as compiled-computation auxiliaries, so the two headline"
               " theorems are kernel-checked conditional on those computations being right, which is exactly what 'by native_decide,"
               " honestly declared' means.",
        verdict="pass", artifact="lean/lp2/AXIOMS.txt"),
]

CLAIMS = [
    dict(
        id="K-INST-309", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="756",
        epistemic="established",
        text="The Lean core is machine-checked, not merely reported: `lake build` with the toolchain its lean-toolchain names succeeds in"
             " 2.5 s, its 8 theorems carry 21 axioms in total - propext, Classical.choice, Quot.sound and four native_decide"
             " auxiliaries - with no sorry or admit anywhere, and the footprint is pinned in lean/lp2/AXIOMS.txt so any drift fails"
             " preflight.",
        detail="Why it matters more than another negative. The project's two strongest statements are exclusions by proof rather than by"
               " search: a strict-filter keyskip cipher cannot print the corpus at all, and with a free key every plaintext of the right"
               " length is compatible with it. Until this lane, both were valid only if a reader trusted a sentence. Now the build, the"
               " axiom names and the absence of sorry are checked in 2.5 s by analysis/lane_756_lean_axioms.py, which was seen RED on an"
               " injected sorry before it was trusted - the project's own rule for gates. The limit is named at the artifact and not"
               " hidden: four native_decide auxiliaries stand for closed computations over the corpus, so the headline theorems hold"
               " conditional on those computations, which is what the registry always meant by 'corpus facts by native_decide'. Not"
               " covered: whether the *encodings* of the mechanisms in Lean match the Python decoders' behaviour - a formal model can be"
               " internally perfect and describe the wrong cipher, and no build can tell us that.",
        evidence=["lean/lp2/AXIOMS.txt", "analysis/lane_756_lean_axioms.py", "lean/lp2/lean-toolchain"],
        exp="EXP-660-LEAN-CORE-RECHECK"),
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
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(["python3", "analysis/lane_756_lean_axioms.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
