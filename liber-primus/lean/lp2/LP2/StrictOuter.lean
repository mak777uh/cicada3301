/-
  LP2 / StrictOuter.lean  --  the strict filter excludes a family, not a cipher.

  `Filter.lean` proves that a strict-filter keyskip cannot print two adjacent equal symbols. That
  statement is specialised in one respect: the candidate symbols come from a combiner applied to a
  plaintext list, `f : P → K → A`. The constructions this project still admits are not of that
  shape. A two-layer construction enciphers, filters, then enciphers again; the deletion
  constructions drop runes instead of skipping key symbols.

  What every such construction shares, when its *last* stage is a strict filter, is that the symbol
  the reader sees was accepted by a rule which forbids a repeat. So the honest general statement is
  about the rule and not about the cipher: give the filter any stream of candidate symbols
  whatsoever - produced by any function, any composition, any generator - and let it print only
  those candidates that differ from the symbol it printed before. The output never carries an
  adjacent equal pair.

  Consequences worth naming, because each is a family and not an instance:

    * `V-TWOLAYER` with a strict outer layer cannot print the corpus, whatever the inner layer does
      - including a deletion or a silent-symbol stage, which are the other two surviving classes;
    * any composition that ends in a strict filter collapses into the same exclusion, so the number
      of distinct families to sweep shrinks by their common tail;
    * what remains admissible is exactly the constructions whose *printed* symbol is not filtered
      for repeats: `V-DELETE`, `V-SILENT`, and a mechanism with no filter at all.

  This is the same proof idea as `go_noAdj` - the invariant is carried in the `prev` argument - with
  the cipher removed, and it is the reason the filter's exclusion does not depend on how the
  candidates are generated.
-/
import LP2.Filter

namespace LP2

variable {A : Type} [DecidableEq A]

/-- The strict printer: walk the candidates, print a candidate only if it differs from the previous
    printed symbol. The candidate list is arbitrary - nothing here knows or cares how it was made. -/
def strictPrint (l : List A) : Option A → List A
  | none =>
    match l with
    | [] => []
    | a :: t => a :: strictPrint t (some a)
  | some p =>
    match l with
    | [] => []
    | a :: t => if a = p then strictPrint t (some p) else a :: strictPrint t (some a)

/-- Whatever the candidates were, the strict printer's output carries no adjacent equal pair. -/
theorem strictPrint_noAdj (l : List A) : ∀ prev : Option A, NoAdjFrom prev (strictPrint l prev)
  | none => by
    cases l with
    | nil => simp [strictPrint, NoAdjFrom]
    | cons a t =>
      refine ⟨?_, strictPrint_noAdj t (some a)⟩
      intro x hx
      cases hx
  | some p => by
    cases l with
    | nil => simp [strictPrint, NoAdjFrom]
    | cons a t =>
      by_cases h : a = p
      · rw [strictPrint, if_pos h]
        exact strictPrint_noAdj t (some p)
      · rw [strictPrint, if_neg h]
        refine ⟨?_, strictPrint_noAdj t (some a)⟩
        intro x hx
        have hxp : x = p := by simpa using hx.symm
        subst hxp
        exact fun hcon => h hcon.symm

/-- The consequence used everywhere else: a stream with an adjacent equal pair is outside the range
    of every construction whose last stage is a strict filter. -/
theorem strictPrint_ne_of_doublet (C : List A) (hC : ¬ NoAdj C) (l : List A) :
    strictPrint l none ≠ C := by
  intro heq
  exact hC (heq ▸ strictPrint_noAdj l none)

/-- Two-layer shape, stated so that the inner stage is visibly arbitrary: `inner` may be a
    deletion, a silent-symbol pass, a keyskip, or anything else. If the outer stage is strict, the
    composite cannot print a stream that carries a doublet. -/
theorem twolayer_strict_outer_ne (C : List A) (hC : ¬ NoAdj C) (inner : List A)
    (g : List A → List A) (h : ∀ x : List A, g x = strictPrint (inner ++ x) none) : g [] ≠ C := by
  rw [h]
  exact strictPrint_ne_of_doublet C hC _

end LP2
