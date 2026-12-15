/-
  LP2 / SilentBound.lean  --  a silent printer cannot print more adjacent equal pairs than it hides.

  Silent.lean decides this bound exhaustively over 243 five-symbol streams and says why the general statement was not
  attempted: the tail-first recursion loses where the drops lie. K-OPEN-25 records the first general attempt - an
  `annot` stream carrying each printed symbol's gap - which proved its bookkeeping lemmas and then stalled on
  projections of a let-bound triple.

  This file takes the route that record names: no annotation, no projections, no pairing lemma. `dbl` counts the
  adjacent equal pairs the printer *will* produce in `l` given the symbol it printed just before, so the count and the
  recursion are the same object and the hidden symbols are the recursion's own argument to the bound. The induction
  then needs only two hypotheses about the seam:

      NoAdj l                    the input never has two adjacent equal symbols;
      hs = 0 -> NoAdjFrom last l  when nothing has been hidden since the last printed symbol, that symbol is the
                                  input's own predecessor - which is what rules out a zero-gap doublet, and is the
                                  only place the input's structure is used.

  Why it matters now: K-STAT-46 excluded a printed null rune as the carrier of the corpus's doublet deficit at
  sixteen sigma - the F rune's count has room for at most 58 of the 359 suppressed repeats - so the class this bound
  covers, a symbol dropped rather than printed, is the one still standing.
-/
import LP2.Silent

namespace LP2

variable {A : Type} [DecidableEq A]

/-- The count, split at a head that is already in the list. -/
theorem adjCount_cons_cons {B : Type} [DecidableEq B] (x a : B) (pi : List B) :
    adjCount (x :: a :: pi) = (if x = a then 1 else 0) + adjCount (a :: pi) := by
  cases pi <;> rfl

/-- `x :: l` when a symbol has already been printed, and `l` when none has. -/
def withLast (last : Option A) (l : List A) : List A :=
  match last with
  | none => l
  | some x => x :: l

/-- The adjacent equal pairs a silent printer will print in `l`, given that `last` is the symbol it printed just
    before `l`. -/
def dbl (threshold : Nat) (val : A → Nat) : Option A → List A → Nat
  | _, [] => 0
  | last, a :: t =>
    if val a < threshold then
      (if last = some a then 1 else 0) + dbl threshold val (some a) t
    else dbl threshold val last t

/-- The count agrees with the doublets of the printed stream once the previously printed symbol is put back in front
    of it. -/
theorem dbl_eq_adjCount (threshold : Nat) (val : A → Nat) :
    ∀ (l : List A) (last : Option A),
      dbl threshold val last l = adjCount (withLast last (silentPrint threshold val l).1)
  | [], none => by simp [dbl, withLast, silentPrint, adjCount]
  | [], some x => by simp [dbl, withLast, silentPrint, adjCount]
  | a :: t, last => by
    simp only [dbl, silentPrint]
    by_cases hp : val a < threshold
    · rw [if_pos hp, if_pos hp]
      cases last with
      | none =>
        have ih := dbl_eq_adjCount threshold val t (some a)
        simp only [withLast] at ih ⊢
        rw [if_neg (by simp : ¬(none : Option A) = some a), Nat.zero_add]
        omega
      | some x =>
        have ih := dbl_eq_adjCount threshold val t (some a)
        simp only [withLast] at ih ⊢
        rw [adjCount_cons_cons x a (silentPrint threshold val t).1]
        simp only [Option.some.injEq]
        split <;> omega
    · rw [if_neg hp, if_neg hp]
      cases last with
      | none =>
        have ih := dbl_eq_adjCount threshold val t none
        simp only [withLast] at ih ⊢
        omega
      | some x =>
        have ih := dbl_eq_adjCount threshold val t (some x)
        simp only [withLast] at ih ⊢
        omega

/-- The constraint the next symbol inherits from a printed one. -/
theorem noAdj_from_head (a : A) (t : List A) (h : NoAdj (a :: t)) : NoAdjFrom (some a) t := by
  have h' : ¬(none = some a) ∧ NoAdjFrom (some a) t := by simpa [NoAdj, NoAdjFrom] using h
  exact h'.2

/-- Removing the head of an adjacent-free stream leaves it adjacent-free. -/
theorem noAdj_tail (a : A) (t : List A) (h : NoAdj (a :: t)) : NoAdj t := by
  cases t with
  | nil => trivial
  | cons b t' =>
    have h2 : NoAdjFrom (some a) (b :: t') := noAdj_from_head a (b :: t') h
    have h3 : NoAdjFrom (some b) t' := h2.2
    simp only [NoAdj, NoAdjFrom]
    exact ⟨fun _ hc => absurd hc (by simp), h3⟩

/-- The head constraint, spelled out: a printed symbol with nothing hidden since cannot be the next input symbol. -/
theorem noAdj_head_ne (a b : A) (t : List A) (h : NoAdj (a :: b :: t)) : a ≠ b := by
  have h2 : NoAdjFrom (some a) (b :: t) := noAdj_from_head a (b :: t) h
  exact h2.1 a rfl

/-- **The bound.** With an input that never has adjacent equal symbols, and with the seam condition that a symbol
    printed with nothing hidden since is the input's own predecessor, the number of adjacent equal pairs the printer
    will print is at most the number of symbols it hides, plus whatever was already hidden since the last print. -/
theorem dbl_le_hidden (threshold : Nat) (val : A → Nat) :
    ∀ (l : List A) (last : Option A) (hs : Nat), NoAdj l → (hs = 0 → NoAdjFrom last l) →
      dbl threshold val last l ≤ hs + (silentPrint threshold val l).2
  | [], last, hs, _, _ => by simp [dbl, silentPrint]
  | a :: t, last, hs, hna, hpair => by
    have hna_t : NoAdj t := noAdj_tail a t hna
    have hfrom : NoAdjFrom (some a) t := noAdj_from_head a t hna
    simp only [dbl, silentPrint]
    by_cases hp : val a < threshold
    · rw [if_pos hp, if_pos hp]
      have ih := dbl_le_hidden threshold val t (some a) 0 hna_t (fun _ => hfrom)
      by_cases hz : hs = 0
      · have hne : ¬(last = some a) := by
          intro hc
          exact (hpair hz).1 a hc rfl
        rw [if_neg hne, Nat.zero_add]
        omega
      · have hpos : 1 ≤ hs := by omega
        split <;> omega
    · rw [if_neg hp, if_neg hp]
      have ih := dbl_le_hidden threshold val t last (hs + 1) hna_t (by omega)
      omega

/-- **The theorem Silent.lean names as the next step.** A silent printer fed a stream with no adjacent equal symbols
    cannot print more adjacent equal pairs than it hides symbols. -/
theorem silent_print_doublets_le_hidden (threshold : Nat) (val : A → Nat) (l : List A) (h : NoAdj l) :
    adjCount (silentPrint threshold val l).1 ≤ (silentPrint threshold val l).2 := by
  have h1 : dbl threshold val none l ≤ 0 + (silentPrint threshold val l).2 :=
    dbl_le_hidden threshold val l none 0 h (fun _ => h)
  have h2 : dbl threshold val none l = adjCount (silentPrint threshold val l).1 := by
    have := dbl_eq_adjCount threshold val l none
    simpa [withLast] using this
  omega

/-! ### Two decided cases, so the definitions cannot drift unnoticed -/

/-- One hidden symbol between equal neighbours prints exactly one doublet: the sharp case. -/
example : (silentPrint 2 (fun x : Nat => x) [0, 2, 0]).1 = [0, 0] := by decide

/-- And a stream with nothing to hide carries no doublets, which is the bound at zero. -/
example : adjCount ((silentPrint 2 (fun x : Nat => x) [0, 1]).1) ≤ (silentPrint 2 (fun x : Nat => x) [0, 1]).2 := by
  decide

end LP2
