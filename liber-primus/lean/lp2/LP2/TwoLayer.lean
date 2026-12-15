/-
  Composition: the one place where the proved pieces did not yet combine.

  The record now has three count facts and they were proved separately because they are about three different things:

    adjCount_map_of_injective   an injective relabelling leaves the count exactly where it was   (`Deletion.lean`)
    adjCount_delete_iter        a sublist carries at most 2 more per element in excess           (`DeletionIter.lean`)
    silentPrint_join_bound      silence is a filter, so it is a sublist and pays the same 2d      (`SilentJoin.lean`)

  A construction is allowed to use more than one of them - a deletion followed by a substitution, a threshold followed by a
  deletion, two deletions in series. `docs/LEAN-LOOP.md` called this the gap that V-TWOLAYER sits in: "two applications of
  a bounded map is a bounded map only if the bound is stated in the right variable". This file states it in the right
  variable and closes the gap, and the answer is that composition buys nothing:

    adjCount l + 2 * l'.length ≤ adjCount (l'.map f) + 2 * l.length      for any injective f and any l' ⊑ l

  so a two-layer construction faces exactly the floor a one-layer construction faces: at least 152 positions have to be
  deleted or silenced to take English's 389 adjacent repeats down to the corpus's 86, whether or not a substitution sits
  on top of it, and whether the layers are applied in one order or the other. Two deletions in series are one sublist, so
  they do not escape either: the bound is 2 per position removed, not 2 per layer.

  Footprints are printed in `Main.lean` with the rest.
-/
import LP2.DeletionIter
import LP2.SilentJoin

namespace LP2

variable {A : Type} [DecidableEq A]

/-- **Composition, in the right variable.** A sublist followed by an injective relabelling carries at most two more
    adjacent equal pairs per element in excess. The relabelling contributes nothing - that is `adjCount_map_of_injective` -
    so the whole bound belongs to the positions that were removed, which is the variable a construction is priced in. -/
theorem adjCount_comp_injective {B : Type} [DecidableEq B] (f : A → B)
    (hf : ∀ a b, f a = f b → a = b) {l' l : List A} (h : l'.Sublist l) :
    adjCount l + 2 * l'.length ≤ adjCount (l'.map f) + 2 * l.length := by
  rw [adjCount_map_of_injective f hf l']
  exact adjCount_delete_iter h

/-- The same for silence followed by a relabelling: the threshold and the substitution together cost exactly what the
    threshold costs alone. -/
theorem adjCount_silent_then_map {B : Type} [DecidableEq B] (p : A → Bool) (f : A → B)
    (hf : ∀ a b, f a = f b → a = b) (l : List A) :
    adjCount l + 2 * (l.filter p).length ≤ adjCount ((l.filter p).map f) + 2 * l.length :=
  adjCount_comp_injective f hf (List.filter_sublist (p := p) (l := l))

/-- Two deletions in series are one sublist, so a second layer does not double the price: the bound is two per position
    removed, not two per layer. -/
theorem adjCount_comp_two_sublists {l'' l' l : List A} (h₁ : l''.Sublist l') (h₂ : l'.Sublist l) :
    adjCount l + 2 * l''.length ≤ adjCount l'' + 2 * l.length :=
  adjCount_delete_iter (List.Sublist.trans h₁ h₂)

/-- **The two-layer incidence.** Whatever a construction is built from - deletions, a threshold, an injective
    substitution, or any chain of them - reaching the corpus's 86 adjacent repeats from the 389 English of its length
    carries needs at least 152 positions removed or silenced, 1.17 per cent of 12 956. Stated for the composed map, so
    V-TWOLAYER inherits the floor rather than being exempt from it. -/
theorem two_layer_incidence {B : Type} [DecidableEq B] (f : A → B) (hf : ∀ a b, f a = f b → a = b)
    {l' l : List A} (h : l'.Sublist l) (hsrc : adjCount l = 389) (htgt : adjCount (l'.map f) = 86) :
    152 ≤ l.length - l'.length := by
  have hb := adjCount_comp_injective f hf h
  omega

end LP2
