"""record what is queued, so the next session starts where this one stopped."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_976_beyond_two.py", "analysis/lane_978_fast_state.py"]

L.record_experiment(
    "EXP-903-TWO-INPUT-OFFSETS",
    "`K-STAT-104` closed two-input rules over the adjacent plaintext pair and named its own residual: rules that read the same rune at two different distances, e.g. (p_{i-1}, p_{i-3}), as local as the others but needing one more rune of state. Is the corpus that class?",
    "The exact MAP decoder generalized to a three-rune state (27 000 cells) with the chain reading a rule table over an arbitrary offset pair, the repair channel at the corpus's own rate, both signs, each cell against its own plant, two non-class floors and the corpus; a rewrite of the same decoder in O(states) instead of O(states x 29) is written to make the sweep cheap and to open the four-rune state, and is required to reproduce lane 976's numbers exactly before it is used",
    "Instrument validated, sweep not finished. All sixteen cells of the three-rune state recover their own plants: agreement 0.9958-1.0000, the letter-model score matching its by-score-call value in every cell, and start state recovered. The full-length floors were still running when the run was stopped; no corpus number exists yet, so no verdict is recorded. The 4-rune state (810 000 cells, offsets (1,4), (2,4), (3,4)) is implemented in `lane_978_fast_state.py` and awaits its equivalence check.",
    "inconclusive", A, lane="976")

L.record_claim(
    "K-OPEN-26",
    "Two-input local rules at offsets (1,3) and (2,3) - and, once the O(states) decoder passes its equivalence check, at (1,4), (2,4) and (3,4) - are built and priced but not yet answered: the decoder recovers its own plants at 0.9958-1.0000 agreement in all sixteen validated cells, and the corpus and floor readings are queued",
    detail="**Why it is open rather than absent.** `K-STAT-104` explicitly named this residual and this lane is the answer to it, so leaving it untracked would make the exclusion table look complete when it is not. **What is established.** The three-rune decoder exists (`lane_976_beyond_two.py`), its state mapping was wrong twice and both errors were caught by the plant control - the exponent carrying offset d is d-1, and the sign has to be passed to the chain - and after the fix every one of the sixteen cells recovers its own plant at 0.9958-1.0000 rune agreement with the letter-model accumulator equal to `lm.score(traced)` in all of them. A mismatched cell (a plant decoded under the wrong offset pair) reads 0.047-0.078 agreement, so the instrument is specific as well as powerful. **What is not.** The corpus numbers: a full-length pass costs 62 ms per position under eight-way contention, and the run was stopped before the floors finished. **The next step, in order.** (1) `python analysis/lane_978_fast_state.py --check` must prove the O(states) rewrite reproduces lane 976 exactly on 24 plant/noise/English cases; (2) then `--all --jobs 6` produces all 36 cells in minutes, including the four-rune state that lane 976 could not afford.",
    epistemic="open", evidence=A, experiment="EXP-903-TWO-INPUT-OFFSETS",
    section="3. What the ciphertext can and cannot show", lane="976")
print("recorded 1 experiment and 1 open claim")
