"""record lane 954: the tail is plaintext, and no stretch of the front matter is a periodic additive cipher."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_954_period_hunt.py", "analysis/lane_954_period_hunt.json"]

E1 = L.record_experiment(
    "EXP-876-SUFFIX-IDENTITY",
    "The 180 runes after the corpus carry the strongest periodicity anywhere in the master (lag max 0.3214 over lags 2-64, against 0.0404 for the corpus). Is that a repeating key, and if not, what is it?",
    "The suffix transliterated by the 29-rune alphabet, its equality-autocorrelation profile computed over lags 1-59 to name the offending lag, the number of equal positions at that lag counted directly, and the suffix searched inside the whole master",
    "The suffix is plain English in runes: '... PARABLE ... THE IN START UNNELING TO THE SURFACE WE MUST SHED OUR OWN CIRCUMFERENCES FIND THE DIVINITY WITHIN AND EMERGE'. The autocorrelation spike sits at lag 9 alone (0.321, every other lag between -0.012 and -0.011) and it is produced by 7 equal positions out of 171 - a repeated motif inside the plaintext, not a cipher period. The runes also occur inside the master as part of the known-plaintext matter, so the tail is the end of the book's plaintext section.",
    "pass", A, lane="954")

E2 = L.record_experiment(
    "EXP-877-PERIOD-HUNT",
    "The front matter's unreadable stretches - 200-1000 and 2400-2797 - are ciphertext-like at IoC 1.09-1.11. Are they additive ciphers with a repeating key, which is the one construction that would make them readable in an afternoon?",
    "Friedman's test rather than the equality autocorrelation: under c_i = p_i + k_i with a repeating key the difference stream c_i - c_{i+q} contains no key, so its IoC is the plaintext's (~1.7) and a period shows up as a spike. Every period from 1 to 60 scored against a per-length simulated null (400 replicates), then per-column key recovery by frequency alignment at the periods that spiked, with the corpus carried as a negative control and a raw substring word count as a second, deliberately crude check",
    "No period anywhere in the front matter: the best difference IoC in 200-1000 is 1.071 at period 8 (z +8.1) and in 2400-2797 it is 1.113 at period 26 (z +5.7), against the ~1.7 a repeating-key additive cipher would produce. Per-column key recovery at periods 5, 8, 16, 24 and 26 produces nothing readable at any of them, and the corpus control behaves the same way, which is what it must do: its only structure is the lag-1 deficit (difference IoC 1.028 at period 1, z +15.6, everything else at the null). The crude substring word count was discarded on the way: it scores 16 to 26 'words' in every section including the corpus, so at these lengths it measures nothing.",
    "negative", A, lane="954")

L.record_claim(
    "K-EXT-61",
    "The master's 180-rune tail is plain English in runes - '... SHED OUR OWN CIRCUMFERENCES FIND THE DIVINITY WITHIN AND EMERGE' - and its lag-9 autocorrelation of 0.321 is a repeated motif in that plaintext (7 equal positions of 171), not a cipher period; and no stretch of the front matter is a repeating-key additive cipher, since every period from 1 to 60 has a difference-IoC of at most 1.11 where the construction requires about 1.7",
    detail="**Two leads, both closed cheaply.** Lane 952 reported the tail as the strongest periodicity in the master and the front matter's unreadable stretches as candidates for a periodic cipher. The tail turned out to be plaintext from the book's known section, with the spike coming from a repeated phrase at lag 9; the front matter turned out to have no period at all under Friedman's test, which is the right instrument and costs a second per period. **Why Friedman and not the equality autocorrelation.** Under c = p + k with a key of period q, the difference c_i - c_{i+q} is p_i - p_{i+q} with no key in it, so its IoC is the plaintext's; that spike is present for a repeating key and absent for a constant shift, a symbol permutation, or a pad. The observed maximum is 1.071 and 1.113 against the 1.7 the construction demands, and per-column key recovery at the spiking periods reads nothing. **What survives.** The front matter's 1000-1600 stretch keeps its own signature - successive-symbol correlation at difference IoC 1.247 (z +20.2) with IoC 1.90 - which is a monoalphabetic substitution or a plaintext, not a periodic cipher, and it remains the one live lead in the 2 797 runes the ledger had never read. **A measurement discipline note.** A raw English-substring count was tried as a second check and rejected: it reports 16-26 'words' in the corpus itself, so it cannot distinguish a reading from noise, and this record keeps it as an example rather than as evidence.",
    epistemic="established", evidence=A, experiment="EXP-877-PERIOD-HUNT",
    section="5. Key provenance and exclusion", lane="954")

print("recorded 2 experiments and 1 claim")
