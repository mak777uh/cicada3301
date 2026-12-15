"""Record the skip-budget test: a decoder question answered negatively, by a calculation that was wrong first.

The reasoning that motivated the lane was: the encoder the corpus requires refuses a would-be repeat with probability supp = 0.827, so its
rejections should run in runs of geometric length with parameter 1 - supp, meaning P(at least four consecutive) = 0.83^4 = 0.47 - which would put
both lanes in flight (max_skip 3 and 8) below the true run length and make their decoders unable to represent the construction their own deficit
measurement implies.

That reasoning is wrong, and the measurement says why. A rejection continues only if the *next* draw also produces the previous rune, which for a
keystream uniform over 29 values happens with probability 1/29; the continuation probability is therefore supp/29 = 0.029, not 0.83. Runs beyond
two draws are rare (0.029^2 = 8e-4) and beyond three are ~2e-5. Measured over twenty plants at the corpus's strength, the longest run observed is
two draws, and recovery of the enciphered plaintext is 20/20 at every budget tried: max_skip 3, 8, 16 and 24, all with pmax 17.93, all above the
5.0 bar.

The consequence is a clean negative about the instrument: the transition model in flight is not the obstacle. Both relations can represent the
encoder that matches the corpus, so the search's limits lie elsewhere - in the key space, the scoring register, or the object itself - and no
budget increase is worth doing.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-697-SKIP-BUDGET", lane="784",
         question="Can the decoders in flight represent the encoder that the doublet deficit implies, or is their skip budget below the true run "
                  "length of that encoder's rejections?",
         method="Twenty seeds enciphered under the rig's own encipher_keyskip at supp 0.827 on a 120-rune plaintext, recording every skip run; "
                "each ciphertext then decoded with max_skip 3, 8, 16 and 24 and the plaintext compared against the input, with pmax recorded.",
         result="The budget is sufficient, and the reasoning that doubted it was wrong. A rejection continues only when the next draw also hits "
                "the previous rune, so the continuation probability is supp/29 = 0.029 rather than 0.83; the longest run observed is two draws "
                "and recovery is 20/20 at every budget tried, pmax 17.93 against the 5.0 bar. So max_skip 3 already represents the encoder, "
                "neither lane in flight is budget-limited, and no budget increase is worth doing.",
         verdict="negative", artifact="analysis/lane_784_skip_budget.json"),
]

CLAIMS = [
    dict(id="K-INST-340", section=SEC, lane="784", epistemic="established",
         text="The sweep's skip budget is not a limitation: the rejections of the encoder the deficit implies continue with probability "
              "supp/29 = 0.029, not 1 - supp, so runs longer than two draws are rare, the longest observed over twenty plants is two, and recovery "
              "of the enciphered plaintext is 20/20 at max_skip 3, 8, 16 and 24 alike. Both relations in flight can represent the construction "
              "that matches the corpus.",
         detail="Why established. The plant uses the project's own encipher_keyskip at the measured strength and records the runs rather than "
                "modelling them; the decode is run at four budgets with the plaintext compared to the input, so the claim rests on recovery rather "
                "than on a formula. What it settles: a candidate instrument defect, negatively - the transition model is not the obstacle, and the "
                "search's limits lie in the key space, the scoring register, or the object. It also corrects an error of reasoning worth recording: "
                "the first estimate took the continuation probability to be 1 - supp, which would have put both lanes below the true run length and "
                "motivated a decoder rebuild that would have bought nothing. What it does not settle: whether a larger budget changes anything at "
                "all - 16 and 24 were tried and behave identically to 3, which is the measurement, not an assumption. related: EXP-697, K-INST-328, "
                "K-INST-335, K-INST-338.",
         evidence=["analysis/lane_784_skip_budget.py", "analysis/lane_784_skip_budget.json"],
         exp="EXP-697-SKIP-BUDGET"),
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
    subprocess.run(["python3", "analysis/build_positive.py"], check=True)
    subprocess.run(["python3", "analysis/build_indexes.py"], check=True)
    subprocess.run(["python3", "analysis/repin.py"], check=True)
    subprocess.run(LED + ["check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
