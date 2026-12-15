# What the corpus actually is, mathematically

Eleven classes are excluded and five survive, and until last week every one of those statements was about a *different* statistic.
This page puts the measurements side by side and asks what single object could produce all of them, because a corpus that is flat in six
directions and broken in one is a much stronger constraint than six separate negatives.

Written by hand: the tables are numbers the lanes produce, the argument between them is not generated.

## 1. The measurements, in one place

| observable | value | what it is compared with | verdict |
|---|---|---|---|
| unigram table, 29 bins, 12 956 runes | chi-square **26.36**, 28 df | uniform, expected 446.8 per bin, observed 399-492 | flat (p ~ 0.55) |
| bigram table, 812 off-diagonal cells, 12 815 pairs | chi-square **1 299** | iid simulation **1 257.8 +- 42.8**; local-repair simulation **1 263.2 +- 36.0** | flat, z = +0.96 / +1.00 |
| adjacent repeat rate, lag 1 | **86 / 12 901 = 0.667 %** | iid 3.448 %: z = **-16.2**; repair model at s = 0.807: z = **-0.32** | the whole anomaly |
| repeat rate, lags 2-40 | mean **3.4371 %** | iid **3.4481 %**; 41 % of lags above; max abs z **2.89**; none beyond 3 sigma | flat |
| the same split by site: inside a word | 60 / 9 640 = 0.622 %, 5.54x deficit | 1/29 | suppressed |
| the same split by site: across a word break | 26 / 3 261 = 0.797 %, 4.32x deficit | 1/29 | suppressed just as much (two-proportion z = -1.06) |
| doublet gap autocorrelation | **+0.3800 over all 85 gaps** (permutation null −0.0126 ± 0.1063, z 3.69, p 0.0006); +0.0843 over the 44 within-page gaps (z 0.94, p 0.18) | permutation nulls on each | **real and unexplained**: the unconditioned figure is the larger one, and conditioning on pages is what removed the signal, not what revealed it (K-STAT-62, superseding K-STAT-39) |

Two things about this table are worth saying out loud, because both were gotten wrong before they were gotten right. The bigram
chi-square of 1 299 looks enormous against its 811 degrees of freedom, and against a *sample* of the same size from either candidate model
it is +1 sigma - the table is a multinomial draw, not a structure. And the site split, which looked like a word-level effect when the two
z scores were subtracted, is nothing once the two proportions are compared properly: the deficit does not know where the spaces are.

One convergence is worth stating. `K-STAT-21` reached the same conclusion in December from a different loader - 58 pages, 13 556 runes,
104 repeats against 462.9 expected, lags 2 to 25 at ratio 1.00 under a page-shuffle null - and `K-STAT-31` measured English set in Gematria
Primus at 3.19 per cent adjacent repeats against the corpus's 0.667. Three routes, one answer: the corpus sits about five times below the
language it claims to hide, and the deficit is one lag deep. They do not agree to the digit because the corpora are not the same size: 86 of
12 901 is 0.193 of expectation, 104 of 13 556 is 0.225, and `K-INST-361` records that the tree carries both definitions without saying which
is meant. Every statistic below names its corpus for that reason.

## 2. The one object that produces all of it

A first-order Markov chain on 29 symbols with a uniform stationary distribution and a suppressed self-transition:

    P(x_i = x_{i-1}) = q = 0.00667          P(x_i = y, y != x_{i-1}) = (1 - q) / 28

Everything in the table follows from that, and nothing in the table requires anything else:

* unigrams are uniform, because q + 28(1-q)/28 = 1 and the chain is symmetric;
* bigrams are uniform off the diagonal, because every non-repeating transition has the same probability;
* R(1) = q, and R(k) for k >= 2 is not free either - memory-one forces **R(2) = q^2 + (1-q)^2/28 = 3.529 %**, which is +2.3 % above
  uniform and, at 12 900 pairs, an effect of +0.4 sigma. The model predicts a flat tail that we could not have detected as flat;
  the honest statement is *compatible with*, not *proved by*;
* the longest repeated substring is ~6 runes, which is what an iid 29-ary stream of this length gives anyway: 2 log_29(12956) = 5.6. That
  invariant carries no information and never did;
* and the one thing that does not fit the plain "one parameter" story is the gap autocorrelation, and it fits it *better* than the model is
comfortable with: over all 85 gaps between the 86 doublets it is **+0.3800** against a permutation null of −0.0126 ± 0.1063 (z 3.69,
p 0.0006), while over the 44 gaps that stay inside a page it is +0.0843 (z 0.94). Two readings of one dataset, and the tree held the second
one for a fortnight because conditioning on pages looked like the careful thing to do; it is not, if the process is homogeneous - the
conditioned statistic discards 41 of the 85 gaps. `K-STAT-62` supersedes `K-STAT-39`: the clustering is real, and the memory-one chain does
not produce it (a memory-one chain's gaps are a renewal process with ac(1) of the wrong sign at this rate). One parameter explains the
deficit and leaves this residual standing, which is the honest state of the elephant.

So the corpus is, at every distance we have measured, an iid uniform 29-ary stream whose adjacent equalities are suppressed by a factor
**5.17**, with that suppression's *rate* constant across the block (no change-point reaches its null: `K-STAT-34`, best LLR 4.77 against a
null of 4.86 ± 2.41) but its *gaps* clustered beyond what a constant coin gives (`K-STAT-62`).

## 3. What that excludes, by argument rather than by sweep

The value of identifying the object is that whole mechanisms become impossible *by shape*, and each one below would have cost a lane (or
1 742 hours) to exclude by search:

1. **A window rule** - "no symbol repeats within the last w positions" - zeroes every lag up to w. Lags 2-40 are flat, so no window exists.
2. **A deletion-only construction** (V-DELETE without an upstream filter). Deleting from an iid stream leaves it iid: any two distinct
   positions are still equal with probability 1/29, so lag 1 would sit at 3.448 %. It sits at 0.667 %. Deletion cannot manufacture the
   deficit, which is the same statement the Lean file makes structurally (`adjCount_delete_bounds`): a deletion is a machine for talking a
   stream *out* of repeats, not into them.
3. **An additive pad with no repair.** c = p + k with k uniform gives lag 1 = 1/29 exactly, whatever the plaintext: 16 sigma away.
4. **A substitution, a relabelling, a word-level code** - the count is invariant under injective relabelling (`adjCount_map_of_injective`),
   and the site split shows the deficit is indifferent to word boundaries, so it is not a property of the word either.
5. **Any statistic at distance >= 2 as evidence for anything.** With the object identified, lags 2-40 are noise by construction. The
   lag-11 coincidence, the isomorph counts, the long-range correlations: these are now expected to be flat, and finding something there
   would be evidence *against* the model rather than a foothold.

## 4. What the object says the mechanism is

The suppression is keyed on the *previous printed symbol* and on nothing else. The only mechanism in this project's vocabulary with that
shape is the soft keyskip: when the next printed symbol would repeat its predecessor, advance the key instead of printing. Inverting the
arithmetic gives the budget:

    would-be doublets under the unfiltered pad   12 901 / 29            = 444.9
    observed                                    86                     = 19.3 % survived
    suppressed                                  358.9                  fire probability s = 0.807

So a keyskip ciphertext of this length carries about **359 unknown key advances**, one at each fired position, and they are not marked in
the text. That number is the reason every alignment-based attack on LP2 has failed, and it is a statement about the shape rather than about
the difficulty: the corpus is flat at distance >= 2 *because* the alignment is destroyed, and the destruction is what the flatness measures.

Put plainly, the elephant: **LP2 is padded twice.** Once by a keystream that looks like an iid uniform draw, and again by a local repair
that erases the only thing a pad would otherwise leak - where in the key the plaintext is. If the first pad is external, the object is
closed and no amount of compute reopens it. If the first pad comes from a short seed, the repair is the entire lock, and the key is not
recovered from symbol statistics at all (there are none) but from the repair's own bookkeeping.

## 5. The foothold the object leaves - and the one it does not

An earlier draft of this page proposed two exact traces as attack instruments. One of them is dead, killed by its own plant in one run
(`lane_798_repair_screen.py`). Saying which and why is the point of keeping the paragraph.

**The dead one: "86 equations".** The relation

    p_i - p_{i-1} = k_{a(i-1)} - k_{a(i)}

holds at *every* position - it is what the cipher is - so stating it at the 86 surviving doublets adds no information at all. The plant
makes the vacuity visible: scoring that relation at the doublet sites against an English difference prior puts the *true* key **-76 sigma
below** random keys on an unfiltered plant and +2.5 sigma on a filtered one with the alignment handed over, i.e. the statistic is not
measuring the plaintext, it is measuring whatever the key's own difference pattern happens to be. It never had power; it looked like power
because the identity is exact. Recorded as K-INST-359 so the next reader does not rediscover it.

**The live one: a repair budget.** Any candidate decode implies a number of fired skips, and the corpus's doublet count fixes that number
near **359** (Poisson, +-19) for the fitted strength. A decode that reads beautifully but implies 900 skips, or 40, is inconsistent with
the object in section 2 and can be rejected without reading it. It is weak - it is one number against a continuum - but it is exact, it
costs one pass, and no existing adjudicator uses it.

**And the reformulation that follows from the repair.** A pad of period L whose key advances on a fire is not a periodic-key cipher with
noise in it. It is a wheel that steps irregularly: the printed symbol at position i uses key index i + (number of fires before i), so the
key's phase drifts by the fire count. That is the historical *stepping rotor* shape - Enigma's middle wheel advancing on a notch, and the
irregular stepping is exactly what made it attackable *and* what made naive periodicity tests fail. Two consequences for this project:

* a periodic-key negative that assumes the phase advances once per printed position does not cover the stepping family at all, and the
  clock space (1 742 hours to enumerate) is priced as if it did;
* the stepping family is not attacked by sweeping key symbols. It is attacked the way the historical machines were: drag a crib, and test
  whether the phase assignments the crib forces at its several occurrences are consistent with one another under a single step pattern.
  That is a constraint problem over phases, not a search over 29^L keys, and its size for a period-L wheel is L phases times a step count,
  which is the kind of space a laptop finishes.

Neither of these has been measured. The next lane is a plant at s = 0.807 with a known stepping key and a known crib, asking whether the
phase-consistency test recovers the truth above chance; if it does, the clock space is reopened at a different price, and if it does not,
the repair is a lock with no handle and the object stands as section 2 describes it.

**Measured since this page was written, and the answer is mixed.** The plant exists (`lane_799_crib_power.py`) and the reformulation does
*not* reopen the clock space: with the key unknown, 79.2 per cent of the admissible step patterns survive a 12-rune crib, so a crib does not
identify the stepping, and the space stays priced at 1 742 hours. What the same run does buy is an adjudicator - a random key admits 0 of
177 147 patterns on twenty of twenty draws, so a proposed decode can be tested for whether it fits the ciphertext under *some* monotone
stepping at essentially no false-positive rate and without a language model (K-INST-364). A sharp verifier is worth having and is not what
was hoped for; the distinction is the reason the row was retired instead of annotated.

## 6. What this page does not claim

- It does not claim the pad is iid *as a construction* - only that the ciphertext is indistinguishable from one, which is all any test here
  can see. Those are different statements and the difference is the whole OTP-class verdict.
- It does not claim the repair is what produced the text. It claims the text's shape is *exactly* what a repair produces and nothing else
  measured is. A mechanism nobody has thought of that mimics that shape is not excluded by this page, and by the shape argument it would
  have to mimic it at every lag simultaneously.
- **Corrected 2026-12-15.** This page said the strength drifts, on the strength of a gap autocorrelation of +0.384. Measuring within pages
  instead of across them gives +0.083 with a permutation p of 0.23 (`lane_806_page_breaks.py`, K-STAT-39): 39 of the 85 gaps had been
  differenced across a page break, where no doublet can exist. Five claims were superseded. The retraction is kept in this list rather than
  deleted, because a page that quietly improves is a page a reader cannot audit.
- **Corrected again 2026-12-16, in the other direction.** That correction was itself too strong (`K-STAT-62`, `lane_856_audit2.py`). Dropping
  the page-crossing gaps is right only if the gaps are not comparable, and nothing establishes that; the unconditioned ac(1) = +0.3800 is
  z 3.69 with a permutation p of 0.0006, so "no signal" was the wrong verdict and is withdrawn. What survives is narrower and more
  interesting: the clustering is real, it is *not* what the memory-one chain produces, and where it comes from is open. The withdrawal is
  kept in this list for the same reason as the correction above.
- **Measured 2026-12-16, resolution.** Every "no plaintext here" in this page and in the ledger was a statement about whole pages of 93-270
  runes, and the corpus's own 180-rune tail (`K-COR-88`) is a plaintext unit that is not a page. Scanned at window resolution instead - 8
  widths, all 29 constant rune shifts, 4 channels - no stretch of 45 runes or more is in the clear (best −5.2797 against a same-family null
  of −5.2944 ± 0.1384) and no stretch of 120 runes or more is a relabelled or transposed English (`K-STAT-65`, `K-STAT-66`, `lane_857`), with
  plant power at both lengths. The bound is at segment resolution now, not at page resolution.
- **Measured 2026-12-17, segments.** Whether the book is one object or several was asked directly, at the resolution the data allows
  (`K-STAT-79`, `K-STAT-80`, `K-STAT-81`, `lane_867`-`lane_875`). No seam appears anywhere: the doublet, F and step rates are constant over
  all 12 956 runes (max likelihood ratio 2.37 against a null whose maximum is 8.82) while a planted boundary that switches the repair off is
  found to within 25 runes with a ratio of 45 to 55, and no page or 1 000-3 000-rune stretch carries a rune distribution of its own (worst
  page 38.3 against a null 99th percentile of 60.6). Two candidate signals were raised during the hunt and both died: a "too flat" evenness
  that was the marginal fitted on the same runes plus the repair itself, and a dispersion test that could not see its own plant
  (`K-INST-399`). What survives is narrower: the *timing* of the repairs is uneven in the front half of the book (ac(1) 0.5069 against
  0.1933) while their rate is flat, so the heterogeneity is inside one intensity rather than between pieces. The limit is arithmetic:
  86 events do not resolve a segment shorter than about 2 000 runes or a rate change smaller than a factor of two (`K-INST-400`).
- The stepping-rotor reading is a formulation with a cost, not a result. Its power is unmeasured, and until it is measured, no negative that
  comes from it means anything. The per-site screen that came before it is retracted, which is the reason to trust the ordering.

## Reproduce

    python3 analysis/lane_795_lag_profile.py        # the lag profile and the two nulls
    python3 analysis/lane_796_doublet_site_split.py # the word-break split, tested properly
    python3 analysis/lane_797_memory_one.py         # margins, bigrams against proper nulls, the windowed parabola
    python3 analysis/lane_798_repair_screen.py      # the plant that killed the 86-equation screen
    python3 analysis/lane_857_clear_windows.py      # is any *stretch* in the clear, or under a simpler method (K-STAT-65/66)
    python3 analysis/lane_868_doublet_boundary_scan.py  # is there a seam in the intensity, and how big an edge would show (K-STAT-79)
    python3 analysis/lane_873_balance_matched.py    # does any page or stretch carry its own alphabet (K-STAT-80)
    python3 analysis/lane_874_gap_robust.py         # where the repair-timing anomaly actually sits (K-STAT-81)
