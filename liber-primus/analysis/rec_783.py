"""record lane 964: the sign the exclusion forgot (lags 1-2, both signs)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_964_signs.py", "analysis/lane_964_signs.json"]

L.record_experiment(
    "EXP-888-BOTH-SIGNS",
    "K-STAT-99 excludes autokey-with-repair at lags 1 and 2, but every number behind it was measured at one sign. Does the exclusion survive the other half of the family, c_i = p_i - p_{i-d}?",
    "The same exact decoder and the same letter model, run at both signs for lags 1 and 2: two plants of 1 200 runes from the book's own prose per cell, two floors that are not in the class (uniform random runes, and real English treated as ciphertext), and the corpus - each decoded by the same state space, the same rate (2.78 per cent, fixed by the corpus's doublet rate) and the same Viterbi pass",
    "Both signs behave identically, which is what the instrument should show and what the record had not measured. Lag 1: references -2.063/-2.067 at sign +1 (agreement 0.985, 0.981) and -2.053/-2.072 at sign -1 (0.989, 0.985); floors -2.638 and -2.584 at +1, -2.639 and -2.586 at -1; the corpus reads -2.638 at +1 and -2.650 at -1. Lag 2: references -2.062/-2.069 (0.998, 0.994) and -2.065/-2.080 (0.999, 0.997); floors -2.620/-2.547 and -2.577/-2.603; the corpus reads -2.596 at +1 and -2.569 at -1. In all four cells the corpus lands within 0.03 nats of a floor and 0.49-0.60 nats below the class reference, so the exclusion is not an artefact of the sign that happened to be run.",
    "pass", A, lane="964")

L.record_claim(
    "K-STAT-100",
    "Autokey composed with the repair rule is excluded at lags 1 and 2 at *both* signs - c_i = p_i + p_{i-d} and c_i = p_i - p_{i-d} - with the corpus reading -2.638 / -2.650 at lag 1 and -2.596 / -2.569 at lag 2 against a class reference of -2.053..-2.080 and floors of -2.547..-2.639, which closes the half of the family K-STAT-99 left unmeasured",
    detail="**Why this record exists at all.** `K-STAT-99` states an exclusion at lags 1 and 2 and quotes four numbers; all four came from one sign. A two-element family excluded on one element is a defect of exactly the kind this session has been finding in older records, and the fix costs seconds at these lags because the state space is 900 cells whatever the sign is. **The measured result.** Sign +1 and sign -1 differ by at most 0.012 nats in the reference and at most 0.034 in the floors, and both put the corpus with the floor: -2.638 and -2.650 against floors -2.584..-2.639 at lag 1, -2.596 and -2.569 against -2.547..-2.620 at lag 2. The distance to the class reference is 0.49 to 0.60 nats in every cell. **What is still owed.** Lag 3 at both signs, and the generalisation from the rate the corpus implies to rates an encoder might have chosen - the first is measured, the second is not claimed anywhere.",
    epistemic="established", evidence=A, experiment="EXP-888-BOTH-SIGNS",
    section="3. What the ciphertext can and cannot show", lane="964")
print("recorded 1 experiment and 1 claim")
