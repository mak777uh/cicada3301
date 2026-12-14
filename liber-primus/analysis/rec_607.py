"""The decoder probe, run before the eight hours: where V-DELETE loses the information, and what the corpus's only anomaly says about it.

Two measurements, both cheap, both aimed at the plan's most expensive row.

The first asked whether V-DELETE is identifiable at all. EXP-614's drift decoders recovered 2 % and 4 % of their plants while scoring as
though they had succeeded, and the plan costed a deletion-aware decoder at eight hours on the strength of that failure. The probe separates
two very different causes by giving the decoder the key and changing nothing else: with the key known, the plaintext rune at each printed
position follows from the position alone, so the only thing left to search is the drift. The answer is that the information is there - a
drift beam recovers 0.680 of a 120-rune plant at the fitted deletion rate, against 0.046 for the rigid assumption every shipped decoder makes
(chance is 0.034) - and that widening the beam past 4000 buys nothing, because the decoded path scores -4.43 while the true path scores
-4.65. The objective ranks a wrong path above the right one. So the eight hours belong to the objective, not to the search, and that is a
different eight hours than the one the plan costed.

The second measurement came out of the first one's fixture. Building a plant from a strict-filtered plaintext and deleting runes made the
truth carry doublets, which is a mechanical fact rather than a bug: delete the rune between two equal neighbours and you have printed a
doublet that the filter removed. Since the corpus's only measured anomaly is a -17 sigma doublet deficit, deletion working in the opposite
direction is a constraint on the mechanism, and it costs a loop to quantify. At the fitted 0.187 a strict-filtered plaintext prints 0.758 %
doublets where the corpus carries 0.664 % - 98 against 86 in 12 955 adjacencies, 1.3 sigma of Poisson noise, and a deletion rate near 0.16
would match exactly. Deletion is therefore compatible with the deficit but does not explain it: it manufactures doublets, so the filter
upstream must be slightly stronger than "no adjacent repeats" for the corpus to come out where it does.

Both results are recorded with their fixture checks, including the one lane 759's first attempt failed: a plant that does not close produces a
confident negative about a broken fixture. The first version of that lane returned 4 % recovery and would have closed the decoder lane as
impossible; it was wrong on the sign of the encipherment and on the beam's width. The lesson is in the lane's docstring rather than in a
commit message, because it is the content this project actually values.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXPS = [
    dict(
        id="EXP-669-VDELETE-IDENTIFIABILITY", lane="759",
        question="Is a V-DELETE plant identifiable at all, or does the drift freedom destroy the plaintext's structure the way EXP-614's 2 %"
                 " recovery suggests - and is the missing information in the cipher or in the search?",
        method="Plants were built from a strict-filtered plaintext with the construction's own bound: zero to two hidden key advances"
               " between printed runes, deletions at 0.10, 0.187 and 0.30, lengths 60 and 120, six plants per cell. The fixture was"
               " reconstructed and checked before any decode - the ciphertext re-read at the plant's key positions must return the truth -"
               " and the decoder was then given the key and asked only for the drift path: a beam over key positions scored by rune"
               " quadgrams, with the width swept over 200, 1000, 4000 and 16000. The rigid decoder, which is the assumption every shipped"
               " decoder makes, was run on the same plants as the control.",
        result="Identifiable, and the ceiling is the objective. At 120 printed runes and the fitted rate the drift beam reaches 0.680"
               " recovery (beam 4000, 5.2 s per plant; 16000 adds nothing), against 0.046 for the rigid decoder and 0.034 for chance."
               " Recovery grows with length rather than with deletion rate, which is what a score-limited decoder looks like. The reason it"
               " stops at 0.680 is measured, not guessed: the decoded path scores -4.43 while the true path scores -4.65, so the quadgram"
               " objective prefers the wrong answer. EXP-614's 2 % was therefore under-search plus an assumption, not lost information, and"
               " the plan's eight hours for a deletion decoder belong to a stronger objective rather than to a wider beam. Honest record:"
               " the first version of this lane returned 4 % and a confident negative because the plant enciphered with the wrong sign and"
               " the beam was narrow enough to prune the true path; the fixture check that caught it is now the first step of the lane.",
        verdict="pass", artifact="analysis/lane_759_vdelete_identifiability.json"),
    dict(
        id="EXP-670-DELETION-DOUBLETS", lane="760",
        question="Does a deletion mechanism produce the corpus's doublet deficit, leave it untouched, or work against it?",
        method="Strict-filtered plaintexts of 12 000 runes (no adjacent repeats, which is what the filter guarantees before encryption) were"
               " passed through V-DELETE at rates 0, 0.05, 0.10, 0.187, 0.30 and 0.50 with the construction's bound of two hidden advances,"
               " 200 plants per rate, and the doublet rate of the printed stream measured. The control - rate zero - must print exactly zero"
               " doublets and reproduce the plaintext, and the corpus rate 86/12 955 is the comparison. The fitted rate is inverted to the"
               " rate that would print exactly the corpus's count.",
        result="Deletion manufactures doublets, and at the fitted rate it lands close to the corpus: 0.000 % at rate zero, 0.203 % at 0.05,"
               " 0.394 % at 0.10, 0.758 % at the fitted 0.187, 1.213 % at 0.30, 2.040 % at 0.50. Against the corpus's 0.664 % (86 in"
               " 12 955) the fitted rate predicts 98, an excess of 12 and 1.3 sigma of Poisson noise, so deletion is compatible with the"
               " deficit but cannot be its cause: it works in the opposite direction, and a rate near 0.16 would match the count exactly."
               " Consequence for the mechanism: whatever the corpus's filter does, it is slightly stronger than 'no adjacent repeats', and"
               " a deletion construction inherits an excess rather than an explanation. Consequence for the plan: the anomaly does not"
               " contradict the decoder lane, which is why that lane stays open on the objective rather than closed as impossible.",
        verdict="pass", artifact="analysis/lane_760_deletion_doublets.json"),
]

CLAIMS = [
    dict(
        id="K-INST-316", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="759",
        epistemic="established",
        text="A V-DELETE plant is identifiable when the key is known: a drift beam over key positions recovers 0.680 of a 120-rune plant at"
             " the fitted deletion rate, against 0.046 for the rigid decoder and 0.034 for chance, and the recovery is limited by the"
             " objective rather than by the search - widening the beam from 4000 to 16000 changes nothing, and the decoded path scores"
             " -4.43 while the true path scores -4.65, so the quadgram objective prefers the wrong answer.",
        detail="Why established. The fixture is closed before the decode: the ciphertext re-read at the plant's own key positions returns"
               " the truth, the drift is bounded to the construction's zero-to-two hidden advances on both sides, and the rigid control is"
               " run on the same plants. What this establishes is where the information stops: it is present, it is findable in two thirds"
               " of the positions with the key known, and it is lost because the score cannot rank the true path first, which makes the"
               " plan's eight hours an objective problem. What it does not establish is recovery on the corpus - no key is known there, and"
               " the joint search over key and drift is strictly harder than what this lane measured. related: EXP-614, EXP-669,"
               " K-INST-317.",
        evidence=["analysis/lane_759_vdelete_identifiability.py", "analysis/lane_759_vdelete_identifiability.json"],
        exp="EXP-669-VDELETE-IDENTIFIABILITY"),
    dict(
        id="K-INST-317", section="8. Instruments, bars and calibration (so a later reader can trust or refute a negative)", lane="760",
        epistemic="bounded",
        text="A deletion mechanism manufactures doublets rather than removing them: from a strict-filtered plaintext with zero doublets,"
             " V-DELETE at the fitted 0.187 prints 0.758 % doublets against the corpus's 0.664 % (98 against 86 in 12 955 adjacencies,"
             " 1.3 sigma of Poisson noise), and the rate scales monotonically from 0.203 % at 0.05 to 2.040 % at 0.50. Deletion is"
             " therefore compatible with the corpus's -17 sigma deficit but cannot be its explanation, and the upstream filter must be"
             " slightly stronger than 'no adjacent repeats'.",
        detail="Why bounded. The count is measured on plants, not on the corpus, and the comparison assumes the corpus's printing is one"
               " strict filter followed by a deletion process of the modelled shape; a different interleaving (for example deletions applied"
               " before the filter) would change the count. What it does establish is the sign and the size: deletion works against the"
               " deficit at every rate tested, so the deficit that is this corpus's only measured anomaly cannot be adduced as evidence for"
               " a deletion construction - it is at best neutral, and at worst an excess the construction has to absorb. The inversion is"
               " narrow: a rate near 0.16 matches 86 exactly, so the anomaly does not exclude deletion either. related: EXP-670,"
               " K-INST-316, K-INST-305.",
        evidence=["analysis/lane_760_deletion_doublets.py", "analysis/lane_760_deletion_doublets.json"],
        exp="EXP-670-DELETION-DOUBLETS"),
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
