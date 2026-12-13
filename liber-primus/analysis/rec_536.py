"""File the additive floor: the statistic that excludes every keystream at once, and what it does not settle."""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP = dict(
    id="EXP-562-ADDITIVE-FLOOR", lane="557/558/559/560",
    question="Every sweep in this map assumes c = p + k. That assumption has a statistic attached to it that no sweep can "
             "bypass: a doublet in the ciphertext happens exactly when the plaintext's adjacent difference cancels the "
             "keystream's, so the rate is a weighted average of the plaintext's difference distribution and cannot fall "
             "below that distribution's smallest value. What is the smallest value, and does the body sit below it?",
    method="The identity rate = sum_v q(v) r(-v) with sum_v r = 1 is exact and needs no keystream model. q was estimated "
           "from 87 texts already used as running keys in this map, 21.4 M runes, so the smallest bin is pinned rather "
           "than guessed: 1.494 %, bootstrap CI 1.489-1.499. Because a short text has empty bins and a short text's floor "
           "is therefore 0, the floor was also computed on 400 windows of exactly the body's 11 744 pairs. The body was "
           "recounted from dataset/liber_primus.json rather than from the constant in lane 545, and the two solved pages "
           "were counted by the same function on both their plaintext and their ciphertext. The repair model's own "
           "prediction was computed and then discarded as circular once it was clear that retention was itself derived "
           "from the body.",
    result="Body verified independently: 82 doubles in 11 744 pairs over 51 blocks, 0.698 %. Pooled floor 1.494 %, so the "
           "smallest count any additive cipher can show is 175 doubles - the body has 82. Window floor over 400 resamples: "
           "median 1.439 %, 2.5th percentile 1.081 %, minimum 0.937 %, and no window reaches the body's rate (0 of 400). "
           "The two pages previously used as unfiltered controls cannot test this bound: their ciphertexts show 3/216 and "
           "0/136, but their plaintexts carry only 216 and 136 pairs, so their own floors are 0.0052 and 0.0032 and their "
           "low counts are what a short additive page does. Their plaintext doublet rates, 4.45 % and 1.93 %, confirm the "
           "text pool is ordinary English. Correction recorded: an earlier version of this lane scored the controls on "
           "their plaintext while calling them ciphertext controls.",
    verdict="pass", artifact="analysis/lane_560_floor_scale.json")

CLAIM = dict(
    id="K-INST-220", section="4. Mechanism recovery", lane="557/558/559/560", epistemic="established",
    text="At the body's scale no additive cipher can produce its doublet deficit. The ciphertext doublet rate of c = p + k "
         "is sum_v q(v) r(-v) with sum_v r = 1, a weighted average of the plaintext's adjacent-difference distribution, so "
         "it cannot fall below that distribution's smallest bin. Over 21.4 M runes of the prose this map already uses as "
         "keys that bin is 1.494 % (bootstrap CI 1.489-1.499); over 400 windows of exactly the body's 11 744 pairs the "
         "smallest floor observed is 0.937 % and the 2.5th percentile 1.081 %. The body, recounted from the corpus, shows "
         "0.698 % - 82 doubles where the floor requires at least 175. No keystream of any kind, periodic or not, closes "
         "that gap.",
    detail="This supersedes the reading of K-INST-202 in one direction. K-INST-202 concluded the deficit was not a filter "
           "fingerprint because two unfiltered pages sat low; those pages have 216 and 136 pairs, and at that size the "
           "plaintext's own difference distribution has empty bins, so their floor is 0.0052 and 0.0032 and they are "
           "consistent with additivity rather than evidence against a mechanism. The bound only bites where every bin is "
           "populated, which happens between 1 000 and 10 000 pairs - hence the window experiment. What the result does "
           "NOT settle: it assumes the body's plaintext is English prose at the difference level, so a structured, "
           "numeric or already-encoded plaintext would escape it; and it cannot distinguish a data-dependent step in the "
           "cipher from the transcription having collapsed duplicated runes, since both remove ciphertext doublets. The "
           "consequence for the search itself is the useful part: the additive space, which is what the 500-odd lanes "
           "swept, is closed by arithmetic rather than by budget, and any further additive sweep is wasted regardless of "
           "the family.",
    evidence=["analysis/lane_560_floor_scale.json", "analysis/lane_560_floor_scale.py", "analysis/lane_558_floor.json",
              "analysis/lane_559_body_count.json"],
    exp="EXP-562-ADDITIVE-FLOOR")

CLAIM2 = dict(
    id="K-INST-221", section="4. Mechanism recovery", lane="559/560", epistemic="bounded",
    text="The corpus doublet rate is one equation in two unknowns and does not identify the keystream class: observed rate "
         "= raw rate x retention. K-STAT-23's retention 0.196 is that product factorised on the assumption that the raw "
         "rate is the uniform 1/29, so it is a derived quantity and cannot be used to confirm the assumption it was "
         "derived from. Stated as a constraint instead: a keystream of the kind the two solved pages use, whose raw rate is "
         "0.852 %, would require a retention of 0.82, and a full-support keystream a retention of 0.202.",
    detail="Filed because the tempting version of this calculation - 'the repair model predicts 79 doubles and the body has "
           "82, so the model is confirmed' - is circular, and the map should carry the non-circular form. What is not "
           "circular is the floor of K-INST-220, which involves no retention at all, and the plaintext check: the solved "
           "pages' plaintexts show 4.45 % and 1.93 % doublets against 3.45 % expected, so the text pool used for q is "
           "ordinary English and the floor is not an artifact of a strange pool.",
    evidence=["analysis/lane_560_floor_scale.json", "analysis/lane_559_body_count.json"],
    exp="EXP-562-ADDITIVE-FLOOR")


def main():
    subprocess.run(LED + ["experiment", "--id", EXP["id"], "--question", EXP["question"], "--method", EXP["method"],
                          "--result", EXP["result"], "--verdict", EXP["verdict"], "--artifact", EXP["artifact"],
                          "--lane", EXP["lane"]], check=True)
    for c in (CLAIM, CLAIM2):
        cmd = LED + ["claim", "--id", c["id"], "--section", c["section"], "--lane", c["lane"],
                     "--epistemic", c["epistemic"], "--text", c["text"], "--detail", c["detail"],
                     "--experiment", c["exp"]]
        for ev in c["evidence"]:
            cmd += ["--evidence", ev]
        subprocess.run(cmd, check=True)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(["python3", "analysis/hypothesis_register.py"], check=True)
    subprocess.run(LED + ["check"], check=True)


if __name__ == "__main__":
    main()
