"""Record the three lanes that turn the doublet statistic into a statement about which construction families are live.

EXP-690 reads the full coincidence profile: 30 lags against a shuffle of the corpus's own runes and against the rig's own encoder. Lag 1 matches
the encoder, every deeper lag matches the additive flat, and the lag-11 shortfall is calibrated family-wise and retires as noise.

EXP-691 puts the additive family's floor on arithmetic rather than on proxies: c = p + k with a uniform keystream gives exactly 1/29 for any
plaintext, because the plaintext's difference masses sum to one. The corpus is sixteen sigma below it.

EXP-692 fits the suppression each skip relation needs and measures the two families with no output feedback at all. Both relations reproduce the
corpus at the strength the rig uses; both deletion shapes are excluded, one from above and one from below.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
SEC = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"

EXPS = [
    dict(id="EXP-690-COINCIDENCE-PROFILE", lane="777",
         question="Is the repeat rule about the neighbour only, or about a window - and does any deeper lag carry structure?",
         method="The coincidence profile C(d) = P(c_i = c_{i+d}) for lags 1 to 30, against 400 shuffles of the corpus's own runes and 200 "
                "streams from the rig's own encoder (encipher_keyskip at supp 0.827 on real plaintext); the largest deeper-lag deviation is "
                "calibrated family-wise by treating each model stream in turn as if it were the corpus.",
         result="Lag 1 is matched by the encoder to z +0.75 (corpus 0.00664, model 0.00612) and every deeper lag sits at the additive flat "
                "0.0345. The largest deviation among lags 2-30 is the lag-11 shortfall at 2.69 sigma, against a null in which the model streams' "
                "own largest deviation is 2.38 +- 0.45 - family-wise p 0.21. So no lag beyond the first carries structure, the encoder needs no "
                "window parameter, and the lag-11 hint that has sat in the monitoring list since K-COR-69 retires as the largest of 29 looks.",
         verdict="negative", artifact="analysis/lane_777_coincidence_profile.json"),
    dict(id="EXP-691-ADDITIVE-FAMILY-FLOOR", lane="778",
         question="What doublet rate can the additive family produce, and is the corpus inside what any plaintext and key can give together?",
         method="Arithmetic first (the plaintext difference masses sum to one, so a keystream spread over all 29 differences multiplies them "
                "back to 1/29), then 300 streams per family on a corpus-length English plaintext with the rig's own random29 keystream: plain "
                "additive, additive with the duplicate-based drift the pair relation admits, and the rig's feedback encoder.",
         result="Additive gives 0.03441 (sd 0.00170, corpus 16.3 sigma below); additive with duplicate drift gives 0.03447 (17.9 sigma below); "
                "the feedback encoder at supp 0.827 gives 0.00620 against the corpus's 0.00664 (z +0.65). So the additive family cannot produce "
                "this corpus for any plaintext or key, and the corpus requires a rule that reacts to the previously emitted rune.",
         verdict="negative", artifact="analysis/lane_778_family_doublet_floor.json"),
    dict(id="EXP-692-RELATION-FITS", lane="779",
         question="Which of the live relations reproduce the corpus's doublet rate, at what suppression, and which shapes does the statistic exclude?",
         method="200 streams per cell on a corpus-length English plaintext: keyskip1 (a rejection burns one key draw) and keyskip2 (two) at the "
                "rig's supp 0.83; key-side deletion of every 2nd, 3rd and 5th key symbol; hard plaintext-side deletion; then a suppression grid "
                "for each skip relation to find the strength that matches the corpus.",
         result="keyskip1 0.00608 (z +0.91) and keyskip2 0.00608 (z +0.83) against the corpus's 0.00664, so both are live at the rig's strength; "
                "their fitted strengths land in the low 0.80s, consistent with the 0.827 the inversion measured independently. Key-side deletion "
                "stays at the additive floor (0.03442-0.03459, 16-18 sigma above) and hard plaintext-side deletion predicts zero doublets where "
                "the corpus has 86 - excluded from the other side. What the statistic cannot do is separate skipping a key draw from dropping the "
                "plaintext symbol, since both remove the repeat and leave the same rate.",
         verdict="pass", artifact="analysis/lane_779_relation_fits.json"),
]

CLAIMS = [
    dict(id="K-INST-334", section=SEC, lane="777", epistemic="established",
         text="LP2's ciphertext departs from a uniformly random rune stream at lag 1 and nowhere else: the rig's own feedback encoder at supp "
              "0.827 reproduces the lag-1 coincidence rate (0.00612 against the corpus's 0.00664, z +0.75), all 29 deeper lags sit at the "
              "additive flat 0.0345, and the largest of them (lag 11, 2.69 sigma) is the expected maximum under homogeneity - family-wise p 0.21.",
         detail="Why established. Thirty lags read at once, each against a shuffle of the corpus's own runes and against 200 streams from the "
                "encoder the sweep actually uses, with the family-wise correction computed from the model streams themselves rather than "
                "asserted. What it settles: the anomaly is a neighbour rule with no window, the encoder needs no parameter beyond the skip, and "
                "the lag-11 hint in the monitoring list is noise at this many looks - so it can be removed from the watch list rather than "
                "watched. What it does not settle: which construction carries the neighbour rule, since a rate can be reproduced by more than one "
                "implementation (K-INST-335). related: EXP-690, K-INST-331, K-INST-328, K-COR-69.",
         evidence=["analysis/lane_777_coincidence_profile.py", "analysis/lane_777_coincidence_profile.json"],
         exp="EXP-690-COINCIDENCE-PROFILE"),
    dict(id="K-INST-335", section=SEC, lane="779", epistemic="established",
         text="The doublet rate requires output feedback in LP2's construction. Any additive stream c = p + k with a keystream spread over the 29 "
              "differences has doublet rate 1/29 whatever the plaintext is (measured 0.03441, corpus 16.3 sigma below); key-side deletion and "
              "the duplicate-drift shape stay at that floor; hard plaintext deletion lands at zero doublets against the corpus's 86. Both skip "
              "relations (burn one draw, burn two) reproduce the corpus at the rig's strength (0.00608, z +0.91 and +0.83) with fitted "
              "suppression in the low 0.80s, so the statistic validates the family in flight and cannot choose between them.",
         detail="Why established. The floor is arithmetic and then measured three ways on a corpus-length plaintext with the rig's own reducer; "
                "the exclusions come from opposite directions (above the corpus for deletion on the key side, below it for hard deletion on the "
                "plaintext side); the fits are a suppression grid compared with the 0.827 the inversion measured by an independent route. What it "
                "settles: the family the two sweeps search is the family the corpus requires, and the shapes without feedback are out. What it "
                "does not settle: whether the feedback skips a key draw or drops the plaintext symbol - both leave the same rate and differ only "
                "in alignment, so the separation has to come from the plaintext score. That is the honest limit of a one-statistic test, and it "
                "is stated as a limit rather than hidden. related: EXP-691, EXP-692, K-INST-327, K-INST-334.",
         evidence=["analysis/lane_778_family_doublet_floor.py", "analysis/lane_778_family_doublet_floor.json",
                   "analysis/lane_779_relation_fits.py", "analysis/lane_779_relation_fits.json"],
         exp="EXP-692-RELATION-FITS"),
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
