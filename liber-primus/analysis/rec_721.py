"""P32: the word-slot screen, built and calibrated - and the community's word-preservation thesis tested for the first time.

The strongest constraint the community states is that the book keeps its words through the encryption, so a real decryption has to drop dictionary words into the
3 316 slots the transcription already marks. This tree had never implemented it. `lane_890` does both halves of the job.

**The instrument works.** Forty plants of KJV English enciphered through this ledger's repair codebook, slots cut from the plaintext's own word lengths, and the
fraction of slots filled by a dictionary word of exactly that rune length: **99.0 per cent under the true key against 23.7 per cent under a random one** (sd
0.003), d' of 282. So a candidate key now has a second score that is almost language-model-free - no quadgram, no n-gram table, just "are these words".

**The thesis does not hold at reader scale on this transcription.** It is a clean test, not a taste: the separators are physical, so the slot lengths *are* a
prediction about the plaintext's word lengths, and KJV English transliterated through the same alphabet is the right reference. The corpus mismatches it at
chi-square **977.6 on 14 df** (z +182), with **3 316 slots where 3 681 are expected** at the English rate - a 9.9 per cent deficit - and one-rune slots at 9.6 per
cent of the text against 2.7 per cent of English. Three quarters of those one-rune slots sit at a line break, against 30 per cent of slots overall (z +17.5), which
is the part that is a fact about the transcription rather than about the book: the line-end handling both splits and merges words, so the thesis cannot be used as
a screen on this file until that is settled.

    python3 analysis/rec_721.py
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
STAT = "2. Statistics of the corpus and what they exclude"
INST = "12. Instrument and claims discipline"
EXP = "EXP-806-WORD-SLOTS"
ART = ["analysis/lane_890_word_slots.py", "analysis/lane_890_word_slots.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_890_word_slots.json"), encoding="utf-8"))
    it, lt, lb = d["instrument"], d["length_test"], d["line_boundary"]

    once(
        map_ledger.record_experiment, EXP,
        question="Does the book really preserve its words, and can a candidate key be scored by the dictionary words it produces in the 3 316 physical slots?",
        method="a rune dictionary of %d English words from the project's lists, transliterated with the alphabet's own digraphs; the corpus's slots taken from "
               "the transcription's separators; a chi-square test of slot lengths against KJV English word lengths; and forty plants of KJV enciphered through "
               "the repair codebook (s = 0.807) scored under the true key and under random ones" % d["dictionary_words"],
        result="The instrument separates almost completely: the true key fills %.1f per cent of slots with dictionary words against %.1f per cent for a random "
               "key (sd %.4f), d' = %.0f. The thesis itself fails at reader scale: slot lengths mismatch English at chi-square %.1f on %d df (z %+.0f), %d slots "
               "against %.0f expected (%.1f per cent deficit), one-rune slots at %.1f per cent against 2.7 per cent, and %.0f per cent of those sit at a line "
               "break against %.0f per cent of slots overall (z %+.1f)."
               % (100 * it["true_rate_mean"], 100 * it["null_rate_mean"], it["null_rate_sd"], it["d_prime"], lt["chi2"], lt["df"], lt["z"],
                  d["corpus_slots"], lt["slots_expected_at_english_rate"], 100 * lt["slot_deficit"],
                  100 * lb["one_rune_slots"] / d["corpus_slots"], 100 * lb["share_at_break"], 100 * lb["share_overall"], lb["z"]),
        verdict="pass",
        artifacts=ART,
        lane="890")

    once(map_ledger.record_claim, "K-INST-407",
         "the word-slot screen is real and usable (a true key fills 99.0 per cent of slots against 23.7 per cent for a random one, d' 282), while the "
         "word-preservation thesis as the community states it does not hold on this transcription: slot lengths mismatch KJV English at chi-square 978 on 14 df, "
         "with a 9.9 per cent slot deficit and three quarters of the excess one-rune slots sitting at line breaks",
         detail="**Two results, deliberately separated.** The screen is the thing this tree was missing: the ciphertext's separators are physical, so a candidate "
                "key can be scored by the fraction of slots it fills with dictionary words of exactly that rune length, without a quadgram table and without a "
                "language model. On forty plants it reads **%.1f per cent** under the true key and **%.1f per cent** under a random one (sd %.4f) - d' **%.0f**, "
                "which is total separation - so it is now the second, nearly assumption-free score any survivor should be run through. Its floor is high because "
                "short random sequences are often words: 23.7 per cent of slots pass by chance, mostly at lengths one to three. **The thesis is a different "
                "matter.** The community's statement that the book keeps its words, and therefore that a decryption must place dictionary words in the slots, "
                "is testable directly: slot lengths are a prediction about the plaintext. Against KJV English transliterated the same way the corpus mismatches "
                "at chi-square **%.1f on %d df** (z **%+.0f**), with **%d** slots where **%.0f** are expected at the English rate (a %.1f per cent deficit) and "
                "one-rune slots at **%.1f per cent** of the text against 2.7 per cent of English. The decisive qualifier is where the one-rune excess lives: "
                "**%.0f per cent** of those slots sit at a line break, against %.0f per cent of slots overall (z **%+.1f**). So the mismatch is not a clean fact "
                "about the plaintext - the transcription's line-end handling both splits words into single-rune stubs and merges neighbours - and until that is "
                "settled the thesis cannot be used as a screen. What the ledger can say now: the instrument exists and works; the thesis is untested in the form "
                "the community states it, because the file's separators carry the transcriber's line decisions as well as the encoder's words."
                % (100 * it["true_rate_mean"], 100 * it["null_rate_mean"], it["null_rate_sd"], it["d_prime"], lt["chi2"], lt["df"], lt["z"],
                   d["corpus_slots"], lt["slots_expected_at_english_rate"], 100 * lt["slot_deficit"],
                   100 * lb["one_rune_slots"] / d["corpus_slots"], 100 * lb["share_at_break"], 100 * lb["share_overall"], lb["z"]),
         epistemic="established",
         evidence=ART,
         experiment=EXP, section=STAT, lane="890")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A14-01", "the word-preservation thesis is the community's strongest constraint and can be tested directly",
         "**tested, and it fails at reader scale on this transcription**",
         "K-INST-407: chi-square %.1f on %d df against KJV English (z %+.0f), %d slots against %.0f expected (%.1f per cent deficit), one-rune slots at %.1f "
         "per cent against 2.7 per cent" % (lt["chi2"], lt["df"], lt["z"], d["corpus_slots"], lt["slots_expected_at_english_rate"],
                                            100 * lt["slot_deficit"], 100 * lb["one_rune_slots"] / d["corpus_slots"]),
         "the thesis stands only after the line-end question is settled; the instrument it motivated is built and works", "closed"),
        ("A14-02", "a candidate key can be judged by the words it places in the physical slots",
         "**yes, nearly perfectly, on plants**",
         "K-INST-407: true key fills %.1f per cent of slots with dictionary words, a random key %.1f per cent (sd %.4f), d' %.0f over 40 plants"
         % (100 * it["true_rate_mean"], 100 * it["null_rate_mean"], it["null_rate_sd"], it["d_prime"]),
         "analysis/lane_890_word_slots.py is the scorer; any future survivor goes through it as well as the quadgram", "closed"),
        ("A14-03", "the transcription's line-end handling is faithful to the book's own word breaks",
         "**no: it splits and merges words**",
         "K-INST-407: %.0f per cent of the 318 one-rune slots sit at a line break against %.0f per cent of all slots (z %+.1f), and the corpus holds %.1f per "
         "cent fewer slots than English word lengths predict"
         % (100 * lb["share_at_break"], 100 * lb["share_overall"], lb["z"], 100 * lt["slot_deficit"]),
         "any screen that uses word slots, and any claim about word-initial or word-final runes, inherits this; it is the transcription-side half of P30",
         "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A14", "audit_date": "2026-12-17",
                     "source": "seventeenth pass, the word-slot screen built and its thesis tested",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E104" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E104", "date": "2026-12-17", "lane": "890",
            "claims": ["K-INST-407"], "experiments": [EXP],
            "statistic": "the fraction of the corpus's 3 316 word slots filled by a dictionary word of exactly that rune length, under a candidate key; and a "
                         "chi-square comparison of the slot lengths themselves against KJV English slot lengths",
            "value": "instrument on 40 plants: %.1f per cent of slots filled under the true key against %.1f per cent under a random key (sd %.4f), d' %.0f. "
                     "Length test: chi-square %.1f on %d df (z %+.0f), %d slots against %.0f expected at the English rate, one-rune slots %.1f per cent "
                     "against 2.7, with %.0f per cent of them at a line break against %.0f per cent of slots overall (z %+.1f)"
                     % (100 * it["true_rate_mean"], 100 * it["null_rate_mean"], it["null_rate_sd"], it["d_prime"], lt["chi2"], lt["df"], lt["z"],
                        d["corpus_slots"], lt["slots_expected_at_english_rate"], 100 * lb["one_rune_slots"] / d["corpus_slots"],
                        100 * lb["share_at_break"], 100 * lb["share_overall"], lb["z"]),
            "null": "random keys in the same plant for the instrument, and KJV English transliterated through the same 29-rune alphabet for the length test",
            "argument": "statistics",
            "excludes": ["the reading of the word-preservation thesis as a constraint that can be applied to this transcription as it stands",
                         "the reading of the corpus's slot boundaries as the encoder's word breaks alone"],
            "leaves": ["the line-end question: which of the transcription's separators are the encoder's, and which are the transcriber's",
                       "the word-slot screen as a live second score for any candidate key (it works, and no candidate has been run through it yet)"],
            "bears_on": ["K-INST-405", "A9-07", "A9-16"],
            "next": "settle the line-end convention, then re-run the length test; and put any future survivor through lane_890's scorer"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(["python3", "analysis/probe.py", "--id", "P32-WORD-SLOTS", "--outcome", "retired",
                    "--note", "run, and it bought both halves: the word-slot screen works almost perfectly on plants (99.0 per cent of slots filled under the "
                              "true key against 23.7 per cent for a random one, d' 282), and the thesis that motivated it fails on this transcription (chi-square "
                              "978 on 14 df, 9.9 per cent slot deficit, one-rune excess concentrated at line breaks, z +17.5), which turns the leftover into a "
                              "transcription question rather than a plaintext one (K-INST-407)"], check=False)
    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
