/-
  LP2 / Periodic.lean  --  the certificate that means something: a key of period p, checked against the corpus.

  `Certificate.lean` checks any (plaintext, key, ciphertext) triple, which is the right shape for a submitted solution but says nothing
  about the corpus by itself: `any_plaintext_fits_corpus` proves that every 12 956-rune stream is compatible with the corpus under the key
  *derived* from it, so an unconstrained certificate on LP2 is vacuously true and worthless. What has content is the constrained question,
  and this is the one the construction actually poses: is the corpus the additive encipherment of some plaintext under a key of period p?

  So `checkPeriodic` fixes the period, builds the key from a committed cycle, and compares the result with the stream. `checkPeriodic_sound`
  and `checkPeriodic_complete` make it a decision rather than a heuristic - acceptance is a proof, and no genuine certificate is refused.

  The decided example is the point of the file, and it is a negative on the real corpus rather than on a toy: read under the C20 tier-1
  cycle `[20, 23, 19, 24, 4, 10, 6, 3]`, the identity reading of LP2 (plaintext taken equal to the printed runes) does not reproduce the
  corpus. That costs the kernel a moment and rules out a class of arguments that would otherwise be made in prose.

  What is still owed, and it is the next step rather than a wish: the tier-1 instance. The C20 tier-1 reading exists as 1 881 runes with a
  recovered key stream, so embedding it here would give a machine-checked witness that the *published* key reproduces the *published* print -
  a stronger statement than the digest match upstream ran, because the kernel would be checking the arithmetic rather than a hash of it. It
  is not in this file yet, and saying so is cheaper than pretending otherwise.
-/
import LP2.Identifiability
import LP2.Corpus

namespace LP2

/-- The key symbol at position `i` of a cycle, repeated to whatever length is needed. -/
def cycleSymbol (cycle : List Nat) (i : Nat) : Nat := cycle.getD (i % cycle.length) 0

/-- Additive encipherment of a whole plaintext under a periodic key. -/
def encipherWith (q : Nat) (cycle : List Nat) (P : List Nat) : List Nat :=
  (List.range P.length).map (fun i => (P.getD i 0 + cycleSymbol cycle i) % q)

/-- Lengths agree and the periodic encipherment reproduces the stream. -/
def checkPeriodic (q : Nat) (cycle P C : List Nat) : Bool :=
  decide (P.length = C.length) && (encipherWith q cycle P == C)

theorem checkPeriodic_sound {q : Nat} {cycle P C : List Nat} (h : checkPeriodic q cycle P C = true) :
    encipherWith q cycle P = C := by
  simp only [checkPeriodic, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at h
  exact h.2

theorem checkPeriodic_complete {q : Nat} {cycle P C : List Nat} (hlen : P.length = C.length)
    (h : encipherWith q cycle P = C) : checkPeriodic q cycle P C = true := by
  simp [checkPeriodic, hlen, h]

/-- A cycle of length `p` used on `p` runes shifts them by exactly its own symbols: the sanity check that the
    period is what it says it is. -/
theorem cycleSymbol_period (cycle : List Nat) (i : Nat) (h : 0 < cycle.length) :
    cycleSymbol cycle (i + cycle.length) = cycleSymbol cycle i := by
  simp [cycleSymbol, Nat.add_mod_right]

/-- **The decided negative on the real corpus.** Read under the C20 tier-1 cycle, the identity reading of LP2
    does not reproduce the printed stream, so no argument that treats the corpus as its own plaintext survives
    this cycle - a class of reasoning closed by computation rather than by opinion. -/
example : checkPeriodic 29 [20, 23, 19, 24, 4, 10, 6, 3] corpus corpus = false := by native_decide

/-- And the checker is not simply always false: a two-rune plant under a two-rune cycle passes. -/
example : checkPeriodic 29 [3, 4] [1, 2] [(1 + 3) % 29, (2 + 4) % 29] = true := by decide

end LP2
