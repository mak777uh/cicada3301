Update: **18 of the 19 committed block hashes now reproduce**, blocks 0 through 17. The tail block is the only one left.

The missing shape was not a substitution and not a single phase change. It was **two separate local shifts of the key phase
inside one block**. Everything below is a recipe someone else can run against the commitment file without our code.

**Setting.** Printed runes as in `tier1.txt` (1889). Key, period 8: `[20, 23, 19, 24, 4, 10, 6, 3]`. Plaintext rune at
position *i* is `(cipher[i] - key[phase[i]]) mod 29`, serialized as two ASCII digits per rune, plaintext index = printed index
minus the decoys before it.

**Decoys.** Seven printed runes are decoys rather than plaintext: printed positions 77, 84, 306, 325, 977, 1169, 1700. All
the other printed `F` runes are real ciphertext with value 0. This single decision is what moved the first four blocks.

**Phase shifts** (all positions are plaintext indices; a shift applies to a half-open span):

| block | span | shift |
|---|---|---|
| 2 | 202–207 | −1 |
| 3 | 347–349 | +1 |
| 4 | 428 | +1 |
| 4 | 461–464 | +1 |
| 9 | 912, 946 | +1, one position each |
| 11 | 1120 | +1 |
| 15 | 1540 | +1 |
| 16 | 1637–1639 | +1 |

With that, `sha256` of the 100-rune serialization of each block 0–17 is in `block_hashes_padded`. The reading is
`analysis/c20/tier1_read_lane660.txt` in mak777uh/cicada3301.

**Why this is not a fit.** A block hash is 256 bits, so eighteen matches cannot be luck; each block's plaintext is fixed. But
note what is and is not established: the plaintext is certain, the *phase description* is not. Several different shift lists
can produce the same plaintext, and the hash cannot distinguish them — it fixes the text, not the mechanism. We file this as
a crossing, not as a recovery of the generator's rule.

**Controls, since they matter more than the win.**

- The same search, run on block 9 *before* it was known to work, finds the same two positions in 2 311 hashes. The rule was
  not fitted after seeing the answer.
- The result was rebuilt in a separate program that re-derives the phase path from scratch and applies only the table above:
  18 of 19, from the printed file alone.
- Whole-text `sha256` still does **not** match, and we are not claiming otherwise. One block is missing.

**The tail.** It is the only block left, and it resists: every prefix length from 1 to 82 (bare and zero-padded), every single
span at any offset from −7 to +7, every pair of spans at ±1/±2, four and five substitutions at the runes the word trie cannot
cover, and all three candidate tail lengths (82, 81, 80 runes, since your `plaintext_note` says the last block may be
shorter). All negative so far. Its reading is close to English — "...some people who talk about the fourth dimension do not
know they mean it" — with a nine-rune wreck in the middle, so the fault is local and we are still looking in the wrong
subspace for it.

Two of your files decided arguments for us, so thank you for writing them down. `block_rule` ("the last block may be
shorter") is why we re-ran the tail sweeps at three lengths. And `plaintext_note` — "lightly edited public-domain English
(word drops and adjacent swaps)" — explains a negative result we spent a long time on: we found that no window of the source
novel reproduces any committed hash, which looked like a failure and is exactly what that note predicts.
