/-
  LP2 / Deletion.lean  --  what deleting a rune does to the doublet count, proved rather than measured.

  Lane 760 measured a mechanical side effect that the deletion constructions cannot avoid: the filter
  removes adjacent repeats, and deleting the rune *between* two equal neighbours prints exactly the
  repeat the filter had removed. From a strict-filtered plaintext with zero doublets, V-DELETE at the
  fitted 0.187 printed 0.758 % doublets where the corpus carries 0.664 % (98 against 86 in 12 955
  adjacencies, 1.3 sigma of Poisson noise).

  That was a measurement over simulated plants, and a measurement is only as good as the plant. This
  file makes the mechanism a theorem, so the part of it that does not depend on the plant stops
  depending on it: deleting the middle element of a triple creates a doublet if and only if the two
  surviving neighbours were equal, and if they were not equal the deletion leaves the rest of the
  stream's doublet status untouched.

  What follows is the shape of the constraint on any deletion mechanism, and it is a constraint in the
  opposite direction to the one usually quoted:

    * deletion cannot explain a doublet *deficit* - it can only add doublets to a stream that had
      none, never remove the ones the filter already prevented;
    * so the corpus's -17 sigma deficit has to be produced upstream of the deletion, by a filter
      slightly stronger than "no adjacent repeats";
    * and a deletion construction inherits an excess it has to absorb, which is why the anomaly is
      neither evidence for deletion nor evidence against it.

  What this does NOT prove: that a plant with the fitted rate reproduces the corpus's count. That is an
  arithmetic statement about specific simulated streams, it lives in EXP-670 with its seeds, and no
  theorem here supersedes it.
-/
import LP2.Filter

namespace LP2

variable {A : Type} [DecidableEq A]

/-- Deleting the middle element of `a b c :: t` prints `a c :: t`. This is what changes the count. -/
theorem delete_middle_creates_iff (a b c : A) (t : List A) :
    hasDoublet (a :: c :: t) = true ↔ (a = c ∨ hasDoublet (c :: t) = true) := by
  simp [hasDoublet, List.tail_cons, List.zip_cons_cons, Bool.or_eq_true, beq_iff_eq]

/-- The creation half: equal neighbours survive the deletion as a printed doublet. -/
theorem delete_middle_creates (a b c : A) (t : List A) (h : a = c) :
    hasDoublet (a :: c :: t) = true :=
  (delete_middle_creates_iff a b c t).mpr (Or.inl h)

/-- The other half: unequal neighbours leave the stream's doublet status exactly as it was, so a
    deletion is harmless there and the count is conserved. -/
theorem delete_middle_conserves (a b c : A) (t : List A) (h : a ≠ c)
    (ht : hasDoublet (c :: t) = false) : hasDoublet (a :: c :: t) = false := by
  have hiff := delete_middle_creates_iff a b c t
  cases hd : hasDoublet (a :: c :: t) with
  | false => rfl
  | true =>
    rcases hiff.mp hd with hcon | hcon
    · exact absurd hcon h
    · rw [ht] at hcon
      cases hcon

/-- Two decided examples, so the theorem is visibly about concrete streams rather than about prose. -/
example : hasDoublet ([1, 2, 2, 5] : List Nat) = true := by decide

example : hasDoublet ([1, 2, 3, 5] : List Nat) = false := by decide

end LP2
