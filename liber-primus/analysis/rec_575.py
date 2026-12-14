"""File the measured negative on C20 tiers 2 and 3, together with the calibration that makes it measured.

Two experiments: lane_694 builds plants from tier 1's own read plaintext and re-enciphers them under the strict filter, which
fixes what a genuine solution scores and proves the search finds one; lane_695 pushes the same calibrated search over
periods 12, 16 and 24 on both tiers.  One claim states what the negatives cover and what they do not.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

EXP1 = dict(
    id="EXP-612-C20-SEARCH-CALIBRATION", lane="694",
    question="Tier 2 and tier 3 do not fall to the search that recovered tier 1. Is that a property of the tiers, or of the "
             "search? A negative means nothing until the same instrument is shown to reach a true key when one exists.",
    method="Tier 1 is read, so its 1 881 plaintext runes can be re-enciphered under the strict doublet filter with a fresh "
           "period-8 key, giving a plant whose answer is known. The search under test is coordinate descent on the key with a "
           "beam decoding the ciphertext through the filter (state: key phase and the last three plaintext runes), scored by the "
           "mean rune-quadgram log probability of the decoded text. Two plants were run, and three reference numbers were "
           "measured first: the score of the real tier-1 plaintext, the score of the raw tier-2 ciphertext, and the score of "
           "each plant ciphertext.",
    result="The scale is fixed. Real English under this table scores -10.876 (tier 1's read plaintext); raw ciphertext scores "
           "-14.953 (tier 2) and -14.884 (tier 3), which is the null a wrong key has to beat. On the two plants the true key "
           "scores -10.881 and -10.876 through the beam, the climb reaches -11.001 and -10.935, and the decoded plaintext "
           "agrees with the plant's truth on 97.4 % and 98.7 % of runes. The climb recovers the key up to a rotation of the "
           "cycle, which is expected since a rotation is the same cipher with a shifted start. So the instrument does find a "
           "periodic key when the construction class is right.",
    verdict="pass", artifact="analysis/lane_694_calibrate.py")

EXP2 = dict(
    id="EXP-613-C20-TIER23-PERIODIC-KEYSKIP", lane="695,696",
    question="Are tiers 2 and 3 periodic-key additive ciphers through the LP2 strict doublet filter - the construction "
             "family the maker names for tier 2 (C17's KEYSKIP) - at periods beyond the eight that tier 1 used?",
    method="The calibrated search of EXP-612 was run on both tiers at periods 12, 16 and 24, with a plant built from tier 1's "
           "plaintext at each period so every cell reports the score its own search reached on a known solution. Keys are "
           "uniform on 0..28, restarts two, coordinate passes two, beam width eight, and every decode is hashed block by block "
           "against the tier's thirty committed slots. A second, later run added the drift decoder: the same beam but allowing "
           "0..2 hidden key advances before each printed rune, which is what V-DELETE (deleted runes take their plaintext and "
           "key symbol with them) and V-SILENT (silent cipher symbols above 28 are never printed) require.",
    result="Both tiers stay in noise at every period, and the gap to a known solution is measured rather than assumed. The "
           "plant climb reaches -11.626 at period 12, -12.795 at 16 and -13.297 at 24, with plaintext agreement falling 0.786 "
           "to 0.615 to 0.503 as the key space grows; tier 2 scores -14.587, -14.526 and -14.448, tier 3 -14.563, -14.538 and "
           "-14.467. Gaps to the plant: 2.96, 1.73 and 1.15 nats. No block matched in any cell. The drift decoder, calibrated "
           "on its own plants at -11.249 (V-DELETE) and -9.508 (V-SILENT), reaches -11.70 / -11.67 on tier 2 under V-DELETE "
           "and -10.04 under V-SILENT - scores that sit above the plant values there because a drift decoder is free to "
           "absorb the filter's skips into phase drift and so reads English-like structure into noise; no block matched, and "
           "the block hash is what decides.",
    verdict="negative", artifact="analysis/lane_695_span.json")

CLAIM = dict(
    id="K-INST-274", section="2. C20, the sealed benchmark", lane="694-697", epistemic="bounded",
    text="C20 tiers 2 and 3 are not periodic-key additive ciphers through the LP2 strict doublet filter at periods 8, 12, 16 "
         "and 24. The instrument used is calibrated on plants built from tier 1's read plaintext: it reaches a known key to "
         "97-99 % of plaintext agreement and -11.0 nats where noise sits at -14.9, so the observed -14.45 to -14.59 on the "
         "tiers is a miss by 1.15 to 2.96 nats rather than a weak search. No 100-rune block matched in any cell.",
    detail="Power envelope, stated as the condition the negative dies under. The gap that decides the claim is the plant gap, "
           "and it shrinks with the period: 2.96 nats at period 12, 1.73 at 16, 1.15 at 24, because coordinate descent finds a "
           "longer key less reliably. So this is a statement about periods whose plants the search can still solve, and a "
           "period-32 or longer periodic key of this family is not excluded at this power - nor is any construction that moves "
           "the key without printing (V-DELETE, V-SILENT, V-TWOLAYER), whose decoders are only partly explored here: see the "
           "drift decoder cells, where the language score is not trustworthy because phase drift can absorb the filter's skips, "
           "and only block hashes count. It also does not touch keys derived from a source rather than drawn uniformly, which "
           "is what the maker says tier 2 withholds ('where the key comes from'). Reopens if: a periodic key of period <= 24 "
           "in this family is shown to read a block; or a decoder with a drift state reaches plant-level agreement on either "
           "tier.",
    evidence=["analysis/lane_694_calibrate.py", "analysis/lane_695_span.py", "analysis/lane_695_span.json",
              "analysis/lane_696_drift.py", "analysis/lane_697_drift_cell.py"],
    exp="EXP-613-C20-TIER23-PERIODIC-KEYSKIP")


def main():
    for e in (EXP1, EXP2):
        subprocess.run(LED + ["experiment", "--id", e["id"], "--question", e["question"], "--method", e["method"],
                              "--result", e["result"], "--verdict", e["verdict"], "--artifact", e["artifact"],
                              "--lane", e["lane"]], check=True)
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
