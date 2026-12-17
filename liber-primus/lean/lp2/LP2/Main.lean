import LP2.Doublet
/-
  LP2 / Main.lean  --  the two halves of the answer joined.

  `strict_keyskip_cannot_print_corpus` (Corpus.lean, from Filter.lean) says: the strict-filter
  keyskip cipher cannot print LP2 at all, because LP2 contains adjacent equal pairs and that
  cipher cannot produce one -- for any alphabet, any key, any plaintext.

  `any_plaintext_fits_corpus` (below, from Identifiability.lean) says: with a free key stream,
  EVERY plaintext of the right length is compatible with LP2 -- no test that looks only at the
  printed runes can rule one out.

  `enc_key_unique` (Identifiability.lean) adds the symbol-level half of the OTP-class
  statement: for a fixed plaintext symbol exactly one key symbol produces each ciphertext
  symbol, so under a uniform key the ciphertext symbol is uniform whatever the plaintext
  is.  That is why no statistic on the printed runes can prefer one plaintext over another
  -- it is a bijection, not a measurement.

  Together they bound the search from both sides.  What remains recoverable is exactly what the
  construction does NOT leave free: the rejection rule and the structure of the key.  That is
  the only place the 12,956 runes can carry information.
-/
import LP2.Filter
import LP2.Multiplicity
import LP2.Identifiability
import LP2.Corpus
import LP2.Invariants
import LP2.StrictOuter
import LP2.Certificate
import LP2.Deletion
import LP2.SampleBound
import LP2.Periodic
import LP2.Silent
import LP2.SilentBound
import LP2.DeletionIter
import LP2.SilentJoin
import LP2.TwoLayer

namespace LP2

theorem corpus_all_lt : corpus.all (fun x => decide (x < 29)) = true := by native_decide

/-- Every printed symbol is a rune index 0..28. -/
theorem corpus_entries_lt : ∀ x ∈ corpus, x < 29 := by
  intro x hx
  exact of_decide_eq_true (List.all_eq_true.mp corpus_all_lt x hx)

/-- Any plaintext of 12,956 runes can be carried onto LP2 by some key stream. -/
theorem any_plaintext_fits_corpus (P : List Nat) (hlen : P.length = 12956)
    (hb : ∀ x ∈ P, x < 29) : ∃ K : List Nat, encList 29 P K = corpus :=
  ⟨keyFor 29 P corpus,
    key_for_plain 29 (by decide) P corpus (by rw [hlen, corpus_len]) hb corpus_entries_lt⟩

#print axioms strict_keyskip_cannot_print_corpus
#print axioms any_plaintext_fits_corpus

-- L1 and L2 are kernel-only: no axioms at all.
#print axioms coincidences_map
#print axioms diff_shift_invariant
#print axioms keyDiff_shift_invariant

-- L2c is a native computation; `Lean.ofReduceBool` is the expected entry.
#print axioms skipVal_shift_29

-- L3: the cipher is a bijection in the key, symbol by symbol.  Kernel only.
#print axioms dec_of_enc
#print axioms enc_key_unique

-- The strict filter excludes a family, not one cipher: any composition whose last stage is strict.
#print axioms strictPrint_noAdj
#print axioms strictPrint_ne_of_doublet
#print axioms twolayer_strict_outer_ne

-- A solution is a certificate the kernel checks: sound and complete in both directions.
#print axioms checkTriple_sound
#print axioms checkTriple_complete
#print axioms checkSolution_sound
#print axioms checkSolution_complete

-- What a deletion does to the doublet count, proved rather than measured.
#print axioms delete_middle_creates_iff
#print axioms delete_middle_creates
#print axioms delete_middle_conserves

-- The sample bound had three theorems outside the axiom gate until the coverage check was added.
#print axioms corpus_is_thirty_five_times_short
#print axioms excess_below_three_sigma
#print axioms excess_below_a_fifth_of_the_bar
#print axioms lag2_needs_more_than_the_book
#print axioms lag2_between_464600_and_464700
#print axioms lag2_needs_more_for_five_sigma
#print axioms corpus_all_lt
#print axioms corpus_entries_lt
#print axioms fire_key_congruent
#print axioms fire_chain_congruent
#print axioms fire_twice_needs_repeat

-- The sample bound had three theorems outside the axiom gate until the coverage check was added.

#print axioms corpus_len
#print axioms corpus_has_doublet
#print axioms corpus_not_noAdj
#print axioms emit_ne
#print axioms go_noAdj
#print axioms not_in_range
#print axioms hasDoublet_iff
#print axioms dec_enc
#print axioms enc_keyFor
#print axioms key_for_symbol
#print axioms keyFor_length
#print axioms key_for_plain
#print axioms cnt_map_of_injective
#print axioms adjCount_pair
#print axioms deletion_delta
#print axioms adjCount_map_of_injective
#print axioms adjCount_delete_bounds
#print axioms adjCount_delete_abs_le_one
#print axioms checkPeriodic_sound
#print axioms checkPeriodic_complete
#print axioms cycleSymbol_period
#print axioms silentPrint_accounts
#print axioms silentPrint_all_kept
#print axioms silentPrint_all_kept_stream
#print axioms silent_one_hidden_joins
#print axioms adjCount_cons_cons
#print axioms noAdj_from_head
#print axioms noAdj_tail
#print axioms noAdj_head_ne
#print axioms dbl_eq_adjCount
#print axioms dbl_le_hidden
#print axioms silent_print_doublets_le_hidden
#print axioms adjCountFrom_sublist_bound
#print axioms adjCount_delete_iter
#print axioms delete_iter_incidence
#print axioms ite_eq_one_le
#print axioms junction_le_one
#print axioms adjCount_eq_adjCountFrom_none
#print axioms adjCountFrom_head_le
#print axioms adjCountFrom_le_length
#print axioms silentPrint_eq_filter
#print axioms adjCount_silent_upper
#print axioms silentPrint_join_bound
#print axioms silent_incidence
#print axioms adjCount_comp_injective
#print axioms adjCount_silent_then_map
#print axioms adjCount_comp_two_sublists
#print axioms two_layer_incidence
#print axioms hits_eq_fires_add_doublets
#print axioms draws_eq_length_add_fires
#print axioms doublet_iff_hit
#print axioms doublets_le_draws
#print axioms fires_from_doublets
#print axioms doublet_iff_difference_match
#print axioms doublet_forces_difference
end LP2
