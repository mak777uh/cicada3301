"""The deficit cannot come from key structure: no periodic additive key reaches 0.664 %, and the floor is measured.

The hypothesis came from the best external fact this project acquired today. C20 tier 1 carries no doublet filter in either direction - of
its 51 double advances none satisfies the strict condition, and at the 16 positions where one step would have printed a doublet, all 16
printed it - so on that tier doublets are simply whatever the arithmetic gives. If LP2 is the same maker, then LP2's 86 doublets in
12 955 adjacencies (0.664 % against 3.45 % for a flat stream) might likewise need no filter, with the suppression coming from the key's own
adjacent differences.

The arithmetic is exact. With c_i = (p_i + k_{i mod L}) mod 29, neighbours are equal iff p_i - p_{i+1} ≡ k_{i+1} - k_i, so the doublet rate
of a periodic key is the average, over its L differences, of the plaintext mass sitting on each. Two proxies, and a formula checked against
simulation before it was allowed to conclude anything: on the tier-1 reading (1 881 runes) the predicted rate matched the measured one to
5 % on average, on a 20 000-rune KJV transliteration to 3 %. Getting the sign of the difference backwards produced a 13 % systematic bias,
which is how the sign error was found rather than argued about.

The answer is a floor, and the floor is above the observation. The best any period-8 key can do is 2.03 % (tier-1 proxy) or 2.06 % (KJV);
period 6, 11 and 13 are no better, and a long key repeating the rarest difference reaches 1.06 % / 1.51 %. The corpus is at 0.664 %, so it
sits 2.8 times below the best a periodic additive key can achieve on ordinary prose. The tier-1 convention therefore does not transfer:
LP2's deficit cannot be key structure. Something must suppress, or LP2's plaintext must have a difference spectrum five times flatter than
any of these proxies - and a flat spectrum is itself a property worth explaining rather than assuming.

The correction is recorded as such, including the part that is uncomfortable: this lane was run to *support* a hypothesis raised upstream in
the tier-1 thread, and it refuted it instead. What survives is the negative, which is worth more than the hypothesis was: the search for the
deficit's cause no longer has to consider key structure as a competing explanation, and the soft-suppression branch has one fewer rival.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(
        id="EXP-680-KEY-DELTA-FLOOR", lane="770",
        question="Can the corpus's 0.664 % doublet rate be produced by a periodic additive key's own adjacent differences, with no "
                 "suppression rule anywhere - as C20 tier 1 would suggest, since that tier carries no doublet filter?",
        method="With c_i = (p_i + k_{i mod L}) mod 29, a doublet requires p_i - p_{i+1} == k_{i+1} - k_i, so the doublet rate of a key is the "
               "average plaintext mass on its own L differences. The plaintext delta distribution was measured on two proxies - the tier-1 "
               "reading (1 881 runes of the maker's English) and a 20 000-rune KJV transliteration - and the formula was validated against "
               "direct simulation on sixteen random keys before being used to conclude anything. Floors were then computed as the smallest "
               "average achievable by any L-difference key, for L = 6, 8, 11, 13, and for a long key that repeats the rarest difference.",
        result="No periodic additive key can produce the corpus's rate. The formula validated to 5 % (tier-1) and 3 % (KJV) mean relative "
               "error. Floors: L=6 1.83 %, L=8 2.03 %, L=11 2.28 %, L=13 2.43 % (tier-1 proxy), and 1.06 % for a long key repeating the "
               "rarest difference - so the best achievable is 2.8 times above the corpus's 0.664 %. The C20 tier-1 convention (no filter, "
               "doublets as they come) therefore does not transfer to LP2: something suppresses, or LP2's plaintext has a difference "
               "spectrum five times flatter than ordinary prose. Recorded honestly as the refutation of a hypothesis this fork raised "
               "upstream one day earlier, and the sign error found on the way (a 13 % bias) is in the file as the reason the check exists.",
        verdict="negative", artifact="analysis/lane_767_key_delta_doublets.json"),
]

CLAIMS = [
    dict(
        id="K-INST-327", section=SEC, lane="770", epistemic="established",
        text="LP2's doublet deficit cannot be produced by key structure alone: a periodic additive key's doublet rate is the average "
             "plaintext mass on its own adjacent differences, and no choice of those differences reaches below 1.83 % (period 6) or 2.03 % "
             "(period 8) on either of two plaintext proxies, with 1.06 % the floor for a long key - against the corpus's 0.664 %. The "
             "deficit therefore requires a suppression mechanism, or a plaintext whose difference spectrum is five times flatter than "
             "ordinary English.",
        detail="Why established. The rate law is exact arithmetic, the formula was validated against simulation on sixteen keys before it was "
               "used, and the floor is a minimum over all keys of the period rather than a property of the ones tried. What it settles: the "
               "C20 tier-1 reading, where doublets are whatever the arithmetic gives, does not transfer to LP2, so the search for the "
               "deficit's cause has one fewer competing explanation and the suppression branch one fewer rival. What it does not settle: the"
               " floor is estimated from proxies, and a plaintext with a flat difference spectrum would move it; that possibility is named "
               "rather than dismissed. related: EXP-680, K-INST-280 (tier 1 has no filter), K-INST-305 (doublet ordering), K-INST-325.",
        evidence=["analysis/lane_767_key_delta_doublets.py", "analysis/lane_767_key_delta_doublets.json"],
        exp="EXP-680-KEY-DELTA-FLOOR"),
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
    subprocess.run(["python3", "analysis/map_ledger.py", "check"], check=True)
    subprocess.run(["python3", "analysis/check_evidence_paths.py"], check=True)


if __name__ == "__main__":
    main()
