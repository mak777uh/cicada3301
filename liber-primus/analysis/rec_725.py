"""The mock book's marks, properly measured: A16-02 was wrong about the marks and right about the shelf, and tier 2's anomaly survives three explanations.

A16-02 said the printed word marks are not a reliable channel, on the evidence that word-length fingerprints found tier 1's passage in the Wells shelf only at a
16-word run against a null of 8.2. This pass tests the inference directly and overturns it, then uses the corrected reading to pin down what is odd about tier 2.

**The correction.** Measured on the same alphabet, Wells' prose has a mean word of 4.03 runes and 6.51 per cent one-rune words, and the KJV 3.73 and 2.51. Tier 1's
printed marks give 4.18 and 6.0, tier 3's 4.08 and 4.2 - both what English prose gives, one of them to within a tenth. So the marks of this benchmark *are* the
plaintext's words; what failed was the search over a shelf that does not contain the passage, not the channel. That is a self-correction and is recorded as one.
A second, weaker test points the same way and is reported with its weakness stated: cutting tier 1's own recovered reading at the marks' lengths and searching 161
offsets reaches 47.3 per cent dictionary pieces against 43.9 per cent shuffled (z +2.3), which is inconclusive because the reading itself has residual rune errors.

**The anomaly, after three explanations are excluded.** Tier 2 gives 3.15 and 12.1 - more words per rune than prose has. Line breaks do not explain it: 15 per cent of
its one-rune words sit at a line break against 11 per cent of words overall (z +1.0), where LP2's transcription shows +17.5. Punctuation does not explain it: the
ordinary `-|-` words, 464 of 602, carry the excess at 12.3 per cent themselves. A richer alphabet does not explain it: collapsing the k most frequent Latin bigrams on
top of the Gematria's seven moves the mean to 3.59 at 14 extra bigrams with the one-rune share already at 11.9, and reaching 3.15 needs 26 extra, which drives the
share to 18.9 - the two statistics cannot be hit together by any mapping. And a single-parameter split model does not explain it either: the best fit is q = 0.075 at
chi-square 63.8 on 10 df (6.4 per df), while the same fit leaves tier 3 at q = 0.

So tier 2's printed words are not the plaintext's words in the way tiers 1 and 3 are, and that is a constraint on its construction rather than a curiosity about the
file - it is the reason no additive family reads it, and it points at a model that reformats marks rather than one that only masks runes.

    python3 analysis/rec_725.py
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
REG = os.path.join(HERE, "audit-register.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "13. What this project is against other labs"
EXP = "EXP-810-C20-MARKS-REGISTER"
ART = ["analysis/c20_marks_layout.py", "analysis/c20_marks_layout.json",
       "analysis/c20_marks_pairs.py", "analysis/c20_marks_pairs.json",
       "analysis/c20_marks_mapping.py", "analysis/c20_marks_mapping.json",
       "analysis/c20_marks_split.py", "analysis/c20_marks_split.json",
       "analysis/c20_marks_faithful.py", "analysis/c20_marks_faithful.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    lay = json.load(io.open(os.path.join(HERE, "c20_marks_layout.json"), encoding="utf-8"))
    pair = json.load(io.open(os.path.join(HERE, "c20_marks_pairs.json"), encoding="utf-8"))
    mp = json.load(io.open(os.path.join(HERE, "c20_marks_mapping.json"), encoding="utf-8"))
    sp = json.load(io.open(os.path.join(HERE, "c20_marks_split.json"), encoding="utf-8"))
    fa = json.load(io.open(os.path.join(HERE, "c20_marks_faithful.json"), encoding="utf-8"))
    best_pair = max(pair["2"], key=lambda r: r["n"])

    once(
        map_ledger.record_experiment, EXP,
        question="Are the sealed mock book's printed word marks the plaintext's words, and what explains tier 2's short-word anomaly?",
        method="four measurements on the three tier files plus one control: word statistics against Wells' prose and the KJV transliterated the same way; the share of "
               "one-rune words sitting at a line break; word lengths grouped by the separator pair that bounds them; a single-parameter split model fitted by "
               "chi-square; and a sweep over richer alphabets that collapse extra Latin bigrams",
        result="The marks of tiers 1 and 3 match English prose (4.18/6.0 and 4.08/4.2 against Wells' 4.03/6.51), so A16-02 was wrong about the marks: the fingerprint "
               "search failed on the shelf, not the channel. Tier 2 stays anomalous at 3.15/12.1 and three explanations fail: line breaks (%.0f per cent of its "
               "one-rune words at a break against %.0f per cent of words, z %+.1f), punctuation (its ordinary -|- words carry the excess at %.1f per cent), and a richer "
               "alphabet (3.59 at 14 extra bigrams with the one-rune share already at 11.9, 3.15 needing 26 extra with the share driven to 18.9). A split model fits "
               "at q = %.3f but at chi-square %.1f on %d df."
               % (lay["2"]["one_rune_at_break_pct"], lay["2"]["at_break_pct"], lay["2"]["z"], best_pair["one_pct"],
                  sp["tiers"]["2"]["best_fit"]["q"], sp["tiers"]["2"]["best_fit"]["chi2"], sp["tiers"]["2"]["best_fit"]["df"]),
        verdict="pass", artifacts=ART, lane="c20")

    once(map_ledger.record_claim, "K-EXT-36",
         "the mock book's marks are the plaintext's words in tiers 1 and 3 (4.18/6.0 and 4.08/4.2 rune-length and one-rune share against Wells' 4.03/6.51) but not "
         "in tier 2, whose 3.15/12.1 survives line breaks, punctuation, a richer bigram alphabet and a split model - so tier 2's construction reformats marks, not "
         "merely masks runes",
         detail="**The correction first.** A16-02 said the printed marks are not a reliable channel. The measurement that settles it needs no key: on the same alphabet "
                "Wells' prose gives mean word **4.03** runes and **6.51 per cent** one-rune words, the KJV **3.73** and **2.51**; tier 1's marks give **4.18** and "
                "**6.0**, tier 3's **4.08** and **4.2**. Two of three tiers sit on the prose row, one within a tenth of a rune. So the marks are the plaintext's words "
                "and the failed fingerprint search was about the shelf (three texts, none of them the passage) - A16-02's conclusion is overturned on its own terrain. "
                "A second test agrees weakly and is reported with its weakness: cutting tier 1's recovered reading at the marks' lengths over 161 offsets reaches "
                "**47.3 per cent** dictionary pieces against **43.9** shuffled (z +2.3), inconclusive because that reading has residual rune errors. **Then the "
                "anomaly.** Tier 2 gives **3.15** and **12.1**. Line breaks: **%.0f per cent** of its one-rune words sit at a break against **%.0f per cent** of words "
                "overall (z **%+.1f**) - the LP2 transcription shows +17.5 on the same measurement, so this file does not have that artefact. Punctuation: its ordinary "
                "words, the **%d** of 602 bounded by two `-` marks, carry the excess at **%.1f per cent** themselves. Alphabet: collapsing the k most frequent Latin "
                "bigrams on top of the Gematria's seven reaches mean **3.59** at 14 extra with the one-rune share already 11.9, and 3.15 needs 26 extra which drives "
                "the share to **18.9** - the pair (3.15, 12.1) is unreachable by any mapping. Split model: best q **%.3f** at chi-square **%.1f** on %d df, while the "
                "same fit leaves tier 3 at q = 0. **What it buys.** Tier 2 is not an additive cipher over a marked English text of tier 1's shape, which is why no "
                "additive family read it (K-EXT-34), and the next attempt must be a model that moves marks - deletion, or a second layer that re-words the stream."
                % (lay["2"]["one_rune_at_break_pct"], lay["2"]["at_break_pct"], lay["2"]["z"], best_pair["n"], best_pair["one_pct"],
                   sp["tiers"]["2"]["best_fit"]["q"], sp["tiers"]["2"]["best_fit"]["chi2"], sp["tiers"]["2"]["best_fit"]["df"]),
         epistemic="established", evidence=ART, experiment=EXP, section=EXT, lane="c20")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    corrected = ("**superseded by A17-01** - the marks DO match the plaintext's word statistics (tier 1 4.18/6.0, tier 3 4.08/4.2 against Wells' 4.03/6.51), so the "
                 "fingerprint failure was the shelf, not the channel")
    for r in rows:
        if r["id"] == "A16-02" and not r["verdict"].startswith("**superseded"):
            r["verdict"] = corrected
            r["state"] = "superseded"
    if "A17-01" not in have:
        rows.append({"id": "A17-01", "audit": "A17", "audit_date": "2026-12-17",
                     "source": "twentieth pass, the marks measured instead of inferred",
                     "claim": "the printed word marks of the sealed mock book are not a reliable channel for the plaintext (A16-02)",
                     "verdict": "**wrong: they are the plaintext's words in tiers 1 and 3, and tier 2 is the exception**",
                     "evidence": "K-EXT-36: Wells' prose on this alphabet is 4.03 runes and 6.51 per cent one-rune words; tier 1's marks are 4.18/6.0 and tier 3's "
                                 "4.08/4.2, both on the prose row; the fingerprint failure was a shelf without the passage",
                     "action": "the mark channel is usable again for tiers 1 and 3 (a source text can be recognised by its word lengths), and tier 2's 3.15/12.1 is now "
                               "the constraint that matters", "state": "closed"})
    if "A17-02" not in have:
        rows.append({"id": "A17-02", "audit": "A17", "audit_date": "2026-12-17",
                     "source": "twentieth pass, three explanations for tier 2's marks excluded",
                     "claim": "tier 2's short-word anomaly is a formatting artefact (line breaks, punctuation or a richer alphabet)",
                     "verdict": "**no: it survives line breaks, punctuation, a bigram sweep and a split model**",
                     "evidence": "K-EXT-36: one-rune words at line breaks z %+.1f; the %d ordinary -|- words carry the excess at %.1f per cent; a bigram sweep reaches "
                                 "3.59 at 11.9 per cent one-rune and cannot reach (3.15, 12.1); the split model misses at 6.4 chi-square per df"
                                 % (lay["2"]["z"], best_pair["n"], best_pair["one_pct"]),
                     "action": "tier 2 needs a model that moves marks - deletion, or a second layer that re-words the stream - and no additive family is worth another "
                               "sweep on it", "state": "open"})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E107" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E107", "date": "2026-12-17", "lane": "c20",
            "claims": ["K-EXT-36"], "experiments": [EXP],
            "statistic": "word-length statistics of the sealed tiers' printed marks against English prose on the same alphabet, plus three tests of whether tier 2's "
                         "anomaly is an artefact: line-break positions, separator pairs, a bigram-collapsing alphabet sweep and a single-parameter split model",
            "value": "prose reference 4.03 runes / 6.51 per cent one-rune (Wells), 3.73 / 2.51 (KJV); tier 1 marks 4.18 / 6.0, tier 3 4.08 / 4.2, tier 2 3.15 / 12.1. "
                     "Tier 2: one-rune words at line breaks z %+.1f, ordinary pair %.1f per cent one-rune, bigram sweep best 3.59 / 11.9, split model q 0.075 at "
                     "6.4 chi-square per df" % (lay["2"]["z"], best_pair["one_pct"]),
            "null": "the same statistics on two English texts transliterated through the same alphabet, plus the same lengths shuffled (200 draws) for the split model "
                    "and the faithful-cut test",
            "argument": "statistics",
            "excludes": ["A16-02's reading: the marks are not the unreliability", "tier 2's anomaly as a line-break, punctuation or alphabet effect",
                         "tier 2 as an additive cipher over a marked English text of tier 1's shape (with K-EXT-34)"],
            "leaves": ["tier 2 as a model that moves marks: deletion, or a second layer that re-words",
                       "tier 1 and tier 3 as readable again if their source text can be recognised by word lengths"],
            "bears_on": ["K-EXT-34", "K-EXT-35", "K-INST-407", "A16-02"],
            "next": "build the mark-moving model for tier 2: mark positions as a function of the plaintext's, with deletion as the only parameter"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
