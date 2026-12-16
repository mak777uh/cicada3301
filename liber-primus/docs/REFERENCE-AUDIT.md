# The reference sheet, re-read at the source

*2026-12-17. A paste arrived listing about sixty links with a claim about what each one closes. This document is the result of opening the ones that
mattered instead of trusting the list. Machine-readable form: `analysis/reference-audit.json`; the ledger rows it produced are `A9-01` to `A9-10`.*

## What the sheet got right

Fourteen sources checked out as real and reachable, and four of them are worth acting on:

| source | what it actually is | what it changes for us |
|---|---|---|
| **open-liber-primus** | coordinated record plus the **word-preservation thesis**: the book preserves word boundaries through encryption, so a valid decryption must put dictionary words in the fixed slots | a screen this tree has never run, and it is cheap - see `P32` |
| **Dukotah #19 / #30 / #45** | three open upstream challenges: the T7 mechanism, telling a mechanism from chance, and a *second implementation of a ledger negative* | our plant instruments are exactly the submission format; `#45` is the cheapest external validation available to us |
| **Leo-Y-Zhang, via FlareZ123 #1541** | the September-2026 "28-symbol chain cipher, flat aperiodic step keystream, no public key source satisfies it" fingerprint | it is our step-flatness statistic (chi-square **41.4 on 27 df**, z 0.44) seen from outside - external agreement on a number we already hold |
| **njloof/cicada-lp2-sweeps** | pre-registered MC-calibrated cross-page running-pad sweeps, and the observation that **LP2 page 55 is missing from every known lineage** | a concrete lead for the 12 956 / 13 039 / 15 933 convention problem, which this tree has listed as unresolved |

## Where the sheet is wrong, and why it matters

The paste is a lead sheet, not a citation list. Four of its statements do not survive contact with the source:

1. **njloof is not eight campaigns and 391 million alignments.** The repository says four campaigns, about **74.5 million** alignments, three clean
   negatives and one public self-correction. A factor of five.
2. **RiskAverseTech is not 1.24 billion decodes and 46 of 75 lanes.** What the repository states is eight controlled negatives on a depth-two IoC test
   over the 56 unsolved pages, plus a model-panel loop gated on the ciphertext's own statistics.
3. **T7 is not our discovery.** Upstream issue `#19` already publishes **r = +0.380, p ≈ 0.001**, independently replicated, with the gaps concentrated
   at stream positions **2739-4388**. Our 0.3795 and our desert addresses are a replication of that, and the ledger must say so rather than let a later
   reader think we found it. The *mechanism* is the open part, which is what our three branches price.
4. **The transcription white spot is not white.** The paste says nobody has compared the transcriptions character by character; `lane_278` and
   `lane_838b` do exactly that in this tree, and `lane_838b` settles it: one text, with a fifteen-page prefix offset that made an earlier comparison look
   like chance agreement. njloof's page-55 observation is the same defect from the other side.

And one of its hopes is already closed: the 2014 steganography toolchain. **FlareZ123 #463** reports no generic transfer of the 2014 OutGuess/OpenPuff
toolchain to the LP2 images - the signatures of the known carriers do not appear. The paste proposes that route as live; it is not.

## The one comparison I tried to settle this session, and could not

Boxentriq's totient tool documents the F skip on the **plaintext** side: a cleartext F is escaped, copied out unchanged, consuming no shift. Our
convention puts F on the **ciphertext** side as an insertion that consumes no key value. Both explain page 56 in principle, so the page is the place to
ask which it uses.

`analysis/lane_884_anend_f_escape.py` asks, and the answer is that this re-implementation cannot decide it:

| model | whole page |
|---|---|
| plaintext escape, no skips (the tool's rule) | **36 / 85** prints |
| ciphertext null + legality-constrained skips (our rule, re-implemented here) | **37 / 85** prints |
| unconstrained jumps up to 40 values per position | **85 / 85**, by spending **50** free choices |

The third line is the useful one: an alignment allowed that much freedom reproduces any page, which is why the legality constraint exists. But the first
two lines mean my re-implementation is not the tree's decoder - the established alignment of this page lives in `lane_262`/`lane_263`, which reach a
single mismatched rune under one rune-order convention (`IA`/`EA` swapped) and none under the other. So the F-convention question is **open**, and it is
open against a specific instruction: rebuild it from `lane_263`'s alignment rather than from scratch. It matters because every totient-class exclusion
downstream rests on this page.

## What is worth buying, and what is not

| proposal | verdict |
|---|---|
| word-preservation screen (`P32`) | **buy.** The ciphertext's word slots are physical, 3316 of them, so any candidate key can be scored by the dictionary rate of the words it produces. New, cheap, and it is the strongest constraint the community has stated that we never implemented |
| upstream challenges `#19`, `#30`, `#45` | **enter, with the user's approval** - these are external actions. `#45` is the cheapest: an independent implementation of a negative we already hold |
| coverage diff against njloof, RiskAverseTech, gahitchi (`P33`) | **buy.** Three labs have swept overlapping algebra. Recording the union and the difference protects us from both duplication and the false white spots the paste advertises |
| artwork layer (`#33`) as a layout null for T7 and lag-5 | **blocked on input.** We hold no page images; the measurement needs them. The question is good - if our two structures are typesetting artefacts, this is where it shows |
| RNGeesus / SMT seed recovery | **not now.** It inverts a generator from its outputs. LP2 gives us no outputs until something decodes, so the keyskip sweep stays a sweep |
| ALICE (bijective head) | **one cheap experiment at most.** It is the right shape for a 29! permutation but it learns a substitution over a known plaintext language; our pi-composition is a key-space permutation. As an initialiser it competes with a Hungarian start that already failed the funnel |
| CryptanalysisBench, the AI-cryptography news | **context only.** A benchmark of primitives with specifications. LP2 has no specification to attack, which is the whole point |

## The number this session leaves behind

Nothing here changed a verdict, and none of it was supposed to: it is a reading pass. What it did change is the ledger's honesty about provenance - the
T7 number is a replication of upstream `#19`, two laboratory counts in the paste were inflated by factors of two to five, and one white spot was already
filled by our own lanes. Two items are now priced (`P32` word slots, `P33` coverage diff), one is blocked on input, and one convention question is
recorded as open instead of quietly assumed.

## Second pass, same day: the sheet's convention problem closes

The sheet lists `12 956 / 13 039 / 15 933` as an unresolved disagreement, and this tree has carried it the same way for months. `lane_885` closes it by
mapping the pin's pages onto the rtkd master by **exact content** - a correspondence a wrong mapping cannot pass - and then adding up:

| count | decomposition |
|---|---|
| **12 956** | the 55 unsolved pages this project pins |
| **13 041** | 12 956 + the AN END page at **85** runes |
| **13 039** | the same with AN END at **83** - the whole difference is one page's length |
| **13 136** | 12 956 + 85 (AN END) + 95 (PARABLE), the krisyotam lineage's total |
| **15 933** | **2 797** (fifteen LP1 pages) + 13 136, the rtkd master, with one empty page |

Both reconstructions are exact. The map is one-to-one over master pages 15..70, master page 65 is empty, and no unsolved page of that lineage is absent
from the pin. So the three numbers were never three corpora, and nothing was silently missing from what every statistic here is computed on.

**A hypothesis I formed and killed in the same pass.** `relikd_p54-55.txt` holds 308 runes; its last 76 are this project's page 54, so the 232 runes in
front of them looked like a full unsolved page nobody counts - which would have been a serious finding. They are our page **53**. relikd's numbering runs
one higher than the pin's in the tail, and a reader who trusts a file name will rebuild that mistake; the record now says so, and `lane_885` maps by
content for exactly this reason.

**Prior art on the F question, found in the same sweep.** Two sources deal with the ordinary-versus-literal F distinction that `lane_884` could not
settle: upstream issue **#21 (C11)** names ledger row `R48-M1-C11-ALT-CONSTRUCTION-BASELINE` and ships `c11_beam_hidden_f_rev2.py` with F interrupters
and a soft filter, and **dbourdeau/cyphersolver #1753** records a page-55 boundary at `p = 129` where only `m = 9, 12, 21` pass with an ordinary F and
none pass with a literal F. So the open question must be reopened *from that prior art*, not re-derived from scratch.

**One mirror, not one laboratory.** `mariostabile1/cicada3301` reproduces this project's upstream verbatim - same title, same OTP-class verdict, same
12 956 over pages 0-54. It is a copy, not a second measurement, and the sheet's framing of it as a fork to watch is how phantom corroboration enters a
field.

Still worth buying, after the second pass: **P32** (word slots), **P33** (coverage diff), and now **P35** - whether AN END prints 83 or 85 runes, which
is an hour and the last piece of the convention question.
