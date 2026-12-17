"""record lane 954 part two: what the 1000-1600 stretch is, by elimination and by its own 6-gram structure."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_954_period_hunt.py", "analysis/lane_954_period_hunt.json"]

E = L.record_experiment(
    "EXP-878-STRETCH-CLASS",
    "The front matter's 1000-1600 stretch has IoC 1.90, no period under Friedman, and reads under neither identity nor mirror. Is it a substitution of prose at all, or is it something else wearing runes?",
    "Five attacks on the 600 runes: identity and mirror; all sixty periods by difference IoC; deletion of each of the 29 symbols in turn (the book's own interrupter idiom) with the certified unigram score; a monoalphabetic assignment solved by linear assignment on the 29 symbols' contact profiles against the plain English stretch at 1600-2400; and finally a direct measure of how much the stretch repeats itself - the share of distinct 6-grams - against the plain English stretches and the corpus",
    "Nothing reads: best after deleting a symbol is -3.955 (uniform is -3.995), the contact-profile assignment reaches a mean similarity of 0.285 and reads -4.177, and no period shows. What does distinguish the stretch is its own repetition: 449 distinct 6-grams in 595 (0.755) with the commonest appearing six times, where the plain English stretch at 1600-2400 has 679 of 795 (0.854) and the corpus 5 995 of 5 995. Together with IoC 1.90 and marginals that match no English, that is the profile of a patterned passage - a formula or a diagram transcribed as runes - and not of a cipher over prose, which is why every cipher attack on it has nothing to bite.",
    "negative", A, lane="954")

L.record_claim(
    "K-EXT-62",
    "The front matter's 1000-1600 stretch is not a cipher over prose: it survives identity, mirror, all sixty periods, single-symbol deletion and a contact-profile substitution assignment without reading anything, and its own 6-gram structure is far more repetitive than English (449 distinct in 595 against 679 in 795 for the plain stretch beside it) - so it is a patterned passage, most likely a diagram transcribed as runes, and it should be settled by looking at the page rather than by cryptanalysis",
    detail="**Why it is worth a record.** `K-EXT-60` left this stretch as the one live lead in the 2 797 runes of front matter. Five attacks later the honest status is narrower and more useful: the stretch has no structure any cipher attack can use, and it has *too much* structure to be prose - a quarter of its 6-grams repeat. **The numbers.** Identity -4.096; mirror -3.938; best single-symbol deletion -3.955 against a uniform baseline of -3.995; contact-profile assignment mean similarity 0.285 reading -4.177; Friedman's best difference IoC 1.071 at period 8 and 1.113 at period 26 in the neighbouring stretch, against the ~1.7 a repeating-key construction requires. Against that, the plain English stretch beside it reads -2.97 to -3.16 and has 0.854 distinct 6-grams. **What it means for the queue.** The remaining work on this stretch is a page-level question - which of the front matter's plates carries these runes - and lane 951 already has the instrument for it; treating it as a cipher would be spending days on something that is not one. **What is not claimed.** That it is meaningless: a diagram in runes may be carrying something, but it is not carrying a text under a substitution, and no substitution attack on it will converge.",
    epistemic="bounded", evidence=A, experiment="EXP-878-STRETCH-CLASS",
    section="5. Key provenance and exclusion", lane="954")

print("recorded 1 experiment and 1 claim")
