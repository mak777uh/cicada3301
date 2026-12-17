"""record lane 962: the lag-3 floor that makes the lag-3 row comparable."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_962_lag3_floor.py", "analysis/lane_962_lag3_floor.json"]

L.record_experiment(
    "EXP-889-LAG3-FLOOR",
    "Lane 960 printed -2.536 nats/rune for the corpus at lag 3 and lane 961 had no lag-3 floor to compare it with. Does the lag-3 number mean anything, or is a decoder with more freedom simply scoring fluent output higher?",
    "The same exact decoder, the same letter model and the same rate, at lag 3 (27 000 states, 636-469 s per full page): one plant from the book's own prose encoded and decoded back, two floors that are not in the class - uniform random runes and real English treated as ciphertext, both at the corpus's full length - and the corpus itself",
    "The floor moves up with the lag, exactly as it should, and not enough to matter: the class reference reads -2.056 at 0.9975 rune agreement, the uniform-random floor -2.553 and the English-as-ciphertext floor -2.546, and the corpus -2.536. So at lag 3 the corpus sits 0.01-0.02 nats above the two floors and 0.48 below the class reference - the same verdict as lags 1 and 2, now with a paired number rather than an unpaired one.",
    "pass", A, lane="962")

L.record_claim(
    "K-STAT-101",
    "At lag 3 the repair-autokey decoder's floors are -2.553 (uniform random) and -2.546 (English as ciphertext) against a class reference of -2.056 at 0.9975 agreement, and the corpus reads -2.536 - 0.01 to 0.02 nats above the floors and 0.48 below the class - so the lag-3 number lane 960 printed was at the floor, not between the floor and the class",
    detail="**Why the record.** A decoded score with no floor is not a measurement, and lag 3 has more freedom than lag 1: the decoder may declare any position repaired, so a wider state space buys a higher score on any input. The floor therefore had to be re-measured at lag 3 rather than borrowed from lags 1-2. **The numbers.** Uniform random runes of the corpus's length decode to -2.553 in 310 s, real English treated as ciphertext to -2.546 in 285 s, a planted page of the class to -2.056 at 0.9975 agreement, and the corpus to -2.536 in 469 s. The corpus is 0.48 nats from membership and 0.02 from noise. **What it does not claim.** That lag 3 is as tightly excluded as lags 1-2: the margin between floor and reference is 0.49 nats, and the corpus sits 0.01-0.02 above the floor, so the honest reading is 'indistinguishable from data that is not in the class', not 'a comfortable gap'. Sign -1 at lag 3 is measured by lane 964.",
    epistemic="established", evidence=A, experiment="EXP-889-LAG3-FLOOR",
    section="3. What the ciphertext can and cannot show", lane="962")
print("recorded 1 experiment and 1 claim")
