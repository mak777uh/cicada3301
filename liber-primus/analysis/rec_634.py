"""Record the measured denominator of the substitution claim: how many adjacent repeats English actually carries.

K-INST-353 rests on two numbers, the corpus's 86 doublets and the expectation for an English text of the same length. The first is
measured on the corpus; the second was, until now, the uniform-alphabet expectation of 445, which is not an English measurement. Two
English texts already in the tree are scored here, so the claim's plaintext side is measured rather than assumed.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXP = dict(id="EXP-711-ENGLISH-DOUBLETS", lane="792",
           question="At LP2's own pair count, how many adjacent repeats does English prose actually carry, and how far is LP2 from it?",
           method="Counted adjacent equal symbols in two independent English texts already in the tree - the King James text with "
                  "non-letters removed (3 225 966 symbols) and Wells's The Time Machine (156 543 symbols) - and expressed both rates at "
                  "LP2's 12 901 pairs, beside the uniform 29-alphabet expectation of 1/29. No sampling: the whole text, every pair.",
           result="English sits at 3.014 per cent (KJV) and 3.253 per cent (Wells) adjacent repeats, i.e. 389 and 420 repeats at LP2's "
                  "pair count, against LP2's 86 (0.667 per cent) and the uniform expectation of 445. The corpus is a factor 4.5 to 4.9 "
                  "below English and, because an injective relabelling preserves the count exactly, no substitution or transposition can "
                  "close that gap at any key.",
           verdict="pass", artifact="analysis/lane_792_english_doublets.py")

CLAIM = dict(id="K-INST-355", section=SEC, lane="792", epistemic="established",
             text="English prose carries 4.5 to 4.9 times LP2's adjacent-repeat rate at the same pair count: 3.014 per cent (KJV, "
                  "3 225 966 symbols, 389 repeats at 12 901 pairs) and 3.253 per cent (Wells, 156 543 symbols, 420 repeats), against the "
                  "corpus's 86 repeats (0.667 per cent) and the uniform-alphabet expectation of 445. Measured on the whole of both texts, "
                  "every pair counted, so the plaintext side of the substitution exclusion is a measurement rather than an assumption.",
             detail="Why established. The statistic is a count over the entire text with no sampling and no model, and the two texts are "
                    "independent of each other and of the corpus. What it settles: the size of the gap the corpus shows, which is what "
                    "K-INST-353 needs to say a substitution cannot fit LP2's law. What it does not settle: which construction produces a "
                    "0.667 per cent rate - that is the open mechanism question (K-EX-18 and the doublet-regime family), and this number is "
                    "the target such a mechanism has to hit rather than an explanation of it. related: K-INST-353, K-STAT-20, EXP-710.",
             evidence=["analysis/lane_792_english_doublets.py", "analysis/lane_792_english_doublets.json"],
             exp="EXP-711-ENGLISH-DOUBLETS")


def main():
    try:
        subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                              "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                              "--lane", EXP["lane"]], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % EXP["id"])
    cmd = LED + ["claim", "--id", CLAIM["id"], "--section", CLAIM["section"], "--lane", CLAIM["lane"],
                 "--epistemic", CLAIM["epistemic"], "--text", CLAIM["text"], "--detail", CLAIM["detail"],
                 "--experiment", CLAIM["exp"]]
    for ev in CLAIM["evidence"]:
        cmd += ["--evidence", ev]
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % CLAIM["id"])
    for argv in ("build", "check"):
        subprocess.run(LED + [argv], check=(argv == "build"))
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_plan.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)


if __name__ == "__main__":
    main()
