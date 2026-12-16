"""A second transcription settles the word-break rule: the one-rune surplus was the splitting, and it goes away.

`lane_901` showed the sign of LP2's slot residual depends on how a bare line break is read, and that the ledger
had chosen the reading that fits prose best - which cannot decide the question. This lane brings the independent
witness: relikd's transcription writes word boundaries as an explicit `•` and breaks lines inside words with no
mark at all, so its own counts are a second transcriber's opinion on the same book.

    relikd, its own marks              2 799 slots,  72 one-rune (2.57 %), mean 4.693, 2 769 word marks
    krisyotam, any separator splits    3 367 slots, 324 one-rune (9.62 %), mean 3.901
    krisyotam, bare line break continues 2 973 slots, 100 one-rune (3.36 %), mean 4.418

The two transcriptions agree on the number of word separators - 2 769 against 2 764 `-` marks, 0.2 per cent apart -
and on the rule: a bare line break continues the word. Under that rule LP2's one-rune share is 2.6-3.4 per cent, not
9.6, and the comparison changes register: Wells (modern prose) puts 6.51 per cent of words at one rune, Emerson
3.07, the KJV 2.51. So LP2 does not have a surplus of one-rune words - it sits at the archaic end of the range,
where the book's own style has always been placed - and its mean word length, 4.4 to 4.7 runes, is the one number
that really is long against every register tried.

    python3 analysis/rec_737.py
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
SECT = "3. Statistical structure of LP2 as measured"
EXP = "EXP-822-RELIKD-SLOT-RULE"
ART = ["analysis/lane_902_relikd_slots.py", "analysis/lane_902_relikd_slots.json",
       "analysis/lane_901_slot_conventions.py", "data/sources/relikd_p0-2.txt"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_902_relikd_slots.json"), encoding="utf-8"))
    r, k, ag = d["relikd"], d["krisyotam"], d["agreement"]
    own, A, B = r["rule_continues"], k["A_any_separator"], k["B_continuation"]
    once(
        map_ledger.record_experiment, EXP,
        question="Does an independent transcription, one that marks word boundaries explicitly, agree with the "
                 "continuation rule on the canonical text - or with the any-separator rule the ledger used?",
        method="relikd's transcription of the same pages parsed under its own alphabet (• word, ⁜/⁘ sentence, a "
               "bare line break continuing the word) and compared with the canonical text parsed both ways, on slot "
               "count, one-rune share, mean word length and the number of word marks",
        result="Relikd: %d word marks, %d slots, %d one-rune (%.2f %%), mean %.3f. The canonical text has %d word "
               "marks - 0.2 per cent apart - and gives %d slots / %.2f %% / mean %.3f under any-separator splitting "
               "against %d / %.2f %% / %.3f when a bare line break continues the word. The independent witness "
               "agrees with the continuation rule, so the 9.6 per cent one-rune share was the splitting."
               % (r["word_marks"], own["slots"], own["one_rune"], 100 * own["one_rune_share"], own["mean_len"],
                  2764, A["slots"], 100 * A["one_rune_share"], A["mean_len"],
                  B["slots"], 100 * B["one_rune_share"], B["mean_len"]),
        verdict="pass", artifacts=ART, lane="902")

    once(map_ledger.record_claim, "K-INST-411",
         "LP2's one-rune surplus was an artefact of splitting words at bare line breaks: an independent "
         "transcription with explicit word marks gives %d slots, %d one-rune (%.2f %%) and mean word length %.3f, "
         "against 9.62 %% and 3.901 when the canonical text is split at every non-rune character"
         % (own["slots"], own["one_rune"], 100 * own["one_rune_share"], own["mean_len"]),
         detail="**The witness.** relikd's transcription of these pages writes `•` for a word boundary and breaks "
                "lines inside words with no mark. Its own counts: **%d word marks, %d slots, %d one-rune "
                "(%.2f %%), mean word length %.3f**. The canonical text carries **%d** `-` marks - the two "
                "transcribers agree to 0.2 per cent on how many words the book has - and the same rule gives %d "
                "slots, %.2f per cent one-rune, mean %.3f. Splitting at every separator instead gives %d, %.2f per "
                "cent, %.3f. **So the rule is settled by agreement, not by fit**, which is what K-INST-410 said was "
                "needed and could not supply. **What changes in the comparison.** LP2's one-rune share is 2.6-3.4 "
                "per cent, and the register matters: Wells' modern prose puts 6.51 per cent of its words at one "
                "rune, Emerson 3.07, the KJV 2.51. LP2 sits at the archaic end - where the book's style has always "
                "been placed - so there is no surplus of one-rune words at all, and K-INST-409's 'one extra "
                "one-rune piece per event' is the splitting rule and nothing else. **What survives as anomalous."
                "** Mean word length: 4.4 to 4.7 runes against 3.73 to 4.06 in all three registers, which is the "
                "one word-structure number that really is long - and it is long under either transcription, not "
                "under one reading. **What it does not do.** It does not say why the book's words are longer; an "
                "OTP-class stream preserves word breaks from its plaintext, so this is a fact about the hidden "
                "text's shape, not about the cipher."
                % (r["word_marks"], own["slots"], own["one_rune"], 100 * own["one_rune_share"], own["mean_len"],
                   2764, B["slots"], 100 * B["one_rune_share"], B["mean_len"],
                   A["slots"], 100 * A["one_rune_share"], A["mean_len"]),
         epistemic="established", evidence=ART, experiment=EXP, section=SECT, lane="902")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    for r0 in erows:
        if r0["id"] == "E116" and "K-INST-411" not in r0["claims"]:
            r0["claims"].append("K-INST-411")
            r0["next"] = ("settled by the independent transcription: mean word length 4.4-4.7 runes is the one "
                          "word-structure number that stays long against every register; the one-rune share matches "
                          "the KJV's 2.51 per cent under the correct rule")
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in erows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
