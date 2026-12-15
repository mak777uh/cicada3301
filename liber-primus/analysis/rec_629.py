"""Record the null and the bar: what noise actually does at the claim threshold, and the instrument defect found by asking.

The plan carried a claim bar as a constant. The question "is our null informative" is the question "where does noise reach", and the lane has
scored 2.09e9 seeds, so the answer is measurable rather than arguable. Deriving it turned up a second thing: the pmax histogram, which is what
anyone would reach for to answer this, covered 5.7% of the lane and said nothing about it.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-705-PMAX-NULL", lane="787",
         question="Where does noise actually reach in pmax, and what bar makes a full-space null mean something?",
         method="The lane's candidate log holds every seed at or above 5.0 - 180 210 of them over the scored coverage - so the tail is measured, "
                "not assumed. Fitted by peaks-over-threshold: the highest threshold still carrying at least a hundred exceedances, with the "
                "excesses above it fitted by maximum likelihood to an exponential tail, then checked at three thresholds the fit never used.",
         result="POT at pmax 6.10 on 148 exceedances, scale 0.2182. The fit predicts 30.9 crossers over the full space at 6.60 against 17 "
                "observed in this lane (rate ratio 1.14), 3.1 at 7.10 against 3 observed (1.98), 0.32 at 7.60 against 0 observed. From it: the "
                "bar at which noise yields one crosser over the whole 2^32 is 7.349, and 8.002 for one crosser in twenty full sweeps. The "
                "plan's pinned bar 7.634193 expects 0.27 noise crossers over a full space, so the observed 7.670723 crossing it once is "
                "unremarkable - P(at least one) is about 24%.",
         verdict="pass", artifact="analysis/lane_787_pmax_null.json"),

    dict(id="EXP-706-HIST-COVERAGE", lane="787",
         question="Does the pmax histogram describe the lane it is filed under?",
         method="Summed the bins of run/hist_S2.u64 and compared the total with the lane's own coverage in STATUS.json, then read the loader to "
                "find out why. Then fixed the loader to keep what rows exist, warn on a shortfall, and report hist_seeds in the aggregate; "
                "rebuilt, re-verified the self-test, and restarted the lane with the stale histogram moved aside.",
         result="It did not. The histogram summed to 113 666 005 seeds against a coverage of 1 990 174 428 - 5.7% of the lane - and a second "
                "independent disagreement pointed the same way: 10 583 bins above 5.0 against 180 003 candidate records, a factor of 17. Cause: "
                "the loader read a fixed number of worker rows and zeroed the whole array on any short read, so a histogram written under a "
                "different worker count was silently discarded and the lane accumulated again from zero. Fixed: rows that exist are kept, the "
                "shortfall is named on stderr, hist_seeds is written into the aggregate, and the lane now reports 7 097 812 at a coverage of "
                "0.4871 - the discrepancy is visible instead of invisible.",
         verdict="negative", artifact="analysis/round27/P1-engine/grind27.c"),
]

CLAIMS = [
    dict(id="K-INST-348", section=SEC, lane="787", epistemic="bounded",
         text="The measured pmax null over 2.09e9 scored seeds puts one noise crosser over the whole 2^32 at 7.349, and one crosser in twenty "
              "full sweeps at 8.002 (peaks-over-threshold at 6.10, 148 exceedances, exponential scale 0.2182, checked at three thresholds it was "
              "not fitted on). The plan's pinned bar 7.634193 expects 0.27 noise crossers over a full space, so a single crossing - which is "
              "what the lane produced at 7.670723 - is what noise does about a quarter of the time.",
         detail="Why bounded, not established. The fit is a model and its own residuals say so: it under-predicts at one checked threshold "
                "(ratio 1.14), over-predicts at another by a factor of two on three events, and is untested beyond 7.6 because nothing there has "
                "been seen yet. With 148 exceedances the scale carries roughly 8% of sampling error, which moves the 8.002 bar by about 0.02. "
                "What it settles: the null from a full-space sweep is informative at the pinned bar - 0.27 expected false alarms is a defensible "
                "price - and the December question about the 7.67 hit was statistically ordinary rather than a sign of a broken instrument. What "
                "it does not settle: what a real hit reads. That is not in doubt: the planted control reads 17.93 against this bar, a separation "
                "no tail model is needed for.",
         evidence=["analysis/lane_787_pmax_null.py", "analysis/lane_787_pmax_null.json"],
         exp="EXP-705-PMAX-NULL"),

    dict(id="K-INST-349", section=SEC, lane="787", epistemic="established",
         text="The lane's pmax histogram described 5.7% of the coverage and nothing reported it: hist_S2.u64 summed to 113 666 005 seeds against "
              "1 990 174 428, and its count above 5.0 disagreed with the candidate log by a factor of 17. The loader read a fixed number of "
              "worker rows and zeroed the array on any short read, so a histogram written under a different worker count was discarded silently. "
              "It now keeps the rows that exist, names the shortfall on stderr, and writes hist_seeds into the aggregate.",
         detail="Why established. Both disagreements were measured on the committed files - the bin sum against the coverage, and the bin count "
                "above 5.0 against the candidate log - and the cause was read in the loader rather than inferred from the numbers. The fix was "
                "then built, re-verified (V1 64/64, V2, V3) and put to work: the lane resumes reporting hist_seeds 7 097 812 at coverage 0.4871, "
                "so the difference is now visible while it exists. The 113.7 million seeds lost are not recoverable and no claim rests on them; "
                "the bar was derived from the candidate log, which was never reset. What it settles: the class of defect - an instrument "
                "reporting health while losing state - has a concrete instance in the histogram, as it had in the hit counter. What it does not "
                "settle: whether the histogram is used anywhere else that inherited the same silence; a grep for hist_ across analysis/ is the "
                "next reader's first move.",
         evidence=["analysis/round27/P1-engine/grind27.c", "analysis/lane_787_pmax_null.json"],
         exp="EXP-706-HIST-COVERAGE"),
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
    subprocess.run(["python3", "analysis/detach_live_evidence.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
