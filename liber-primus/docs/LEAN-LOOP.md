# Lean as a loop, not a folder

Generated from `analysis/map-ledger.jsonl`, `lean/lp2` and `analysis/lane_791_closure_map.json` by `analysis/lane_794_lean_loop.py`. Do not edit by hand.

This project has three kinds of research and they are paid for in different currencies. Mining what the community has published costs network attention. A sweep costs machine time, and the clock space is priced at 1 742 hours on this host. Lean costs **seconds** - the core builds without Mathlib - and it is the only one of the three that removes a class without searching it. So it is polled every cycle like the sweep, and this is the poll.

`77` theorems and lemmas, `11` examples, `77` with a pinned footprint.

## The excluded classes that rest on a theorem, and the theorem

| class | theorem | what it says | footprint |
|---|---|---|---|
| Monoalphabetic substitution, any key | `adjCount_map_of_injective` | an injective relabelling preserves the number of adjacent equal pairs exactly, at any key | kernel and propext |
| Strict anti-repeat filter as the encoder | `not_in_range` | the filter removes every adjacent repeat, which is strictly stronger than the deficit the corpus shows | kernel and propext |
| Strict keyskip, no deletion | `strict_keyskip_cannot_print_corpus` | a keyskip print that keeps every position cannot reproduce the corpus at all | Classical.choice, Quot.sound, corpus_has_doublet._native.native_decide.ax_1_1, propext |
| Periodic key | `cycleSymbol_period` | a periodic key repeats its symbol cycle, so the stream it prints carries the period | kernel and propext |

A footprint of *kernel and propext* is the strong case: the statement is checked by Lean's kernel against the definition, with no compiled computation to take on trust. Anything listing a `native_decide` axiom is a decided computation and is labelled as such in `AXIOMS.txt`, which is the whole reason that file is pinned.

## The numbers that follow from a theorem and a measurement

The count is bounded locally, so the corpus's gap becomes a constraint on the construction rather than a remark:

| construction | theorem | constraint it produces |
|---|---|---|
| monoalphabetic substitution | `adjCount_map_of_injective` | none is possible at any key: the count is invariant, and the corpus sits 4.5-4.9 times below English |
| any deletion or silence, one position | `adjCount_delete_bounds` | at most one adjacent repeat destroyed per touched position, so reaching the corpus's 86 from English (kjv 3.014%, wells_time_machine 3.253%) needs at least 303/334 positions - an incidence of 2.34-2.58 per cent of 12 956 |
| any deletion or silence, a chain | `adjCount_delete_iter` | the k-fold bound: a chain of d deletions moves the count by at most 2d, so the requirement halves - at least 152/167 positions, an incidence of 1.17-1.29 per cent, and the pair of numbers is the test a V-DELETE fit has to pass |

The deletion row is the one that is *testable*, and it is testable against the plants this project already runs: a V-DELETE fit whose fitted rate sits below that incidence cannot reach the corpus's count, and one well above it has to explain where the extra destruction goes. That is a prediction about a construction, made from arithmetic and a lemma, which is the shape of result worth having.

## The next lemma each surviving class needs

Judgement, written down so it can be argued with, and cited by nothing that is a claim:

| class | the lemma that would move it | what it buys |
|---|---|---|
| V-DELETE | `adjCount_delete_iter` — **proved** in `LP2/DeletionIter.lean`: a chain of d deletions moves the count by at most 2d | the queue's first entry, and it closed in one sitting - the argument for the queue's order. What remains for this class is the other direction: that d deletions chosen by a *rule* rather than adversarially destroy close to d repeats, which would turn the 1.17 per cent incidence from a floor into an estimate |
| V-SILENT | `silentPrint_join_bound` — **proved** in `LP2/SilentJoin.lean`: silence is a filter, so a sublist bound gives it the same 2d as deletion, and `silent_incidence` puts it at the same 152-position floor | the queue's second entry, and it closed as a corollary rather than a second induction: `silentPrint_eq_filter` shows the printed stream is `l.filter p`, `List.filter_sublist` makes that a sublist, and E50's k-fold bound does the rest. What remains is the other side of the same count - printed doublets at most one per hidden *run* rather than one per hidden symbol - which needs positions and would tighten what a threshold can produce, not what it can destroy |
| V-TWOLAYER | `adjCount_comp` — **proved** in `LP2/TwoLayer.lean`: composition in the right variable, and it buys nothing - an injective relabelling costs zero, two deletions in series are one sublist, so the price stays two per removed position rather than two per layer | the queue's third entry. `two_layer_incidence` puts V-TWOLAYER on the same 152-position floor as one-layer deletion, so a two-layer fit below 1.17 per cent is excluded by arithmetic. What is left for this class is not a bound but a discriminator: nothing here says which of the two layers is which, and that is a question for a statistic, not for a count |
| Plaintext-dependent feedback (autokey-class) | `adjCount_feedback_injective` — a map whose action per position is injective given the prefix leaves the count where it was | this is the family the corpus's own structure points at (doublet-regime clustering), and it is the only surviving class with no theorem aimed at it at all |
| External one-time pad, not from this CD-ROM | nothing formal, by construction | no theorem can exclude an information-theoretic pad; Lean's contribution is to say so precisely rather than to attack it |

## What this loop refuses

- nothing: every theorem-backed class resolves to a theorem in the tree with a pinned footprint

