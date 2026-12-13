"""Close row 4 without searching it, and record the two traps that nearly produced a wrong correction."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-568-SIGN-CLOSURE", lane="566",
    question="Row 4 of the queue: 14.jpg reads with c = p - v(key), so a sign that flips at an interrupter is a shape the "
             "book already uses, and no search in this tree has enumerated it. Does the family need enumerating, or does "
             "the additive bound already cover it?",
    method="If the sign is a function of position - an interrupter, a word parity, a line parity - then c_i = p_i + s_i k_i "
           "is an additive cipher with effective stream k'_i = s_i k_i, so the doublet identity and the floor of K-INST-220 "
           "apply to k' exactly as to k. The lane therefore does two things instead of a search. It verifies the identity "
           "itself by enciphering real prose with five constant-step keystreams and checking that the measured doublet rate "
           "equals q at the negated step to six decimals, plus a uniform keystream against 1/29. And it states the bound "
           "honestly in the way the identity allows: the 7.05 % of pairs adjacent to an interrupter are allowed to "
           "contribute nothing at all, since that is where the additive identity does not hold.",
    result="Identity verified exactly: step 1 predicts 0.03628 and simulates 0.03628, step 4 0.01967, step 7 0.02734, "
           "step 18 0.02989, step 25 0.01805, all with error 0.000000; a uniform keystream simulates 0.03432 against "
           "1/29 = 0.03448. Unspaced q on a 11 744-rune KJV slice: minimum 0.01609 at v = 18, maximum 0.08686, q(0) 0.02614. "
           "The generous bound is (1 - 0.0705) x 0.01609 = 0.01496, and the corpus's 0.00698 is 0.467 of it. So every "
           "positional sign rule is excluded without enumerating a single key.",
    verdict="pass", artifact="analysis/lane_566_sign_closure.json")

CLAIM = dict(
    id="K-INST-227", section="4. Mechanism recovery", lane="566", epistemic="established",
    text="Per-position sign switching is inside the additive class and needs no enumeration: c = p + s.k with s a function of "
         "position is additive under the effective stream s.k, so the floor applies. Even allowing every "
         "interrupter-adjacent pair to contribute nothing, the bound is 1.496 % against the corpus's 0.698 %, a factor of "
         "2.1. Verified on the way: a constant-step keystream produces exactly q at the negated step, to six decimals on "
         "five steps, and a uniform keystream produces 1/29.",
    detail="The lane also carries the two mistakes an earlier draft of this argument made, because both are easy to repeat "
           "and the first one nearly produced a false retraction of K-INST-220. First, the doublet condition is "
           "p_i - p_(i-1) = -(k_i - k_(i-1)), so the plaintext statistic must be the *signed* difference; using the absolute "
           "difference folds v and -v together, puts the floor at the wrong index, and made the bound appear 100 times "
           "smaller than it is. Second, the floor's *value* depends on the plaintext's word structure - within-word English "
           "bottoming at 0.0002 against running English at 0.0016 - so substituting a within-word q makes 0.698 % look "
           "reachable when it is not. For this book the unspaced q is the correct one, and that is a fact about the "
           "transcription rather than a choice: the `-` separator carries the spaces and is not a rune, while F in the "
           "stream is the letter F at 3.6 % of runes (K-COR-40). Both errors were caught by the same instrument, the "
           "measured identity, which is why the identity is recorded with the result rather than assumed.",
    evidence=["analysis/lane_566_sign_closure.json", "analysis/lane_566_sign_closure.py"],
    exp="EXP-568-SIGN-CLOSURE")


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
    subprocess.run(["python3", "analysis/lint_citations.py"], check=True)


if __name__ == "__main__":
    main()
