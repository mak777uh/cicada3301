# The elephant, audited: one law, one wound, and what is left to search

2026-12-16. Written after a full pass over the ledger (644 claims, 550 experiments), the closure map, the elephant map's 56 rows
and the 78 kernel-checked theorems. Two of its findings are corrections of this project's own work: the corpus was not one text
in practice, and the screens that produced the most-quoted negatives could not have found the key. Both are recorded, both are
cheap to fix, and neither changes what the cipher looks like.

## 1. The pile, made consistent first

Nothing below is quotable until the text is settled, so it was settled first (`lane_838`, `lane_838b`, `K-COR-87`, `E57`).

| candidate corpus | runes | doublets | rate | IoC x 29 |
|---|---|---|---|---|
| krisyotam, truncated at 12 956 (**the ledger's loader**) | 12 956 | 86 | 0.6638 % | 0.99987 |
| krisyotam, in full | 13 136 | 89 | 0.6776 % | 0.99984 |
| `rtkd_master` pages 16..72 | 12 956 | 86 | 0.6638 % | 0.99987 |
| `rtkd_master` minus the stale readable set (**what the key screens load**) | 13 875 | 113 | 0.8145 % | 0.99998 |
| the same loader, first 12 956 runes (**what the screens actually screened**) | 12 956 | **107** | 0.8259 % | 1.00020 |

The two transcriptions are one text. `rtkd_master` opens with fifteen pages krisyotam does not carry; after the offset of 2 797
runes they agree on **100.0000 %** of runes, and pages 16..72 reproduce the canonical text exactly. The readable-page set the
screens subtract is stale by that offset: it misses pages 2, 3, 13 and 14, which are readable pages, so the screened stream
begins with **834 runes of solved plaintext** (3.001 % doublets) and 85 runes of `AN END` before the book starts.

That is not a blemish, it is a wound: a drift Viterbi over 12 956 positions asks **one** path to explain **every** position, so a
stream that opens with plaintext cannot be read by the book's keystream however right that keystream is. Planted and measured
(`lane_839`, `K-INST-388`, `E58`): the same keystream reads **12 956 of 12 956** on the clean book and dies at positions **17, 12
and 6** on the loader's stream. The 86 keytexts rejected in 19 s (`K-INST-371`) are therefore *superseded*, not reinterpreted.

## 2. What the corpus is, as a mathematical object

One measured law, and it is smaller than the map suggests (`lane_837`):

- **uniform**: IoC x 29 = 0.99987 on 12 956 runes, entropy 4.856 of 4.858 bits, all 29 values used, each at least 399 times;
- **one defect, at lag one**: 86 doublets in 12 955 pairs = 0.6638 % where uniformity gives 3.4483 %, a **5.19-fold deficit at
  −17.4σ**; from lag 2 to 64 the equality rate is **flat at 3.475 %** (range 3.015–3.756), i.e. independence;
- **no memory beyond one symbol**: runs of length 3 number **0** and runs of length 4 number **0** against 86 doublets, and the
  repeat rate after a kept repeat is 0.000 against 0.0082 after anything else. A nearest-symbol filter predicts 86 x 0.0066 ≈ 0.6
  triplets, so zero is the expected answer, and any window rule, plaintext-driven filter or pre-mixing filter would not give zero;
- **deficit is alphabet-blind**: per-symbol doublet counts fit at χ² = 31.3 on 28 df (p ≈ 0.30);
- **one parameter describes the whole anomaly**: a nearest-symbol suppression of strength **s = 0.813** on a uniform draw
  reproduces both the doublet rate and the zero tail. The ledger's independent estimate from the fire count is 0.807 ± 0.038
  (359 fires / 12 956), and 0.813 sits inside it.

So the printed stream is: uniform over 29 symbols, i.i.d. except that a draw equal to the previous printed symbol is redrawn
with probability ≈ 0.81. Written as a cipher,

    c_i = (p_i + k_i) mod 29      k uniform i.i.d. (or derived)
    if c_i = c_{i-1}: with probability s, k advances and c_i is redrawn

and **the doublet deficit is a property of the `if`, not of `k`**. That sentence is the elephant's trunk, and it is what the map
has been circling: `K-INST-335`'s additive floor (any additive stream gives exactly 1/29) is true of the cipher without the `if`,
and void with it. The project already knows this in one place (`K-OPEN-18`) and has not carried it to the other 77 claims.

## 3. What the ciphertext can and cannot say

The audit's hardest statement is an accounting one:

- the entire visible departure from an i.i.d. uniform stream is **one parameter at one lag**; everything else is at the sampling
  level — **840 distinct 2-grams out of 841 possible**, 9 945 distinct 3-grams of 24 389 (expected 10 050), **zero** repeated
  8-grams, **zero** runs of three, per-symbol χ² 26.6/28 (p ≈ 0.30). The 2-gram saturation is the sharpest form of it: the text
  uses essentially every adjacent pair the alphabet allows, which is what full mixing looks like;
- with `k` uniform, `c` is *independent of `p`* — a one-time pad, in the strict sense. There is no statistic on the ciphertext
  that can recover the plaintext, and no amount of doublet work, lag profiles, permutation tests or change-point scans will
  change that. The corpus is not under-analysed; it is, in that model, empty of handles;
- the only place plaintext information can re-enter is **through a hypothesis about how `k` was derived**, because then `k` is
  not free and the acceptance test ("does this decode to English") becomes a measurement rather than a guess;
- the filter makes that test *feasible*: a wrong derived keystream dies within tens of positions under the hard letter mask
  (measured: 6–17 positions with a corrupted stream, and ~83 for random keystreams on the corpus), so the price of a hypothesis is
  milliseconds, and a hypothesis space of 10⁹–10¹⁰ becomes hours rather than years.

Which is the answer to "can we already decrypt it". Not from the text: the text is a pad. What is left is a finite list of
derivations, ranked by how much the surrounding material (solved pages, printed integers, primes, the clock, the 3301
conventions) constrains them — and that list is short enough to be swept.

## 4. What is excluded, and what of it survives this audit

Twenty classes are dead. Four by Lean theorem, two by full coverage, the rest by statistic or by an instrument that could not
have seen the target. The audit sorts them by whether they survive the removal of the doublet statistic and of the loader:

**Still dead, and nothing here touches them**
- monoalphabetic substitution, any key — `adjCount_map_of_injective`: an injective relabelling preserves adjacent-equal count
  exactly, and no key search moves 86 to ~445;
- strict anti-repeat filter, and strict keyskip — a filter that never repeats cannot print 86 doublets;
- transposition alone — preserves the multiset, whose random permutation carries ~3.5 % doublets;
- page-restarting keys — `K-STAT-19`: no two pages share a keystream, 27σ below the shared-key prediction;
- public pad (Marsaglia CD-ROM) — 100.0000 % of 17 639 963 712 offsets;
- V-SILENT as a threshold on the printed symbol — the corpus uses all 29 values, each ≥ 399 times.

**Weakened by the audit**
- every "keystream excluded by its doublet rate": 77 live claims, void as stated, because the rate belongs to the filter;
- every key-screen negative that loaded the contaminated stream: void until re-run (section 1);
- the periodic-key negative: the theorem covers a strict stepper, and a probabilistic filter is outside it; the difference
  spectrum is at the independence level at lags 2–3 400, which is *not* evidence against a long period, only against a short one.

**Alive, ranked**
1. **derived keystream families** (PRNG seeds, hashes of printed integers, the clock window) under the filter — the only branch
   where a sweep is a measurement;
2. **V-DELETE / silent deletion under feedback** — the mechanism can create the deficit without touching the key, and its incidence
   floor is 152 positions (1.17 %);
3. **plaintext-dependent feedback (autokey-class)** — not excluded by anything, needs a decoder that models the dependence;
4. **V-TWOLAYER** — a container rather than a hypothesis until a specific pair is pre-registered;
5. **external OTP** — unfalsifiable by construction, and honest to say so.

## 5. The better moves, in cost order

| move | cost | what it buys |
|---|---|---|
| **P0-CORPUS** — fix the page list, assert 12 956 / 86 in the loader, re-run the cheap families (keytexts, printed integers, arithmetic streams) | 0.4 h | converts the tree's most-quoted rejections from anecdotes into measurements; nothing else is worth doing first |
| **P4-CLOCK** — the clock space at cap 3 on the clean corpus, batched over keystreams | 0.27 h on 12 threads (3.25 h serial) | a complete, readable null over 1 336 959 keys × 3 families, or plaintext |
| **stage-1 screen for the seed spaces** — 20-position prefix screen, batched, before the full DP | ~0.5 h to build and calibrate | makes 2^32 seeds ≈ 12 core-hours instead of 10 500; the only way a 32-bit space is ever "done" |
| **Lean** — the lemmas the survivors still need (deletion incidence under a probabilistic filter, the composition bound) | 0.5 h | removes classes without searching them; the marginal cost is seconds |
| **publication / upstream** — tier1 confirmed upstream | 6 h | other people's sweeps, which is the only way the pad branch ever closes |

What not to do: any further work whose statistic is the doublet rate, the lag profile or a permutation null. Section 3 says why,
and section 2 says the model has no free parameters left to fit.

## 6a. What the rest of the field has, measured against this one

Six public laboratories work the same 12 956 runes. Four things they hold are worth recording, and one of them is a gap in our
instrument rather than a disagreement about the data (`E62`, `K-EXT-17`..`K-EXT-20`, `K-STAT-52`).

- **The chain reading.** `Leo-Y-Zhang/LiberPrimusAnalysis` reports that the only family reproducing the fingerprint is a chain
  cipher — each rune the previous rune plus a non-zero step from a flat, aperiodic keystream — and that the step is uniform on
  1..28 and independent of the rune before it. Measured here: the step is zero 86 times in 12 955 (0.6638 %), flat over the other
  28 values at χ² 41.4 on 27 df, and **independent of the previous rune at χ² 801.4 on 784 df (z 0.45)**. The claim holds. It is
  a re-description rather than a rival — a chain with strictly non-zero steps prints no doublets, so it needs a zero-step mass of
  0.0066, which is our filter strength inverted — but it names a different **search object**: our drift screen searches a
  keystream of symbols, and a step keystream is invisible to it (`P14-CHAIN`).
- **The image key hunt.** The same lab closed it: outguess over 75 images with no key and 96 keys recovers every known 2014
  payload and nothing else, page-56 SHA-512 matches none of 697 000 archive candidates, and none of the no-key payloads, the
  growing string or the raw image bytes is the keystream. This tree has no image key-source work, so it is coverage to cite.
- **A billion decoder tests.** `RiskAverseTech/cicada-ioc` reports 1.24 billion decoder tests, 46 of 76 lanes closed null, and
  notes that a page pair sharing a keystream would show in the raw between-page IoC at under 2σ across 1 485 pairs — the same
  power problem our `K-STAT-19` documents from the other side.
- **A shared, replay-checked ledger with distributed shards**, `open-liber-primus`: Facts / Possible ciphers / Ideas per section,
  a protocol that charges for every bit of a recipe and requires a replayable search, and named brute-force shards. That is the
  only free compute this problem has, and it has an import path for existing work (`P15-OLP`).

The lesson the comparison teaches is uncomfortable and useful: two labs reached "only a chain cipher fits" and "only a filtered
additive stream fits" about the same corpus, and **both are right**, because no statistic on the text can separate them — the
separation is made by which screen you can build.

## 6b. The screen that section 6a asked for, built and measured (`E63`, `K-STAT-53`)

The gap `K-STAT-52` recorded was closed in one lane, and the closure is smaller than the row assumed, which is the useful part.

- **Under the chain reading the keystream is directly observable.** `s_i = (c_i − c_(i−1)) mod 29`, so searching a step keystream is a
  comparison, not a decode. On a chain plant built from a keytext the comparison recovers **1.0000** of the keystream.
- **A *periodic* step keystream was never a gap.** If the steps repeat with period p then `c_(i+p) = c_i + S_p`, an affine relation of
  slope 1 at lag p, which the symbol lag sweep already counts: on plants at periods 37 and 211 the step screen scores z **593.3** and
  **589.3**, the symbol screen **601.5** and **597.4**. The row's own wording — "a chain keystream is invisible to our screens" — is
  right only for the aperiodic case, and is corrected here rather than in place.
- **An *aperiodic* step keystream is invisible to both symbol instruments**: on a chain plant with steps from a generator both stay flat
  (z 4.61 and 4.16 over 4 000 lags), and a shuffled-corpus null for the same statistic reaches **9.16**, so those are not near-misses.
- **On the corpus the step stream is flat**: autocorrelation over periods 1..4 000 inside pages, max z **2.50** at lag 20, no lag over
  4.2. The symbol lag sweep over the same periods gives max z **5.29** at lag 276 against shuffled nulls of 9.16 / 5.29 / 5.29 — inside
  its own null, so the lag profile carries nothing at these periods either way.
- **First family through the comparison**: the 194 keytext forms as step streams, best z **2.60** against an expected maximum of
  **3.25** for 194 draws of nothing, none over 3.

What this changes: `P14-CHAIN` drops from 1.5 h to 1 h and its probe is `done` — the instrument exists, its power is exact, and what
remains is pointing the other family lists at the step stream. What it does not change: the periodic-key exclusion stands (`K-COR-69`,
`K-INST-367`), because a repeating step is exactly the affine relation those screens already counted.

## 6c. What the step stream being iid implies, and what it let us close (`E65`, `E66`)

Two lanes follow from 6b, and together they are the sharpest statement this audit can make about where the elephant is not.

- **The step stream has no structure of its own** (`K-STAT-55`, `E65`). Eight 29×29 contingency tests over lags 1..8 reach at most
  z **0.40**; the adjacent-equal rate is 0.03659 against 1/29 = 0.03448; and the stream does not compress against its own shuffles
  (8197 against 8193, z 0.68). The instruments are not blind — a Markov step at 0.25 self-transition scores z **587**, a period-37
  step stream z **5160**. So under the chain reading the keystream is a **one-time pad**, and no statistical handle on it can exist.
- **Which means only a named derivation can break the book**, and the first such space is now closed exactly: the clock window
  (`K-INST-391`, `E66`). 445 653 authenticated seconds × {MT19937, SHA-256 counter mode, drand48} × three mappings × four offsets =
  36 combinations, **0 survivors** against 0.0007 expected false ones per combination; the per-page restart convention matches
  **no seed on two pages**. The sweep costs **seconds**, not the 3.25 h the symbol-reading screen was priced at, because the steps are
  observable and the comparison's power is 1 — the planted key is the only seed flagged, in every family.

The three-hour purchase became a measurement. That is the recurring lesson of this audit (no. 1, no. 5, no. 8): price an instrument before
buying compute with it, and prefer the object you can observe over the object you must decode. What the pair does **not** say: that the
cipher is unbreakable. It says the break cannot come from statistics — it has to come from a derivation, and the derivations left are named
(seeded generators beyond the clock window, a window outside the authenticated timestamps, mappings this lane did not test, and the filter's
own repair, which is the one place where ciphertext and plaintext still touch).

## 6d. A class the ledger never recorded: a secret alphabet inside the repair rule (`E67`)

Searching the ledger for `quagmire`, `alberti` or `mixed alphabet` returned **nothing**. The class was not excluded, it was absent — and it
matters, because the theorem that looks like it covers it does not: an injective map cannot change how many neighbours are equal, so a swap
*after* the key is excluded (**K-STAT-20**), but that argument counts an un-suppressed stream. Put the repair rule inside the swap and the
redraw triggers on the *printed* rune, so 86 doublets comes out for **any** alphabet, and the alphabet is invisible to every statistic at
once: marginal uniform, 86 doublets, iid steps.

Only a decode can see it, and now one has run: 98 alphabets (identity plus one keyed alphabet per keytext) × 104 keys = **10 192 decodes,
none** keeping a letter path to the end, with the identity control reproducing the earlier negatives and plants reading **12 956 of 12 956**
(353–376 fires). The 784 integer-key decodes are **unreadable, not negative**: those keystreams force 1 011–1 105 fires against a 520-cell
drift axis, and the integer plant dies at 727 — that half is `P16-ALPHABET`, priced at 0.3 h.

What stays open is the sentence the community's own topic ends on: an alphabet chosen so that a plaintext step becomes rare, together with a
matching key. A general permutation is 29! and unreachable by enumeration, so that case can only fall to an idea, not to compute.

## 6e. The clock window, read whole under both readings (`E70`, `K-INST-395`)

The plan's top row was the last big named space nobody had read end to end. It is now read twice: as a step keystream (6c) and as a symbol
keystream (here), and both readings close it.

- **The statistic that made it cheap.** The cap-3 screen carries a hard constraint that costs nothing to test: a wrong key puts a rune outside
  the 26-letter alphabet about three times in twenty-nine positions, so it **dies in ten runes**. Read length, not score, decides a key.
- **The result.** All **1 336 959** keys (445 653 authenticated seconds × mt19937, drand48, SHA-256) read at most **186 of a 256-rune prefix**;
  a null of the same size from iid uniform keystreams reaches **180** with **14** keys past 128 positions, against **12/12/9** for the three
  clock families — indistinguishable. Stage 2 stops the three longest reads at **155/186/180 of 12 956**: they do not survive one rune past
  their prefix.
- **The price.** **269 s** on eight workers, not the 3.25 h the row was priced at, and the plants read 256/256 and 12 956/12 956 (fires
  347–361).

With this, both readings of the clock window are shut, and what is live is a short list rather than a long one: the filter's own repair (V-DELETE),
plaintext-dependent feedback (autokey), alphabets outside the keyword construction, and the possibility that the derivation is something nobody
has named. That last item is the honest one: the audit can now say the keystream is uniform, memoryless, iid and not derived from the clock,
and it cannot say what it *is*.

## 6f. Autokey excluded by enumeration, not by a screen (`E72`, `K-STAT-58`)

Autokey sat on the live list for days because it looked like a search. It is not. `c_i = p_i + p_(i−1)` gives `p_i = (c_i − p_(i−1)) mod 29`, so
the whole plaintext follows from the start values: **1** decode for ciphertext autokey, **29** at lag 1, **841** at lag 2. That is an afternoon of
arithmetic, and it comes with its own null (the same recurrence on 40 random corpora), because a uniform stream reads tens of runes of letters by
chance.

Result: the best read over all 871 decodes is **198 of 12 956** runes, and every configuration sits at or below its null (43/56/90 at 26 values,
99/100/136 at 27, 83/279/298 at 28). Plants are recovered exactly — lag 1 and lag 2 both read 12 956/12 956 with agreement **1.0000** — so the
recurrence is sound and the corpus simply does not satisfy it. Ciphertext autokey also closes by argument: its plaintext *is* the step stream,
which §6c measured to be iid uniform.

The live list is now two classes and an admission: the filter's repair (V-DELETE), alphabets outside the keyword construction, and the
possibility that the derivation is something nobody has named. Autokey *inside* the repair rule is not on the list as excluded — it is not even
defined, since a repair advances a keystream index and autokey has none, and that model is now an explicit invitation to outside readers.

## 6g. An external audit was run against this tree, and it was right about four things (`E73`)

An outside agent worked from a fresh clone on 2026-12-16 and produced five findings. Writing the disposition down is the point: a correction
that is not in the ledger did not happen.

- **The fire count was not an independent estimate** (`K-AUD-02` → **K-STAT-59**). `lane_828` computes 359 as *445 expected equal pairs minus 86
  observed*, so `0.807` and `0.8129` are one measurement through two formulas, and `elephant_view.py` called it a check. It no longer does. Three
  quantities had also been conflated: suppressed repeats **360.7** (derived), positions with at least one redraw **363.1 expected / 353
  simulated**, total redraws **373.6 expected / 364 simulated**.
- **The mechanism is not identifiable from the ciphertext** (`K-AUD-01` → **K-STAT-60**). A chain cipher with increment 0 at probability
  `r = 86/12 955` reproduces every observable; on the same English plaintext it gives **74** doublets where the repair model gives **94** and the
  corpus has **86** (χ² 27.6 / 21.6 / 26.4, IoC×29 0.99997 / 0.99950 / 0.99987). The repair model is a description, not an identification.
- **The `π(n)` exclusion rested on one simulation with an unestablished decoder** (`K-AUD-03`) — and the conclusion now stands on arithmetic
  instead (**K-STAT-61**): a printed repeat is *forced* wherever the plaintext repeats across an unchanged keystream. For `π(n)` that is
  **343–365** over 29 offsets and both signs against **86**, with a random keystream forcing **7–25**. No cap, drift or alphabet changes it.
- **The public copy could not reproduce the lanes** (`K-AUD-04`). `data/kjv.txt` is untracked by design, and every lane calling
  `l834.english()` died in a fresh clone; `lane_852` silently shrank its word set. Fixed: a committed Bible fallback that prints its source,
  a fail-closed word list, and `data/MANIFEST.md` with the SHA-256 of every input.
- **HMAC-SHA256 was never in the hash family** (`K-AUD-05`) — accepted as work, recorded as `P17-HMAC` with the audit's protocol as its
  requirement.

What the audit did not overturn: the corpus, the deficit, the uniform marginals, the clock closure, the keytext, alphabet, hash and autokey
exclusions. What it did change is the tree's *voice* about the filter, and that change is worth more than a number.

## 6h. A second external audit, and it took a claim away (`E74`, `E75`, `E76`)

A second outside reader reproduced every core number of the brief exactly and then found what the first audit could not see from a fresh clone.

- **The clustering was real and we had conditioned it away** (`K-STAT-62`, supersedes `K-STAT-39`). Over all **85** gaps between the 86 doublets
  `ac1 = 0.3800` against a permutation null of `−0.0126 ± 0.1063` (**z 3.69**, p 0.0006); over the 44 within-page gaps, 0.0843 (z 0.94). Both
  come from one dataset, **41 of the 85 gaps were being discarded**, and the unconditioned statistic is the primary one if the doublet process is
  homogeneous. "No signal" was too strong, and the earlier claim was superseded through the ledger's own path.
- **The running-key class, not just the library** (`K-STAT-63`). English plaintext under an English key, both mapped through Gematria, gives
  monogram χ² **832** on 28 df (**873** with the repair filter) and IoC×29 1.062, against the corpus's **26.4** and 0.99987 — about **113σ**. That
  turns `E61`'s "0 of 2 910 forms" into a statement about every natural-language key, including texts nobody collected.
- **The step screens are blind to autokey with drift** (`K-STAT-64`). `K-STAT-58` excluded autokey without the filter by closed-form decode; the
  composition needed its own model, and the audit built the plant that shows a step screen would see it as noise (step monogram χ² 25 on 27 df).
  The instrument that would work — a drift-aware beam over plaintext hypotheses — is now `P18-AUTOKEY-BEAM`.
- **The tail is ground truth** (`K-COR-88`, `E76`). `data/krisyotam_runes.txt` holds 13 136 runes; the 180 after the canonical 12 956 end in
  "…parable … the instar tunneling to the surface … find the divinity within and emerge", and the first ~90 of the tail do not read. The
  rune→index convention is pinned on real plaintext, and the cipher/plain boundary sits inside the tail rather than at 12 956.

What this costs and buys: one claim withdrawn, one class strengthened from bounded to established, one instrument limit recorded before it could
produce a false negative, and a plaintext anchor for future plants. That is a better return than any lane written this week.

## 7. Audit of the audit


Two mistakes were made inside this pass and are recorded rather than tidied away:

- the first comparison of the two transcriptions was at position 0, found 3.44 % agreement against a chance level of 3.45 %, and
  concluded they were **different books**; page lengths refuted it in one line (`lane_838b`);
- the run-length and per-symbol tests were first computed on the **loader's** 13 875-rune stream, which is how the 113-doublet
  figure entered this audit's own working notes before it was traced to pages 2, 3, 13, 14.

Both are the same class of error — measuring on a text that is not the text — which is why the recommendation to assert the corpus
inside the loader is a recommendation to make that class of error impossible, not merely unlikely.

---

Sources: `analysis/lane_837_elephant_audit.py`, `lane_838_corpus_reconcile.py`, `lane_838b_transcription_split.py`,
`lane_839_contaminated_screen.py`, `lane_834_fire_multiplicity.py`, `lane_835_batch_cap3.py`, `lane_836_drift_cap3.py`;
ledger claims `K-COR-87`, `K-INST-385`–`K-INST-388`, `K-STAT-17`, `K-STAT-19`, `K-STAT-20`, `K-STAT-23`, `K-INST-335`,
`K-STAT-50`, `K-STAT-51`; rows `E54`–`E59`.

## 6i. A third audit, and this one was about the instrument (`E79`–`E81`)

The third external reader did not argue with a number; it read the decoder and found that the decoder could not read the book. All 41 atomic
claims of all three audits are in `analysis/audit-register.jsonl`, generated into `docs/AUDIT-REGISTER.md`, so nothing here is answered only
in prose. What this audit changed:

- **The flagship decoder is alphabetically blind** (`K-STAT-68`, `E79`). `lane_836.score_drift_batch` gates the plaintext at `p < 26` in
  Gematria space — forbidding **Y, IA, EA** — and scores what survives through a model trained in Latin order, so Gematria E is read as Latin
  `s`. Genuine plaintext is 4.58 % forbidden values, the decoder returns **−inf on its own true keystream at rune 38** (plant: 54), and its
  plant lived in `letters(...)`, an alphabet the book does not have. A matched rune-space model separates the same text from noise by **1.863
  nats per rune**, and with the gate opened the true key ranks **1 of 201**. Six lanes read through that decoder; one of them (the keytext
  family) has been re-read with the repaired instrument and still reads nothing, at −4.6696 against its own shuffled control at −4.6781.
- **The law has one degree of freedom** (`K-STAT-69`). 0.812884 = 0.807487/(1 − r): the two s values are algebra, and the solved pages cannot
  supply a second measurement because they are unfiltered (2.771 % against the iid 3.448 %, z −1.55).
- **The lower tail is now measured, and it is small** (`K-STAT-70`, `E80`). The equal-match maximum sits at the bottom of its null: 2.124
  against 3.112 ± 0.702 (p 0.005), and 2.991 ± 0.686 under a permutation null that fixes the monogram (p 0.015). The audit's other arm does
  not reproduce: its contingency maximum reads 8.316 against 7.402 ± 1.091 (p 0.79), not 0.40 against 1.80. One flag, no disproof of the iid
  premise, and a two-sided gate is owed (`P20`).
- **The deficit is uniform below a page** (`K-STAT-71`): 0 doublets at 54 page boundaries, where a per-page restart would put 1.86 — so the
  repair does not restart on each page, which nothing in this tree had said. Per-rune χ² 27.7 on 28 df; solved pages 2.771 % against the
  block's 0.664 % as a named transcription control.
- **The single missing bigram is BB** (`K-STAT-72`), a doublet, which is what the repair predicts.
- **Eighteen families it said we never enumerated read nothing** (`K-STAT-73`, `E81`): base-29 Champernowne and Copeland–Erdős, rule 30,
  xorshift32, KISS99, MWC1616, six constants in base 29, six RC4 keys — 72 variants, best −4.7220 against a read bar of −3.2, every family's
  own plant recovering at rank 1 of 20.
- **Two of its findings were wrong**, and the register says so with the measurement: R28/L3's write-up exists (`analysis/round28/L3/RESULTS.md`,
  and the ledger cites the round five times), and the contingency hyper-flatness does not survive reconstruction.

The plan's first row is now the instrument and not an enumeration: `P19-ALPHABET-RE-READ` re-reads the five families that remain, because a
labelled derivation behind a decoder with no power is exactly the failure this audit found.
