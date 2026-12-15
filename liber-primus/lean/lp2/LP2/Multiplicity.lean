/-
  LP2 / Multiplicity.lean  --  why a fire of multiplicity k needs k equal key symbols.

  This turns K-INST-368 into a theorem.  Under the soft repair the encoder redraws while the candidate
  cipher symbol equals the previous printed one, and every rejected draw uses the *same* plaintext
  symbol with the next key symbol.  A draw is determined by (plaintext, key symbol) alone, so every draw
  that prints the same symbol must have used congruent key symbols modulo the alphabet size - 29 for LP2,
  written out rather than abbreviated so that arithmetic can see the numeral.

  Consequences, all below:

    * `fire_key_congruent`   two draws that print the same target use congruent key symbols;
    * `fire_chain_congruent` every key symbol of one fire chain is congruent to every other;
    * `fire_twice_needs_repeat` a chain of two draws forces an adjacent repeat in the key stream, so a key
      with no two consecutive equal symbols can never fire twice at one position.

  Why it matters.  The screens that search key space (analysis/lane_816, lane_817, lane_819) allow at
  most `k` fires per position, and this is the bound on `k`.  A decoder that allows more is looser than
  the construction permits; one that allows fewer can be wrong about a key with repeated symbols.  The
  measured counterpart is EXP-730: a plant keyed [3,3,7,11,11,11,19] at s = 0.95 fails a decoder that
  allows two fires at a position and survives one that allows three, matching its run of 11s.
-/

namespace LP2

/-- Two draws that print the same target from the same plaintext must use congruent key symbols.

    Both hypotheses are the encoder's own condition: the draw `p + k` printed the symbol `t`. -/
theorem fire_key_congruent {p a b t : Nat} (ha : (p + a) % 29 = t % 29) (hb : (p + b) % 29 = t % 29) :
    a % 29 = b % 29 := by
  have h : (p + a) % 29 = (p + b) % 29 := by rw [ha, hb]
  omega

/-- Every key symbol a single fire chain consumes is congruent to every other.

    The chain is the list of key symbols actually drawn at one position, and the hypothesis is that each
    of them printed the previous printed symbol - which is exactly what makes the encoder redraw. -/
theorem fire_chain_congruent {p t : Nat} (ks : List Nat)
    (h : ∀ k ∈ ks, (p + k) % 29 = t % 29) :
    ∀ a ∈ ks, ∀ b ∈ ks, a % 29 = b % 29 := by
  intro a ha b hb
  exact fire_key_congruent (h a ha) (h b hb)

/-- If two key symbols are distinct modulo the alphabet, no two draws can both print the same symbol:
    the encoder cannot have fired twice across them. -/
theorem fire_twice_needs_repeat {p t a b : Nat} (hdiff : a % 29 ≠ b % 29) :
    ¬ ((p + a) % 29 = t % 29 ∧ (p + b) % 29 = t % 29) := by
  intro h
  exact hdiff (fire_key_congruent h.1 h.2)

end LP2
