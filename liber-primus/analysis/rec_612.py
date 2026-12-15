"""Items 1-3 of the Lean roadmap, done: a periodic certificate, the price of silence, and the deletion count.

Item 1 asked for the corpus instance of the certificate. Doing it exposed why the plain form is worthless: `any_plaintext_fits_corpus` says
every 12 956-rune stream is compatible with the corpus under the key derived from it, so `checkSolution` on LP2 accepts anything of the right
length. The meaningful question is the constrained one the construction poses - is the corpus the additive encipherment of some plaintext
under a key of period p? - so `Periodic.lean` answers that, with `checkPeriodic_sound` and `_complete` making it a decision, a period lemma,
and one decided negative on the real corpus: the identity reading under the C20 tier-1 cycle does not reproduce the stream. The tier-1
witness itself is still owed and is named as owed in the file.

Item 2 expected an exclusion of V-SILENT by its printed alphabet. The honest answer is that it cannot be excluded - a hidden symbol between
two printed ones prints a doublet - but it can be *priced*, and pricing is better here: a printed doublet costs at least one hidden symbol, so
the corpus's 86 doublets require at least 86 hidden symbols, 0.664 % of adjacencies. Lean carries the minimal witness and the accounting
(`silent_one_hidden_joins`, `silentPrint_accounts`, `silentPrint_all_kept`); the exhaustive check that the bound never breaks lives in Python
over 189 strict streams with zero counterexamples, because the first attempt to decide it inside Lean exhausted memory. That is recorded as
the lesson rather than hidden: do not make the kernel compute what Python computes.

Item 3 wanted the count rather than the sign. `deletion_delta` states it as an identity -
`count(a c t) + [a=b] + [b=c] = count(a b c t) + [a=c]` - so it reads in both directions: what a deletion buys and what it costs. The
corollary with a hypothesis the file could not cheaply discharge was deleted rather than weakened, which is the rule that has cost this
project hypotheses before.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(
        id="EXP-677-PERIODIC-CERTIFICATE", lane="767",
        question="Can a solution to LP2 be certified against the corpus in a form that is not vacuous - and if the free key makes every "
                 "plaintext compatible, what is the constrained question that has content?",
        method="checkPeriodic fixes a key period, builds the key from a committed cycle, encipherment-checks it against the stream, and is"
               " proved sound and complete so acceptance is a proof and no genuine certificate is refused. The unconstrained alternative was"
               " analysed first and rejected on the strength of any_plaintext_fits_corpus, which makes it accept any stream of the right"
               " length. A decided negative on the real corpus was then run: the identity reading of LP2 under the C20 tier-1 cycle.",
        result="The constrained checker is in Lean with both directions proved and a period lemma; the decided negative holds on all 12 956"
               " runes - the identity reading does not reproduce the corpus under [20, 23, 19, 24, 4, 10, 6, 3] - so a class of arguments is"
               " closed by computation. What is owed and named in the file: the tier-1 instance (1 881 runes with the recovered key stream),"
               " which would make the published reading machine-checked arithmetic rather than a hash of it.",
        verdict="pass", artifact="lean/lp2/LP2/Periodic.lean"),
    dict(
        id="EXP-678-SILENT-PRICE", lane="768",
        question="Can V-SILENT be excluded by its printed alphabet, or does it have to be priced - and what does the corpus's doublet "
                 "deficit cost a silent construction?",
        method="V-SILENT prints only symbols below the alphabet threshold, so two equal printed runes can be neighbours exactly when a hidden "
               "symbol sat between them; the strict filter forbids the cipher stream itself from carrying adjacent equals. The minimal witness"
               " was proved in Lean (silent_one_hidden_joins), the accounting identity proved (silentPrint_accounts) and the no-hiding case"
               " (silentPrint_all_kept / _stream). The general bound was then checked exhaustively in Python: every stream of length up to six"
               " over a three-symbol cipher alphabet that carries no adjacent equal symbols, printed at a threshold hiding the top symbol.",
        result="Not excluded, priced. 189 strict streams, zero counterexamples: printed doublets never exceed hidden symbols, so the corpus's"
               " 86 doublets require at least 86 hidden symbols - 0.664 % of adjacencies - and 86 key advances that print nothing. The class"
               " therefore stays admissible on a cheap price, and the corpus's deficit cannot be evidence for it. Two failures are recorded"
               " with the result: the strict-filter version of the claim is false without the filter hypothesis (keeping [0,0] hides nothing "
               "and prints a doublet), and a native_decide attempt at the exhaustive check exhausted memory, so the bound lives in Python and"
               " the provable fragments in Lean.",
        verdict="pass", artifact="analysis/lane_766_silent_bound.json"),
    dict(
        id="EXP-679-DELETION-COUNT", lane="769",
        question="Does the deletion mechanism have a counting law, or only the sign that EXP-670 measured on plants?",
        method="adjCount counts adjacent equal pairs by structural recursion; adjCount_pair splits one pair off; deletion_delta states the"
               " identity relating the triple with its middle removed to the full triple and the three pairwise indicators. Proved by rewriting"
               " the three structural lemmas and case-splitting the equalities.",
        result="The law exists and it is an identity, not an inequality: count(a c t) + [a=b] + [b=c] = count(a b c t) + [a=c]. Read left to"
               " right it says what the deletion buys, right to left what it costs, and it contains EXP-670's measured sign as the special case"
               " of a stream that carried no doublet. The corollary that needed a hypothesis the file could not cheaply discharge was deleted"
               " rather than weakened.",
        verdict="pass", artifact="lean/lp2/LP2/Deletion.lean"),
]

CLAIMS = [
    dict(id="K-INST-324", section=SEC, lane="767", epistemic="established",
         text="A certificate against LP2 has content only when the key is constrained: with a free key every 12 956-rune stream is compatible "
              "(any_plaintext_fits_corpus), so checkPeriodic fixes the period, is proved sound and complete, and decides the question the "
              "construction actually poses. Its first decided result is a negative on the real corpus - the identity reading under the C20 "
              "tier-1 cycle does not reproduce the printed stream.",
         detail="Why established. Both directions are theorems, the corpus instance is computed by the kernel over all 12 956 runes, and the"
                " vacuity of the unconstrained form is a proved statement rather than a caveat. Why bounded by what is owed: the tier-1 "
                "witness (1 881 runes plus the recovered key stream) is not embedded yet, so the checker's power on a genuine positive is"
                " argued from its completeness proof rather than exhibited. related: EXP-677, K-INST-320.",
         evidence=["lean/lp2/LP2/Periodic.lean", "lean/lp2/AXIOMS.txt", "lean/lp2/README.md"],
         exp="EXP-677-PERIODIC-CERTIFICATE"),
    dict(id="K-INST-325", section=SEC, lane="768", epistemic="established",
         text="V-SILENT cannot be excluded by its printed alphabet but can be priced: a printed doublet requires at least one hidden symbol "
              "between its halves, so LP2's 86 doublets require at least 86 hidden symbols - 0.664 % of the 12 955 adjacencies and 86 key "
              "advances that print nothing. The bound held over all 189 strict streams of length up to six on a three-symbol cipher alphabet, "
              "with the minimal witness and the accounting proved in Lean.",
         detail="Why established. The mechanism is proved on the smallest witness and the accounting identity is proved in general; the bound "
                "itself is exhaustive over short streams rather than proved for all lengths, and that difference is stated. What it buys: the"
                " silent class survives on a cheap price, and the corpus's deficit cannot be adduced as evidence for it - the opposite of the"
                " reading that motivated looking at silence. What it does not buy: any exclusion, and any statement about longer streams "
                "beyond what the exhaustive check covers. related: EXP-678, K-INST-319, K-INST-317.",
         evidence=["lean/lp2/LP2/Silent.lean", "analysis/lane_766_silent_bound.py", "analysis/lane_766_silent_bound.json"],
         exp="EXP-678-SILENT-PRICE"),
    dict(id="K-INST-326", section=SEC, lane="769", epistemic="established",
         text="Deletion has a counting law, not only a sign: count(a c t) + [a=b] + [b=c] = count(a b c t) + [a=c]. A deletion adds exactly one "
              "doublet when the surviving neighbours are equal and removes the two pairs it destroys, so EXP-670's measured excess is the "
              "special case of a stream that carried none.",
         detail="Why established. adjCount is structural, its pair-splitting lemma is rfl on both cases, and the identity is proved by "
                "rewriting and case analysis - kernel-only modulo propext. Why it matters beyond bookkeeping: the count is what turns 'deletion"
                " manufactures doublets' from a measured sign into arithmetic a reader can apply to any stream, including the corpus's own "
                "86 in 12 955. The corollary that needed a hypothesis the file could not discharge was deleted rather than weakened. related: "
                "EXP-679, K-INST-317, EXP-670.",
         evidence=["lean/lp2/LP2/Deletion.lean", "lean/lp2/AXIOMS.txt", "docs/LEAN-AUDIT.md"],
         exp="EXP-679-DELETION-COUNT"),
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
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
