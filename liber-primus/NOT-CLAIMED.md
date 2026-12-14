# What we do not claim

This file exists because three of our own recent negatives were weak nulls dressed as results, and because a benchmark crossed
once is exactly the situation in which a project starts claiming more than it measured. Everything below is a claim we have
*not* established. If a document elsewhere in this repo implies any of them, that document is wrong and this file wins.

Adopted from the same discipline as `mak777uh/marfagenez`: an assertion without a command is level `D`, a formula without a
boundary is half a record, and the standing list of non-claims is part of the apparatus rather than an apology.

---

## About C20 (the sealed benchmark)

**We do not claim LP2 is readable because tier 1 was read.** Tier 1 is a mock the maintainers built; crossing it says our
instrument can read *that* construction, nothing about the real book.

**We do not claim tiers 2 and 3 are outside the construction space.** We claim something narrower: they are not periodic-key
additive ciphers through the *strict doublet filter* at periods 8, 12, 16 and 24, measured with plant-calibrated power
(`EXP-613`, `K-INST-274`). Every other member of C17's space is untested or untestable with our decoders.

**We do not claim V-DELETE and V-SILENT are excluded.** Our decoders for them are blind: on plants with known answers they
recover 2 % and 4 % of the plaintext while scoring at or above real English (`EXP-614`, `K-INST-275`), and the trie version
ranks the true key 10th of 31 (`EXP-616`, `K-INST-277`). A blind instrument has no silence worth reading.

**We do not claim the keyword sweep of tiers 2 and 3 is a null.** It found nothing, but its own control fails: with the correct
keyword MARIGOLD in hand, no decoder here reproduces tier 1 (`EXP-621`).

---

## About tier 1 specifically

**We do not claim tier 1's generator is known.** We know the plaintext (hash match), the key word (MARIGOLD, with the committed
cycle a rotation of it), and the exact accounting: 1 829 steps of one key symbol, 51 of two, 8 spliced interrupters, 1 932 key
symbols for 1 881 runes. We do **not** know what spends the 51 extra symbols. That is one open question, not three: the extra
advances, the key-stream duplications and the spec's phase spans are the same steps described three ways (`K-INST-282`).

**We do not claim the maker's mechanism is the strict filter.** It is not: with the true key the strict beam matches 0 of 19
blocks (`EXP-618`, `K-INST-279`).

**We do not claim the doublet deficit proves a filter — or that it is explained at all.** We claim only that tier 1 reaches
0.85 % doublets with no doublet-triggered rule anywhere in it, so the deficit is not by itself evidence of one (`EXP-619`,
`K-INST-280`). Whether key structure explains the deficit quantitatively is unmeasured.

**We do not claim the maker's plaintext is Wells unedited.** It begins at book rune 408 and matches exactly for twenty runes;
beyond that the words are swapped and dropped, and we have not measured the edit rate (`EXP-622`).

**We do not claim tier 1 demonstrates anything about LP2's construction class.** Tier 1's ciphertext is a period-8 repeating key
word with an output-side interrupter convention and free duplications — a construction orders of magnitude weaker than anything LP2
is believed to use. Reading it validates the *mechanics* (a pipeline that recovers 1 881 runes of LP2-shaped ciphertext from the
ciphertext alone), and nothing about the verdict on the real book.

**We do not claim tier 1's plaintext was unfindable.** It is a lightly mutated passage of a **public** novel (Wells, *The Time
Machine*), so there is a legitimate second attack the challenge does not exclude: sweep public-domain classics with small edits.
That path is cheaper than cryptanalysis and is not a criticism of the tier — it is a property of the corpus choice that any reader
should know before treating a solve as a cryptanalytic result.

**We do not claim tier 1 grades the mechanism.** The submission is graded on the plaintext: the recovered text hashes to the committed
blocks, while the phase path that produces it involves roughly fifty non-arithmetic decisions (which key symbol is duplicated where)
that no instrument here derives. A score for *recovering the mechanism* would be a different, harder challenge, and this archive does
not pass it.

---

## About the real book (LP2)

**We do not claim any LP2 page is decrypted.** No new plaintext of an unsolved page has been confirmed.

**We do not claim the doublet statistics of LP2 have a mechanism.** The suppression is real; its cause is open.

**We do not claim the pages are independent or dependent.** Both remain untested at usable power.

---

## About our instruments

**We do not claim a detector's silence is evidence unless its control passed.** Where a control is missing or failed, the
ledger records `bounded` or `open`, not `established`, and `analysis/control_gate.py` lists the experiments that should be read
that way.
