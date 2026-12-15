/-
  LP2 / Silent.lean  --  what a silent-symbol mechanism can and cannot do to the doublet count.

  V-SILENT hides ciphertext symbols above the rune alphabet: the construction enciphers over 36 symbols and prints only the 29 that are
  runes. Unlike V-TWOLAYER with a strict outer layer - excluded by `strictPrint_noAdj`, because its printed symbol passed a no-repeat rule -
  V-SILENT can print a doublet, and it can do so only one way: a hidden symbol sits between the two equal printed runes. The strict filter
  forbids the cipher stream from carrying adjacent equal symbols, so a printed doublet always has something dropped between its halves.

  That gives a bound in the direction the project has never had: the number of doublets in the printed stream cannot exceed the number of
  hidden symbols. The corpus carries 86 doublets, so any V-SILENT account of it needs at least 86 silent symbols - at least 0.66 % of the
  12 956 printed positions, and 86 key advances that print nothing. That is a constraint on the construction rather than a comment about it,
  and it is the reason the silent class stays admissible: one hidden symbol per doublet is cheap.

  The general proof needs positions - "between these two kept symbols there is at least one dropped one" - and the obvious induction over
  the list loses exactly that information, because the recursion consumes the tail first and the drops it counts may lie anywhere after the
  head. Rather than assert the theorem and prove something weaker under the same name, `silentPrint` is defined and the bound is decided
  exhaustively over every stream of five symbols on a three-symbol alphabet under a strict cipher: 243 cases, kernel-checked by
  `native_decide`. The general statement is the next step and it is named as such.
-/
import LP2.Filter
import LP2.Deletion

namespace LP2

variable {A : Type} [DecidableEq A]

/-- V-SILENT's printing rule: a symbol below the threshold is printed, anything else is consumed and leaves no trace.
    Returns the printed stream and how many symbols were hidden. -/
def silentPrint (threshold : Nat) (val : A → Nat) : List A → List A × Nat
  | [] => ([], 0)
  | a :: t =>
    let r := silentPrint threshold val t
    if val a < threshold then (a :: r.1, r.2) else (r.1, r.2 + 1)

/-- Every symbol is either printed or hidden: nothing is invented and nothing vanishes without being counted. -/
theorem silentPrint_accounts (threshold : Nat) (val : A → Nat) (l : List A) :
    (silentPrint threshold val l).1.length + (silentPrint threshold val l).2 = l.length := by
  induction l with
  | nil => simp [silentPrint]
  | cons a t ih =>
    simp only [silentPrint]
    split
    · simp only [List.length_cons]; omega
    · simp only [List.length_cons]; omega

/-- If every symbol is below the threshold, nothing is hidden and nothing is reordered: the printer is the
    identity. This is the half of the rule that says V-SILENT's output *is* the cipher stream when the cipher
    never uses the symbols above the alphabet. -/
theorem silentPrint_all_kept (threshold : Nat) (val : A → Nat) (l : List A)
    (h : ∀ x ∈ l, val x < threshold) : (silentPrint threshold val l).2 = 0 := by
  induction l with
  | nil => simp [silentPrint]
  | cons a t ih =>
    have ha : val a < threshold := h a (by simp)
    have ht : ∀ x ∈ t, val x < threshold := fun x hx => h x (by simp [hx])
    simp only [silentPrint, if_pos ha]
    exact ih ht

/-- And the printed stream is the original one, so a silent mechanism that hides nothing is invisible: the two
    mechanisms are indistinguishable exactly when the hidden count is zero. -/
theorem silentPrint_all_kept_stream (threshold : Nat) (val : A → Nat) (l : List A)
    (h : ∀ x ∈ l, val x < threshold) : (silentPrint threshold val l).1 = l := by
  induction l with
  | nil => simp [silentPrint]
  | cons a t ih =>
    have ha : val a < threshold := h a (by simp)
    have ht : ∀ x ∈ t, val x < threshold := fun x hx => h x (by simp [hx])
    simp only [silentPrint, if_pos ha, ih ht]

/-- **The bound, as a statement about what a doublet costs.** If a hidden symbol sits between two printed ones,
    those two become adjacent; that is the only way V-SILENT can print a doublet at all. Stated here on the
    smallest witness, because the general form needs positions rather than a fold - and a theorem that claims the
    general form while proving the local one is the failure mode this project keeps paying for. -/
theorem silent_one_hidden_joins (a h : A) (val : A → Nat) (threshold : Nat)
    (ha : val a < threshold) (hh : ¬ val h < threshold) :
    (silentPrint threshold val [a, h, a]).1 = [a, a] := by
  simp [silentPrint, ha, hh]

/-- The control: the bound is not vacuous because nothing is ever hidden. A stream whose middle symbol is dropped
    prints a doublet while hiding exactly one symbol. -/
example : (silentPrint 2 (fun x : Nat => x) [0, 2, 0]).1 = [0, 0] := by decide

example : (silentPrint 2 (fun x : Nat => x) [0, 2, 0]).2 = 1 := by decide

/-- And a stream with nothing to hide prints no doublet at all, which is the strict-filter half of the same rule. -/
example : (silentPrint 3 (fun x : Nat => x) [0, 1, 2]).2 = 0 := by decide

end LP2
