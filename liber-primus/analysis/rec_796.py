"""record lane 975: two-term plaintext recurrences are excluded, with measured power."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_975_two_term.py", "analysis/lane_975_two_term.json"]

L.record_experiment(
    "EXP-900-TWO-TERM",
    "The exact decoder settled one-term plaintext recurrences and the ledger has never touched two-term ones, although the natural way to hand-write a self-keyed cipher is Fibonacci-style. Do k = p_{i-1}+p_{i-2}, p_{i-1}-p_{i-2}, p_{i-1}*p_{i-2} or 2p_{i-1}+p_{i-2} cipher this corpus?",
    "The same exact MAP decoder as K-STAT-98, with the chain reading a rule table over the two most recent plaintext runes - the state space is the same 900 cells - the same repair channel at the corpus's own rate, both signs, and for each of the eight cells a plant of 1 200 runes from the book's own prose, two floors that are not in the class and the corpus itself",
    "All eight cells land on their floors. Plants are recovered at 0.9908-1.0000 rune agreement to -2.057..-2.067 nats/rune, the floors are -2.533..-2.623 and the corpus reads -2.574..-2.605: 0.514-0.544 nats below membership and within 0.04 of a floor in every single cell. The closest cell is the difference rule at sign +1, still half a nat short.",
    "negative", A, lane="975")

L.record_claim(
    "K-STAT-104",
    "Two-term plaintext recurrences are excluded: for k = p_{i-1}+p_{i-2}, p_{i-1}-p_{i-2}, p_{i-1}*p_{i-2} and 2p_{i-1}+p_{i-2}, each at both signs and each composed with the repair channel, the exact decoder recovers its own plants at 0.9908-1.0000 agreement to -2.057..-2.067 nats/rune while the corpus reads -2.574..-2.605 and the floors -2.533..-2.623 - so the corpus sits 0.51-0.54 nats below membership and within 0.04 of noise in all eight cells",
    detail="**Why this was a real gap.** `K-STAT-98` made the point general - a local key rule is exactly decodable, because the state is the last few plaintext runes - and then only one-term rules were tested. A two-term rule is just as local and just as cheap (900 cells, seconds per pass), so leaving it untested was a hole in the exclusion table rather than a hard problem, and the section-5 residual spoke only of rules reading the plaintext at *unbounded* distance, which this is not. **The numbers.** Eight cells, each with its own matched plant: references -2.057, -2.061, -2.059, -2.061, -2.061, -2.059, -2.061, -2.067; floors -2.533..-2.623; corpus -2.593, -2.596, -2.574, -2.605, -2.578, -2.581, -2.604, -2.592. Gap to membership 0.514-0.544 in every cell; gap to the floor -0.036 to +0.010. **What is not claimed.** That every two-input rule is excluded: these are four functions of the two runes, chosen as the natural hand-written candidates, and the same instrument extends to any rule expressible as a 29x29 table. A rule whose inputs are further apart (p_{i-1}, p_{i-3}) is a different state space and is not covered here.",
    epistemic="established", evidence=A, experiment="EXP-900-TWO-TERM",
    section="3. What the ciphertext can and cannot show", lane="975")
print("recorded 1 experiment and 1 claim")
