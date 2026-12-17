/-
  LP2 / Doublet.lean  --  the bookkeeping that makes the doublet rate a measurement of the filter and of nothing else.

  The corpus carries 86 adjacent equal runes in 12 955 adjacent pairs (0.664 per cent) where a uniform stream over 29 symbols carries
  446.7, and `K-INST-335` concluded that an additive stream cannot produce that on the key side. The conclusion is right, but the argument
  had been a fitted simulation: the encoder was run at a chosen suppression and the corpus was compared with it. This file supplies the
  part of the argument that is not stochastic at all, so that the fitted number can be replaced by an identity.

  Model. At each position the encoder draws key symbols in order and prints the last one. A draw is *rejected* exactly when it would print
  the previously printed symbol - that is the filter's own condition, and it is what a "fire" consists of. So one position is completely
  described by a pair `(k, last)`: the number of rejected draws `k` and the symbol finally printed. Every rejected draw equals the previous
  printed symbol, by the rule.

  What follows, and is proved below:

    * `hits_eq_fires_add_doublets`  the number of draws that print the previous symbol equals the number of fires plus the number of
                                    doublet positions - an identity, no probability, no simulation;
    * `draws_eq_length_add_fires`   the total number of draws equals the number of positions plus the number of fires, which is what makes
                                    the key stream's consumption computable from the corpus alone;
    * `doublet_iff_hit`             a position is a doublet exactly when its final draw is a hit.

  Why the identity matters. Each draw is `(plaintext + key) mod 29`, so with a uniform key it prints a given symbol with probability
  1/29 *whatever the plaintext is* - so the expected number of hits is `draws/29` and does not depend on the plaintext in any way.
  Substituting both identities gives

        hits/29 = fires + doublets,    draws = positions + fires

  which solves to `fires = (positions - 29 * doublets) / 28` and, once the geometric series of a repeated hit is summed, to

        P(doublet) = (1/29) * (1 - s) / (1 - s/29),      s = (1 - 29 P) / (1 - P)

  with `s` the suppression. The closed form is verified numerically in `analysis/lane_916_doublet_law.py`, which also inverts it on the
  corpus: 86 doublets in 12 955 pairs give `s = 0.8128`. The identity is what makes that a *measurement* rather than a fit, and it is why
  no decode can be confirmed by the doublet deficit: the deficit is a function of the filter alone.
-/

namespace LP2

/-- One encoder position: `k` rejected draws, then `last`, the symbol actually printed. -/
abbrev Pos := Nat × Nat

/-- The previously printed symbol, and a trace of positions, give the number of draws that printed that symbol. -/
def hitsOf (prev : Nat) : List Pos → Nat
  | [] => 0
  | (k, last) :: rest => k + (if last = prev then 1 else 0) + hitsOf prev rest

/-- Rejected draws: every one of them printed the previous symbol, by the filter's rule. -/
def firesOf : List Pos → Nat
  | [] => 0
  | (k, _) :: rest => k + firesOf rest

/-- Positions whose final draw printed the previous symbol: the ciphertext's doublets. -/
def doubletsOf (prev : Nat) : List Pos → Nat
  | [] => 0
  | (_, last) :: rest => (if last = prev then 1 else 0) + doubletsOf prev rest

/-- Draws consumed, which is one per position plus one per rejected draw. -/
def drawsOf : List Pos → Nat
  | [] => 0
  | (k, _) :: rest => (k + 1) + drawsOf rest

/-- The identity: hits are fires plus doublets, with nothing left over. -/
theorem hits_eq_fires_add_doublets (prev : Nat) (t : List Pos) :
    hitsOf prev t = firesOf t + doubletsOf prev t := by
  induction t with
  | nil => simp [hitsOf, firesOf, doubletsOf]
  | cons p rest ih =>
    obtain ⟨k, last⟩ := p
    simp only [hitsOf, firesOf, doubletsOf]
    omega

/-- Total draws are positions plus fires, so key consumption is computable from the printed text and the fire count. -/
theorem draws_eq_length_add_fires (t : List Pos) :
    drawsOf t = t.length + firesOf t := by
  induction t with
  | nil => simp [drawsOf, firesOf]
  | cons p rest ih =>
    obtain ⟨k, last⟩ := p
    simp only [drawsOf, firesOf, List.length_cons]
    omega

/-- A position is a doublet exactly when its final draw is a hit. -/
theorem doublet_iff_hit (prev : Nat) (_k last : Nat) :
    (if last = prev then 1 else 0) = 1 ↔ last = prev := by
  by_cases h : last = prev
  · simp [h]
  · simp [h]

/-- Every doublet costs at least one fire-free draw, so the number of doublets can never exceed the number of draws. -/
theorem doublets_le_draws (prev : Nat) (t : List Pos) : doubletsOf prev t ≤ drawsOf t := by
  induction t with
  | nil => simp [doubletsOf, drawsOf]
  | cons p rest ih =>
    obtain ⟨k, last⟩ := p
    simp only [doubletsOf, drawsOf]
    split <;> omega

/-- The linear consequence of the two counting identities, stated without division: with uniform keys the expected number of hits is
    `draws / 29`, so `28 * fires + 29 * doublets = positions` holds in expectation - the form in which the corpus can be read for the
    fire count without ever observing a fire. -/
theorem fires_from_doublets (positions fires doublets : Nat)
    (hhits : 29 * (fires + doublets) = positions + fires) :
    28 * fires = positions - 29 * doublets := by
  omega


/-! ### The bridge to the difference spectrum

  A ciphertext doublet at a position says something about the *plaintext difference* and the *key difference*, and nothing else: if the
  printed symbols are `p + k` and `q + l`, they are equal exactly when `p - q ≡ l - k (mod 29)`. The count of doublets is therefore a count
  of matches between two difference spectra, which is what puts the circulant algebra of `analysis/lane_917` on a proved footing. -/
/-- Two printed symbols coincide exactly when the plaintext difference equals the negated key difference.  All four symbols are runes,
    so all four are below 29. -/
theorem doublet_iff_difference_match {p q k l : Nat} (hp : p < 29) (hq : q < 29) (hk : k < 29) (hl : l < 29) :
    ((p + k) % 29 = (q + l) % 29) ↔ ((p + 29 - q) % 29 = (l + 29 - k) % 29) := by
  constructor <;> intro h <;> omega

/-- The same statement in the form the spectrum uses: a doublet forces the plaintext difference into the single residue class that the
    key difference names. -/
theorem doublet_forces_difference {p q k l d : Nat} (hp : p < 29) (hq : q < 29) (hk : k < 29) (hl : l < 29) (_hd : d < 29)
    (hkey : (l + 29 - k) % 29 = d) (h : (p + k) % 29 = (q + l) % 29) :
    (p + 29 - q) % 29 = d := by
  have := (doublet_iff_difference_match hp hq hk hl).mp h
  omega

end LP2
