"""record lane 965: the repair rate is not the exclusion's weak point."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_965_rate_grid.py", "analysis/lane_965_rate_grid.json"]

L.record_experiment(
    "EXP-890-RATE-GRID",
    "K-STAT-99..101 fix the repair rate at the 2.78 per cent of positions the corpus's doublet deficit implies. Is the exclusion only valid at that one rate?",
    "A channel that rewrites a fraction r of positions with a fresh rune, swept over eleven rates at lag 1, each cell matched - the plant is encoded at r and decoded at r, so the decoder's power is measured at the same rate as its reading - then the corpus decoded at that same r. The first version of this lane had a scaling bug (r*29 positions rewritten instead of r) which destroyed its own plants and was discarded rather than reported",
    "For every rate up to 0.2 the plant is recovered at 0.828-0.999 rune agreement and the corpus sits 0.19-0.87 nats below it: 0.005 -0.874, 0.010 -0.750, 0.015 -0.687, 0.020 -0.635, 0.0278 -0.572, 0.040 -0.512, 0.060 -0.416, 0.100 -0.304, 0.200 -0.187. At 0.4 the plant itself is only 0.570 recovered and at 0.807 only 0.068, so above 0.4 the instrument has no power and its gap (-0.032, +0.039) says nothing. The single-rate exclusion therefore holds across a 40-fold range of rates, and what it does not cover is exactly the range where nothing can be read.",
    "pass", A, lane="965")

L.record_claim(
    "K-STAT-102",
    "The repair-autokey exclusion does not depend on the repair rate: swept over eleven rates at lag 1 with matched plants, every rate up to 0.2 keeps the corpus 0.19-0.87 nats below a class member recovered at 0.828-0.999 agreement, and above 0.4 the decoder loses its own plants (0.570 and 0.068) so no reading there is evidence either way - which matters because the rate at which a rewrite-anywhere channel reproduces the corpus's doublet deficit is 0.807, and at that rate the construction destroys 81 per cent of the plaintext by design rather than enciphering it",
    detail="**Why the sweep.** The excluded class had one parameter fixed by the corpus, and an exclusion that holds only at the fixed value is the kind of record an auditor is right to attack. The rate enters the score in one line, so the sweep costs one pass per rate. **The numbers.** Matched cells at lag 1: r 0.005 gap -0.874, 0.010 -0.750, 0.015 -0.687, 0.020 -0.635, 0.0278 -0.572, 0.040 -0.512, 0.060 -0.416, 0.100 -0.304, 0.200 -0.187, with plants recovered at 0.828-0.999 agreement throughout. At r 0.400 and 0.807 the plant recovery is 0.570 and 0.068, so the decoder is out of its depth and the corpus readings are noise. **The argument the numbers do not carry.** The doublet deficit alone is also reproduced by a channel that rewrites any position at 0.807, and that channel is not a cipher: at 0.807 of positions the ciphertext is independent of the plaintext, so 81 per cent of the book's letters would be unrecoverable by anyone, including its author. A construction that lossy cannot be the book's encoder, which excludes it on grounds of what the book is rather than on this instrument. **What is not measured.** Lags 2 and 3 across the grid, and any rate model where the rewrite is not a fresh uniform rune - the second is the residual this lane does not touch.",
    epistemic="established", evidence=A, experiment="EXP-890-RATE-GRID",
    section="3. What the ciphertext can and cannot show", lane="965")
print("recorded 1 experiment and 1 claim")
