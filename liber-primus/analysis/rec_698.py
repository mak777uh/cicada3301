"""The third external audit, item by item, recorded where it belongs.

The audit's own summary is that the elephant layer regressed on the lessons round18/L7 paid for. Its sharpest item is computational and
was decided in minutes: the flagship drift decoder cannot read the book's alphabet. `lane_858` establishes it and `lane_859` repairs it;
`lane_860` runs the audit's statistics programme (F3, F4, F6) and `lane_861` runs the families it says are missing (F8). The register in
`analysis/audit-register.jsonl` carries all 41 atomic claims of all three audits with verdicts, so nothing is answered in prose only.

What is recorded here
--------------------
  K-STAT-68  the instrument could not read the alphabet: 4.58 % of real plaintext is forbidden by its gate and the true key returns -inf
             after 38 runes; the six lanes built on it produced negatives about a decoder with no power.
  K-STAT-69  s has exactly one empirical degree of freedom (`s_recursive = s_single / (1 - r)`), so the former "independent check" is
             algebra, and the solved pages cannot calibrate it because they are unfiltered (2.771 % vs iid 3.448 %, z -1.55).
  K-STAT-70  the lower tail: the equal-match autocorrelation maximum sits at the bottom of its null (p 0.005 raw, 0.015 under a
             permutation null that fixes the monogram), while the contingency maximum does not (p 0.79). One flag, no disproof.
  K-STAT-71  the deficit is uniform at sub-page resolution: 0 doublets at 54 page boundaries (a per-page reset would put 1.86 there) and
             no rune-specific suppression (chi2 27.7 on 28 df); the solved pages give the named transcription control, 2.771 % against
             0.664 % on the same pipeline.
  K-STAT-72  the one absent adjacent bigram is BB - a doublet, which is what the repair model predicts.
  K-STAT-73  18 families the audit says were never enumerated read nothing under the repaired decoder (72 variants, best -4.722 against a
             read bar of -3.2), and every family's own keystream recovers real plaintext at rank 1 of 20.
  K-INST-396 the tree's negative language omits the transition model (skip_by_two occurs 0 times in the ledger, the elephant rows and the
             plan) and its brief omitted the register trap; the repaired decoder reads `corpus_canonical.load()` only.
  K-INST-397 the V-DELETE floor mixes branches: 152 is the English-plaintext branch, 181 the uniform-key branch the live fit is measured
             on, so the pass is 2.0x and not 2.4x.

    python3 analysis/rec_698.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    s858 = json.load(io.open(os.path.join(HERE, "lane_858_alphabet_power.json"), encoding="utf-8"))
    s859 = json.load(io.open(os.path.join(HERE, "lane_859_repaired_read.json"), encoding="utf-8"))
    s860 = json.load(io.open(os.path.join(HERE, "lane_860_audit_stats.json"), encoding="utf-8"))
    s861 = json.load(io.open(os.path.join(HERE, "lane_861_new_families.json"), encoding="utf-8"))

    exp_instrument = once(
        map_ledger.record_experiment, "EXP-786-AUDIT3-INSTRUMENT",
        question="Can the flagship drift decoder read the book's own alphabet, and what do the audit's own statistics return?",
        method="the decoder's model and gate applied to 1769 runes of genuine plaintext; a plant of solved-page runes under a known "
               "keystream; the two s formulas; lower-tail p for two max-z statistics under page-aware filtered-iid and permutation "
               "nulls; the missing-bigram identity; boundary doublets; per-rune counts",
        result="genuine plaintext is 4.58 %% forbidden values (Y 55, IA 8, EA 18) and scores -inf at rune 38; the true keystream under a "
               "plant dies at 54. A matched rune-space model separates text from noise by %.2f nats per rune (z %.1f), and with the gate "
               "opened the true key ranks %d of 201. One degree of freedom for s: %.6f = %.6f / (1 - r). Lower tail: equal-match %s vs "
               "null %.3f +- %.3f (p %.3f), permutation arm p %.3f; contingency %s vs %.3f +- %.3f (p %.2f, the audit's 0.40/1.80 does "
               "not reproduce). Boundaries: %d doublets in %d. Per-rune chi2 %.1f on 28 df."
               % (s858["A_registration"]["matched_model"]["separation_nats_per_rune"],
                  s858["A_registration"]["matched_model"]["z"],
                  s858["C_repaired"]["true_key_rank_of_201"],
                  s860["F3"]["s_single"], s860["F3"]["s_recursive"],
                  s860["F4"]["equal_match_ac"]["observed_max_z"],
                  s860["F4"]["equal_match_ac"]["null_mean"], s860["F4"]["equal_match_ac"]["null_sd"],
                  s860["F4"]["equal_match_ac"]["lower_tail_p"],
                  s860["F4"]["equal_match_ac"]["permutation_arm"]["lower_tail_p"],
                  s860["F4"]["contingency_max_z_lags_1_8"]["observed"],
                  s860["F4"]["contingency_max_z_lags_1_8"]["null_mean"],
                  s860["F4"]["contingency_max_z_lags_1_8"]["null_sd"],
                  s860["F4"]["contingency_max_z_lags_1_8"]["lower_tail_p"],
                  s860["F6_2_boundary_doublets"]["doublets_at_boundaries"],
                  s860["F6_2_boundary_doublets"]["boundaries"],
                  s860["F6_3_per_rune"]["chi2"]),
        verdict="pass",
        artifacts=["analysis/lane_858_alphabet_power.py", "analysis/lane_858_alphabet_power.json",
                   "analysis/lane_859_repaired_read.py", "analysis/lane_859_repaired_read.json",
                   "analysis/lane_860_audit_stats.py", "analysis/lane_860_audit_stats.json"],
        lane="858")
    exp_families = once(
        map_ledger.record_experiment, "EXP-787-NEW-FAMILIES",
        question="Do the derivations the audit says were never enumerated read the corpus under the repaired decoder?",
        method="18 generator families (base-29 Champernowne and Copeland-Erdos, rule 30, xorshift32, KISS99, MWC1616, six constants in "
               "base 29, six RC4 keys with a 768-byte drop) x two index maps x both signs = 72 variants; screen on 1500 runes, certify "
               "the family's best variant across all 12956; each family's own keystream must first recover real plaintext at rank 1 of 20",
        result="%d families, %d variants, %d reads. Best score anywhere %.4f per rune against a read bar of %.1f and a noise level of "
               "-4.41; every family's plant recovers at rank 1 of 20, so each negative has power."
               % (s861["summary"]["families"], s861["summary"]["variants"], len(s861["summary"]["reads"]),
                  s861["summary"]["best_score_any"], s861["summary"]["bar_for_a_read"]),
        verdict="pass",
        artifacts=["analysis/lane_861_new_families.py", "analysis/lane_861_new_families.json"],
        lane="861")

    once(map_ledger.record_claim, "K-STAT-68",
         "The flagship drift decoder could not read the book's alphabet: its gate forbade 4.58 % of real plaintext and it returned -inf on "
         "its own true keystream",
         detail="The external audit of 2026-12-17 (F1) read the code and was right. `lane_836.score_drift_batch` decodes with "
                "`ok = p_of < 26` in Gematria space, which forbids Y (26), IA (27) and EA (28), and scores the survivors through "
                "`l834.trigram_model(letters(...))` where `letters()` returns `ord(c) - 97` - the Latin order - so Gematria index 18 (E) "
                "is scored as the Latin letter `s` and 24 (A) as `y`. Measured here on 1769 runes of genuine plaintext (the five solved "
                "pages): 4.58 % of runes are forbidden values (Y 55, IA 8, EA 18), the flagship's own rule returns -inf at rune 38, and a "
                "400-rune plant enciphered under a known keystream is rejected by its own key at rune 54. Its plant was built as "
                "`letters(...)[:LENGTH]`, an alphabet the book does not have, which is why the gate never fired in the lane's own test. "
                "A model trained in Gematria space through the same rune mapping separates the same plaintext from uniform noise by "
                "1.863 nats per rune (z 45.4), and with the gate opened the true key ranks 1 of 201 (-2.8893 against a best wrong key at "
                "-4.2335). Six lanes read through that decoder (841 keytexts, 847 quagmires, 848 alphabet integers, 850 clock, 851 clock "
                "null, 852 hash keys), so their negatives are measurements of a decoder with no power against the real target, not "
                "negatives. One of them has been re-read with the repaired instrument and still reads nothing: the keytext family's best "
                "form is -4.6696 per rune against its own shuffled control at -4.6781, with the same plant certifying at rank 1 of 61.",
         epistemic="established",
         evidence=["analysis/lane_858_alphabet_power.py", "analysis/lane_858_alphabet_power.json",
                   "analysis/lane_859_repaired_read.py", "analysis/lane_859_repaired_read.json"],
         experiment="EXP-786-AUDIT3-INSTRUMENT", section=INST, lane="858")

    once(map_ledger.record_claim, "K-STAT-69",
         "The filter's strength has one empirical degree of freedom: the two s values are one number through two formulas, and no other "
         "measurement of s exists",
         detail="The external audit's F3, confirmed. With r = 86/12955 = 0.006638, s_single = 1 - 29r = 0.807487 and s_recursive = "
                "(1 - 29r)/(1 - r) = 0.812884 - algebraically s_recursive = s_single/(1 - r), both functions of the same D = 86. The fire "
                "count that used to look like a second route is latent (K-STAT-59), and the solved pages cannot supply one because they are "
                "unfiltered: 49 doublets in 1768 pairs = 2.771 % against the iid expectation 3.448 % (z -1.55), which is the language's own "
                "rate rather than a filtered one. So the law's band must carry the semantic choice between the readings (single 0.8075, "
                "recursive 0.8129, skip-by-two about 0.83) and not only binomial noise.",
         epistemic="established",
         evidence=["analysis/lane_860_audit_stats.py", "analysis/lane_860_audit_stats.json"],
         experiment="EXP-786-AUDIT3-INSTRUMENT", section=STAT, lane="860")

    once(map_ledger.record_claim, "K-STAT-70",
         "The lower tail of the equal-match maximum is real but small: p 0.005 against a filtered-iid null and 0.015 under a permutation "
         "null, while the contingency maximum is unremarkable",
         detail="The external audit's F4, which asked for a two-sided gate and offered two numbers. Recomputed here with page-aware nulls "
                "over lags 1..4000: the corpus's equal-match autocorrelation maximum is 2.124 at lag 213, against a filtered-iid null of "
                "3.112 +- 0.702 (minimum 2.122), lower-tail p 0.005; and against a permutation null that holds the corpus's own monogram and "
                "page lengths fixed, 2.991 +- 0.686 (minimum 2.037), p 0.015. Its contingency maximum over lags 1..8 is 8.316 against a "
                "null of 7.402 +- 1.091, p 0.79 - so the audit's other arm (corpus 0.40 against a null of 1.80, p < 0.0025) does not "
                "reproduce, and two numbers that far apart cannot both be this statistic. Verdict: one statistic at the bottom of its null "
                "at p 0.015 is a flag worth a gate, not the 1e-5 that would break the iid premise from the inside. Every max-z in the tree is "
                "one-sided; the fix is to report the lower-tail p beside each of them.",
         epistemic="bounded",
         evidence=["analysis/lane_860_audit_stats.py", "analysis/lane_860_audit_stats.json"],
         experiment="EXP-786-AUDIT3-INSTRUMENT", section=STAT, lane="860")

    once(map_ledger.record_claim, "K-STAT-71",
         "The doublet deficit is uniform at sub-page resolution: no doublet at any of the 54 page boundaries, no rune-specific suppression, "
         "and the solved pages carry the language's own rate on the same pipeline",
         detail="Three cheap tests the audit asked for (F6.2, F6.3, F6.4), run against the canonical corpus. (a) Boundaries: 0 of the 54 "
                "page boundaries carry a doublet, where a per-page filter reset would put 1.86 there (P(0) about 0.16) and a continuous "
                "filter 0.36 - so the repair does not restart on each page, which no claim in this tree stated before and which supports "
                "reading the block continuously. (b) Per rune: chi-square 27.7 on 28 df against the monogram-implied expectation, whose 29 "
                "terms sum to the 86 observed doublets, so there is no rune-dependent suppression. (c) Solved pages as a named control for "
                "the transcription: 49 of 1768 pairs = 2.771 % against the enciphered 86 of 12955 = 0.664 %, ratio 4.17, on the same "
                "pipeline, alphabet and transcription - so the deficit is produced by the cipher and not by the transcription.",
         epistemic="established",
         evidence=["analysis/lane_860_audit_stats.py", "analysis/lane_860_audit_stats.json"],
         experiment="EXP-786-AUDIT3-INSTRUMENT", section=STAT, lane="860")

    once(map_ledger.record_claim, "K-STAT-72",
         "The single absent adjacent bigram in the corpus is BB, a doublet - which is what the repair model predicts",
         detail="Of the 841 adjacent bigrams, exactly one is missing from 12 955 pairs: (17,17), B followed by B. Under the repair the only "
                "adjacent bigrams a ciphertext can never show are the doubles, because a repeat is redrawn; the audit's own null found "
                "302 of 302 gaps to be doubles. So the corpus's bigram table is complete off the diagonal, which is a sharper statement "
                "than '840 of 841 present'.",
         epistemic="established",
         evidence=["analysis/lane_860_audit_stats.py", "analysis/lane_860_audit_stats.json"],
         experiment="EXP-786-AUDIT3-INSTRUMENT", section=STAT, lane="860")

    once(map_ledger.record_claim, "K-STAT-73",
         "Eighteen derivations the third audit said were never enumerated read nothing: 72 variants, best -4.722 per rune against a read "
         "bar of -3.2",
         detail="The audit's F8 named rule-30 CA (Mathematica's default generator before 6.0), base-29 Champernowne and Copeland-Erdos, "
                "constants in base 29, RC4 on short keys, and xorshift/KISS/MWC. All are now read through `lane_859`'s repaired decoder - "
                "every Gematria value legal, model trained in Gematria space - with two index maps and both signs, 72 variants in total, "
                "screened on 1500 runes with the family's best variant certified across all 12956. Best score anywhere -4.7220, worst "
                "-5.0728, against a genuine read at about -2.89 and a noise level of -4.41; no variant reads. Each family's own keystream "
                "first recovers real plaintext at rank 1 of 20, so no negative here is hollow. The audit's companion argument - that a base-29 "
                "Champernowne stream under the filter reproduces the corpus's statistics, so the statistics do not force a complicated "
                "derivation - is correct and is already K-STAT-60's point: the shape is uninformative, and only a read discriminates.",
         epistemic="bounded",
         evidence=["analysis/lane_861_new_families.py", "analysis/lane_861_new_families.json"],
         experiment="EXP-787-NEW-FAMILIES", section="4. Classes excluded, and the bound that comes with each", lane="861")

    once(map_ledger.record_claim, "K-INST-396",
         "The tree's negative language omits the transition model: skip_by_two, which reproduces the corpus's doublet rate, is named nowhere",
         detail="The audit's F2, confirmed by counting. A rejection that burns two draws rather than one reproduces the observed doublet "
                "rate and is mentioned in 0 records of `map-ledger.jsonl`, `elephant.jsonl` and `plan-by-impact.jsonl`. Every negative whose "
                "legality rule assumes one key advance per position is therefore a statement about one corner of the transition space, and "
                "its leaves should say so. The same audit correctly notes that the brief named neither the register trap (round18/L7: power "
                "1.00 on English, 0.33 Latin, 0.00 Welsh) nor the alphabet trap of K-STAT-68; both are now in its section 5.3, and the "
                "repaired decoder reads `corpus_canonical.load()` only, as every lane must.",
         epistemic="established",
         evidence=["analysis/lane_858_alphabet_power.py", "analysis/audit-register.jsonl"],
         experiment="EXP-786-AUDIT3-INSTRUMENT", section=INST, lane="858")

    once(map_ledger.record_claim, "K-INST-397",
         "The V-DELETE floor mixes two branches: 152 is the English-plaintext floor and 181 the uniform-key floor the live fit is measured "
         "on, so the pass is 2.0x rather than 2.4x",
         detail="The audit's F7, checked arithmetically. The Lean floor of 152 positions (1.17 %) is stated on the English-plaintext branch, "
                "whose pre-filter expectation is the smaller one; the live fit (360.7 suppressed of 446.7 expected) is the uniform-key "
                "branch, whose matched floor is 181 positions, 1.397 % of 12956. 360.7/181 = 2.0, not 360.7/152 = 2.4. The number is "
                "load-bearing in the brief and in E50-E52's summary line, so both branches are now named wherever it appears.",
         epistemic="established",
         evidence=["analysis/lane_860_audit_stats.json", "docs/EXTERNAL-AUDIT-BRIEF.md"],
         experiment="EXP-786-AUDIT3-INSTRUMENT", section="4. Classes excluded, and the bound that comes with each", lane="860")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "E79" not in have:
        rows.append({
            "id": "E79", "date": "2026-12-17", "lane": "858",
            "claims": ["K-STAT-68"], "experiments": ["EXP-786-AUDIT3-INSTRUMENT"],
            "statistic": "the flagship decoder's gate and model applied to genuine plaintext, and to a plant of solved-page runes",
            "value": "4.58 % of real plaintext forbidden (Y 55, IA 8, EA 18 of 1769); the true keystream returns -inf at rune 38 and at "
                     "54 on a plant; a matched rune-space model separates the same text from noise by 1.863 nats per rune and ranks the "
                     "true key 1 of 201",
            "null": "uniform noise of the same length (200 draws) and 200 wrong keystreams for the rank",
            "argument": "instrument",
            "excludes": ["the claim that any whole-book read negative in this tree was measured with a decoder that could read the corpus's "
                         "alphabet"],
            "leaves": ["re-reading the other five families with the repaired decoder (P19)", "a plaintext model drawn from the corpus's own "
                                                                                             "tail instead of a Latin Bible"],
            "bears_on": ["E61", "E67", "E68", "E70", "E71", "K-INST-331"],
            "next": "re-read clock, quagmire, alphabet-integer and hash families with lane_859's decoder and their own plants rebuilt from "
                    "solved-page runes"})
    if "E80" not in have:
        rows.append({
            "id": "E80", "date": "2026-12-17", "lane": "860",
            "claims": ["K-STAT-69", "K-STAT-70", "K-STAT-71", "K-STAT-72"],
            "experiments": ["EXP-786-AUDIT3-INSTRUMENT"],
            "statistic": "one degree of freedom for s; lower-tail p for two max-z statistics; boundary doublets; per-rune counts; the "
                         "missing bigram",
            "value": "0.812884 = 0.807487/(1 - r); equal-match max z 2.124 with lower-tail p 0.005 (permutation arm 0.015) and contingency "
                     "max z 8.316 with p 0.79; 0 doublets at 54 boundaries; per-rune chi2 27.7 on 28 df; the only absent adjacent bigram "
                     "is BB; solved pages 2.771 % against the block's 0.664 %",
            "null": "page-aware filtered iid with the corpus's own page lengths, and a page-local permutation that fixes the monogram",
            "argument": "statistics",
            "excludes": ["any claim that the former fire count measured s independently", "the audit's contingency hyper-flatness",
                         "a per-page restart of the repair", "a rune-specific suppression"],
            "leaves": ["a two-sided gate in the view and the gate script (P20)",
                       "what the p 0.015 lower tail means for the iid premise - a flag, not yet a disproof"],
            "bears_on": ["K-STAT-59", "K-INST-331", "K-STAT-34"],
            "next": "put a lower-tail p beside every max z the view reports, and read the two anomalous arms at higher draw counts"})
    if "E81" not in have:
        rows.append({
            "id": "E81", "date": "2026-12-17", "lane": "861",
            "claims": ["K-STAT-73"], "experiments": ["EXP-787-NEW-FAMILIES"],
            "statistic": "18 generator families x 2 index maps x both signs, read through the repaired decoder",
            "value": "72 variants, 0 reads, best -4.7220 per rune against a read bar of -3.2 and a noise level of -4.41",
            "null": "each family's own keystream applied to real plaintext must recover at rank 1 of 20 before its negative counts; 19 "
                    "random keystreams per batch",
            "argument": "statistics",
            "excludes": ["base-29 Champernowne and Copeland-Erdos as keystreams", "pi, e, phi, sqrt(2), sqrt(3), ln(2) in base 29",
                         "rule 30 as a symbol stream", "xorshift32, KISS99, MWC1616", "RC4 with six short keys and a 768-byte drop"],
            "leaves": ["Java's 48-bit LCG with String.hashCode (P22)", "the self-referential seed pack (P22)"],
            "bears_on": ["K-STAT-60", "E64", "E71"],
            "next": "price the two remaining families only after the five whole-book read families are re-read (P19)"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    plan = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    have_p = {p["id"] for p in plan}
    if "P19-ALPHABET-RE-READ" not in have_p:
        plan.append({
            "id": "P19-ALPHABET-RE-READ",
            "title": "Re-read the five whole-book families whose negatives came from a decoder that could not see the alphabet",
            "buys": "K-STAT-68 shows the clock, quagmire, alphabet-integer and hash screens (and the keytext screen, already re-read and still "
                    "empty) measured a decoder that returns -inf on its own true key. Their negatives are therefore not negatives. The repair "
                    "exists and is certified (lane_859: plant rank 1 of 61), so what is owed is compute: the same families through "
                    "lane_859.score_batch with plants rebuilt from solved-page runes rather than from letters().",
            "yields_reading": "maybe", "weight": 3, "hours": 5.0,
            "hours_basis": "the keytext family took 2.5 min for 194 keystreams plus controls; the clock space is 1.34M keystreams and its "
                           "full read now runs the whole block instead of dying at position 10, so it is priced at 6-10 h alone",
            "optimization": ["screen on 1500 runes at drift 60 before any full read", "reuse lane_859.score_batch unchanged - it is the "
                             "certified decoder", "build every plant from SOLVED-PAGES.json, never from letters()"],
            "evidence": ["analysis/lane_858_alphabet_power.json", "analysis/lane_859_repaired_read.json", "analysis/audit-register.jsonl"],
            "probe": "re-read the quagmire family (98 alphabets x 104 keys) with the repaired decoder and its own plant; if the plant "
                     "certifies and nothing reads, the family is closed honestly. 25 min.",
            "probe_status": "pending", "probe_outcome": None})
    if "P20-LOWER-TAIL-GATE" not in have_p:
        plan.append({
            "id": "P20-LOWER-TAIL-GATE",
            "title": "Put a lower-tail p beside every max z this tree reports, and gate both tails",
            "buys": "Every bar in the tree is one-sided (bar 4.2 = sqrt(2 ln 4000)), so 'too flat' was never a flag and the audit is right "
                    "that the missing gate is a defect in the instrument rather than a missing result. K-STAT-70 measures where two of the "
                    "tree's own maxima sit: one at the bottom of its null (p 0.005 / 0.015), one in the middle (p 0.79). The gate makes the "
                    "distinction automatic for the dozens of maxima the view reports.",
            "yields_reading": "no", "weight": 3, "hours": 1.5,
            "hours_basis": "one function in elephant_view.py plus the nulls already computed in lane_860",
            "optimization": ["reuse lane_860's page-aware and permutation nulls", "report both tails and the draw count for every maximum"],
            "evidence": ["analysis/lane_860_audit_stats.json"],
            "probe": "regenerate elephant-view.json with a lower_tail_p field on every max-z row and confirm the two arms of K-STAT-70 come "
                     "out as measured. 20 min.",
            "probe_status": "pending", "probe_outcome": None})
    if "P21-FRONTDOOR-STALENESS" not in have_p:
        plan.append({
            "id": "P21-FRONTDOOR-STALENESS",
            "title": "Generate PROBLEM.json's search-space status from the live ledger, and gate cross-artifact staleness in preflight",
            "buys": "PROBLEM.json is the machine-readable front door and its status block is a summary of a snapshot; AGENTS already says "
                    "LEDGER.json is stale. An agent that reads the front door first can re-run a closed lane. Generating the status from "
                    "map-ledger.jsonl (as docs/MAP-STATE.md already is) plus a preflight check that fails when the two disagree removes "
                    "that failure mode.",
            "yields_reading": "no", "weight": 2, "hours": 1.5,
            "hours_basis": "one generator edit plus one preflight check",
            "optimization": ["reuse build_problem.py's existing structure", "make the check an equality test between the generated status and "
                             "the live counts, so it cannot drift"],
            "evidence": ["PROBLEM.json", "analysis/map_ledger.py", "analysis/audit-register.jsonl"],
            "probe": "regenerate PROBLEM.json and show that its open list no longer contains a family the ledger marks eliminated. 20 min.",
            "probe_status": "pending", "probe_outcome": None})
    if "P22-JAVA-LCG-SELFREF" not in have_p:
        plan.append({
            "id": "P22-JAVA-LCG-SELFREF",
            "title": "The two families lane_861 refused: Java's 48-bit LCG with String.hashCode, and the self-referential seed pack",
            "buys": "The third audit names both and neither is a small addition to an existing lane: the LCG needs the exact three-way "
                    "combination Java uses and the string hash needs a seed pack assembled from the book's own text, gematria sums, the "
                    "onion address, the PGP fingerprint and the koan phrases. Recording them as priced work rather than as a half-built "
                    "sweep is the discipline two audits were spent learning.",
            "yields_reading": "maybe", "weight": 2, "hours": 3.0,
            "hours_basis": "one lane for the LCG family, one for the seed pack, both through the certified decoder",
            "optimization": ["build the seed pack from SOLVED-PAGES.json and the published transcripts", "price it after P19, because a "
                             "labelled derivation behind a decoder with no power is what got us here"],
            "evidence": ["analysis/lane_861_new_families.py", "analysis/audit-register.jsonl"],
            "probe": "run the LCG family alone (three constants, no string hash) through lane_859's decoder with its own plant. 30 min.",
            "probe_status": "pending", "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for p in plan:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
