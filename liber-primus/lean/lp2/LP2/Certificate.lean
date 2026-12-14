/-
  LP2 / Certificate.lean  --  a solution is a certificate the kernel can check, not a paragraph.

  The project's oracle adjudicates a candidate by statistics: a score, a null, a threshold, a
  decision written down in prose. That is the right instrument for deciding whether a key *looks*
  right on 12 956 runes. It is the wrong instrument for the one question that matters after a
  candidate appears - whether the claimed key stream reproduces the printed stream exactly - and
  the difference between those two questions is why a solve can be argued about at all.

  So the exact question is formalised here, in the same arithmetic the decoders use: given a
  candidate key stream, a candidate plaintext, and the corpus, is the corpus literally
  `encList q P K`? `checkTriple` answers it; `checkTriple_sound` says a `true` answer is a proof
  that the encipherment reproduces the stream, and `checkTriple_complete` says the checker never
  rejects a genuine certificate. Both directions matter: a checker that only rejects is as
  uninformative as an oracle that only accepts.

  What this does NOT do is decide whether a plaintext is meaningful. `any_plaintext_fits_corpus`
  already says every 12 956-rune stream is compatible with the corpus under some key, so
  certificate-checking settles consistency and nothing else. The meaning question stays where it
  belongs - with the language model, the null and the probes - and this file exists so that the
  consistency question stops being prose.
-/
import LP2.Identifiability

namespace LP2

/-- Lengths agree and the additive encipherment reproduces the stream exactly. -/
def checkTriple (q : Nat) (P K C : List Nat) : Bool :=
  decide (P.length = K.length) && decide (encList q P K = C)

theorem checkTriple_sound {q : Nat} {P K C : List Nat} (h : checkTriple q P K C = true) :
    encList q P K = C := by
  simp only [checkTriple, Bool.and_eq_true, decide_eq_true_eq] at h
  exact h.2

theorem checkTriple_complete {q : Nat} {P K C : List Nat} (hlen : P.length = K.length)
    (h : encList q P K = C) : checkTriple q P K C = true := by
  simp [checkTriple, hlen, h]

/-- The certificate form a solver would submit: the key stream that turns the corpus into the
    claimed plaintext. `checkSolution` accepts it iff the arithmetic reproduces the corpus. -/
def checkSolution (q : Nat) (P C : List Nat) : Bool :=
  checkTriple q P (keyFor q P C) C

/-- A checker that cannot accept a genuine certificate, or whose acceptance proves nothing. -/
theorem checkSolution_sound {q : Nat} {P C : List Nat} (h : checkSolution q P C = true) :
    encList q P (keyFor q P C) = C :=
  checkTriple_sound h

/-- And it accepts every genuine one, so a refusal means the candidate is wrong rather than the
    checker being too strict. -/
theorem checkSolution_complete {q : Nat} {P C : List Nat} (hq : 0 < q) (hlen : P.length = C.length)
    (hP : ∀ x ∈ P, x < q) (hC : ∀ x ∈ C, x < q) : checkSolution q P C = true :=
  checkTriple_complete (by simp [keyFor_length, hlen]) (key_for_plain q hq P C hlen hP hC)

/-! ### Two decided examples, so the definitions cannot drift unnoticed -/

/-- Round trip on a two-rune stream. -/
example : checkTriple 29 [1, 2] [3, 4] [(1 + 3) % 29, (2 + 4) % 29] = true := by decide

/-- A wrong key stream is rejected, which is the half that makes the checker worth having. -/
example : checkTriple 29 [1, 2] [3, 4] [(1 + 4) % 29, (2 + 4) % 29] = false := by decide

end LP2
