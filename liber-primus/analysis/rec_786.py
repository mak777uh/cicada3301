"""record lane 966: lag 3 at the second sign, where the corpus and noise are 0.002 nats apart."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_966_sign_minus_lag3.py", "analysis/lane_966_sign_minus_lag3.json"]

L.record_experiment(
    "EXP-891-SIGN-MINUS-LAG3",
    "K-STAT-100 closed lags 1-2 at both signs and K-STAT-101 gave lag 3 at sign +1. Does the lag-3 exclusion survive the other sign, or is it another half-measured family?",
    "The lean version of the same cell: the exact decoder at lag 3 (27 000 states), sign -1, with one plant of 1 200 runes from the book's own prose as the class reference and one floor at the same sign - uniform random runes of the corpus's full length - then the corpus. Lane 964 attempted all five decodes per sign and was stopped under load after 90 minutes; this lane is the same measurement with the parts lane 962 already supplies removed",
    "The second sign reads exactly like the first: the plant comes back at 0.9983 rune agreement to -2.066 in 30 s, the uniform-random floor lands at -2.536 in 260 s, and the corpus lands at -2.534 in 274 s. So the corpus is +0.002 nats from the floor and -0.468 from membership - two thousandths of a nat from data that carries no plaintext at all. That is the tightest of the six cells measured for this class (lags 1, 2, 3 at both signs) and it makes the whole family closed rather than half closed.",
    "pass", A, lane="966")

L.record_claim(
    "K-STAT-103",
    "At lag 3 the second sign behaves like the first and tighter: a plant of the class decodes back to -2.066 at 0.9983 rune agreement, uniform random runes decode to -2.536, and the corpus decodes to -2.534 - 0.002 nats from the floor and 0.468 below membership - so autokey-with-repair is now excluded at lags 1, 2 and 3 at both signs, from measurement at every cell rather than by symmetry",
    detail="**Why it was owed.** `K-STAT-100` covered lags 1-2 at both signs and `K-STAT-101` covered lag 3 at one, so the family was closed with a symmetry argument at one cell. Symmetry is exactly what this project does not accept in place of a measurement: the two signs differ in how the chain alternates, and a decoder is not obliged to treat them alike. **The numbers.** Sign -1, lag 3: reference -2.066 (0.9983), floor -2.536, target -2.534. Sign +1 for comparison: reference -2.056 (0.9975), floors -2.553 and -2.546, target -2.536. Every cell of the family now has its own plant and its own floor, and in every cell the corpus sits within 0.03 nats of a floor and 0.47-0.60 below the class. **What this completes and what it does not.** It completes the exclusion table entry for plaintext-autokey with a length-preserving repair at lags 1-3 and both signs. It does not touch the residual named in section 5: a rule that reads the plaintext at unbounded distance, which is not this class and needs a different instrument.",
    epistemic="established", evidence=A, experiment="EXP-891-SIGN-MINUS-LAG3",
    section="3. What the ciphertext can and cannot show", lane="966")
print("recorded 1 experiment and 1 claim")
