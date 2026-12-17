# The mathematics of LP2, in one file

Every closed form, theorem, bound and estimator bar this campaign rests on, with its derivation, the file that proves or computes it, the
ledger id that carries it, and - where it is cheap - the number recomputed on the spot rather than quoted. Two marks are used throughout and
they mean different things:

- **recomputed** - the number below was produced by `analysis/lane_936_math_dossier.py` in this run; rerun it and you should get the same digits.
- **recorded** - the number comes from the artifact named beside it and was not recomputed here. Check the artifact, not this file.

```
python analysis/lane_936_math_dossier.py     # every recomputed number in this document, ~30 s
python analysis/map_ledger.py check          # the ledger's own consistency: zero problems over 1 518 records
python analysis/corpus_canonical.py          # the corpus, asserted: 12 956 runes, 86 doublets, or it refuses to load
```

The corpus is LP2: 12 956 runes over a 29-symbol alphabet, 55 pages, read through `analysis/corpus_canonical.py`, which raises rather than
loads if the transcription is not the one every count in the ledger is stated for. Nothing in this document is measured on any other text.

---

## 1. The object: one parameter, and it is the filter's

### 1.1 The repair law

Write the encoder as: draw the plaintext, and if the next symbol would repeat the printed one, delete it with probability $s$ - the book's own
filter, strength one free parameter. Printing is then a thinning of the plaintext, and the printed stream's adjacent-repeat rate is

$$\rho(s) = \frac{1}{29}\cdot\frac{1-s}{1-s/29}$$

**Derivation.** A plaintext symbol repeats the symbol before it with probability $1/29$. The filter deletes a repeat with probability $s$ and
keeps it with probability $1-s$, so repeats survive at $(1/29)(1-s)$ per plaintext position, while positions survive at $1-s/29$ per plaintext
position - a position is lost only when it repeats and the filter fires. Printing is a thinning, so the rate per *printed* pair is the ratio:

$$\rho(s) = \frac{(1/29)(1-s)}{1-s/29}$$

Equivalently, the encoder's plaintext was longer than its output by $1/(1-s/29)$ = 1.028 at the fitted strength: about 13 320 plaintext runes
for the 12 956 printed. The check below is that a simulation of that mechanism reproduces both the rate and the length ratio.

**Recomputed** (319,992 printed pairs per row, 320,000 plaintext runes simulated):

| $s$ | law $\rho(s)$ | simulation | z |
|---|---|---|---|
| 0.000 | 0.03448 | 0.03449 | +0.02 |
| 0.500 | 0.01754 | 0.01728 | -1.14 |
| 0.807 | 0.00685 | 0.00684 | -0.05 |
| 0.950 | 0.00178 | 0.00168 | -1.39 |

### 1.2 Inverting it on the corpus

With $\rho$ measured on the corpus, $s = \dfrac{1-29\rho}{1-\rho}$.

**Recomputed:** 86 adjacent repeats in 12,955 pairs, $\rho$ = 0.00664, $s$ = **0.81288** [0.76878, 0.84858] (Wilson interval on $\rho$, propagated).
The ledger records the interval as [0.77315, 0.85251] from a block bootstrap; the two intervals agree to two decimals, not three: 0.76878 against 0.77315 and 0.84858 against 0.85251 differ in the third.
Carried in the ledger as `K-INST-419`. An iid stream would print 446.7 repeats where the corpus prints 86.

### 1.3 What the object is, in one sentence

The corpus is a **symmetric random walk on $\mathbb{Z}_{29}$ with a deficit at zero increment**: unigrams uniform, increments iid, no order-3
structure, and a lag-repeat spectrum flat at $1/29$ for every lag of two or more. Recorded as `K-INST-423`, with the fitted zero-increment probability
0.00664. This is the whole of the object's structure: one free parameter, and it is the encoder's filter strength, not the plaintext's.

### 1.4 The corpus's own uniformity

**Recomputed:** $\chi^2$ = 26.4 on 28 df, $p$ = 0.553; largest deviation from $1/29$ is 0.0037; counts run from 399 to 492.
Recorded independently as `K-STAT-15`. A uniform monogram is exactly what an additive cipher with a uniform key produces from *any* plaintext - see
§3.1 - so this is a fact about the key's marginal, not about the text.

### 1.5 The lag spectrum is a spike, not a slope

**Recomputed:** lag 1 = 0.00664 (z -17.4 against $1/29$); the mean of lags 2..40 = 0.03440 (z -0.3 over 504,465 pairs).
The deficit lives at lag 1 and nowhere else, which is what a *pairwise* repair mechanism produces and what no window rule does.

---

## 2. Theorems: the classes a kernel check removes

84 theorems and lemmas live in `lean/lp2/LP2/`, built without Mathlib. Each is Lean-checked against its definition; the ones that use
`native_decide` carry a compiled decision axiom and are labelled in `lean/lp2/AXIOMS.txt`, which is the reason that file is pinned.

The four that carry the most weight, with the argument each one closes:

| theorem | file | what it says | the class it removes |
|---|---|---|---|
| `adjCount_map_of_injective` | `lean/lp2/LP2/Deletion.lean#L133` | an injective relabelling preserves the number of adjacent equal pairs exactly | monoalphabetic substitution at any key - the corpus's 86 against English's ~390 is invariant, so no key can do it |
| `not_in_range` | `lean/lp2/LP2/Filter.lean#L80` | a strict anti-repeat filter removes every adjacent repeat | the filter itself as the mechanism, since the corpus prints 86 |
| `strict_keyskip_cannot_print_corpus` | `lean/lp2/LP2/Corpus.lean#L38` | a keyskip that keeps every position cannot print a text with a doublet | strict keyskip without deletion, on the corpus itself |
| `cycleSymbol_period` | `lean/lp2/LP2/Periodic.lean#L48` | a periodic key repeats its symbol cycle, so the stream it prints carries the period | a periodic key hiding behind a non-periodic-looking stream |

The two *quantitative* theorems turn a measurement into a constraint on the construction - this is the shape of result worth having, and it
is why the deletion family is testable rather than merely unrefuted:

$$|\mathrm{adjCount}(A) - \mathrm{adjCount}(\mathrm{delete}_d A)| \le 2d$$

**Recomputed** exhaustively for every subset of up to three positions over 400 random words of length 9 on a 4-symbol alphabet: the bound
holds (True), worst excess over $2d$ is 0. Carried as `adjCount_delete_bounds` in `lean/lp2/LP2/Deletion.lean#L94` and `adjCount_delete_iter` in `lean/lp2/LP2/DeletionIter.lean#L120`,
chains of deletions included, and as `silentPrint_eq_filter` in `lean/lp2/LP2/SilentJoin.lean#L35` for the silence variant, where the printed stream is a
`List.filter` and `List.filter_sublist` gives the same bound for free.

**The number that follows from it.** Reaching the corpus's 86 repeats from English's 3.014 per cent needs at least 303 destroyed positions, or
152 for a chain of deletions - an incidence floor of 1.17 per cent of the corpus. A V-DELETE or V-SILENT fit below that floor cannot reach the
count; one far above it has to explain where the extra destruction went. Recorded in `docs/LEAN-LOOP.md`, which is generated from the Lean tree.

**Soundness of the oracle.** `LP2/Certificate.lean` proves `checkTriple_sound`, `checkTriple_complete`, `checkSolution_sound` and
`checkSolution_complete`: any submitted solve is verified by a checker that is proved to accept exactly the true solutions. That is what makes a
claim from outside this repo adjudicable rather than arguable.

---

## 3. Key structure: why the plaintext cannot be read out of the object

### 3.1 The convolution theorem, and its sharpness

Let $c = p + k \bmod 29$ with $k$ uniform on $\mathbb{Z}_{29}$ and independent of $p$. Then for every $p$, $c$ is uniform, and
$I(p;c) = 0$: the ciphertext carries **no information** about the plaintext. This is not an approximation about English - it holds for every
plaintext distribution whatsoever, which is why four hundred frequency negatives in the map were asking a uniform source to remember its source
text.

**Recomputed** on a deliberately non-uniform plaintext, with the joint distribution summed exactly over $\mathbb{Z}_{29}\times\mathbb{Z}_{29}$:

| key support | $I(p;c)$ in nats | ciphertext's max deviation from uniform |
|---|---|---|
| all 29 symbols | 3.331e-16 | 6.939e-18 |
| 28 of 29 symbols | 0.0301 | 0.0166 |

The second row is the sharpness check: drop a single symbol from the key's support and the leak is immediately visible. So the corpus's
uniformity is a *measurement with teeth* - it bounds the key's marginal, it does not merely fail to reject it.

### 3.2 The corpus verifies nothing

For every plaintext of 12 956 symbols there is exactly one key mapping it to the corpus, that reconstruction is exact by construction, and the
implied key passes every uniformity test - so the corpus confirms any plaintext you bring to it. Recorded as `K-INST-430`. This is the same statement as
§3.1 seen from the other side, and it is the reason this campaign stopped looking for a plaintext that *fits* and started looking for a key that
*exists* somewhere.

### 3.3 A periodic key cannot survive the filter, but the argument depends on where the filter sits

If the filter acts after the key is added, the key index advances by one plus the number of fires, so alignment decays: the drift is 374 $\pm$ 20
symbols over the corpus. That was stated as a single mechanism by `K-INST-424`, which `K-INST-440` now supersedes in phrasing: the drift exists only in this
placement, and the other one needs a different argument - given below, because both readings are consistent with the corpus's own statistics and
the map should not have asserted one. What survives unchanged is the consequence: periodic-key screens are cheap, and the ladder's one success
came from a sealed benchmark built with a filter that consumes the key (C20 tier 1, `K-INST-273`).

**Where the filter sits, and why the argument has to be made twice** (`analysis/lane_939_filter_models.py`):

| filter placement | key index | drift over the corpus | how a periodic key dies |
|---|---|---|---|
| after the key is added | advances 1 + fires | 348 to 384 fires across the three models | alignment decays by 0.0297 per rune, so a period-$L$ key is aligned over only $L/	heta$ runes - about 470 for $L = 13$ and 10 400 for $L = 300$ - and the surviving excess falls under the screen's resolution |
| before the key is added | advances 1 always, no drift | none | it cannot decay, so it imprints the plaintext's own lag structure: a prose rate of 0.06126 at multiples of the period, against a measured maximum of 0.03982 over lags 2..300 (mean 0.03441, uniform 0.03448), about 17 sigma |

Three filter models - thinning, repair over 28, repair over 29 with re-fire - all reproduce the corpus's 0.00664 at a strength inside the ledger's interval (thinning 0.8055, repair28 0.8165, repair29 0.7925), so the corpus cannot tell them apart and the strength does not depend on which one the author used. The periodic-key exclusion survives both placements, but its argument changes with them, and the record now says so.

### 3.4 The unicity bound: information is not the barrier, search time is

With the plaintext's redundancy measured out of sample at 0.596 nats per rune, a key of $b$ bits is pinned by $b / 0.8598$ runes:

| key | runes needed | positions available | ratio |
|---|---|---|---|
| 32 bits | 37.2 | 12,955 | 348$\times$ |
| 128 bits | 148.9 | 12,955 | 87.0$\times$ |

**Recomputed.** The ensemble size is $29^{12956}$, i.e. $10^{18945}$ texts. For a *seed* search the quantity that matters is the expected number of wrong candidates surviving the whole corpus, $2^{b}e^{-nR}$: $10^{-3344}$ for a 32-bit seed, $10^{-3315}$ for a 128-bit key. The ledger's $10^{-3344}$ (`K-INST-427`) is this number with $b = 32$.
Read carefully: the bound says a *candidate* key is falsifiable almost immediately, and says nothing about finding it.

**And now measured, not assumed** (`analysis/lane_941_solved_page_calibration.py`): the redundancy of the solved-page text is 0.6076 nats per rune under an order-1 model and 0.4468 under an order-2 model, on 565 held-out runes. A 32-bit key is therefore pinned by 37.2 to 49.6 runes rather than by exactly 37.2 - the model matters at this sample size, and the conclusion does not: 12 955 positions is still 261 to 343 times what a 32-bit key needs.

---

## 4. Instruments and their bars

### 4.1 The scorer that judges a decode

A decode is scored by mean unigram log-likelihood per rune under the solved-page plaintext distribution. The band is certified by plants, not
assumed:

| stream | score (nats per rune) | source |
|---|---|---|
| certified English chain (a plant decoded by its own rule) | **-2.965** | `analysis/lane_934_word_anchored_decode.json` |
| the raw ciphertext | -4.004 | same |
| uniform noise | -3.995 | same |

The separation is a full nat, which is why a family that lands at -3.97 can be called dead on one pass. Every structural map in the map was judged
by this band: `K-INST-438` (six index maps), `K-INST-439` (fourteen word-anchored families, every plant at -2.965).

### 4.2 Plant-and-recover, not look-and-hope

Every screen in this repo is required to recover a planted answer built by the same rule it tests. The rule is enforced rather than promised:
`analysis/lane_934_word_anchored_decode.py` caught its own first encoder this way - the plant scored -4.10 instead of -2.965 because the encoder
had keyed on the plaintext instead of the ciphertext. A screen whose plant does not decode is a broken screen, and that has happened here and is
written down (`docs/AUDIT-FINDINGS.md`).

### 4.3 The price of a sweep, in the same units

The cascade screen runs at 4 176 seeds per second, so $2^{32}$ seeds is 11.9 days on one core; the real MT19937 sweep is 680 per second, or 73
days. Both figures are recorded (`K-INST-432`, superseded upward by `K-INST-433`'s cascade). They are the reason brute force is a fallback here
and not a plan: the arithmetic of finding a seed is known to every digit, and it is too slow.

---

## 5. The map in one table: what the mathematics removes

| class | removed by | the number |
|---|---|---|
| monoalphabetic substitution, any key | theorem `adjCount_map_of_injective` | count invariant; corpus 86 against ~390 in English |
| strict anti-repeat filter as the encoder | theorem `not_in_range` | prints exactly 0 repeats; corpus prints 86 |
| strict keyskip without deletion | theorem `strict_keyskip_cannot_print_corpus` | cannot print a doublet at all |
| any additive keystream with a human-language marginal | monogram alone | 23$\sigma$ or worse, `K-EX-12` |
| periodic key, periods 2..300 | lag spectrum + drift theorem | `K-COR-69`, `K-INST-424` |
| the key being the corpus through reversal, shift, page or transposition | certified scorer | 13 000+ maps, best -3.948 against -2.965 |
| the key being the corpus's own word structure | certified scorer | 14 families, best -3.964 |
| deriving the key from the plaintext | needs a crib to certify - open, not excluded | - |

## 6. What this mathematics cannot do

Stated plainly, because an auditor should start here:

1. **It cannot read the plaintext.** §3.1 says why no statistic on the corpus can: the key's marginal is uniform. Every negative in the map is
   consistent with every plaintext.
2. **It cannot bound the key's provenance.** The key came from somewhere - a generator, a seed, a file. §3.4 says a candidate is falsifiable in
   37 runes; it says nothing about generating one.
3. **It cannot certify a plaintext-derived key without a crib.** A rule keyed on the plaintext is self-referential and unplantable in general;
   the two families that can be planted are in §4.1 and both are dead.
4. **It cannot see sub-pixel structure.** The page files are 400 dpi rasters (`K-EXT-50`), so a kerning channel below one pixel is not readable from
   them - that bound is arithmetic, not a failed search.

## 7. Index

| what | where |
|---|---|
| every claim, with status and evidence pins | `analysis/map-ledger.jsonl` (1 414 records), rendered in `docs/MAP-STATE.md` |
| the positive claims, in reading order | `docs/POSITIVE.md` |
| the 241 negatives and what each one costs | `docs/ELIMINATED.md` |
| the object as one page of rows | `docs/ELEPHANT-MAP.md` (135 rows, no debt) |
| the Lean tree and its footprints | `lean/lp2/`, `docs/LEAN-LOOP.md`, `lean/lp2/AXIOMS.txt` |
| this document's own numbers | `analysis/lane_936_math_dossier.json` |
| how to reproduce any number | `docs/REPRODUCE.md` |

Generated by `analysis/lane_936_math_dossier.py`. Do not edit by hand: the numbers are computed, and a hand edit would be indistinguishable from
a miscalculation to the next reader.
