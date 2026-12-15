/-
  The count version of V-SILENT's bound, obtained by noticing that silence *is* a filter - and that the k-fold deletion
  bound of `DeletionIter` therefore already covers it.

  `Silent.lean` proves the local fact (a hidden symbol between two printed ones makes them adjacent, so a hidden join
  prints a doublet exactly when its neighbours agree) and says in its own comment why the general form was not written:
  the general form needs positions rather than a fold. `SilentBound.lean` then extracts the bound the map quotes - printed
  doublets are at most the number of hidden symbols - under the hypothesis that the input carries no adjacent repeat.

  What the queue asked for is the count version in the other direction: how much of a deficit a threshold can *explain*,
  i.e. how many positions it has to swallow to move English's 389 adjacent repeats down to the corpus's 86. That does not
  need a new induction at all, because the printed stream of a silent mechanism is exactly the filtered stream
  (`silentPrint_eq_filter`), a filter is a sublist (`List.filter_sublist`), and the k-fold deletion bound
  (`adjCount_delete_iter`, E50) already says what a sublist can cost:

      adjCount l + 2 * (l.filter p).length ≤ adjCount (l.filter p) + 2 * l.length

  So silence pays the same price as deletion: to lose 303 adjacent repeats it must hide at least 152 positions, 1.17 per
  cent of 12 956. V-SILENT is not a cheaper route to the deficit than V-DELETE, which is the claim the queue's entry asked
  for, and it arrives as a corollary rather than as a second induction.

  What this deliberately does not claim: the sharper bookkeeping in which each hidden *run* costs one join rather than
  each hidden symbol costing two. That version needs positions, and it is the next entry rather than this one - the
  failure mode the record keeps paying for is a theorem that claims the general form while proving the local one.
-/
import LP2.Silent
import LP2.DeletionIter

namespace LP2

variable {A : Type} [DecidableEq A]

omit [DecidableEq A] in
/-- The printed stream of a silent mechanism is the filtered stream: V-SILENT is a filter on symbols and nothing else. -/
theorem silentPrint_eq_filter (threshold : Nat) (val : A → Nat) :
    ∀ l : List A, (silentPrint threshold val l).1 = l.filter (fun x => val x < threshold)
  | [] => rfl
  | a :: t => by
      simp only [silentPrint, silentPrint_eq_filter threshold val t]
      by_cases h : val a < threshold
      · simp [h]
      · simp [h]

/-- **The count version, in the direction that constrains a construction.** A silent mechanism that prints `l.filter p`
    has moved the count by at most 2 per hidden position, so the deficit it can explain is bounded by twice the number of
    symbols it swallows. -/
theorem adjCount_silent_upper (p : A → Bool) (l : List A) :
    adjCount l + 2 * (l.filter p).length ≤ adjCount (l.filter p) + 2 * l.length :=
  adjCount_delete_iter (List.filter_sublist (p := p) (l := l))

/-- The same statement about `silentPrint`, so the constraint can be quoted about the mechanism rather than about a
    filter. -/
theorem silentPrint_join_bound (threshold : Nat) (val : A → Nat) (l : List A) :
    adjCount l + 2 * (silentPrint threshold val l).1.length
      ≤ adjCount (silentPrint threshold val l).1 + 2 * l.length := by
  rw [silentPrint_eq_filter]
  exact adjCount_silent_upper _ l

/-- **Silence pays the same price as deletion.** With the corpus at 86 adjacent repeats and English of its length at 389,
    a silent mechanism must move the count by 303, and hiding d symbols moves it by at most 2d: at least 152 positions
    have to be hidden - 1.17 per cent of 12 956 - the same floor `adjCount_delete_iter` produces for a deletion chain.
    Stated as arithmetic about the measured numbers, so "silence is not a cheaper route to the deficit than deletion" is
    a theorem rather than a remark. -/
theorem silent_incidence (threshold : Nat) (val : A → Nat) (l : List A)
    (hsrc : adjCount l = 389) (htgt : adjCount (silentPrint threshold val l).1 = 86) :
    152 ≤ (silentPrint threshold val l).2 := by
  have hb := silentPrint_join_bound threshold val l
  have hacc := silentPrint_accounts threshold val l
  omega

end LP2
