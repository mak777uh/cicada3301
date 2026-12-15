"""Record the beam-width dial: work against candidate retention, measured on the same 1.4 million seeds.

The question is the one the whole schedule turns on. The decode is 90.7% of a seed, so the only lever with the right magnitude is to make the
decode itself cheaper, and the cheapest possible change is to narrow the beam. The question is what narrowing costs.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-702-BEAM-WIDTH", lane="786",
         question="How much work does a narrower beam save, and how many candidates does it lose doing so?",
         method="The same source built at BEAMW 8, 16, 32 and 64 (one define, overridable), each run over the identical band "
                "[100 000 000, 101 400 001) - 1.4 million seeds - at six threads, writing its candidate JSONL. Rates, best pmax, best word and "
                "the candidate lists compared byte for byte.",
         result="A real dial with a real cost. Width 64: 135 candidates at 74 995 seeds/s. Width 32: 133 candidates at 99 178/s (1.32x, two "
                "candidates lost). Width 16: 131 candidates at 135 896/s (1.81x, four lost). The best pmax and its seed are identical at all "
                "three widths, 6.047203 at word 100 237 204, so the narrowing costs marginal candidates near the 5.0 bar and not the top of the "
                "distribution. Width 8 was rejected earlier: it moves reference pmax by 1.26.",
         verdict="negative", artifact="analysis/round27/P1-engine/grind27.c"),
]

CLAIMS = [
    dict(id="K-INST-345", section=SEC, lane="786", epistemic="bounded",
         text="Beam width in the stage-A screen is a work-versus-retention dial, measured on one 1.4-million-seed band at six threads: width 64 "
              "gives 135 candidates at 74 995 seeds/s, width 32 gives 133 at 99 178/s (1.32x), width 16 gives 131 at 135 896/s (1.81x). The best "
              "pmax and its seed are identical at every width tested, so what narrowing costs is marginal candidates near the 5.0 bar rather "
              "than the top of the distribution.",
         detail="Why bounded, not established. The trade is measured on one band and one relation; a candidate that is lost at width 32 could be "
                "the planted kind, so the dial may be turned for a screening pass only after a retention-power test at that width - the same "
                "standard EXP-697 and the panel exam were held to. Note also what it does not buy: 1.81x, not 12x. The schedule to thirty "
                "minutes needs an order of magnitude, and no width change supplies it. What it settles: width 64 is not required for the head of "
                "the distribution, so a GPU port may run a narrow beam per thread without abandoning the strong candidates. related: OPT-02, "
                "OPT-07, K-INST-343, EXP-702.",
         evidence=["analysis/round27/P1-engine/grind27.c", "analysis/opt-cookbook.json"],
         exp="EXP-702-BEAM-WIDTH"),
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


if __name__ == "__main__":
    main()
