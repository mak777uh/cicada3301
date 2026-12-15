/-
  The iterated deletion bound, and the reason it needs a different definition rather than a longer proof.

  `Deletion.lean` proves the local fact: one deletion moves the count of adjacent equal pairs by at most one, and its own
  comment says why the k-fold version is not written - the head junction. If a prefix is fixed outside the induction,
  then `adjCount (a :: l')` and `adjCount (a :: l)` can differ by one even when the tails are identical and the same
  elements were removed, because the pair straddling the junction is decided by the head. So the induction cannot assume
  the prefix away.

  The fix here is to carry the prefix inside the counted object: `adjCountFrom prev l` counts the adjacent equal pairs of
  the stream plus the junction between `prev` and the head of `l`. With the junction counted, the shared-head case of a
  `Sublist` induction has the same junction on both sides, that term cancels, and the induction goes through. The bound
  is stated additively (`c l + 2 * l'.length ≤ c l' + 2 * l.length`), because a statement about `Nat` subtraction costs
  more arithmetic than it explains.

  What it buys is the statement `docs/LEAN-LOOP.md` asks for, with a number attached: d deletions move the count by at
  most 2d, so reaching the corpus's 86 doublets from the 389 that English of its length carries (K-INST-355) needs at
  least 152 positions touched - 1.17 per cent of 12 956 - and any V-DELETE fit whose rate is below that incidence cannot
  reach the corpus's count whatever else it does. The one-deletion bound of `adjCount_delete_bounds` gives 303 positions
  (2.34 per cent); the two differ by exactly the slack a chain of deletions can share.
-/
import LP2.Deletion

namespace LP2

variable {A : Type} [DecidableEq A]

/-- The junction between a prefix and the head of a stream: one if they agree, none if the prefix is absent. Kept as its
    own definition so that the equations of `adjCountFrom` below are clean matches on the list alone. -/
def junction : Option A → A → Nat
  | none, _ => 0
  | some a, b => if a = b then 1 else 0

/-- The count of adjacent equal pairs, with the junction to a prefix made part of the counted object. `none` means the
    stream has no predecessor, which reproduces `adjCount` exactly. -/
def adjCountFrom : Option A → List A → Nat
  | _, [] => 0
  | prev, b :: t => junction prev b + adjCountFrom (some b) t

/-- An indicator is at most one. -/
theorem ite_eq_one_le (a b : A) : (if a = b then 1 else 0) ≤ 1 := by
  by_cases h : a = b <;> simp [h]

/-- The junction contributes at most one, whatever the prefix and the head. -/
theorem junction_le_one (prev : Option A) (b : A) : junction prev b ≤ 1 := by
  cases prev with
  | none => simp [junction]
  | some a => exact ite_eq_one_le a b

/-- The plain count is the contextual count with no predecessor: the bridge that lets the bound below be quoted about
    `adjCount`. -/
theorem adjCount_eq_adjCountFrom_none : ∀ l : List A, adjCount l = adjCountFrom none l
  | [] => rfl
  | [_] => rfl
  | a :: b :: t => by
      rw [adjCount_pair a b t, adjCount_eq_adjCountFrom_none (b :: t)]
      simp [adjCountFrom, junction, ite_eq_one_le]

/-- The junction a prefix can add is at most one beyond the junction any other prefix adds: the whole of the slack the
    skipped-head case needs. -/
theorem adjCountFrom_head_le (prev : Option A) (a : A) (l : List A) :
    adjCountFrom (some a) l ≤ adjCountFrom prev l + 1 := by
  cases l with
  | nil => simp [adjCountFrom]
  | cons b t =>
      have h1 : junction (some a) b ≤ junction prev b + 1 := by
        have := junction_le_one (some a) b
        omega
      simp only [adjCountFrom]
      omega

/-- A junction count never exceeds the number of positions: one junction per element. -/
theorem adjCountFrom_le_length (prev : Option A) : ∀ l : List A, adjCountFrom prev l ≤ l.length
  | [] => by simp [adjCountFrom]
  | b :: t => by
      have h1 := junction_le_one prev b
      have ih := adjCountFrom_le_length (some b) t
      simp only [adjCountFrom, List.length_cons]
      omega

/-- **The iterated bound.** A stream that contains another as a sublist carries at most two more adjacent equal pairs for
    every element it carries in excess - a statement about a construction that deletes positions rather than about a
    position. -/
theorem adjCountFrom_sublist_bound (prev : Option A) (l' l : List A) (h : l'.Sublist l) :
    adjCountFrom prev l + 2 * l'.length ≤ adjCountFrom prev l' + 2 * l.length := by
  induction l generalizing l' prev with
  | nil =>
      cases h with
      | slnil => simp [adjCountFrom]
  | cons a t ih =>
      cases l' with
      | nil =>
          have hlen := adjCountFrom_le_length prev (a :: t)
          have hlen' : adjCountFrom prev (a :: t) ≤ t.length + 1 := by simpa using hlen
          simp only [List.length_nil]
          omega
      | cons b l₁ =>
          cases h with
          | cons a' h₁ =>
              have ih' := ih (prev := some a) (l' := b :: l₁) h₁
              have e₂ : adjCountFrom (some a) (b :: l₁) = junction (some a) b + adjCountFrom (some b) l₁ :=
                rfl
              have hsum : junction prev a + junction (some a) b ≤ junction prev b + 2 := by
                have ha := junction_le_one prev a
                have hab := junction_le_one (some a) b
                have hb := junction_le_one prev b
                omega
              simp only [List.length_cons] at ih' ⊢
              rw [e₂] at ih'
              simp only [adjCountFrom] at ih' ⊢
              omega
          | cons_cons a' h₁ =>
              have ih' := ih (prev := some a) (l' := l₁) h₁
              simp only [List.length_cons] at ih' ⊢
              simp only [adjCountFrom] at ih' ⊢
              omega

/-- The bound in the form the record quotes, about the plain count: `l'` is what survives when `d` positions of `l` are
    deleted, so `adjCount l ≤ adjCount l' + 2 d`. -/
theorem adjCount_delete_iter {l' l : List A} (h : l'.Sublist l) :
    adjCount l + 2 * l'.length ≤ adjCount l' + 2 * l.length := by
  rw [adjCount_eq_adjCountFrom_none l, adjCount_eq_adjCountFrom_none l']
  exact adjCountFrom_sublist_bound none l' l h

/-- The incidence law as arithmetic about the numbers this record measured: English of the corpus's length carries 389
    adjacent repeats (K-INST-355) and the corpus carries 86, so a deletion mechanism must destroy 303, at most 2 per
    deleted position, hence it must touch at least 152 positions - 1.17 per cent of 12 956. -/
theorem delete_iter_incidence {l' l : List A} (h : l'.Sublist l) (hsrc : adjCount l = 389) (htgt : adjCount l' = 86) :
    152 ≤ l.length - l'.length := by
  have hb := adjCount_delete_iter h
  omega

end LP2
