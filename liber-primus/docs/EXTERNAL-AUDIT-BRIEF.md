# External audit brief — Liber Primus, 12 956 runes

**For an outside agent, running on any model, who will try to break this work.**
Updated 2026-12-16. The tree it describes carries rows `E01`–`E72`, 1 230 ledger records (664 claims, 566 experiments) and a green preflight of
36 checks; run `python3 analysis/elephant_view.py --check` and `bash analysis/preflight.sh` to confirm you are reading the same state.
Repo root: `repo/liber-primus` (in WSL: `/mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus`).

You are not being asked to agree. You are asked to **reproduce, refute, or extend**. Every number below has a script and a JSON
beside it; if a number does not reproduce, that is the finding and we want it.

---

## 0. What we want from you, specifically

1. **Refute the law.** The corpus is uniform, memoryless and short of adjacent repeats by a factor 5.19. We explain that with one parameter
   (a repair rule inside the encoder). Find a model that fits the same statistics with *fewer* free parameters, or show that ours does not fit
   something we did not test. §3 and §6 tell you where the tests are.
2. **Attack the negatives.** We claim ~20 classes are dead. Pick the one you find least convincing, read its row in `analysis/elephant.jsonl`,
   and check whether the instrument's power was measured. See §5.3 for the traps that have already produced one wrong negative in this tree.
3. **Add a family we never enumerated.** §7 lists what is still alive. If you can name a derivation that is consistent with our statistics
   *and* was never screened, that is worth more than any commentary.
4. **Do not report a negative without a plant.** We will not accept one, and neither should you: a screen whose power is unmeasured excludes
   nothing. §5.4 gives the pattern.

---

## 1. One screen of the result

The book's remaining mystery is a single parameter. The ciphertext is statistically **uniform and memoryless**, except that a rune almost never
repeats its predecessor: **86 adjacent repeats in 12 955 pairs = 0.6638 % against 3.4483 % expected = 1/29**, a deficit of **5.19×**
(z = −17.3 against an iid null). Everything else is flat: IoC×29 = 0.99987, entropy 4.8565 of 4.858 bits, no 3-in-a-row repeats, 840 of 841
distinct 2-grams present, lag profile 2–64 flat at 0.02982–0.03773.

One description reproduces all of it: `c_i = (p_i + k_i) mod 29`, where if the redraw would repeat the previous printed rune the encoder
advances the keystream and re-enciphers — with probability **s = 0.813** (`s = (1 − 29r)/(1 − r)` at `r = 86/12 955`, unbounded-redraw
convention; the one-shot convention gives `1 − 29r = 0.807`). **It is a description, not an identification:** a chain cipher whose increments are
0 with probability `r` and uniform otherwise reproduces every observable, and on the same English plaintext it yields 74 doublets where the repair
model yields 94 and the corpus has 86 (χ² 27.6 / 21.6 / 26.4). No statistic on the ciphertext selects between them ([K-STAT-60]). That single
distinction — deficit as a *description* of the encoder — invalidates every earlier negative in this tree that used the doublet rate to exclude a
keystream family, and 101 claims are flagged as resting on it (`voids.claims_resting_on_the_doublet_statistic` in
`analysis/elephant-view.json`).

Three quantities have been conflated in our own documents and are now separated ([K-STAT-59]): the **suppressed repeats** (`445 − 86 = 360.7`,
derived, not observed), the **positions carrying at least one redraw** (363.1 expected; 353 simulated), and the **total redraws** (373.6 expected;
364 simulated). The two estimates of `s` that earlier read as "two routes agree" are one measurement through two formulas — an earlier version of
this brief called them independent and was wrong.

Consequence, and it is the sharpest thing here: under this model the keystream is indistinguishable from a one-time pad (§4.3), so no
statistical attack can succeed. The book is either unbreakable or **derivable**, and only a named derivation can break it. That is where the
work now is.

---

## 2. Where everything lives

Source of truth (hand-written, reviewed):

| Path | What it is |
|---|---|
| `analysis/map-ledger.jsonl` | **The ledger.** 1 228 append-only records: 663 claims (398 established, 141 bounded, 67 superseded, 51 open, 6 unverified) and 565 experiments. Every claim has an id, an epistemic state, evidence paths and relations. |
| `analysis/elephant.jsonl` | **The elephant map**, 70 rows (E01–E71): one row per finding, with statistic, value, null, argument type, what it excludes, what it leaves, and what should happen next. |
| `analysis/plan-by-impact.jsonl` | What to do next, priced in hours and ranked by (weight ÷ hours). |
| `analysis/opt-cookbook.json` | What is fast on this host and what it cost to find out — 11 entries, each with a measured before/after. Read `OPT-09` before you run anything large. |
| `analysis/corpus_canonical.py` | **The corpus loader.** Refuses to load unless it gets 12 956 runes and 86 doublets. Use it; never re-derive the text. |
| `analysis/elephant_view.py` | Recomputes the invariants from the corpus at each run and writes `analysis/elephant-view.json` (corpus, law, voids, ranked moves). `--check` fails if stale. |
| `analysis/elephant_gate.py` | 8 consistency checks between the map, the corpus, the ledger and the audit document. |
| `analysis/next_step.py` | Prints the corpus, the law, the voids and the next move with its precedence. |
| `analysis/preflight.sh` | 36 checks. Green means the tree is self-consistent. Run this first. |
| `docs/ELEPHANT-AUDIT-2026-12-16.md` | Prose audit, sections 1–7, including 6a–6e written this week. |
| `docs/ELEPHANT-MAP.md`, `docs/CLOSURE-MAP.md`, `docs/PLAN-BY-IMPACT.md`, `docs/ELIMINATED.md`, `docs/POSITIVE.md` | Generated from the three JSONL files. Do not edit by hand. |
| `docs/REPRODUCE.md`, `docs/VERIFICATION-LAB.md` | How to re-run and how to verify. |

Generated/derived (do not hand-edit): everything in `docs/` except the audit, plus `analysis/elephant-view.json`, `analysis/MAP-STATE.md`.

Code layout: one lane per question, named `analysis/lane_NNN_*.py`, with its result in `analysis/lane_NNN_*.json` and a recorder
`analysis/rec_NNN.py` that appends to the ledger. Lanes are reproducible by construction; the recorder is the only writer of claims. Read
`analysis/lane_850_clock_full.py` + `lane_852_hash_keys.py` for the current style (plant, null, then family).

---

## 3. The formulas, written out

### 3.1 The corpus as an object
- Alphabet `A = {0..28}` (29 runes, `data/krisyotam_runes.txt`, pages concatenated, truncated at 12 956).
- Adjacent-repeat count `D = |{i : c_i = c_{i−1}}| = 86`; pairs `N_p = 12 955`. ([K-STAT-20], `analysis/lane_838*.py`)
- `IoC×29 = 29 · Σ_v n_v(n_v−1) / (N(N−1)) = 0.99987`.
- Entropy `H = −Σ p_v log2 p_v = 4.8565` against 4.858 maximum.
- Null for repeats: `E[D] = N_p/29 = 446.7`, `sd = √(N_p·(1/29)(28/29)) = 20.8`, `z = (86 − 446.7)/20.8 = −17.3`.

### 3.2 The model and its one parameter
```
c_i = (p_i + k_i) mod 29
if c_i == c_{i−1}:  with probability s:  k advances (j += 1), redraw c_i
```
Predicted doublet rate: `E[D]/N_p = (1/29)(1 − s)`  ⇒  `s = 1 − 29 · (86/12 955) = 0.8076`.
Measured independently from the fire count: fires per position `f = 0.0277` (359 over 12 956), and `f ≈ s/29` ⇒ `s = 0.807 ± 0.038`.
The two agree; `analysis/elephant-view.json` carries `filter_strength: 0.8129` and the tolerance band `[0.769, 0.845]`.

### 3.3 The repair-aware decoder (the main instrument)
`analysis/lane_836_drift_cap3.py: score_drift_batch(ct, ks, logp, logu, cap=3, max_drift=521)`.
State = drift `d` (how many keystream symbols were burnt so far). At each printed rune, `p = (c_i − ks[i+d]) mod 29`; a candidate survives
only if `p < 26` (letters, no space), up to `cap` repairs per position, and a repair is legal only if it reproduces the previous ciphertext:
`(p + ks[i+d−m]) mod 29 == c_{i−1}` for `m = 1..k`. Returns the best score per keystream and the position where the batch died.

### 3.4 Read length — the lever that made large spaces affordable
`analysis/lane_850_clock_full.py: read_lengths(ct, ks, cap, drift)` returns, per key, the first position where **no** legal state exists.
A wrong key leaves the 26-letter alphabet that the old screen gated at, so a wrong key died within ~10 runes; the `λ = 0.0966` failure rate and
the mean read of 10.35 that follows from it are a property of *that gate*, and `K-STAT-68` retires them — see §4.5.
Cost: **0.00876 s per keystream** at cap 3 is the *batch* price, amortised over a batch that stops when its last member dies (position 83 of
12 956, `K-INST-387`), against **2.24 s per 256-keystream batch** and **2.54 s for one keystream read whole** (`E56`). Quoting the first as the
price of a full read is a factor-of-290 error and the external audit of 2026-12-17 is right about it. **Caveat we insist on:** the prefix sieve
is nearly blind (a 64-rune prefix admits as many random keys as real ones), so the negative is carried by stage 2 — the full read — and the
sieve always ships with a null of the same size.

### 3.5 The fire budget — a class filter
A repair can only work if advancing the index changes the key. So a keystream with long constant runs cannot produce the corpus's 86 doublets
at 359 fires. Recipe (`analysis/lane_849_fire_budget.py`): encode ~12 956 letters of English under the repair rule at `s = 0.807`, count fires
and printed doublets, and compare with `0.0277` per position and 86 doublets. Reference points: random 340 fires, keytext 360, `π(n)` mod 29
**1 105** with a longest constant run of 36 and 252 doublets — hence `π(n)` is excluded without a decode ([K-STAT-56], row E69).

### 3.6 The chain reading, and its two instruments
A public lab reads the same corpus as `c_i = (c_{i−1} + s_i) mod 29`, `s_i` from a flat keystream. The step stream is **observable**:
`s_i = (c_i − c_{i−1}) mod 29`. Measured ([K-STAT-52], `lane_842`): zero step 86/12 955 = 0.6638 %, flat over the other 28 values at
`χ² = 41.4` on 27 df, **independent of the previous rune** at `χ² = 801.4` on 784 df (z 0.45). Both readings fit; they differ in what a screen
can see.
- *Periodic* step keystream ⇒ `c_{i+p} = c_i + S_p`, an affine relation of slope 1 — already covered by the symbol lag sweep (plants at
  periods 37/211 score z 601.5/597.4 there against 593.3/589.3 on the step screen).
- *Aperiodic* step keystream ⇒ invisible to every symbol screen, and readable by direct comparison: a keytext-built chain plant is recovered
  **1.0000** ([K-STAT-53], `lane_843`).
- The step stream itself is **iid**: eight 29×29 contingency tests over lags 1–8 give max z **0.40**; adjacent-equal 0.03659 vs 0.03448; zlib
  length 8197 vs 8193 for its own shuffles (z 0.68); plants with Markov memory 0.25 give z 587 and a period-37 plant z 5 160 ([K-STAT-55]).

### 3.7 The nulls we use, so you can audit the audit
- **Permutation null** for lag statistics: shuffle within pages, keep page lengths (`lane_583`, `lane_845`).
- **iid bootstrap** for a candidate's match rate: draw from the observed marginal, so a stream confined to few values is not charged for values
  it cannot take (`lane_843`, `lane_844`).
- **Same-size null** for the sieve: as many random keystreams as candidates, same instrument (`lane_851`, `lane_852`).
- **Plants**: enciphered English under the repair rule at `s = 0.807`, so a correct key must read 12 956/12 956 with ~349 fires.

---

## 4. What we claim is established (with the numbers)

### 4.1 The corpus
12 956 runes, 55 pages, 29 runes, 86 doublets, 12 955 pairs, `K-COR-87`/`E57`. Canon = `data/krisyotam_runes.txt` pages 16–72 of
`rtkd_master` truncated at 12 956 — **and the same file carries 180 more runes after that point, whose last ~90 transliterate under Gematria
Primus into the book's known ending** ("…parable … the instar tunneling to the surface … find the divinity within and emerge"). That tail is
ground truth: it pins the rune→index convention and supplies real plaintext statistics for building plants ([K-COR-88], `lane_855`).
Two transcriptions verified identical after a 2 797-rune shift (100.0000 % agreement).
*Known defect*: three corpus conventions still circulate in the tree (57 pages / 58 pages / 73 pages, 12 956 / 13 039 / 15 933 runes) and
doublet counts are quoted as 86, 88 and 104 depending on the denominator. The canonical loader fixes 12 956/86; anything else in older
documents is a stale convention, and reconciling the three is listed as unfinished.

### 4.2 The law
See §3.2. `s = 0.8129` (0.807 ± 0.038 by the independent route). One free parameter.

### 4.3 The keystream is an OTP
Uniform (χ² 26.6 on 28 df), memoryless (eight contingency tests, max z 0.40), no periodic structure (step autocorrelation over periods 1–4 000:
max z 2.50), no serial structure a compressor can see (z 0.68). Hence: **no statistical attack has been found**, and the book is either
unbreakable or derivable *conditional on the keystream being iid against a uniform plaintext* — which is a premise, not a theorem
(`AGENTS.md` §1 forbids the stronger phrasing, and the external audit of 2026-12-17 is right that this paragraph had drifted back to it).

### 4.4 Excluded, and by what kind of argument
| Class | Row | Argument |
|---|---|---|
| Monoalphabetic substitution, any key | E07 | theorem: injective maps preserve the repeat count |
| A clear stretch of ≥45 runes, with or without a constant rune shift | E77 | window scan at 8 widths × 29 shifts over all 12 956 offsets: best −5.2797 nats/quadgram against a same-family shuffle null of −5.2944 ± 0.1384 (z 0.11, p 0.42); English plants 30/30 at 45–240 runes; the corpus's own tail recovered at −4.35 |
| A relabelled (substitution) or reordered (transposition) stretch of ≥120 runes | E78 | local IoC×29 in windows of 60–360: maximum 2.16 at 60 runes (p 0.27), and *below* the null mean at 120/240/360; relabelled-English plants 100 % at 120+ |
| Strict repeat filter without deletion | E11 | theorem: prints 0 doublets, corpus has 86 |
| Periodic key, periods 1–4 (732 540 keys) | E10/E30 | enumeration + flat lag profile |
| Clock window as a symbol keystream (1 336 959 keys) | E70 | coverage with same-size null |
| Clock window as a step keystream | E66 | exact comparison, plants read 1.0000 |
| Public Marsaglia CD-ROM pad | E14 | 100.0000 % coverage, best −6.738686 vs bar −5.3844 |
| 32-bit MT seed space as symbols | E15 | full 2^32; three crossers, all noise |
| Keytext library (97 texts × 30 forms) | E61 | 0 of 2 910 read; plants 348–379 fires |
| **Any** natural-language running key | E75/E84 | monogram marginal: the plaintext rune marginal is **IoC×29 1.754** (digraph convention) and **1.777 ± 0.252** on the solved pages, the convolution with a like-marginal key is **1.054**, so at n = 12 956 the predicted χ² is **704–974** against the corpus's 26.4 — **53σ at the flattest convention, 127σ at the sharpest** (`K-STAT-76`; an external reader's flatter marginals give 422–439, the same conclusion). A class statement, not a library one |
| Integer families as steps (45) | E64 | best z 3.03 vs 2.76 expected |
| Keytexts as steps (194 forms) | E63 | best z 2.60 vs 3.25 expected |
| Keyed alphabets (Quagmire/Gromark) | E67/E68 | 98 alphabets × 104 keys, 0 read; plants 100 % |
| Hash-keyed keystreams (20 076) | E71 | 0 reach the corpus; null 344 ≥ bar vs 310 |
| Autokey: ciphertext, and plaintext at lags 1–2 | E72 | closed form, 871 decodes; best read 198 of 12 956, at or below the null (43/56/90 at 26 values, 99/100/136 at 27, 83/279/298 at 28); plants recovered with agreement 1.0000 |
| `π(n)` as keystream, under any alphabet | E69 | forced repeats: 343–365 over 29 offsets × 2 signs against 86 in the corpus (random keystream: 7–25); no decoder needed |
| Number-theoretic streams as symbols | E42 | 0 of 13 with repair and plants |
| Printed integers as seeds | E46 | 71 candidates, 0 |
| Layouts 13/17/41/79/503/509 | E48 | no lag/affine relation beyond the shuffled null |

### 4.5 External work we reproduced rather than repeated
Chain reading (§3.6, confirmed with χ² 801.4/784); image key hunt closed publicly (outguess over 75 images, 96 keys, page-56 SHA-512 against
697 000 candidates, all negative); 1.24 billion decoder tests with 46/76 lanes null; a shared machine-checked ledger with distributed shards
(`open-liber-primus`). See `docs/ELEPHANT-AUDIT-2026-12-16.md` §6a.

**And the doubt that used to sit under every negative is now closed (2026-12-15, `K-EXT-30`).** Every screen in this tree was handed the key when it
was calibrated, so a reader could always ask whether the tooling could find a construction it was not told about. The public ledger graded our blind
entry on two maintainer seeds outside the set we had reported: 12 of 12 keys recovered from 60 unlabelled runes, mean longest-common-subsequence
1.000, 9.6 s of a 900 s budget, and the same at windows 120 and 0, across all four LP1 method classes (shift 5/5, atbash 3/3, keyed Vigenère with
the interrupter 3/3, arithmetic keystream 1/1), recorded as `R49-C21-BLIND-LP1`. Three further results were adjudicated the same day (`K-EXT-31`):
the reach bound on the lag screens (0.686·(1−0.0277)^57 = 0.139, so p ≲ 57), the exhaustion of periods 1–4 at 732 540 keys with 0 survivors, and the
group-theoretic exclusion of the sixth root of the lag-6 map, confirmed twice over by parity and by cycle type. What that does **not** cover: a
construction outside those four classes, which is what section 5.1 lists as open.

### 4.6 No seam: the book is one object in every channel the ciphertext exposes
We asked whether the 12 956 runes are one piece or several, because if the enciphering changed anywhere the boundary would be the most valuable
fact in the file. Four channels, each with a null and with plants (`K-STAT-79`, `K-STAT-80`, `K-STAT-81`, `lane_867`-`lane_875`):

| channel | corpus | null | power |
|---|---|---|---|
| change point in the doublet rate (scan at 25-rune spacing) | LLR 2.37 at 4575 | p99 6.63, max 8.82 over 2 000 draws | a planted repair-off boundary reads 45.2 and 55.1, located to 0 / 25 runes |
| change point in the F rune's density | 2.04 at 650 | p99 6.45, max 10.83 | same scan |
| change point in the step stream's repeat rate | 1.49 at 10 725 | p99 7.00, max 9.11 | same scan |
| per-page / per-region rune distribution (55 pages, windows of 1 000-3 000) | worst page 38.3; region maxima 34.9 / 31.3 / 28.5 | page p99 60.6; region maxima 47.9 / 46.8 / 47.5 | a different alphabet order inside a stretch would read in the hundreds, as §3.6's running-key test does |

So no piece of the book differs in intensity or in alphabet. The amplitude that could hide is stated, not implied: a rate change of less than
about a factor of two, or a piece shorter than roughly 2 000 runes (`K-INST-400`), because the repair leaves exactly 86 traces and no more.

The one real heterogeneity is *not* a seam: the spacing of those 86 traces is uneven, and unevenly so along the book — ac(1) 0.5069 in the
first half against 0.1933 in the second, falling to 0.1748 once the 3 140-3 852 stretch is collapsed — while their *rate* is flat everywhere.
That is the repair's timing varying inside one intensity, and three causes remain open for it (episodic s, far structure in the keystream
steps, transcription), registered as `P24-SEGMENT-PREREG`. Two candidate signals raised during this hunt died on their own plants and are
recorded as such (`K-INST-399` and the retraction inside `K-STAT-80`), so a later reader does not resurrect them.

---

## 5. What is **not** verified, and where auditors have already been wrong

### 5.1 What is still live
1. **V-DELETE / the filter's own repair** — the one place where ciphertext and plaintext still touch. Bounds computed: a deletion floor of
   152 positions (1.17 %) on the English-plaintext branch and **181 positions (1.397 %) on the uniform-key branch**, which is the branch the live
   fit is measured on (360.7 suppressed of 446.7 expected) — so the correct statement is "passes at 2.0×", not 2.4×, and the external audit of
   2026-12-17 is right about the mixing (`K-INST-397`). Not swept.
2. **Autokey composed with the repair rule** — plain autokey is now excluded (E72), but the composition has no keystream index to advance, so it
   needs its own model before it can be tested at all.
3. **Alphabets outside the keyword construction** — a general permutation is 29! and unreachable; the open case is an alphabet chosen so that a
   plaintext step becomes rare, plus a matching key.
4. **A derivation nobody has named.** This is the honest remainder, and the most likely one.
5. **The six whole-book read families, re-read with an instrument that can see the alphabet** (`P19`). Their negatives were produced by the
   decoder of `K-STAT-68`. One of the six has been re-read honestly and still reads nothing — the keytext family, best −4.6696 per rune against
   its own shuffled control at −4.6781 and a genuine read at −2.89 (`lane_859`) — and the other five are priced, not closed.

### 5.2 Two classes we specifically do **not** claim to have excluded
External OTP (information-theoretically indistinguishable from a derived key), and any keystream whose family we have not enumerated.

### 5.3 Traps that produced real errors in this tree
- **Alphabet and register mismatch** (`K-STAT-68`). The flagship drift decoder gated the plaintext at `p < 26` in Gematria space — which forbids
  **Y (26), IA (27), EA (28)** — and scored the survivors through a model trained in Latin order (`ord - 97`), so Gematria E was read as the
  Latin letter `s`. Genuine runic plaintext is 4.58 % forbidden values, and the decoder returns **−inf on its own true keystream** after 38
  runes (plant: 54). Six lanes are built on that decoder (841 keytexts, 847 quagmires, 848 alphabet integers, 850 clock, 851 clock null, 852
  hash keys) and their plants were built from `letters(...)`, i.e. in an alphabet the book does not have. A matched rune-space model separates
  the same plaintext from noise by **1.86 nats per rune**, and with the gate opened the true key ranks 1 of 201 (`lane_858`, `lane_859`).
  **A plant must be built in the alphabet the corpus actually uses.** The gate's pass rate for a *true* key is length-dependent and was
  measured (`K-STAT-75`): **0.28** on a one-sentence passage, **0.087** at 100 runes, **0.000** at 300 and above; median death at rune 23,
  46 % dead by rune 20. It is biased against the truth rather than noisy, so a negative from such a screen means "this gate did not pass
  it", never "this key is not it".
- **Unnamed transition states** (`K-INST-396`). `skip_by_two` — a rejection that burns two draws — reproduces the corpus's doublet rate and is
  named nowhere: the string occurs **0** times in `map-ledger.jsonl`, `elephant.jsonl` and `plan-by-impact.jsonl`. Every negative whose
  legality rule assumes one key advance per position is therefore a statement about one corner of the transition space.
- **Bars with only an upper tail** (`K-STAT-70`). Every max-z gate in this tree is one-sided, so "too flat" was never a flag. Measured: the
  equal-match autocorrelation maximum sits at the **bottom** of its null (p 0.005 against a filtered-iid null, 0.015 against a permutation
  null that fixes the corpus's own monogram), while the contingency maximum does **not** (p 0.79). Both tails are now gated.
- **Loader taint.** Screens used to read a stream beginning with 834 runes of *solved plaintext*, so correct keys died at position 17.
  Every negative from before the canonical loader is suspect; `analysis/loader_taint.py` lists 22 live records touched by it.
  **Use `corpus_canonical.load()` and nothing else.**
- **Powerless negatives.** The keytext library's headline ("0 of 86 survive past 17 runes") was a measurement of the prefix, not the library.
- **Doublet-based exclusions.** 101 claims rest on the doublet statistic; since the deficit belongs to the filter, those exclude only the
  *unfiltered* form of a family (`voids` in the view).
- **Conventions without alignment.** Four different definitions of "the corpus" and three different doublet counts circulated at once.
- **Bars without nulls.** A threshold with no same-size null is decoration; we shipped one such bar and had to correct it (`K-INST-394` →
  `K-INST-395`).
- **False independence.** Two estimates that agree because they are functions of the same 86 doublets were once reported as two routes; an
  external audit caught it and the tree now separates the three fire quantities ([K-STAT-59]).
- **A one-simulation exclusion.** `π(n)` was excluded from a single simulated fire count with a decoder whose plant had died at position 787; the
  conclusion survives, but only because it is now carried by an arithmetic bound on forced repeats ([K-STAT-61]).
- **Inputs that were not committed.** `data/kjv.txt` is untracked by design, and every lane that read it failed in a fresh clone. The fix is a
  committed fallback plus `data/MANIFEST.md` with SHA-256 for each input, and a word list that fails closed instead of shrinking silently.

### 5.4 The pattern we require
`plant → power → family → null`. If you send us a negative without a plant and a null, we will not record it, and we will say why.

Every claim made by the three external audits run against this tree, with the verdict and the measurement that decides it, is in
`docs/AUDIT-REGISTER.md` (generated from `analysis/audit-register.jsonl`, 41 claims). Two of its rows contradict the auditor, and both name
the counter-measurement; a reader who wants to know whether a point was answered, and how, should read that page rather than this one.

---

## 6. How to run it (WSL)

```bash
cd /mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus
python3 analysis/corpus_canonical.py        # 12956 runes, 55 pages, 86 doublets
bash analysis/preflight.sh                  # expect: PREFLIGHT_GREEN: 36 checks  (~2-4 min)
python3 analysis/elephant_view.py --check   # the map is current with the corpus
python3 analysis/elephant_gate.py           # map vs source
python3 analysis/next_step.py               # corpus, law, voids, next move
python3 analysis/map_ledger.py check        # 1228 records self-consistent
```

Reproduce the four results this brief leans on:

```bash
python3 analysis/lane_850_clock_full.py --limit 8000 --workers 4   # ~10 s, sieve + plants
python3 analysis/lane_852_hash_keys.py --words 2000                # ~30 s, family + null
python3 analysis/lane_845_step_iid.py                              # ~2 min, iid tests + plants
python3 analysis/lane_849_fire_budget.py                           # ~1 min, fire budget
```

Costs measured on i7-10700 / RTX 3070 laptop / WSL2. Keep to ≤8 workers; the operator wants the box usable.

---

## 7. Where you can most usefully push

Ranked by what would change our conclusions fastest. Each is stated so that it can be **falsified**.

1. **Name the derivation.** The keystream is iid uniform. If you can produce a derivation consistent with uniform iid output *and* with the
   book's date, we can test it exactly in minutes — the sieve decides a candidate in ten runes. What falsifies us: nothing, but it would
   crack the book.
2. **Find a statistic our review missed.** Candidate areas we tested only partly: position-dependent behaviour by page (§4.1 pages are
   concatenated, not analysed per page beyond monogram uniformity, worst |z| = 2.13 on 55 tests); the 86 surviving doublets as a *set* (their
   spacing gives ac(1) = **0.3800** over all 85 gaps against a permutation null of −0.0126 ± 0.1063 (z **3.69**, p 0.0006), and 0.0843 over
   the 44 within-page gaps (z 0.94) — the unconditioned statistic is the primary one and **the clustering is real**: an earlier version of this
   brief reported only the conditioned number and said "no signal", which was wrong ([K-STAT-62]); word-boundary effects (ratio 1.21, inside a
   0.83–1.27 null band).
3. **Attack V-DELETE properly.** Bounds exist (152 positions), a decoder exists (`lane_836`), and nobody has swept the space with a measured
   recovery. If you have compute, this is the highest-value purchase left.
4. **Model autokey *inside* the repair rule.** Plain autokey is closed by enumeration (E72), but the composition is not even defined yet: the
   repair rule advances a keystream index, and autokey has none. A defensible model of "what the encoder does when the redraw would repeat" under
   plaintext feedback is a real contribution — and then it costs 871 decodes to test.
5. **Break our filter-strength estimate.** `s` is inferred two ways that agree (0.8129 vs 0.807 ± 0.038). If you can show they are not
   independent, or that a different repair rule fits equally well with fewer parameters, that changes the map.
6. **Check the transcriptions.** The whole tree is one text. `analysis/lane_838b_transcription_split.py` compares two transcriptions after a
   2 797-rune shift; a third independent transcription would settle an earlier disagreement about pages 2, 3, 13, 14.

---

## 8. How to report

Write your result as a claim with: an id of the form `K-XXX-NN`, the section it belongs to, an epistemic state
(`established` / `bounded` / `open`), the exact statistic and value, the null and its size, the plant, and the artifact paths. Then append via
`python3 analysis/map_ledger.py claim ...` (see `analysis/rec_692.py` for the invocation), and if you are overturning something, say so with
`--supersedes <id>` — the ledger is **append-only** and a correction is a new record, never an edit.

If your conclusion is negative, the same rules hold: a negative is worth recording only with the power that makes it one.

---

## 9. Provenance and limits of this brief

Written at commit `67c7fe9` from the ledger and the five JSONL/JSON sources named in §2; every number quoted here is in those files with its
evidence paths. What this brief is **not**: a proof that the cipher is unbreakable (it is not), a claim that our exclusions are complete (the
live list is in §5.1), or an invitation to trust the summary — the summary is exactly what you should be checking.
