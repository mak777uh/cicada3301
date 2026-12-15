# The audit register

Every atomic claim made by an external audit against this tree, with the verdict and the measurement that decides it.
Generated from `analysis/audit-register.jsonl` by `analysis/audit_register.py`; do not hand-edit this page.

**56 claims from 5 audits.** confirmed 42, partly 4, refuted 2, executed 2, accepted 2, open 1. By state: 41 closed, 15 open.

Two rows are worth reading first, because they are the ones where the register contradicts the auditor rather than
agreeing with them: **A3-14** (the contingency hyper-flatness does not reproduce - observed 8.316 against a null of
7.402 +- 1.091, lower-tail p 0.79, where the audit reports a corpus value of 0.40 against a null of 1.80) and **A3-17**
(R28/L3's write-up exists, at `analysis/round28/L3/RESULTS.md`, and the ledger cites the round five times).

## Audit 1 - 2026-12-10, five findings, all five accepted

| id | claim | verdict | what decides it | disposition |
|---|---|---|---|---|
| A1-01 | the fire count 359 was presented as an independent estimate of s | **confirmed** | K-STAT-59: 359 = 445 - 86, derived; three fire quantities separated (360.7 suppressed, 363.1 positions, 373.6 redraws) | K-STAT-59 recorded; elephant_view.py no longer calls it a check |
| A1-02 | the mechanism is not identifiable from the ciphertext (a zero-increment chain reproduces every observable) | **confirmed** | K-STAT-60: chain at r = 86/12955 gives 74 doublets vs the repair's 94 and the corpus's 86; chi2 27.6/21.6/26.4 | the law is a description, not an identification |
| A1-03 | the pi(n) exclusion rested on one simulation with an unestablished decoder | **confirmed** | K-STAT-61: a printed repeat is forced wherever the plaintext repeats across an unchanged keystream - 343-365 for pi(n) over 29 offsets and both signs against 86 | conclusion now carried by arithmetic, no decoder needed |
| A1-04 | the public copy cannot reproduce the lanes (untracked data/kjv.txt, a word list that shrinks silently) | **confirmed** | data/MANIFEST.md with SHA-256 per input; committed fallback Bibles; lane_852 fails closed | fixed and pinned |
| A1-05 | HMAC-SHA256 was never in the hash family | **accepted** | recorded as work, not as a defect | P17-HMAC in the plan with the audit's protocol as its requirement |

## Audit 2 - 2026-12-16, four findings, one of which took a claim away

| id | claim | verdict | what decides it | disposition |
|---|---|---|---|---|
| A2-01 | the doublet-gap clustering is real and the tree conditioned it away | **confirmed** | K-STAT-62 over all 85 gaps: ac1 +0.3800, permutation null -0.0126 +- 0.1063, z 3.69, p 0.0006; within pages +0.0843 (z 0.94) | K-STAT-62 supersedes K-STAT-39; ELEPHANT.md prose corrected |
| A2-02 | running key is excluded family-wide, not just for the library | **confirmed** | K-STAT-63: English plaintext under an English key gives monogram chi2 832 on 28 df (873 with the filter), IoC x29 1.062, against 26.4 and 0.99987 | E61 strengthened from a library statement to a class statement |
| A2-03 | the step screen has no power against autokey with drift | **confirmed** | K-STAT-64: the plant's step stream is flat, chi2 25 on 27 df against the corpus's 41.4 | recorded as an instrument limit; P18-AUTOKEY-BEAM added |
| A2-04 | the tail of the corpus file is ground truth | **confirmed** | K-COR-88: 13 136 runes in the file, 180 after the canonical 12 956; the last ~90 read straight off Gematria Primus | E76; the tail is now the recommended plaintext model for plants |

## Audit 3 - 2026-12-17, F1-F8, the instrument audit

| id | claim | verdict | what decides it | disposition |
|---|---|---|---|---|
| A3-01 | the decoder gates the plaintext at p < 26, which forbids Y, IA and EA | **confirmed** | K-STAT-68: 4.58 % of genuine plaintext is forbidden (Y 55, IA 8, EA 18 of 1769 runes); the true keystream returns -inf at rune 38 (plant 54) | lane_858, lane_859 |
| A3-02 | the language model is trained in Latin order (ord - 97) and applied to Gematria indices | **confirmed** | lane_836.letters() returns ord(c) - 97; the same model scores genuine plaintext at -inf and cannot separate it from noise | matched rune-space model built from the same English; separation 1.86 nats per rune, z 45.4 |
| A3-03 | the plant was built in a 26-letter alphabet the book does not have, so the quoted power is against the wrong alphabet | **confirmed** | lane_836 main: plain = letters(...)[:LENGTH]; same construction in lane_841's plant | the repaired decoder is certified on a plant of solved-page runes: rank 1 of 61 |
| A3-04 | power against the real target is 0 by construction | **confirmed** | K-STAT-68: a decoder that rejects its own true key has no power on any key of that form; the repair restores rank 1 of 201 | as above |
| A3-05 | this breaks the whole-book negatives E61, E67, E68, E70, E71 | **partly** | E61 re-read with the repaired decoder still reads nothing (best keytext -4.6696 per rune against its own shuffled control -4.6781 and a genuine read at -2.89, lane_859). E67/E68/E70/E71 are not yet re-read: the negatives stand as measurements of a broken instrument, not as negatives | K-STAT-68 voids them as negatives; P19 prices the re-read of the remaining five |
| A3-06 | the brief names none of the three conditionals (key space, transition model, register) | **confirmed** | brief 3.3 and 5.3 as they stood | 5.3 now names the alphabet/register trap and the unnamed transition states; K-INST-396 |
| A3-07 | skip_by_two, which burns two draws and reproduces the corpus doublet rate, is named nowhere in the tree | **confirmed** | K-INST-396: the string occurs 0 times in map-ledger.jsonl, elephant.jsonl and plan-by-impact.jsonl | recorded as a transition-model gap; every single-advance negative is conditional on it |
| A3-08 | the register trap (a Latin or Welsh register drops decoder power to 0.33 / 0.00) is absent from the brief | **confirmed** | no occurrence of 'register' or 'Welsh' in docs/EXTERNAL-AUDIT-BRIEF.md before this change | brief 5.3 now carries it, citing round18/L7 |
| A3-09 | lane_836.load_corpus still uses the stale READABLE set that E57/E60 flag as tainted | **confirmed** | lane_836 line 40 and 65-73: READABLE = {1,4,5,6,7,8,9,10,11,12,15,73} | K-INST-396; the repaired decoder reads corpus_canonical.load() and nothing else |
| A3-10 | the quoted 0.00876 s per full read is an amortised batch price (a full read costs 2.54 s), a factor-290 error in wording | **confirmed** | K-INST-387 states it as a batch price stopping at position 83; E56 gives 2.54 s for one keystream read whole | brief 3.4 rewritten to quote both prices and name the error |
| A3-11 | the two s values are both algebraic functions of the same D = 86, so the 'independent check' is a tautology | **confirmed** | K-STAT-69: s_recursive = s_single / (1 - r) with r = 86/12955; 0.807487 and 0.812884 from one observed number | K-STAT-69; the law has one empirical degree of freedom and the band must carry the semantic choice |
| A3-12 | the fire count is latent and not observable from the ciphertext | **confirmed** | K-STAT-59 already separates the three fire quantities; E54's 0.02802 per position is a simulation calibrated to D | no claim rests on an observed fire count |
| A3-13 | s cannot be calibrated on the solved pages because they are unfiltered - a hypothesis the audit itself proposed and refuted | **confirmed** | recomputed: solved pages 49 doublets in 1768 pairs = 2.771 %, iid expectation 3.448 %, z -1.55 - consistent with iid, so no filter to measure | recorded; the audit's self-refutation is correct and is kept in the register |
| A3-14 | the corpus's contingency max z (0.40) sits below every null draw (null mean 1.80, min 0.51, p < 0.0025) | **refuted** | K-STAT-70: recomputed on the same page-aware filtered-iid null - observed 8.316, null 7.402 +- 1.091, null min 4.769, lower-tail p 0.79. Their two numbers (0.40 and 1.80) cannot both come from the statistic this tree computes | recorded as refuted with the number; the direction of the claim does not survive reconstruction |
| A3-15 | the equal-match autocorrelation max z (2.50) sits at the bottom of its null (p < 0.0066), which would break the iid premise from inside | **partly** | K-STAT-70: direction reproduces, magnitude does not - observed 2.124, filtered-iid null 3.112 +- 0.702 (min 2.122, p 0.005); under a permutation null that fixes the corpus's own monogram, 2.991 +- 0.686 (min 2.037, p 0.015). p 0.015 over one statistic is a flag, not 1e-5 and not a disproof | two-sided gate added (P20); the premise is not overturned |
| A3-16 | no lower-tail gate exists for any max-z statistic in this tree | **confirmed** | every bar in the tree is one-sided (bar 4.2 = sqrt(2 ln 4000)) | P20: report a lower-tail p beside every max z in the view and the gate |
| A3-17 | R28/L3 finished 2 500 207 seeds but has no RESULTS.md and no ledger row, so the result does not exist | **refuted** | analysis/round28/L3/RESULTS.md exists and reconstructs the verdict from the committed artefacts (NULL in every cell, best pmax 6.3148); the ledger mentions R28 in 5 records | no write-up owed; the audit read the round's index rather than the lane directory |
| A3-18 | PROBLEM.json is stale: it lists KDF/F-01/A-03/PHP as open although round 16 closed them | **partly** | PROBLEM.json is generated by build_problem.py and its search_space_status is a summary that points at LEDGER.json as authoritative; whether an individual family is stale depends on that snapshot, which AGENTS 2 already labels stale | P21: generate search_space_status from the live ledger and gate cross-artifact staleness in preflight |
| A3-19 | the leaves of E61/E63/E66/E71 (per-page reset forms, periods over 4000, other window mappings, sentence passphrases, keys from the book's own text) are not in the brief and are unpaid | **confirmed** | brief 5.1 listed four live classes and none of these tails | P19/P21 carry them as a priced queue |
| A3-20 | under the repair model the single missing adjacent bigram must be a doublet XX | **confirmed** | K-STAT-72: the only absent adjacent bigram in 12 955 pairs is (17,17) = BB | recorded as an identity the model predicts and the corpus satisfies |
| A3-21 | doublets at the 54 page boundaries would distinguish a per-page filter reset (1.86 expected) from a continuous filter (0.36), and 2-3 would confirm the reset | **executed, claim's expectation not met** | K-STAT-71: 0 doublets at 54 boundaries. A per-page reset would put 1.86 there (P of zero about 0.16), a continuous filter 0.36 | the filter does not restart per page - a structural fact no claim here stated before; whole-book continuity is supported |
| A3-22 | per-rune doublet counts would show overdispersion if s were rune-dependent | **executed, clean negative** | K-STAT-71: chi2 27.7 on 28 df against the monogram-implied expectation summing to the 86 observed | no rune-specific suppression |
| A3-23 | the solved pages are a named negative control for the transcription, not just a number in passing | **confirmed** | K-STAT-71: solved 49 of 1768 pairs = 2.771 %, enciphered 0.664 %, ratio 4.17 on the same pipeline, alphabet and transcription | recorded as a control, which is what the audit asked for |
| A3-24 | sweeping V-DELETE as a compute purchase is ill-posed; the open item is a discriminator between layers | **confirmed** | E50-E52 already established the floor and the composition bound; E52 leaves say identifying the layers is a statistic's job | the plan row is worded as a discriminator, not a sweep |
| A3-25 | the floor mixes branches: 152 comes from the English-plaintext branch, the live fit is on the uniform-key branch where the matched floor is 181 (1.397 %), so the pass is 2.0x not 2.4x | **confirmed** | K-INST-397: 360.7 suppressed of 446.7 expected is the uniform-key branch; 181/12956 = 1.397 %; 360.7/181 = 2.0 | brief 5.1 corrected to name both branches |
| A3-26 | the brief had drifted back to 'no statistical attack can succeed', which AGENTS 1 forbids | **confirmed** | brief 4.3 read 'Hence: no statistical attack exists' | downgraded to a conditional statement naming the premise and the forbidden phrasing |
| A3-27 | rule-30 CA (Mathematica's default RNG before 6.0) is not enumerated | **confirmed** | K-STAT-73: now read - 4 variants, plant rank 1, best corpus -5.0728 against a read bar of -3.2 | lane_861 |
| A3-28 | base-29 Champernowne, Copeland-Erdos and constants in base 29 are not enumerated, and their statistics land in the corpus's band | **confirmed** | K-STAT-73: champernowne29 -4.7555, copeland_erdos29 -4.7587, pi/e/phi/sqrt2/sqrt3/ln2 in base 29 between -4.7220 and -4.7521; all plants rank 1 of 20 | lane_861. Their statistical shape is confirmed as uninformative (K-STAT-60), and only the read discriminates |
| A3-29 | RC4 on short keys is not enumerated | **confirmed** | K-STAT-73: six keys x 4 variants, drop 768, plant rank 1, best -4.7220 to -4.7306 | lane_861 |
| A3-30 | xorshift32, KISS and MWC are not enumerated | **confirmed** | K-STAT-73: xorshift32 -4.7406, kiss99 -4.7496, mwc1616 -4.7433, plants rank 1 | lane_861 |
| A3-31 | Java's 48-bit LCG with String.hashCode and a self-referential seed pack are not enumerated | **confirmed** | neither is a small addition to lane_861, and a half-built sweep is the negative this tree spent two audits learning not to publish | priced, not run: P22 |
| A3-32 | the elephant layer regressed relative to round18/L7 and the shortest path is instrument repair (F1 -> F3 -> F2), not a new sweep | **confirmed** | F1, F3, F2-07, F2-09 all confirmed by computation or by counting occurrences in the tree; the six-lane blast radius is real | the plan's first row is the instrument, not an enumeration |

## Audit 4 - 2026-12-17, the same defect found independently, plus two self-corrections by the auditor

| id | claim | verdict | what decides it | disposition |
|---|---|---|---|---|
| A4-01 | the project's filter passes a true key on realistic runic plaintext only 70 times in 1000, and 317 of 1000 reach 48 runes | **confirmed** | K-STAT-75 reproduces it: 0.278 to 48 runes, 46.2 % dead by rune 20, median death 23, and a length sweep 0.28 at 48 runes falling to 0 at 300 | lane_863 |
| A4-02 | the cause is the 0-25 plaintext gate, since 26/27/28 are the real runes Y, IA and EA | **confirmed** | K-STAT-68: 4.58 % of genuine plaintext is forbidden; the auditor's own sentence dies at rune 20 on an EA and reads at -2.821 under the repaired decoder | already recorded; the auditor's independent route corroborates it |
| A4-03 | this puts the negatives of lane_850, lane_852 and other p < 26 screens in question for real runic plaintext | **confirmed** | K-STAT-68 and K-INST-398: eight lanes carry the gate, and E42/E46 inherit it through lane_816 | P19 prices the re-read; E46's is done |
| A4-04 | their own earlier HMAC negative is void because it used A=0..Z=25 rather than Gematria | **confirmed** | K-EXT-26: a self-correction, which changes P17-HMAC's status from 'negative exists' to 'untested in the real alphabet' | P17-HMAC open on both sides |
| A4-05 | the 256-byte block as key material: 6 656 checks, nothing convincing, best worse than a random-data control | **cannot verify** | K-EXT-27: the block is a page image and is not transcribed here; lane_256 tested only its lag fingerprint as a cyclic key | P23-PAYLOAD-BYTES prices the transcription so the derivation can be run |
| A4-06 | the shortest path is to replace p < 26 with a model over all 29 runes trained on solved Liber Primus text, then re-read the families the old filter rejected | **confirmed** | the repaired decoder does exactly this (K-STAT-68, lane_859: plant rank 1 of 61, keytext family re-read), and P19 carries the remaining five families | executed in part; P19 continues it |

## Audit 5 - 2026-12-16, public corpus only: reproduction, the running-key magnitude, and an autokey closure that needs its screens named

| id | claim | verdict | what decides it | disposition |
|---|---|---|---|---|
| A5-01 | T7: ac(1) over all 85 gaps is 0.3795, z 3.78; the brief's 0.083 is within-page conditioning and the signal is real | **confirmed** | K-STAT-62 (already): 0.3800 over all 85, permutation null -0.0126 +- 0.1063, z 3.69, p 0.0006; within pages 0.0843 (z 0.94) | K-STAT-62 supersedes K-STAT-39; the three falsifiable branches are in the plan |
| A5-02 | the two s routes are cyclic and the provenance of the 359 fires must be shown | **confirmed** | K-STAT-59 (359 = 445 - 86, derived; three fire quantities separated) and K-STAT-69 (one degree of freedom: s_recursive = s_single/(1 - r)) | 'independent' removed from the text; the band carries the semantic choice |
| A5-03 | the natural-language running key is excluded family-wide by the monogram marginal at chi-square 422-439, ~50 sigma | **confirmed in conclusion, magnitude corrected** | K-STAT-76: the convention range is 422-974, the empirical plaintext marginal is 1.777 +- 0.252 on the solved pages, and the bar is 53 sigma at the flattest convention, 127 at the sharpest | K-STAT-63's 832 sits inside the range; its plaintext IoC of 1.062 is corrected |
| A5-04 | the step screen has no power against autokey with drift (plant step chi-square 25 against the corpus's 41.4) | **confirmed** | K-STAT-64, measured independently here with the same plant | recorded as an instrument limit before any autokey negative could be published |
| A5-05 | the autokey family is closed entirely: lag-1 (plant 95.7 %), lag-2 (98.7 %), plaintext-resample, ciphertext-autokey (-13.80), with corpus score equal to its own null | **cannot verify** | K-EXT-28: the code is not in this tree; its prose cites the p < 26 gate, which K-STAT-75 measures as passing a true key 28 % of the time on a sentence and never on a paragraph, so either the code does not gate or the plants did not recover | P18-AUTOKEY-BEAM stands; the drift-variant disagreement is open |
| A5-06 | a sequential decoder's absolute score is an optimizer artefact; every such claim must show corpus, random and uniform-key plant scores together | **accepted** | their triple (-9.47 / -9.45 / -9.48) is the demonstration, and it is a discipline this tree should adopt | adopted as a requirement for P18 |
| A5-07 | the tail: the boundary lies inside the 180 runes, the direct transliteration reads the known ending, and plaintext in runes has a 1.676 % adjacent-repeat rate and IoC 1.224 | **partly** | K-EXT-29: the convention agrees with K-COR-88, but the rate disagrees with K-STAT-31 (3.19 %) and the IoC with K-STAT-76 (1.75-1.78 on the solved pages); 90 readable runes cannot estimate a 3 % rate | anchor taken from the solved pages, not the tail |
| A5-08 | shifts x atbash x 55 segments, 24 keyword Vigenere keys, periods 1-24, word/line-boundary doublets: all at the calibrated null | **confirmed** | consistent with this tree's own screens (K-COR-69, K-STAT-42, K-STAT-13) and adds an independent null calibration | no action; recorded as corroboration |
| A5-09 | doublets avoid the first 20 runes of a segment (3 against 7.3 expected) and prefer the last 20 (9 against 7.3); 7 of 10 'deserts' are 54-92 runes after a boundary | **open** | a position-in-segment statistic with its own null has not been run here; the audit reports low power and says so | probe: bin doublets by position in segment with a page-local permutation null |

## What the register is for

A triage that lives in prose decays: the three earlier triages disagree about how many findings they answered, and one of
them answers a finding the re-measurement has since refuted. This file is the machine answer to "did we deal with point
N", and `map_ledger.py check` keeps it honest in the same way it keeps the claims honest - every row names a file or a
claim id, and a row that names neither would be visible in review.

