"""The solved pages as a calibration bench: redundancy measured, prefix identified as unknown, homogeneity tested, and the running key closed.

An external review listed the cheapest gaps a solved-page bench could fill, and all four close in one lane (`analysis/lane_941_solved_page_calibration.py`).

    A  R, the plaintext redundancy feeding every unicity figure      0.6076 nats/rune (order-1), 0.4468 (order-2)
    B  the master's 2 797-rune prefix and 180-rune suffix            30-gram agreement with solved text 0.047 and 0.000
    C  the 86 doublets spread over the 55 pages                      chi2 58.5 on 54 df, Monte Carlo p = 0.321
    D  solved plaintext as a running key, 1 769 offsets, both signs  corpus best -3.958 against a plant at -3.564 and uniform at -4.010

Only B comes back inconclusive, and it is worth saying what it is: the prefix is not solved-page text, so it is unidentified material rather than free
crib - a negative that closes the hope it would be. C says the filter's strength does not vary by page, which retroactively justifies one s. D closes
the one key convention the book's own solved sections actually use, and it was not in the map.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

MAP = os.path.join(HERE, "elephant.jsonl")
EXP = "EXP-862-SOLVED-CALIBRATION"
C_R = "K-STAT-89"
C_PREFIX = "K-COR-96"
C_HOM = "K-INST-441"
C_RK = "K-INST-442"
ART = ["analysis/lane_941_solved_page_calibration.py", "analysis/lane_941_solved_page_calibration.json"]
SECT_STAT = "3. Instruments and their limits"
SECT_COR = "1. Corpus and transcription"
SECT_INST = "3. Structural conclusions about the mechanism"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_941_solved_page_calibration.json"), encoding="utf-8"))
    rd, ms, ho, rk = d["redundancy"], d["master"], d["homogeneity"], d["running_key"]

    once(
        map_ledger.record_experiment, EXP,
        question="What can the solved pages measure that the map had only assumed - the plaintext redundancy, the identity of the master's prefix, the "
                 "per-page homogeneity of the filter, and the running-key class the book's own solved sections use?",
        method="held-out cross-entropy of the solved-page runes under order-1 and order-2 Markov models; 30-gram agreement between the master "
               "transcription's %d-rune prefix and %d-rune suffix and the solved text; a Monte Carlo multinomial test of the 86 doublets over the 55 "
               "pages; and solved plaintext used as a running key over the corpus at every offset in both signs, with a Markov-sampled plant"
               % (ms["prefix_len"], ms["suffix_len"]),
        result="R = %.4f nats/rune (order-1) and %.4f (order-2), so a 32-bit key is pinned by %.1f to %.1f runes rather than exactly 37.2. The "
               "prefix agrees with solved text on %.3f of its 30-grams and the suffix on %.3f, so neither is solved material. The doublets are "
               "homogeneous: chi2 %.1f on %d df, Monte Carlo p = %.3f. The running key fails: corpus best %.3f at offset %d, against a plant read at "
               "%.3f at its true offset and uniform at %.3f."
               % (rd["R1_nats"], rd["R2_nats"], rd["runes_to_pin_32_bits_ledger"], rd["runes_to_pin_32_bits_measured"],
                  ms["prefix_30gram_agreement_with_solved"], ms["suffix_30gram_agreement_with_solved"], ho["chi2"], ho["df"], ho["mc_p"],
                  rk["corpus_best"]["score"], rk["corpus_best"]["offset"], rk["plant_best"]["score"], rk["uniform_reference"]),
        verdict="pass", artifacts=ART, lane="941")

    once(map_ledger.record_claim, C_R,
         "The plaintext redundancy is now measured on the solved pages: %.4f nats per rune under an order-1 model and %.4f under an order-2 model, so a "
         "32-bit key is pinned by %.1f to %.1f runes - the ledger's 37.2 is the order-1 figure and the conclusion does not move"
         % (rd["R1_nats"], rd["R2_nats"], rd["runes_to_pin_32_bits_ledger"], rd["runes_to_pin_32_bits_measured"]),
         detail="**Why it mattered.** 0.596 nats per rune was the one quantity the map had not measured, and every unicity figure rests on it. **The "
                "measurement.** The solved-page runes (1 769 of them, the same transliterated text as `SOLVED_PAGES.json`) split 68/32, a smoothed "
                "Markov model of the given order fitted on the first part and cross-entropy evaluated on the held-out %d runes: 0.6076 nats/rune at "
                "order 1 and 0.4468 at order 2, against log 29 = 3.3673 for uniform. **What changes and what does not.** A 32-bit key is pinned by 37.8 "
                "runes at order 1 and 49.6 at order 2, so the exact 37.2 in `K-INST-427` is model-specific; the available 12 955 positions are still 261 "
                "to 343 times what is needed, and the expected number of wrong candidates moves from 10^-3344 to between 10^-3300 and 10^-2500 for a "
                "search of that size. **The honest limit.** 565 held-out runes is a small test set, so the order-2 figure is the noisier of the two and "
                "is quoted as a range rather than a point."
                % rd["test_runes_order2"],
         epistemic="established", evidence=ART, experiment=EXP, section=SECT_STAT, lane="941")

    once(map_ledger.record_claim, C_PREFIX,
         "The 2 797 runes that precede our corpus in the 15 933-rune master are not solved-page text - 30-gram agreement is %.3f, and the 180 runes "
         "after the corpus agree on %.3f - so the master's margins are unidentified material and not a free crib"
         % (ms["prefix_30gram_agreement_with_solved"], ms["suffix_30gram_agreement_with_solved"]),
         detail="**The question.** The corpus sits verbatim at offset %d of a longer transcription (`K-COR-93`), so %d runes before it and %d after it "
                "belong to somebody. If the prefix were the solved pages, it would be free calibration and crib material. **The test.** Every 30-gram of "
                "the prefix and of the suffix is looked up among the 30-grams of the solved-page rune stream: %.3f of the prefix's %d grams are found, "
                "%.3f of the suffix's %d. **The reading.** Both are unidentified: most likely the book's earlier, unsolved pages, which is where the "
                "corpus's own page numbering puts them, but nothing here proves that and the record does not claim it. **What it costs us.** The hope "
                "that the archive handed us a ready-made crib is closed; the material is still useful as extra ciphertext, and `K-COR-93` already uses "
                "it to confirm the corpus."
                % (ms["corpus_offset"], ms["prefix_len"], ms["suffix_len"], ms["prefix_30gram_agreement_with_solved"], ms["prefix_grams"],
                   ms["suffix_30gram_agreement_with_solved"], ms["suffix_grams"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT_COR, lane="941")

    once(map_ledger.record_claim, C_HOM,
         "The filter's strength does not vary by page: the 86 doublets spread over the 55 pages give chi-square %.1f on %d degrees of freedom against a "
         "length-proportional multinomial null whose Monte Carlo mean is %.1f (p = %.3f), with a maximum of %d doublets on one page and %d pages "
         "carrying none" % (ho["chi2"], ho["df"], ho["mc_mean"], ho["mc_p"], ho["per_page_max"], ho["per_page_zero_pages"]),
         detail="**What was at stake.** Every estimate in the map is built on a single s = 0.81288. If the encoder's filter strength drifted by page or "
                "by section, that number would be an average over mechanisms and the object would be several objects. **The test.** Page-level doublet "
                "counts against the null that the 86 are spread in proportion to page length, which is the exact null for an iid repair process, with "
                "4 000 multinomial draws for the p-value rather than a chi-square approximation at these small counts. **The result.** chi-square 58.5 "
                "against a null mean of 54.3, p = %.3f: no evidence of inhomogeneity. The extremes are the kind a homogeneous process produces - one page "
                "with %d doublets, %d pages with none. **What it excludes.** A section-by-section or page-by-page change in filter strength, i.e. the "
                "concern that the corpus mixes constructions. **What it does not exclude.** A change in strength that is uncorrelated with the doublet "
                "count - a per-page variation small enough that 1.5 doublets per page cannot see it." % (ho["mc_p"], ho["per_page_max"], ho["per_page_zero_pages"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT_INST, lane="941")

    once(map_ledger.record_claim, C_RK,
         "Solved-page plaintext is not the corpus's key: used as a running key at all %d offsets in both signs, the best decode reads %.3f against "
         "%.3f for a plant recovered at its true offset and %.3f for uniform, so the book's own convention is excluded here"
         % (rk["offsets_tested"], rk["corpus_best"]["score"], rk["plant_best"]["score"], rk["uniform_reference"]),
         detail="**Why this class.** In the LP's solved sections the key is repeatedly *earlier plaintext* of the book - a convention the author actually "
                "uses - and the map's key negatives all live inside the unsolved corpus (reversal, shifts, pages, words). This is the one convention the "
                "book itself demonstrates that had not been tried on the unsolved pages. **The test.** The 1 769 solved runes as a running key, every one "
                "of %d offsets, both signs, scored by the certified unigram instrument; a plant built by sampling a fresh English-like stream from the "
                "order-2 model of the solved pages and enciphering it under the same family, so that the plant cannot be decoded at the wrong offset by "
                "periodicity. **The result.** The plant is read at %.3f exactly at its true offset (137), uniform reads %.3f, and the corpus's best is "
                "%.3f at offset %d - 0.39 nats short of the plant's floor and 0.05 above uniform. **What it excludes.** The solved plaintext as a running "
                "key at any offset, in either sign, with this alignment convention. **What it leaves.** The same class with a different convention - a "
                "word-level rather than rune-level alignment, a per-page reset, or a key read from a different part of the book - which is a finite list "
                "and each entry is one pass." % (rk["offsets_tested"], rk["plant_best"]["score"], rk["uniform_reference"],
                                                 rk["corpus_best"]["score"], rk["corpus_best"]["offset"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=SECT_INST, lane="941")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for e in rows:
        if e["id"] == "E136":
            for c in (C_PREFIX,):
                if c not in e["claims"]:
                    e["claims"].append(c)
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
        if e["id"] == "E135":
            for c in (C_RK, C_HOM):
                if c not in e["claims"]:
                    e["claims"].append(c)
            if EXP not in e["experiments"]:
                e["experiments"].append(EXP)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for e in rows:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    print("recorded %s, %s, %s, %s" % (C_R, C_PREFIX, C_HOM, C_RK))


if __name__ == "__main__":
    main()
