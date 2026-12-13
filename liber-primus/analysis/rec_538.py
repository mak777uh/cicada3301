"""File the residue test: the mechanism's surviving doubles carry no marker, at the interrupter or by identity."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-564-RESIDUE-MARKER", lane="562",
    question="K-INST-222 leaves the mechanism as a retry firing near 0.82, which is odd for a hand cipher. A conditional "
             "deterministic rule would look exactly like that from outside: the residue would sit at whatever marks the "
             "exception. This book supplies one candidate marker - F, index 0, the interrupter the solved pages pass "
             "through without consuming a keystream step, and the only positional marker in an unspaced stream. Do the 82 "
             "surviving doubles sit at it, or are they spread like a coin's?",
    method="All 51 unsolved blocks: each adjacent pair classified by whether either rune is F, and by whether the pair is a "
           "double. Fisher's exact two-sided on the 2x2, computed in log space because the corpus counts overflow a direct "
           "hypergeometric. Per-block replication counted separately, since a pooled effect with no per-block support would be "
           "a length artifact. Separately, the identity of the doubled rune was tested against its own share of the stream by "
           "a 29-cell chi-square, so that a marker at a particular rune rather than at F would also be caught.",
    result="Doubles at the interrupter: 4 of 82, 4.9 %, against a base share of 7.1 % of pairs being F-adjacent - 5.8 "
           "expected under a coin, Fisher two-sided p = 0.6622. Per block, 4 of 22 blocks that carry two or more doubles sit "
           "above their own base share, i.e. no replication. FF pairs specifically: 4 observed against 5.75 expected. Rune "
           "identity: chi-square 25.7 over 28 dof, p about 0.59, so the doubles are spread across the alphabet in proportion "
           "to it.",
    verdict="negative", artifact="analysis/lane_562_f_doubles.json")

CLAIM = dict(
    id="K-INST-223", section="4. Mechanism recovery", lane="562", epistemic="bounded",
    text="The mechanism's surviving doubles carry no marker. Of the 82, four are adjacent to the interrupter F where 5.8 "
         "would be expected if a coin decided (4.9 % against a 7.1 % base share, Fisher p = 0.6622), four are FF pairs "
         "against 5.75 expected, no per-block replication exists (4 of 22 blocks above their own base share), and the "
         "doubled rune's identity is uniform over the alphabet (chi-square 25.7 over 28 dof). So the probabilistic reading "
         "of K-INST-222 is not a stand-in for a hidden deterministic condition that the ciphertext can see.",
    detail="The value is that it removes the most attractive explanation of an uncomfortable number. A firing probability of "
           "0.82 with one retry is a strange thing to build on purpose and a strange thing to do by hand, so the natural "
           "next guess is a conditional rule - suppress inside words but not across separators, or everywhere except at a "
           "particular rune - which would explain the residue without any coin. Both versions of that guess are excluded "
           "here, and excluded cheaply, on counts that cannot be argued with. What the test cannot see: a marker that is not "
           "in the ciphertext at all, such as a condition on the plaintext (suppress only when the repeated plaintext rune is "
           "a vowel sequence, say), or a condition on the key position, since neither is observable without the key. So this "
           "is bounded by 'no marker in the ciphertext', not by 'no conditional rule'.",
    evidence=["analysis/lane_562_f_doubles.json", "analysis/lane_562_f_doubles.py"],
    exp="EXP-564-RESIDUE-MARKER")


def main():
    subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                          "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                          "--lane", EXP["lane"]], check=True)
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
