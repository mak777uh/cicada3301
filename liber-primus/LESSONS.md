# LESSONS — what this project learned the hard way

Every line here cost something. They are written down so the next run does not pay again. The pattern is in
`PROTOCOL.md`; the standing non-claims are in `NOT-CLAIMED.md`.

---

## 1. A negative from an instrument whose control failed is not a negative

Three of ours were exactly that within one week: an escalation path whose condition was unreachable
(`score >= 5.0` against a score that is always negative), a lane that resolved its key stream through the
Bible without saying so, and a keyword sweep whose own control stopped working the moment the model got
subtly wrong. In each case the printed null looked like evidence and was an absence of measurement.

**Rule.** No `negative` verdict without a plant that the same instrument reads, and a stated gap between the
plant's score and the null's. `analysis/control_gate.py` lists every negative lacking that.

## 2. A gate nobody has seen red is a sentence

Our ledger `check` was quoted in hundreds of records as "clean". It had never been observed to fail, and
when nine defects were finally planted (`analysis/gate_probes.py`) it turned out a malformed record crashed
it and a routine run exited 0 whatever it found. Both are fixed; the lesson is the order of events.

**Rule.** Every check ships with a planted defect that proves it can fail. `bash analysis/preflight.sh`.

## 3. Prose drifts from artifacts silently, and the prose is what people read

Writing the numbers down is not the same as checking them. `analysis/check_doc_numbers.py` recomputes the
tier-1 accounting from the artifacts and requires the documents to match - it immediately found a
key-symbol count that was off by one in the JSON, a defect nobody would have noticed in the prose.

**Rule.** Every number in prose has a command that recomputes it, and the gate compares the two.

## 4. The same finding described three ways is one finding

Tier 1's "51 duplications in the key stream", "51 extra phase advances" and "the fitted phase spans" are the
same 51 steps. Counting them as three converging observations would have inflated confidence in exactly the
one place where we had nothing.

**Rule.** Before calling something corroborated, check whether two descriptions are two measurements.

## 5. A solver with freedom will find English in noise

A decoder that may choose two or three hidden key advances per position scores above real English on
*plants whose answer is known*, while recovering 2 % of the plaintext. Any language score loses its meaning
once the freedom exceeds what the cipher actually has.

**Rule.** State the decoder's freedom, and measure its agreement with a known answer, before quoting any
score it produces.

## 6. Symmetry assumptions break at the first exception

Crib-dragging assumes printed position `i` uses key symbol `i mod p`. Tier 1's first doublet spends an extra
symbol and every later phase shifts, so the drag corrupted the very key it was supposed to determine - 10
mismatches in 60 runes at the true offset. The instrument failed on the one tier whose answer was known,
which is the only reason we did not publish its silence as a result.

**Rule.** Validate a new instrument on the solved case first. If it cannot reproduce what is known, its
silence elsewhere carries no information.

## 7. The maker's mechanism need not be the mechanism in the paper

Tier 1 reaches LP2's doublet rate with no doublet filter at all: 0 of its 51 extra advances avoid a doublet,
and 16 of 16 offered doublets were printed. Three of the four published constructions are filters of a kind
this tier does without, so a deficit in the statistics is not by itself evidence of one.

**Rule.** Distinguish "the data look like X" from "X is what produced the data", and check which claim the
measurement supports.

## 8. Everything goes through WSL, and the host interpreter is not the one you think

Python on the Windows side of this machine is broken; every run here is `wsl -e bash -lc ...`. A run that
"worked" on the host and silently differs in the container is a run that measured a different program.

**Rule.** One environment, named in `REPRODUCE.md`, and no results from anywhere else.

## 9. Measure the separation of a reward before writing a decoder around it

The within-word bigram was written because a diagnosis said a per-letter model was the missing piece. On the
solved tier it separates the true phase from a lost duplication at AUC 0.42-0.52 - a coin - so two decoders
built on it were built on noise, and their failure read as a property of the search. The same measurement on
the prefix count gave 3.2 nats per rune, and the decoder that followed reproduced the reading's exact shape
first time.

**Rule.** Before a search is built, score the true answer and a perturbed one with the reward it will optimise
and report the gap. A reward with no gap cannot be searched, whatever the width.

## 10. A move that consumes no ciphertext is not a step

The word-end decoder first charged a word boundary by creating a state for the next rune, which ate one printed
rune per boundary: 1 889 in, 1 447 letters out, and a score above the truth's because it had deleted a quarter
of the text. The same class of error hides in any no-consumption transition - a boundary, a repair, a resync.

**Rule.** Assert the count: letters out plus interrupters equals printed runes in. An instrument that cannot
account for its input is measuring itself.

## 11. Fifteen minutes is the budget, and the run is the problem

The keyword sweep was launched at 244 candidates a second: twenty-one minutes a tier, twice, with a third stage behind it. The
same code forked over twelve cores - after building the trie in the parent so the children share it - does 1 400 a second and
four minutes a tier. Nothing about the statistic changed. The only thing the slow version bought was waiting.

**Rule.** Measure throughput on a hundred items first; if the projection is over fifteen minutes, optimise before launching.
Fork (`analysis/parallel.py`), vectorise, cheapen the statistic *after* measuring that its separation survives, and make the run
resumable. This is now in `AGENTS.md` and `PROTOCOL.md` 1a, because a rule that lives only in a message is not a rule.
