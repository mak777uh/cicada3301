"""The formal layer audited: a gate that checked 8 of 39 theorems, three new results, and the numbers moved to a counter.

The audit question was whether the Lean work is built the way the rest of the project is - automatically, with the numbers taken from the
tree - and the honest answer was no. `lane_756` rebuilt the library and compared axiom footprints, but only for the theorems that somebody had
written `#print axioms` for in `LP2/Main.lean`. That list held eight names out of thirty-nine declarations. The mechanism lemmas - `go_noAdj`,
`not_in_range`, `dec_enc`, `key_for_plain` - the whole sample bound and `cnt_map_of_injective` were outside the pin entirely: their axiom
footprints had never been checked, while `lean/lp2/README.md` said "8 theorems, minimum axioms" as though the eight were the library.

Two more defects surfaced while closing it. Theories with an empty footprint could not be pinned at all, because the parser only matched
"depends on axioms" and Lean answers "does not depend on any axioms" for a kernel-only proof. And an `example` I wrote asserted that
`[1,2,1,5]` carries a doublet, which it does not - the compiler rejected it in a second, which is the argument for decided examples sitting
next to theorems.

With the coverage check in place the gate now pins 39 theorems and 81 axiom entries, of which 31 theorems are kernel-only and 8 lean on
`native_decide`. That is the number a reader should judge: not "8 theorems", and not "39", but 31 kernel-only out of 39, with the eight
native ones named.

Three new results went in, each in the mode the formal core is actually good at - exclusion and verification:

  * `strictPrint_noAdj` generalises the no-doublet filter from "keyskip with a combiner" to *any* candidate stream, so
    `twolayer_strict_outer_ne` excludes V-TWOLAYER with a strict outer layer whatever its inner layer does - including a deletion or a
    silent-symbol stage. A family, not an instance.
  * `checkTriple_sound`/`checkTriple_complete` and `checkSolution_*` make a submitted solution a certificate the kernel checks in both
    directions: acceptance proves the encipherment reproduces the stream, and a refusal means the candidate is wrong rather than the checker
    being narrow.
  * `delete_middle_creates_iff` proves the mechanism EXP-670 measured: deleting the middle of a triple creates a doublet exactly when the
    surviving neighbours were equal. The sign of the effect stops depending on the plant.

The page's numbers are no longer typed: `analysis/lane_762_lean_numbers.py --write` fills markers from the tree and `--check` fails preflight
when they drift. Three rules from `marfagenez/laws` were adopted with the mechanism, including the one that cost three hypotheses their
place: a theorem that assumes what it proves is not a theorem, so unused hypotheses are deleted rather than carried for the look of it.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-672-LEAN-COVERAGE-GATE", lane="762",
        question="Does the Lean gate actually cover the library, or only the theorems someone remembered to list - and are the numbers on the"
                 " page taken from the tree or typed by hand?",
        method="A coverage check was added to analysis/lane_756_lean_axioms.py: every `theorem`/`lemma` declaration under lean/lp2/LP2 must"
               " appear in the pinned axiom record, or the gate is red. The footprint parser was extended to record theorems with an empty"
               " footprint (Lean's 'does not depend on any axioms') as `none`, since such theorems could not be pinned before. A separate"
               " counter, analysis/lane_762_lean_numbers.py, writes the page's live markers from the tree (--write) and fails when they"
               " drift (--check), mirroring marfagenez/laws. The coverage check was tested in both directions: an injected unpinned theorem"
               " turns it red, removing it turns it green.",
        result="Before: 8 of 39 theorems pinned, and the page said '8 theorems, minimum axioms'. The unpinned 31 included every mechanism"
               " lemma (go_noAdj, not_in_range, dec_enc, key_for_plain), the whole SampleBound and cnt_map_of_injective. After: 39 theorems"
               " and 81 axiom entries pinned, 31 kernel-only and 8 native, with coverage enforced by the gate and the page's numbers"
               " generated. Two further defects were found and fixed on the way: theorems with an empty footprint could not be pinned at"
               " all, and one decided example asserted a doublet for [1,2,1,5], which the compiler rejected immediately.",
        verdict="pass", artifact="docs/LEAN-AUDIT.md"),
    dict(
        id="EXP-673-LEAN-STRICT-OUTER", lane="763",
        question="Does the strict filter exclude one construction, or every construction whose last stage filters repeats - and can that be"
                 " proved once instead of once per family?",
        method="Filter.lean proves the no-doublet property for a combiner applied to a plaintext list. StrictOuter.lean removes the cipher"
               " from the statement: `strictPrint` walks an arbitrary list of candidate symbols, printing a candidate only if it differs from"
               " the previous printed symbol, and `strictPrint_noAdj` proves by induction that the output never carries an adjacent equal"
               " pair. `strictPrint_ne_of_doublet` turns that into exclusion given a stream that does carry one, and"
               " `twolayer_strict_outer_ne` states the two-layer case with an arbitrary inner stage. The library was rebuilt and the axiom"
               " footprints pinned.",
        result="Proved, kernel-only modulo propext: the strict filter's exclusion is a property of the final stage and does not depend on how"
               " candidates are generated. Consequence: V-TWOLAYER with a strict outer layer cannot print the corpus whatever the inner"
               " layer does, including deletion and silent-symbol stages. What remains admissible is exactly the constructions whose printed"
               " symbol is not filtered for repeats - V-DELETE, V-SILENT, and no filter at all - which is the same set round 48 named, now"
               " for a reason that does not accumulate per construction.",
        verdict="pass", artifact="lean/lp2/LP2/StrictOuter.lean"),
    dict(
        id="EXP-674-LEAN-CERTIFICATE", lane="763",
        question="Can a submitted solution be a certificate the kernel checks, instead of a paragraph the oracle argues about?",
        method="Certificate.lean formalises the exact question the oracle answers statistically: given a candidate key stream, a candidate"
               " plaintext and the corpus, is the corpus literally `encList q P K`? `checkTriple` decides it; `checkTriple_sound` proves"
               " that acceptance implies the encipherment reproduces the stream, `checkTriple_complete` that a genuine certificate is never"
               " refused; `checkSolution` states the solver-facing form with the key stream derived from the plaintext, and two `example`"
               " lines decide a round trip and a rejection. Deletion.lean proves the mechanism EXP-670 measured,"
               " `delete_middle_creates_iff`, in the same file series.",
        result="Both directions proved: soundness is kernel-only (propext), completeness inherits the project's existing key_for_plain. The"
               " pair settles the consistency question mechanically and leaves the meaning question where it belongs - any_plaintext_fits_"
               " corpus already says every 12 956-rune stream is compatible under some key, so a certificate proves arithmetic and says"
               " nothing about whether the text is human. What is still owed is the corpus instance: running checkSolution over the pinned"
               " 12 956 runes through native_decide, which is the next step and takes minutes rather than an argument.",
        verdict="pass", artifact="lean/lp2/LP2/Certificate.lean"),
]

CLAIMS = [
    dict(
        id="K-INST-319", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="763",
        epistemic="established",
        text="The strict filter excludes a family of constructions and not one cipher: `strictPrint_noAdj` proves that an arbitrary candidate"
             " stream passed through a filter which forbids repeats can never print an adjacent equal pair, so `twolayer_strict_outer_ne`"
             " rules out V-TWOLAYER with a strict outer layer whatever its inner stage does - deletion and silent symbols included. The set"
             " still admissible is exactly the constructions whose printed symbol is not filtered for repeats.",
        detail="Why established. The statement is generic in the alphabet and in the candidate stream, proved by induction on the stream"
               " with the previous printed symbol carried as the invariant, and its axiom footprint is propext alone - no native_decide, no"
               " classical choice. What it does not establish: anything about V-DELETE or V-SILENT, which is the point of the exclusion -"
               " they survive it - and nothing about whether the surviving constructions are the right ones. It also does not cover a"
               " composition whose strict stage is not last, which is why the theorem is stated about the last stage and not about a"
               " construction. related: EXP-673, K-INST-320.",
        evidence=["lean/lp2/LP2/StrictOuter.lean", "lean/lp2/AXIOMS.txt", "lean/lp2/README.md", "docs/LEAN-AUDIT.md"],
        exp="EXP-673-LEAN-STRICT-OUTER"),
    dict(
        id="K-INST-320", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="763",
        epistemic="established",
        text="A candidate solution is now checkable by the kernel rather than adjudicated in prose: `checkTriple_sound` proves that"
             " acceptance implies the additive encipherment reproduces the printed stream and `checkTriple_complete` that no genuine"
             " certificate is refused, with `checkSolution` as the solver-facing form. The certificate settles consistency only -"
             " `any_plaintext_fits_corpus` still says every 12 956-rune stream is compatible under some key - so it cannot decide whether a"
             " reading is meaningful.",
        detail="Why established. Soundness is kernel-only; completeness inherits the existing key_for_plain theorem, so both directions are"
               " proofs rather than tests. Three hypotheses that the first draft carried but did not use were deleted, because a theorem that"
               " appears to assume its conclusion is the failure mode the marfagenez laws/README names and this project has already paid for"
               " once. What is owed: the corpus instance (checkSolution over the pinned runes via native_decide), which converts a future"
               " solve into a machine-checked fact in minutes. related: EXP-674, K-INST-319, lean/lp2/README.md.",
        evidence=["lean/lp2/LP2/Certificate.lean", "lean/lp2/LP2/Main.lean", "lean/lp2/AXIOMS.txt"],
        exp="EXP-674-LEAN-CERTIFICATE"),
    dict(
        id="K-INST-321", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="762",
        epistemic="established",
        text="The Lean gate now covers the library instead of a list: all 39 declared theorems are pinned with their axiom footprints (81"
             " entries, of which 31 theorems are kernel-only and 8 rest on native_decide), a theorem declared in the sources without a pin is"
             " red, theorems with an empty footprint are recorded as `none`, and the numbers printed on the page are counted from the tree by"
             " analysis/lane_762_lean_numbers.py under a preflight check.",
        detail="Why established. The coverage check was exercised in both directions - injecting an unpinned theorem reddens it, removing it"
               " greens it - and the pinned record is regenerated by the same gate that verifies it. What this closes: before this, 31 of 39"
               " theorems, including every mechanism lemma and the whole sample bound, had never had their axiom footprint checked, while the"
               " page claimed '8 theorems, minimum axioms'. What it does not close: the `#print axioms` registry still lives by hand in"
               " LP2/Main.lean, so the emission step remains manual even though coverage is now enforced. related: EXP-672, docs/LEAN-AUDIT.md.",
        evidence=["analysis/lane_756_lean_axioms.py", "analysis/lane_762_lean_numbers.py", "lean/lp2/AXIOMS.txt", "lean/lp2/README.md",
                  "docs/LEAN-AUDIT.md", "analysis/preflight.sh"],
        exp="EXP-672-LEAN-COVERAGE-GATE"),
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
    subprocess.run(["python3", "analysis/device_matrix.py"], check=True)
    subprocess.run(["python3", "analysis/lane_762_lean_numbers.py", "--write"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)
    subprocess.run(["python3", "analysis/check_audit_findings.py"], check=True)
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
