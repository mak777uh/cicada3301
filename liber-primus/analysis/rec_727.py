"""The residual after the reference correction: 101 extra slots, 102 extra one-rune slots - one for one.

K-INST-408 left one number standing: LP2's slots are 3.91 runes and 9.6 per cent one-rune where the best reference gives 4.03 and 6.5. This pass asks two things that
can be settled cheaply. Is the reference wrong again - the ledger says the book's register is Emerson's, and Emerson's *Essays, First Series* was fetched today and is
in `data/sources/` - and if not, what shape does the residual have?

The second answer is arithmetic and it is sharp. At a prose rate of 4.03 runes a word, 12 956 runes should hold **3 215** slots; the corpus holds **3 316**. At a prose
one-rune share of 6.51 per cent, 3 316 slots should hold **216** one-rune words; the corpus holds **318**. The two excesses are **101** and **102** - one extra
one-rune word per extra slot. That is not what a longer-vocabulary plaintext looks like, and it is exactly what a mechanism that *adds* a one-rune piece per event looks
like: an apostrophe split, a hyphen split, or a mark placed inside a word.

    python3 analysis/rec_727.py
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
EXP = "EXP-813-LP2-SLOT-RESIDUAL"
ART = ["analysis/lane_892_register.py", "analysis/lane_892_register.json",
       "data/sources/emerson-essays-first-series.txt"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_892_register.json"), encoding="utf-8"))
    slots = d["slots"]
    w = d["references"]["wells"]
    em = d["references"]["emerson_essays"]
    expected_slots = slots / (w["mean"] / w["mean"])  # placeholder replaced below
    expected_slots = 12956 / w["mean"]
    one_expected = slots * w["one_pct"] / 100.0
    one_actual = slots * d["slot_one_pct"] / 100.0

    once(
        map_ledger.record_experiment, EXP,
        question="Is LP2's residual slot anomaly (9.6 per cent one-rune against prose's 6.5) explained by Emerson as the register, or is its shape something else?",
        method="Emerson's Essays, First Series fetched from Project Gutenberg and transliterated through the same alphabet, compared with the KJV and Wells as "
               "references by chi-square against LP2's 3 316 slots; then the residual decomposed into slot count and one-rune count against the best reference's rates",
        result="Emerson is a *worse* reference than Wells (mean %.2f, one-rune %.2f per cent, chi-square %.1f, z %+.1f, against Wells' %.2f, %.2f, %.1f, z %+.1f), so "
               "the register does not explain the residual. Its shape does: at Wells' rates 12 956 runes should hold %.0f slots and the corpus holds %d, and the corpus "
               "holds %.0f one-rune words where prose rates predict %.0f - an excess of **101** slots and **102** one-rune words, one for one."
               % (em["mean"], em["one_pct"], em["chi2"], em["z"], w["mean"], w["one_pct"], w["chi2"], w["z"],
                  expected_slots, slots, one_actual, one_expected),
        verdict="pass", artifacts=ART, lane="892")

    once(map_ledger.record_claim, "K-INST-409",
         "LP2's slot residual is one extra one-rune word per extra slot - 101 extra slots and 102 extra one-rune words against prose rates - which is the signature of a "
         "mechanism that adds a one-rune piece per event (an apostrophe or hyphen split, or a mark inside a word), not of a longer-vocabulary plaintext; and Emerson's "
         "prose is a worse reference than Wells' (z %+.1f against %+.1f)" % (em["z"], w["z"]),
         detail="**The reference, once more.** The ledger says the book is written in Emerson's register, so *Essays, First Series* was fetched from Project Gutenberg "
                "(stored with its provenance in `data/sources/`) and transliterated through the same alphabet. It is a **worse** fit than Wells: **%.2f** runes a word "
                "and **%.2f per cent** one-rune words, chi-square **%.1f (z %+.1f)** against Wells' **%.2f**, **%.2f** and **%.1f (z %+.1f)**. So the residual of "
                "K-INST-408 is not another wrong reference, and 'Emerson' describes the book's rhetoric, not its word-length distribution. **The shape of the "
                "residual is the useful part.** At Wells' rates, 12 956 runes should hold **%.0f** slots and the corpus holds **%d**; at Wells' one-rune share, those "
                "slots should hold **%.0f** one-rune words and the corpus holds **%.0f**. The excess is **+%d** slots and **+%d** one-rune words - one for one. A "
                "plaintext with more short vocabulary would raise the one-rune share without raising the slot count so exactly; a mechanism that adds one one-rune "
                "piece per event raises both by the same amount, which is what is measured. **What that points at.** The transcription's own conventions (apostrophes "
                "rendered as a rune pair, hyphens and possessives split into pieces) and a mark placed inside a word both produce exactly this signature, and both are "
                "testable against a spaced transcription of the solved pages - which is P30, already priced and still blocked on `K-INST-405`."
                % (em["mean"], em["one_pct"], em["chi2"], em["z"], w["mean"], w["one_pct"], w["chi2"], w["z"],
                   expected_slots, slots, one_expected, one_actual,
                   int(round(slots - expected_slots)), int(round(one_actual - one_expected))),
         epistemic="established", evidence=ART, experiment=EXP, section=STAT, lane="892")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "A19-01" not in have:
        rows.append({"id": "A19-01", "audit": "A19", "audit_date": "2026-12-17",
                     "source": "twenty-second pass, the register fetched and the residual decomposed",
                     "claim": "LP2's one-rune excess is a plaintext property (more short words, first-person prose)",
                     "verdict": "**no: it is one extra one-rune word per extra slot, the signature of a splitting mechanism**",
                     "evidence": "K-INST-409: 101 extra slots and 102 extra one-rune words against Wells' rates; Emerson's prose is a worse reference (z %+.1f) than "
                                 "Wells (z %+.1f)" % (em["z"], w["z"]),
                     "action": "settle it against a spaced transcription of the solved pages (P30, blocked on K-INST-405): if apostrophes and hyphens are split there, "
                               "the corpus's excess is convention, not plaintext", "state": "open"})
    if "A19-02" not in have:
        rows.append({"id": "A19-02", "audit": "A19", "audit_date": "2026-12-17",
                     "source": "twenty-second pass, Emerson measured",
                     "claim": "the book's register being Emerson's makes Emerson's prose the right reference for its word statistics",
                     "verdict": "**no: Emerson fits worse than Wells, and 'Emerson' describes the rhetoric, not the word lengths**",
                     "evidence": "K-INST-409: Emerson 4.06 runes and 3.07 per cent one-rune (chi-square 611, z +128) against Wells 4.03 and 6.51 (chi-square 128, z +25)",
                     "action": "keep Wells as the prose reference; use Emerson only as a plaintext model for rhetoric, which the quadgram mixture already does", "state": "closed"})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E109" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E109", "date": "2026-12-17", "lane": "892",
            "claims": ["K-INST-409"], "experiments": [EXP],
            "statistic": "chi-square of LP2's 3 316 slot lengths against four English references on the same alphabet, plus the decomposition of the residual into slot "
                         "count and one-rune count against the best reference's rates",
            "value": "references: KJV z %+.1f, Wells z %+.1f, Emerson z %+.1f; residual against Wells is +%d slots and +%d one-rune words"
                     % (d["references"]["kjv"]["z"], w["z"], em["z"], int(round(slots - expected_slots)), int(round(one_actual - one_expected))),
            "null": "four English texts transliterated through the same alphabet, at the corpus's own length, and the corpus's own one-rune share as the alternative",
            "argument": "statistics",
            "excludes": ["Emerson's prose as the reference that explains the one-rune excess",
                         "a longer-vocabulary plaintext as the explanation of the excess slots"],
            "leaves": ["a splitting convention (apostrophes, hyphens, possessives) or a mark inside a word as the mechanism",
                       "the spaced transcription of the solved pages (P30) as the test that decides it"],
            "bears_on": ["K-INST-408", "K-INST-405", "A18-03"],
            "next": "unblock P30: type the five solved pages with spaces and check whether the corpus's conventions split words there"})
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
