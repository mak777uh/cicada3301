# PREREG — repaired periodic keys: reach of the lag statistics, and exhaustive periods 1–5

**Status:** written in our tree on 2026-12-15 before the sweep below was run, and reproduced here unchanged apart from this sentence, because the
public conventions ask for a preregistration and the honest way to supply one after the fact is to say which part predates the output. The
hypotheses, the statistic, the null and the hit criterion did predate it; this file's wording did not.

## Hypothesis

The corpus's lag profile is flat at every lag (IoC·29 = 0.99987 at lag 1, 0.02982–0.03773 across lags 2–64), and that flatness has been read as
excluding a periodic key. For an *unrepaired* Vigenère that reading is correct: positions i and i+p share a key index, so the lag-p IoC sits near
the plaintext's. Under the repair the key does not advance at a fire, so the phase drifts and, after ~360 fires, most pairs at lag p no longer share
a key index.

**H1 (the premise to test):** the repair destroys the lag-p signal, so a repaired periodic key is invisible to every lag statistic, and the class has
to be closed by enumeration rather than by statistics.
**H2 (the consequence):** if H1 is false — let us say the signal is thinned, not destroyed — then the existing lag negatives already cover the class
out to some reach `p_max`, and the enumeration only matters above it.

## Statistic

Two, one per hypothesis.

1. **Retained lag-p signal.** For a plant enciphered with a period-p key, the lag-p IoC·29 with and without the repair, on the same plaintext and the
   same key. Reported as a ratio and as the z of each arm against the iid expectation.
2. **Exhaustive enumeration.** For period p, all `29^p` keys scored with the repair carried in the decoder's state; a key survives if its path never
   needs a plaintext value outside 0–28 (which in Gematria is no constraint at all) and its score stays finite. Reported per period: keys, seconds,
   survivors with their scores.

## Null

For the ratio in (1): the iid expectation 1/29 = 3.45 % per lag, and the same statistic on the same plant with the repair switched off, so the plant
supplies its own control. For (2): a survivor is its own null — there is no threshold to calibrate, because the class is enumerated exhaustively and a
finite score is a witness. The threshold question is only whether the *decoder* has power, which is answered by the plants below.

## Positive control (plant), required before any negative is read

Plants are enciphered from English with a known key and the repair switched on, then swept with the same driver. A plant must be recovered, i.e. its
own key must survive with a finite score. Plants are run at every period swept, plus one whose key has adjacent repeats (`3,3,7,11,11,11,19`) so that
multi-fire positions actually occur.

## What counts as a hit

- **(1)** a retained-signal ratio above ~0.5 at the reach lag with the plant's own unrepaired arm as reference — that would make H1 false.
- **(2)** any surviving key at any period, which is a candidate decode and gets adjudicated as plaintext.

## Corpus

The pinned unsolved block: runes in Gematria order, `%` between pages, cut at 12 956 runes, SHA-256 of the comma-joined indices
`023312066df471005264b9cbe7997cb77d2a9a6a2dc9b3316d22674023af1585`. The script prints the hash of what it loaded and flags a mismatch, because the
first version of this work was run on a 13 875-rune internal transcript and that difference is exactly the kind of thing that makes a negative
irreproducible.

## Honest scope

- **English only.** The plaintext model is a trigram model over a public-domain English text; a non-English plaintext is not covered by this lane and
  the negative says so.
- **At most 3 fires at a position.** The encoder's own loop allows more, but each extra fire needs an extra repeated key symbol; the
  `multi_fire_positions` count in each plant says how often that actually happens.
- **Periods above 5 are not covered.** The enumeration grows by 29× per step; above the reach measured in (1) only enumeration speaks, and this lane
  does not reach there.
