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

/-- How many adjacent equal pairs a stream carries. Recursive rather than a zip-and-filter, so the counting
    lemmas below are structural and a reader can check them line by line. -/
def adjCount : List A → Nat
  | [] => 0
  | [_] => 0
  | a :: b :: t => (if a = b then 1 else 0) + adjCount (b :: t)

/-- One adjacent pair, then the rest of the stream: the structural lemma the count rests on. -/
theorem adjCount_pair (a b : A) (t : List A) :
    adjCount (a :: b :: t) = (if a = b then 1 else 0) + adjCount (b :: t) := by
  cases t <;> rfl

/-- **The count, not just the sign.** Deleting the middle symbol of a triple changes the number of adjacent equal
    pairs by exactly the indicator of the two surviving neighbours being equal, minus the two pairs the deletion
    destroyed. Stated as an identity, so it can be used in either direction:

      count(a c t) + [a = b] + [b = c] = count(a b c t) + [a = c]

    Read left to right it says what the deletion buys; right to left, what it costs. EXP-670 measured the sign and
    the size of this on simulated plants; this is the same statement with no plant in it. -/
theorem deletion_delta (a b c : A) (t : List A) :
    adjCount (a :: c :: t) + (if a = b then 1 else 0) + (if b = c then 1 else 0)
      = adjCount (a :: b :: c :: t) + (if a = c then 1 else 0) := by
  rw [adjCount_pair a c t, adjCount_pair a b (c :: t), adjCount_pair b c t]
  by_cases hab : a = b <;> by_cases hbc : b = c <;> by_cases hac : a = c <;> simp [hab, hbc, hac] <;> omega

/-- **The size of what one deletion can move, and it is one, not two.** `deletion_delta` is an identity, and an identity is only
    usable once its sides are bounded. The bound that comes out of it is tighter than the first version of this file claimed: a deleted
    symbol can lose at most **one** adjacent repeat and can create at most one, because the case that looks like a loss of two is
    `a = b = c`, where the surviving pair `a c` is itself a repeat and the loss collapses to one.

    Counted consequence, which is what makes it worth stating. The corpus carries 86 adjacent repeats where English of its length carries
    389 (K-INST-355, measured on two texts), so a deletion mechanism has to destroy at least 303 of them, at most one per deleted symbol:
    **it must touch at least 303 of the 12 956 positions, an incidence of 2.34 per cent**, and any V-DELETE fit whose rate is below that
    cannot reach the corpus's count at all. That is a prediction about the construction, derived here and checkable against a plant. -/
theorem adjCount_delete_bounds (a b c : A) (t : List A) :
    adjCount (a :: b :: c :: t) ≤ adjCount (a :: c :: t) + 1 ∧
      adjCount (a :: c :: t) ≤ adjCount (a :: b :: c :: t) + 1 := by
  have h1 : (if a = b then 1 else 0) ≤ 1 := by split <;> omega
  have h2 : (if b = c then 1 else 0) ≤ 1 := by split <;> omega
  have key : (if a = c then 1 else 0) ≤ (if a = b then 1 else 0) + (if b = c then 1 else 0) + 1 := by
    by_cases hab : a = b <;> by_cases hbc : b = c <;> by_cases hac : a = c <;>
      simp [hab, hbc, hac] <;> omega
  -- the case that makes the bound one rather than two: two destroyed pairs force `a = b = c`, and then `a c` is a repeat itself
  have key2 : (if a = b then 1 else 0) + (if b = c then 1 else 0) ≤ (if a = c then 1 else 0) + 1 := by
    by_cases hab : a = b <;> by_cases hbc : b = c <;> by_cases hac : a = c <;>
      simp_all [hab, hbc, hac]
  rw [adjCount_pair a c t, adjCount_pair a b (c :: t), adjCount_pair b c t]
  constructor <;> omega

/-- The sharp form of the same fact: the difference is in `{-1, 0, 1}`, so the count of a stream and the count after one deletion
    differ by at most one in either direction. This is the lemma a k-fold induction needs, and the induction itself is not written yet:
    the obstruction is the head junction, where `adjCount (a :: l')` and `adjCount (a :: l)` can differ by one even when the tails are
    identical, so a `Sublist` induction has to carry the prefix as context rather than assume it away. -/
theorem adjCount_delete_abs_le_one (a b c : A) (t : List A) :
    adjCount (a :: c :: t) + 1 ≥ adjCount (a :: b :: c :: t) ∧
      adjCount (a :: b :: c :: t) + 1 ≥ adjCount (a :: c :: t) :=
  adjCount_delete_bounds a b c t

/-- Two decided examples, so the theorem is visibly about concrete streams rather than about prose. -/
example : hasDoublet ([1, 2, 2, 5] : List Nat) = true := by decide

example : hasDoublet ([1, 2, 3, 5] : List Nat) = false := by decide

/-- **A relabelled alphabet does not move the count.** A monoalphabetic substitution is an injective map on runes, and
    injectivity is exactly what an adjacent pair's equality needs: `f a = f b ↔ a = b`. So the number of adjacent equal
    pairs is invariant under the whole substitution family, at any key, and the invariant is what the corpus's deficit is
    measured in - LP2 carries 86 doublets where any relabelling of its own English-frequency multiset carries roughly five
    times that (K-STAT-20). Stated here so the exclusion is a proof rather than a sweep: no substitution cipher can be the
    answer, and no key search over that family is worth running.

    The transposition family is *not* covered by this and must not be read as if it were: permuting positions changes which
    runes are adjacent, so the count can move. What excludes transposition is weaker and statistical - a permutation
    preserves the multiset, hence the expected count, and the corpus sits 5.2x below it (K-STAT-20). -/
theorem adjCount_map_of_injective {B : Type} [DecidableEq B] (f : A → B)
    (hf : ∀ a b, f a = f b → a = b) : ∀ l : List A, adjCount (l.map f) = adjCount l
  | [] => rfl
  | [_] => rfl
  | a :: b :: t => by
      have h : (f a = f b) = (a = b) :=
        propext ⟨fun hab => hf a b hab, fun hab => by rw [hab]⟩
      have ih : adjCount (f b :: List.map f t) = adjCount (b :: t) :=
        adjCount_map_of_injective f hf (b :: t)
      simp only [List.map_cons, adjCount, h]
      rw [ih]

end LP2
