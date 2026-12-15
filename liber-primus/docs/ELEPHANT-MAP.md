# The elephant, built one observation at a time

Generated from `analysis/elephant.jsonl` and `analysis/map-ledger.jsonl` by `analysis/elephant_map.py`. Do not edit by hand; edit the data, or run an experiment and add a row for it.

The rule this page exists to enforce: **every experiment owes an entry.** An observation that changes what we know about the object and does not change this map is a night spent making the map wrong by omission, which is the failure mode this project keeps finding in prose. A row that says nothing about the cipher is allowed and is marked `argument: instrument` - what is not allowed is silence.

## The object, in the shortest form the rows support

An iid uniform 29-ary stream whose adjacent equalities are suppressed by a factor **5.17**, with the strength of that suppression drifting slowly along the book. Everything measured at distance >= 2 is flat, which is a property of the model rather than a gap in the data: a memory-one chain with a uniform margin predicts it.

## What the rows exclude, and by what kind of argument

| # | observation | value | null it was compared with | argument | excludes |
|---|---|---|---|---|---|
| E01 | repeat rate at every lag 1..40 | lag 1: 86/12901 = 0.667 per cent; mean of lags 2..40: 3.4371 per cent | 200 iid simulations of the same page lengths, plus 40 simulations of the soft repair at s = 0.807 | statistic | a window rule (no symbol repeating within the last w) for any w; any mechanism that touches pairs at distance >= 2 in a detectable way |
| E02 | the deficit split by kind of adjacency | inside words 60/9640 = 0.622 per cent; across word breaks 26/3261 = 0.797 per cent; two-proportion z = -1.06 | 1/29 on each pair count, and a two-proportion test rather than a difference of z scores | statistic | a word-level codebook or per-word transform as the cause of the deficit |
| E03 | unigram table, 29 bins | chi-square 26.36 on 28 df, bins 399-492 against 446.8 expected | uniform | statistic | a value-threshold silence that removes specific symbols (it would leave the marginal non-uniform); any construction whose output alphabet is smaller than the printed one |
| E04 | bigram table, 812 off-diagonal cells | chi-square 1299 against a simulated null of 1257.8 +- 42.8 (iid) and 1263.2 +- 36.0 (repair): z = +0.96 and +1.00 | 40 iid and 40 repair simulations, because the cells are a multinomial draw and the theoretical p is not the right comparison | statistic | a short-period additive key (its bigram table would be a mixture of shifted English bigrams and would not be flat); any construction that leaves a two-symbol fingerprint |
| E05 | windowed parabola R(2) = q^2 + (1-q)^2/28 | residual -0.74 sigma over 16 overlapping 1500-rune windows; q per window 0.0020-0.0114 | the memory-one model itself, evaluated at each window's own q | statistic | a memory-one chain whose strength is a fixed function of the window (the parabola would fit; it does not fit *better* than flat, and it is underpowered at 16 windows) |
| E06 | serial autocorrelation of the gaps between doublets | +0.384 Pearson (z ~ +3.9 against 600 constant-strength filter chains), Spearman +0.272 (p = 0.0033) | 600 chains of the constant-p filter, which is the model's own null | statistic | a constant-strength repair as the complete mechanism |
| E07 | adjacent-equal count under an injective relabelling | invariant, exactly: adjCount (map f w) = adjCount w | none needed; the statement is a theorem in Lean 4 core | theorem | monoalphabetic substitution, at any key; any relabelling or homophonic scheme that is injective per rune |
| E08 | change in the adjacent-equal count under one deletion | in {-1, 0, +1}, kernel-checked; so destroying the 303-repeat gap between English and the corpus needs at least 303 of 12956 positions, 2.34 per cent | none needed; a theorem, with the k-fold induction documented as unwritten | theorem | a deletion construction whose rate sits below 2.34 per cent |
| E09 | doublet rate of an additive keystream spread over all 29 differences | exactly 1/29 = 3.448 per cent, whatever the plaintext; the corpus is 16.3 sigma below it | analytic | statistic | every additive pad without a repair, at any key material - the floor is a property of the group, not of the generator |
| E10 | periodicity of the printed stream, and doublet rate inside a periodic additive key | no periodic additive key reaches 0.664 per cent, floor 1.8-2.0 per cent; the key does not restart per page | enumeration over periods with the same instrument | statistic | a periodic additive key without a repair, over the periods tested |
| E11 | a keyskip print that keeps every position | cannot reproduce the corpus at all: it prints zero doublets where the corpus has 86 | none needed; a theorem in Lean 4 core (strict_keyskip_cannot_print_corpus), footprint includes one native_decide computation | theorem | strict keyskip, deterministic, no deletion |
| E12 | the per-site relation p_i - p_(i-1) = k_(a(i-1)) - k_(a(i)) scored at doublet sites | truth at -76.4 sigma against random keys with a free alignment, +2.5 sigma with the true trace: the statistic tracks the key, not the plaintext | 400 random keys on the same plant | instrument | - |
| E13 | number of monotone step patterns consistent with a crib, key unknown and key given | key unknown: 140337 of 177147 patterns survive at crib length 12 (79.2 per cent); random key: 0 of 177147 on 20 of 20 draws | 20 random keys on the same plant, cap 2 fires per position | instrument | - |
| E14 | coverage of the Marsaglia public pad | 756 of 756 units, 17 639 963 712 offsets, 100.0000 per cent, best score -6.738686 against a bar of -5.3844 | the binding bar and its power from plants | coverage | a pad drawn from the 1995 Marsaglia CD-ROM, end to end |
| E15 | coverage of the 32-bit MT seed space under the pair relation | the full 2^32 space, with the hit counter now persistent (K-INST-350) | the lane's own claim bar from the plant | coverage | a 32-bit MT19937 seed under that relation |
| E16 | adjacent-repeat rate of English prose, measured on whole texts | KJV 97246/3225965 = 3.014 per cent; Wells 5092/156542 = 3.253 per cent; at LP2's 12901 pairs that is 389 and 420 repeats against the corpus's 86 | the uniform 29-alphabet expectation of 1/29 = 444.9 at the same pair count | statistic | nothing directly: it is the plaintext side of an exclusion |
| E17 | whether a class labelled 'proved' can be required to name a theorem | four classes of type T resolve to four theorems with pinned footprints; the unpinned list went to zero after one re-pin | none: this is a process rule, not a measurement of the corpus | instrument | - |
| E18 | the doublet rate each live relation reproduces, and what a silent print costs | recorded in the two experiments; the relations reach the corpus's rate only at suppressions in the range the soft repair implies | each relation's own plant | statistic | relations that cannot reach 0.664 per cent at any suppression |
| E19 | the difference arithmetic on a page whose construction is known | reproduces the known page, so the arithmetic every recent exclusion rests on is calibrated on a solved example | a page solved by other means (the tier-1 target) | instrument | - |
| E20 | change-point scan on the doublet sites, with a planted 4x rate change as the power control | corpus best split LLR 4.77 against a constant-rate null of 4.86 +- 2.41 (z -0.04), zero boundaries at the null's 95th percentile; plant recovered in 38 of 40 runs (mean LLR 50.4) | 200 memory-one chains at q = 86/12901, cut into the corpus's own page lengths, plus 40 planted chains with a 4x rate change | statistic | any claim that the book segments into doublet-density regimes at page scale or half-book scale; the 'segment the book by doublet density' attack as a foothold |
| E21 | Lomb-Scargle periodogram of the inter-doublet gaps, maximum peak | corpus peak 0.0814 at a period of 4 sites; null 0.0830 +- 0.0154 (max 0.1745): z = -0.10 | 400 memory-one chains at q = 86/12901 cut into the corpus's own page lengths, each taking its own maximum peak | statistic | a sinusoidal component in the drift, at any period from 4 to 6000 sites - so no clock, no page cycle, no book-length wave |
| E22 | autocorrelation of the inter-doublet gaps at lags 1 to 12 | ac(1) = +0.380, z = +3.76; only lag 1 beyond two sigma; inside one sigma from lag 2; lags 2-12 null | 400 memory-one chains at the corpus's own rate and page structure, per-lag z | statistic | a constant-strength repair as the complete event model (its gaps are memoryless, and these are not); a long-ranged correlation, which would have made E20's and E21's negatives suspect |
| E23 | ac(1) of the gaps for three planted strengths at the corpus's own rate | constant -0.016, plaintext-driven +0.009, key-driven -0.013, estimator sd about 0.10, against the corpus's +0.380 | each plant's own 60 runs, so the estimator's noise is measured rather than assumed | statistic | a strength that varies at word scale or at key scale as the cause of the clustering |
| E24 | index of dispersion of the doublet count at six window widths | z = -1.42, -1.41, -0.42, +0.89, +1.72, -0.76 for w = 50 to 1600; the counts are Poisson at every scale | 200 memory-one chains at the corpus's rate and page lengths | statistic | a rate that drifts slowly enough to clump events at any scale from 50 to 1600 sites; any rate modulation as the cause of the gap clustering, at the scales measured |
| E25 | ac(1) of the gaps against a permutation null | +0.3795 against -0.0115 +- 0.1038 over 20 000 shuffles, p = 0.0004 | the observed 85 gaps shuffled among themselves, which assumes nothing about their distribution | statistic | the explanation that the +0.38 was an artefact of the geometric null or of the estimator's variance |
| E26 | gap autocorrelation and dispersion recomputed with page breaks handled three ways | 44 within-page gaps: ac(1) = +0.0826 (z +0.90, permutation p 0.2334), dispersion z -0.91/-0.70/-0.21, runs z -0.76; 39 of the 85 gaps were page-crossing pseudo-gaps | 200 memory-one chains at the corpus's rate and page lengths, plus 20 000 permutations of the within-page gaps | statistic | the drift, the clustering and the 'memory of one event' as properties of the ciphertext - they were differencing artefacts; any need for a second parameter in the object: one suppressed self-transition explains every measurement |
| E27 | exchangeability of the 86 survivors: rune identity, position in word, page | p = 0.409, 0.384, 0.447 - all exchangeable, smallest far above the Bonferroni threshold for three tests | each test's own exposure (rune occurrence counts, pair counts within words, pair counts per page) | statistic | an informed repair keyed on the rune value, the position inside the word, or the page; any hope that the survivors carry plaintext structure beyond their number |
| E28 | character accuracy of a repair-aware DP on a plant, key known and fires hidden | 0.999 repair-aware against 0.075 for the same decode ignoring the fires; 95 fires recovered from the ciphertext alone | the baseline that differs in one variable - whether the key drift is in the DP state | instrument | the reading that the repair makes the construction unreadable: it does not, given a key; the 2-4 per cent plant recovery of the earlier drift decoders as evidence about the cipher |
| E29 | seconds per candidate key for a repair-aware screen, and the resulting price of the clock space | 0.870 s at one key, 0.02506 s at a batch of 1 024 (35x); clock space 1 742.5 h serial becomes 9.3 h serial, 0.78 h on twelve threads | the same DP with the state the earlier lane used, timed on the same plant and host | instrument | the reading that a key-space screen is bound by months of compute rather than by arithmetic: the bound was the decoder's state, not the space |
| E30 | are repaired periodic keys excluded, and by what - statistics or enumeration | repaired lag-4 IoC 1.686 against 1.749 unrepaired (89 per cent of the signal kept); 732 540 keys of period 1-4 enumerated, 0 survivors, 47.6 s | the same plant with the suppression set to zero, one variable changed | statistic | the claim that the flat lag profile cannot see a repaired periodic key: it loses 11 per cent of the signal, not the signal; every repaired periodic key of period 1 to 4, by enumeration rather than by argument |
| E31 | power of the lag profile against the doublet rate over selection and permutation constructions | lag max |z| 1.82 and 2.17; doublet rate 3.605 % (41 sigma) and 3.173 % (35 sigma) against the corpus's 0.667 %; tolerable adjacency loss ~12 % | the same generator without the transform, which is the corpus-like stream itself | instrument | the reading that the flat lag profile is the evidence against masks, strides and columnar reads: it has no power there; any construction that destroys more than about 12 per cent of adjacent pairs, at 3 sigma on the doublet rate |
| E32 | doublet rate as a function of the order of permutation and thinning | permute-then-suppress 0.587-0.602 % (-1.1 to -0.9 sigma); suppress-then-permute 0.849 % (+2.5 sigma); suppress only 0.625 % | the same generator with no permutation at all | instrument | the reading that the deficit excludes the structural family in general: it excludes disorder applied after the thinning only |
| E33 | survival of candidate keytexts under a repair-aware decoder | 0 of 86 survive past 17 runes (median 17), 0.22 s each; plant from the same material read at 99.9 % with 388 fires | shuffled-order versions of the same keystreams, which reject identically | instrument | every one of the 86 keytexts as the keystream under this mapping, this length and this repair rate |
| E34 | survival of derived keytext candidates under a repair-aware screen, and the cost of one candidate | 0 of 2 838 survive; 16.8 ms per candidate (220 ms before the rows were computed lazily); four plants read at full length with 359-419 fires | four plants, one per derivation class, enciphered by the same generator the sweep uses | instrument | the keytext library as a class under reversal, the 28 offsets, per-page reset and two alphabet maps |
| E35 | reproducibility of the artwork census prose from its shipped data | 6 claims checked: 4 hold exactly, 2 fail (13-dot count 28 not 33; flower counts absent from the JSON), 1 untestable without the page images | the package's own JSON, recomputed independently | data | the 13-dot form being uniform across 33 marks; the flower counts being a detector output rather than a human reading of the exhibits |
| E37 | cost and selection of a repair-aware screen over generated keystreams | 1.53 ms per candidate on a 64-rune prefix, from 220 ms at full length; 85 of 20 000 MT timestamps survive the prefix, none survive 256 | one plant per generator family, surviving both the prefix and the full-length decode | instrument | nothing yet: the full window was stopped before it finished, so the family totals are unmeasured |
| E38 | whether the screens' fire-multiplicity bound is theorem or measurement | theorem: three kernel-only lemmas (propext, Quot.sound); core 12 modules, 54 theorems, 46 kernel-only, 108 axiom entries | EXP-730's repeated-key plant, which fails at two fires and survives at three | theorem | the reading that two fires per position is a tuning choice: it is the multiplicity a key with no three equal adjacent symbols can produce |

## The surviving families, and which rows bear on each

A row that *bears on* a family is evidence a later reader has to answer when attacking it. A family with few rows is a family nobody has measured, which is where a foothold would come from.

| family | what it is | prior | rows that bear on it | rows |
|---|---|---|---|---|
| `V-DELETE` | deletion of plaintext runes under a feedback filter | highest | E01, E02, E03, E04, E05, E07, E08, E11, E13, E16, E18, E26, E27, E28, E29, E30, E31, E32, E33, E34, E35, E37, E38 | 23 |
| `V-SILENT` | runes hidden by a value threshold | high | E01, E02, E03, E04, E05, E07, E08, E11, E13, E16, E18, E26, E27, E28, E29, E30, E31, E32, E33, E34, E35, E37, E38 | 23 |
| `V-TWOLAYER` | two applied constructions | medium | E01, E02, E03, E04, E07, E10, E13, E15, E16, E18, E27, E28, E29, E30, E31, E32, E33, E34, E37, E38 | 20 |
| `autokey` | plaintext-dependent feedback | medium | E01, E04, E05, E09, E10, E13, E15, E26, E27, E28, E29, E32, E33, E34, E37, E38 | 16 |
| `external-OTP` | an external one-time pad, not from this CD-ROM | cannot be excluded | E09, E14 | 2 |

## What each row says should happen next

- **E01** (statistic): the drift of the suppression strength along the book, which this row measures as constant and the gap autocorrelation says is not
- **E02** (statistic): nothing: this one is settled, and it is settled against an explanation that looked likely
- **E03** (statistic): whether the margin is uniform inside every page, which no row has yet asked
- **E04** (statistic): the same test restricted to pairs that straddle a word break, where a word-level mechanism would have to show up if one existed
- **E05** (statistic): a window count large enough to resolve the parabola, which needs a statistic that does not need 1500 runes per window
- **E06** (statistic): superseded by E26 (K-STAT-39)
- **E07** (theorem): the same question for maps that are injective given the prefix (autokey), which has no theorem yet
- **E08** (theorem): the k-fold induction over subsequences, blocked on the head junction; until it lands the 2.34 per cent is arithmetic on a local bound
- **E09** (statistic): the same floor for a *stepping* additive print, where the floor becomes a function of the step rate
- **E10** (statistic): the stepping family, which a crib does not identify (E13) - so the next instrument has to be a joint inference over the step pattern
- **E11** (theorem): the stochastic version has no theorem: the statement to prove is that a fire-probability s prints a doublet rate of (1-s)/29
- **E12** (instrument): no repair: the relation holds at every position, so no per-site screen of it can carry plaintext evidence
- **E13** (instrument): whether several cribs sharing phases prune the step patterns jointly, which is the only remaining route to a finder
- **E14** (coverage): nothing: the space is walked, and this is the row that lets the OTP reading be a measurement rather than a shrug
- **E15** (coverage): the same for 64-bit seeds is a purchase, not a measurement - price it before it is proposed
- **E16** (statistic): the same count for English set in Gematria Primus rather than the Latin alphabet, which K-STAT-31 reports at 3.19 per cent and which agrees
- **E17** (instrument): the lemma queue in docs/LEAN-LOOP.md, which now has a target per surviving family
- **E18** (statistic): a relation that reaches the rate AND has a decoder that reads its own plant - the second half is what EXP-614 says is missing
- **E19** (instrument): the same control for the doublet arithmetic specifically, since the 86 is what carries the weight
- **E20** (statistic): superseded by E26 (K-STAT-39)
- **E21** (statistic): superseded by E26 (K-STAT-39)
- **E22** (statistic): superseded by E26 (K-STAT-39)
- **E23** (statistic): superseded by E26 (K-STAT-39)
- **E24** (statistic): superseded by E26 (K-STAT-39)
- **E25** (statistic): superseded by E26 (K-STAT-39)
- **E26** (statistic): restate what the suppression *is* rather than how it varies: a stochastic keyskip is the only mechanism consistent with one parameter, and its fire rate is what the deficit fixes at 0.807
- **E27** (statistic): use the count as the channel: the fire rate 0.807 is a measured parameter of the construction, so a candidate decode can be tested for whether it *could* have produced 86 survivors at that rate before any language model is applied
- **E28** (instrument): run the repair-aware DP over the priced spaces - the clock key-pages and the MT seed families - with the fire count as the screen, since a candidate that cannot produce ~359 fires at 0.807 is rejected before any language model is consulted
- **E29** (instrument): lift the one-fire-per-position restriction, then point the screen at the clock key-pages and read what survives
- **E30** (statistic): the difference identity (K-INST-368) as a key-recovery handle rather than only as a decoder bound - a candidate key is inconsistent when the positions demanding a difference it does not contain exceed the fire budget
- **E31** (instrument): test the bound on the corpus per page, since page-level reordering would destroy adjacency inside a page and the deficit is measured whole-book
- **E32** (instrument): state the residual space precisely: base stream, rearrangement, thinning - three stages where only the last is observable, which is the honest statement of what a solver is up against and the right frame for C17's denominator
- **E33** (instrument): run the same screen over derived variants of the same material - reversed, offset, per-page reset, alphabet folded onto 29 - since the screen costs a fifth of a second and the library is already here
- **E34** (instrument): the screen is now cheap enough to run over generated keystreams rather than library texts - short-seed PRNG families at the corpus length, which is where the priced spaces actually live
- **E35** (data): if the images are ever supplied, run the rebuild claim; until then cite the dot census and ghost layer with the hash and cite the flowers as a reading
- **E37** (instrument): re-run the full 445 653-timestamp window across the three families when the machine is not carrying another sweep; the instrument is plant-verified and priced at 1.53 ms per candidate, so the run is minutes of wall clock, not a project
- **E38** (theorem): the same treatment for the fire *count*: if a theorem can bound how many positions the deficit allows to fire, given only the doublet count and the suppression rate, then the screens get a second provable bound and the corpus's 86 doublets become a constraint on the fire pattern rather than a statistic

## Rows that are about the instruments, not the cipher

Kept in the same file because a dead instrument is knowledge, and because the next reader should not have to rediscover that it is dead: E12 (K-INST-359), E13 (K-INST-364), E17 (K-INST-350), E19 (-), E28 (K-INST-366), E29 (K-INST-367), E31 (K-STAT-42), E32 (K-STAT-43), E33 (K-INST-371), E34 (K-INST-372), E37 (-).

## Debt: experiments recorded since 2026-12-15 with no row

None. Every experiment recorded since the map began has been read back into it.

Rows: 37 observations, 35 claims cited, 11 instruments, 28 experiments exempt with a written reason.

