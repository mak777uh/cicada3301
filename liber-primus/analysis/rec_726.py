"""Two corrections in one pass: running keys do not read tiers 2 or 3, and LP2's word slots were judged against the wrong register.

**C20 tiers 2 and 3, running keys.** Tier 3's brief says it is "keyed from something a solver could in principle find", and this tree had never pulled that handle: a
running key taken from a text, at an unknown offset. Six candidate texts - the LP2 canon itself (12 956 runes of key material sitting in this repository), the three
tier ciphertexts, Wells' prose, and the KJV - scanned at every offset in both combine rules. Nothing reads either tier. The scan's power is shown by its plant: English
enciphered under the canon at an offset of 4 321 is recovered at exactly 4 321 with the English score (-11.63 on tier 3's window, -11.53 on tier 2's), against a null
of random key streams whose maximum is -13.86.

**LP2's word slots, against the right register.** K-INST-407 rejected the word-preservation thesis at chi-square 977 on 14 df against the KJV. Two things were wrong
with that. The register: measured on this alphabet the KJV gives 3.73 runes a word and 2.51 per cent one-rune words, while the book is written in the register of
Wells' prose, 4.03 and 6.51. And the arithmetic that followed: against Wells the same slots give chi-square **127.9 (z +24.9)** rather than 977, and the corpus has
**3 316 slots where 3 215 are expected** - an excess of three per cent, not the nine per cent deficit the KJV implied. The residual anomaly is real but narrower: LP2
has **9.6 per cent** one-rune slots against Wells' 6.5.

**And the stubs are not fragments.** The natural repair - join the 240 line-break single-rune slots to the neighbour the break cut - makes the fit *worse*, to z +35.7
(joined forward) and z +37.8 (backward), and the diagnostic says why: the word after such a stub has mean 3.80 runes against 3.91 overall, i.e. *shorter*, and only
the word before it is slightly longer (4.12). A split word leaves a longer remainder; this does not. So LP2's single-rune slots are genuine words, the transcription's
line breaks are not manufacturing them, and the book simply has more one-rune words than Wells' prose does - which is a statement about its plaintext, not about the
file.

    python3 analysis/rec_726.py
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
STAT = "2. Statistics of the corpus and what they exclude"
EXP_A = "EXP-811-C20-RUNNINGKEY"
EXP_B = "EXP-812-LP2-SLOTS-REGISTER"
ART_A = ["analysis/c20_runningkey_scan.py", "analysis/c20_runningkey_tier2.json", "analysis/c20_runningkey_tier3.json"]
ART_B = ["analysis/lane_891_slots_repaired.py", "analysis/lane_891_slots_repaired.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    r2 = json.load(io.open(os.path.join(HERE, "c20_runningkey_tier2.json"), encoding="utf-8"))
    r3 = json.load(io.open(os.path.join(HERE, "c20_runningkey_tier3.json"), encoding="utf-8"))
    sl = json.load(io.open(os.path.join(HERE, "lane_891_slots_repaired.json"), encoding="utf-8"))
    best2 = max(row[rule]["score"] for row in r2["keys"].values() for rule in ("sub", "add"))
    best3 = max(row[rule]["score"] for row in r3["keys"].values() for rule in ("sub", "add"))

    once(
        map_ledger.record_experiment, EXP_A,
        question="Are C20's tiers 2 or 3 keyed by a running key taken from a text a solver can find, as tier 3's brief invites?",
        method="six candidate key streams - the LP2 canon, the three tier ciphertexts, Wells' prose and the KJV - scanned at every offset in both combine rules, "
               "scored on the mixture table, against a null of random key streams searched the same way and a plant placed at a known non-zero offset",
        result="Neither tier reads. Tier 2's best is %.4f and tier 3's %.4f, against a bar of %.4f and %.4f; the null over random key streams tops out at -13.855 and "
               "-13.867, and the plant - English under the canon at offset 4 321 - is recovered at exactly 4 321 with the English score of the window (-11.53 and -11.63)."
               % (best2, best3, r2["bar"], r3["bar"]),
        verdict="pass", artifacts=ART_A, lane="c20")

    once(
        map_ledger.record_experiment, EXP_B,
        question="Does the word-preservation thesis survive on LP2 once the slot statistics are judged against the book's own register and the line-break stubs are repaired?",
        method="LP2's 3 316 printed slots rebuilt with their bounding separators, compared by chi-square against two English references transliterated through the same "
               "alphabet (KJV and Wells' prose), then the 240 line-break single-rune slots joined to the neighbour the break cut, forward and backward, with a fragment "
               "test: a split word must leave a remainder longer than average",
        result="The reference was wrong: against the KJV the slots mismatch at chi-square 977, against Wells the same slots give **%.1f** (z %+.1f), and the corpus holds "
               "%d slots where %.0f are expected - an excess, not the deficit the KJV implied. The repair makes the fit worse (%s: z %+.1f), and the fragment test says "
               "why: the word after a stub averages %.2f runes against %.2f overall, i.e. shorter, so the stubs are genuine single-rune words. The residual anomaly is "
               "narrow and real: %.1f per cent one-rune slots against Wells' %.1f."
               % (sl["raw_vs_wells"]["chi2"], sl["raw_vs_wells"]["z"], sl["slots"],
                  sl["fragment_test"]["expected_slots_at_wells_rate"], sl["best_repair"],
                  sl["repaired_%s" % sl["best_repair"]]["vs_wells"]["z"],
                  sl["fragment_test"]["next_mean"] or 0.0, sl["fragment_test"]["all_mean"],
                  100 * sl["one_pct"] / 100 * 100 / 100 if False else sl["one_pct"], sl["reference"]["wells"]["one_pct"]),
        verdict="pass", artifacts=ART_B, lane="891")

    once(map_ledger.record_claim, "K-EXT-37",
         "no running key from the six texts this tree holds reads C20's tier 2 or tier 3: the best offset in both combine rules scores %.4f and %.4f against a null "
         "maximum of -13.86, with the plant recovered at its exact offset 4 321" % (best2, best3),
         detail="Tier 3's brief says the construction is 'keyed from something a solver could in principle find', and the most direct reading of that is a running key from "
                "a text. Six candidates were searched at **every offset**, in both combine rules: the **LP2 canon** (12 956 runes of key material in this repository), the "
                "three tier ciphertexts, **Wells' prose** and the **KJV**. Nothing: tier 2's best is **%.4f**, tier 3's **%.4f**, against null maxima of -13.855 and "
                "-13.867 from twelve random key streams each. The scan is not blind - a plant of English under the canon at offset **4 321** is recovered at offset "
                "**4 321** with the window's English score (-11.53 on tier 2, -11.63 on tier 3) - so this excludes the family rather than failing to look for it. What it "
                "leaves: a key from a text not in this tree, a key that is not text at all, or a construction that mixes the key with something else."
                % (best2, best3),
         epistemic="established", evidence=ART_A, experiment=EXP_A, section=EXT, lane="c20")

    once(map_ledger.record_claim, "K-INST-408",
         "LP2's word slots were judged against the wrong register: against Wells' prose the mismatch is chi-square %.1f (z %+.1f) rather than the KJV's 977, the corpus "
         "has an excess of slots rather than a nine per cent deficit, and the 240 line-break single-rune slots are genuine words - joining them makes the fit worse and "
         "the word after a stub is shorter, not longer" % (sl["raw_vs_wells"]["chi2"], sl["raw_vs_wells"]["z"]),
         detail="K-INST-407 rejected the community's word-preservation thesis on a KJV reference and is superseded by this. **The reference.** On this alphabet the KJV gives "
                "**%.2f** runes a word and **%.2f per cent** one-rune words; Wells' prose gives **%.2f** and **%.2f**, and it is Wells' row the sealed mock book's "
                "known-faithful marks sit on (4.18/6.0), so that is the register this book belongs to. Against Wells, LP2's %d slots give chi-square **%.1f on %s df "
                "(z %+.1f)** - large but seven times smaller than the recorded 977 - and the head-count reverses: **%d** slots where **%.0f** are expected is an *excess* "
                "of three per cent, where the KJV implied a deficit of ten. **The stubs are not fragments.** Joining the 240 line-break single-rune slots to the "
                "neighbour across the break makes the fit worse, to z **%+.1f** forward and **%+.1f** backward, and the diagnostic explains it: the word after such a "
                "stub averages **%.2f** runes against **%.2f** overall - shorter - while only the word before it is slightly longer (**%+.2f**). A split word leaves a "
                "longer remainder, so these are real single-rune words. **What remains.** LP2 has **%.1f per cent** one-rune slots where Wells' prose has **%.1f**, and "
                "that residual is a statement about the plaintext (a first-person text, or an encoder that occasionally merged words), not about the transcription. The "
                "word-slot screen of lane_890 therefore stands, calibrated on the corpus's own lengths rather than on English's."
                % (sl["reference"]["kjv"]["mean"], sl["reference"]["kjv"]["one_pct"], sl["reference"]["wells"]["mean"], sl["reference"]["wells"]["one_pct"],
                   sl["slots"], sl["raw_vs_wells"]["chi2"], sl["raw_vs_wells"]["df"], sl["raw_vs_wells"]["z"],
                   sl["slots"], sl["fragment_test"]["expected_slots_at_wells_rate"],
                   sl["repaired_next"]["vs_wells"]["z"], sl["repaired_prev"]["vs_wells"]["z"],
                   sl["fragment_test"]["next_mean"] or 0.0, sl["fragment_test"]["all_mean"],
                   (sl["fragment_test"]["prev_mean"] or 0.0) - sl["fragment_test"]["all_mean"],
                   sl["one_pct"], sl["reference"]["wells"]["one_pct"]),
         epistemic="established", evidence=ART_B, experiment=EXP_B, section=STAT, lane="891")

    try:
        map_ledger._mark_superseded("K-INST-407", "K-INST-408")
        print("marked K-INST-407 superseded by K-INST-408")
    except Exception as exc:                                        # noqa: BLE001
        print("could not mark superseded: %s" % exc)

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A18-01", "C20 tiers 2 and 3 are keyed by a running key from a text a solver can find",
         "**no: six candidate texts at every offset, both rules, with the plant recovered at its exact offset**",
         "K-EXT-37: best %.4f (tier 2) and %.4f (tier 3) against null maxima of -13.855 and -13.867; plant at offset 4 321 recovered at 4 321" % (best2, best3),
         "a running key from a text outside this tree, or a key that is not text, remains open; the canon and the obvious shelves are closed", "closed"),
        ("A18-02", "LP2's word slots can be tested against the KJV as the book's register",
         "**wrong, and the KJV reference inflated the negative sevenfold**",
         "K-INST-408: KJV 3.73/2.51 against Wells 4.03/6.51; LP2's slots give chi-square 977 against the KJV and %.1f (z %+.1f) against Wells, with an excess of slots "
         "rather than a deficit" % (sl["raw_vs_wells"]["chi2"], sl["raw_vs_wells"]["z"]),
         "every future slot statistic on this corpus is compared against prose of the book's register", "closed"),
        ("A18-03", "the 240 line-break single-rune slots are transcription fragments",
         "**no: they are real words, and joining them makes the fit worse**",
         "K-INST-408: repairing forward gives z %+.1f and backward %+.1f against Wells; the word after a stub is %.2f runes against %.2f overall"
         % (sl["repaired_next"]["vs_wells"]["z"], sl["repaired_prev"]["vs_wells"]["z"], sl["fragment_test"]["next_mean"] or 0.0, sl["fragment_test"]["all_mean"]),
         "LP2's one-rune excess (%.1f per cent against Wells' %.1f) is a plaintext property to explain, not a file defect to clean" % (sl["one_pct"], sl["reference"]["wells"]["one_pct"]),
         "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A18", "audit_date": "2026-12-17",
                     "source": "twenty-first pass, running keys excluded and LP2's slots re-referenced",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    for r in rows:
        if r["id"] == "A14-03" and not r["verdict"].startswith("**superseded"):
            r["verdict"] = "**superseded by A18-03** - the stubs are real words, not split ones"
            r["state"] = "superseded"
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E108" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E108", "date": "2026-12-17", "lane": "c20/891",
            "claims": ["K-EXT-37", "K-INST-408"], "experiments": [EXP_A, EXP_B],
            "statistic": "running-key scans of C20's tiers 2 and 3 over six candidate texts at every offset in both combine rules; and LP2's slot statistics against "
                         "two registers, before and after repairing line-break stubs",
            "value": "running keys: tier 2 best %.4f, tier 3 %.4f, null maxima -13.855/-13.867, plant at offset 4 321 recovered exactly. Slots: LP2 3 316 slots at 3.91 "
                     "runes and 9.6 per cent one-rune; vs KJV chi-square 977, vs Wells %.1f (z %+.1f); repair forward z %+.1f, backward %+.1f; the word after a stub is "
                     "3.80 against 3.91 overall" % (best2, best3, sl["raw_vs_wells"]["chi2"], sl["raw_vs_wells"]["z"],
                                                     sl["repaired_next"]["vs_wells"]["z"], sl["repaired_prev"]["vs_wells"]["z"]),
            "null": "twelve random key streams searched over all offsets for the running keys; two English registers transliterated on the same alphabet, plus the "
                    "fragment test's own average for the slots",
            "argument": "statistics",
            "excludes": ["C20 tiers 2 and 3 as running-key constructions over the LP2 canon, the tier ciphertexts, Wells' prose or the KJV",
                         "the KJV as a register reference for LP2's word statistics (K-INST-407's 977)",
                         "the line-break stubs of LP2's transcription as split words (A14-03)"],
            "leaves": ["LP2's one-rune excess (9.6 against 6.5 per cent) as a plaintext property",
                       "a running key from a text outside this tree for the mock book"],
            "bears_on": ["K-INST-407", "K-EXT-34", "K-EXT-36", "A14-03"],
            "next": "explain LP2's one-rune excess; and for the mock book move from key families to the construction itself"})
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
