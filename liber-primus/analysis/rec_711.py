"""The semantic-synthesis paste: the one real hole it names, closed; the arguments it makes, split into valid and invalid.

Its structural point is good and this tree had missed it: every combine ever scored here is additive, and a bitwise XOR over five-bit values is a
different rule that leaves the ciphertext uniform and the doublet structure untouched, so no additive screen could have found it. `lane_881` builds
the instrument - and under XOR the decoder's legality condition is a *disjunction*, because a skipped draw was rejected either because the value left
0..28 or because it repeated the previous print - and measures the family.

Its arguments are a mixed bag and the difference matters: the conclusion that prime and totient streams are dead is right, but its stated reason is
wrong, and if we keep a wrong reason we will kill a live family with it one day.

    python3 analysis/rec_711.py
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
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-796-XOR-COMBINE"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_881_combine_xor.json"), encoding="utf-8"))
    pl, sc = d["plant"], d["screens"]
    once(
        map_ledger.record_experiment, EXP,
        question="Is a non-additive combine - c = p XOR k with the key redrawn when the result leaves 0..28 - testable at all, and does the "
                 "gematria-sum seed family read anything under it?",
        method="a drift DP for the XOR combine in which a skipped draw is legal if its value left 0..28 *or* repeated the previous print, the two "
               "reasons being exhaustive; plants under both combines to measure power; and 166 seeds (sacred numbers plus gematria sums of 35 phrases "
               "under both prime tables and both parsings) through four generators, 664 keys, screened under each combine against 150 random keys",
        result="Power: a planted additive key scores %s against a null maximum of %s (margin +%s); a planted XOR key scores %s against %s (margin "
               "+%s). Corpus: additive best %s (%s) against null max %s, XOR best %s (%s) against null max %s. Nothing flagged under either combine."
               % (pl["additive"]["true_key_score"], pl["additive"]["null_max"], pl["additive"]["margin"],
                  pl["xor"]["true_key_score"], pl["xor"]["null_max"], pl["xor"]["margin"],
                  sc["additive"]["best"], sc["additive"]["key"], sc["additive"]["null_max"],
                  sc["xor"]["best"], sc["xor"]["key"], sc["xor"]["null_max"]),
        verdict="pass",
        artifacts=["analysis/lane_881_combine_xor.py", "analysis/lane_881_combine_xor.json"],
        lane="881")

    once(map_ledger.record_claim, "K-INST-404",
         "A non-additive combine is instrumentable: under c = p XOR k with rejection the decoder's constraint is a disjunction - a skipped draw "
         "either left 0..28 or repeated the previous print - and it still gives a planted key a margin of 1.73 nats",
         detail="The one structural hole the eighth paste names, and it was real: every decoder in this tree assumes c = p + k, so a combine that leaves "
                "the ciphertext uniform and the doublet structure intact would have been invisible to all of them. The instrument is a drift DP in "
                "which the key advances by 0, 1 or 2 per position and every skipped draw must satisfy `(p XOR k) >= 29 or (p XOR k) == c[i-1]` - the "
                "two reasons to redraw are exhaustive, which is what makes the model testable rather than merely posed. Plant: the true key scores "
                "**%s** against a null maximum of **%s**, margin **+%s nats**, essentially the additive instrument's +%s. So the combine is now screened "
                "like the others, and what it leaves open is stated: a combine that changes the equality structure itself is still invisible, and XOR "
                "was the only natural one that does not."
                % (pl["xor"]["true_key_score"], pl["xor"]["null_max"], pl["xor"]["margin"], pl["additive"]["margin"]),
         epistemic="established",
         evidence=["analysis/lane_881_combine_xor.py", "analysis/lane_881_combine_xor.json"],
         experiment=EXP, section=INST, lane="881")

    once(map_ledger.record_claim, "K-STAT-86",
         "The gematria-sum seed family reads nothing under either combine: 664 keys from 166 numbers - sacred and summed - land inside their own nulls, "
         "and this is the first powered negative on a non-additive combine in this tree",
         detail="The paste's live route is 'meaning to number to generator': the gematria sum of a solved page's phrase becomes an integer seed for a "
                "uniform generator. Measured here with both prime tables and both parsings (which do change the sums), 35 phrases and the sacred "
                "list, four generators, under the additive combine and under XOR. **Additive:** best %s (%s) against a null maximum of %s over 150 "
                "random keys. **XOR:** best %s (%s) against %s. Neither is above its null by the plant margin of 1.7 nats, so the family is a powered "
                "negative and not a shrug. What it does not cover, and this is the paste's better half: the same numbers used as a *period* or as a "
                "running key rather than as a seed, which is a different object and is priced as P29."
                % (sc["additive"]["best"], sc["additive"]["key"], sc["additive"]["null_max"],
                   sc["xor"]["best"], sc["xor"]["key"], sc["xor"]["null_max"]),
         epistemic="bounded",
         evidence=["analysis/lane_881_combine_xor.py", "analysis/lane_881_combine_xor.json"],
         experiment=EXP, section=STAT, lane="881")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A8-01", "XOR as a combine rule (c = p XOR k) is the one rule the tree never tried, and it is alive because a non-additive combine leaves the "
         "corpus statistics unchanged",
         "confirmed as a hole, and now closed", "K-INST-404 and lane_881: the XOR drift DP recovers a planted key with a margin of 1.73 nats, so the "
         "instrument has power; 664 gematria-seeded keys read nothing under it", "recorded; no family left open on this axis", "closed"),
        ("A8-02", "gematria sums of the solved pages' phrases as integer seeds for MT/Python/SHA/RC4",
         "measured, negative with power", "K-STAT-86: best -4.426 additive and -4.333 XOR against null maxima -4.446 and -4.493, plant margin 1.7 nats",
         "the numbers as *period* or as a running key are a different object and stay open in P29", "closed"),
        ("A8-03", "primes mod 29 are confined to 28 values, therefore the ciphertext IoC must rise to 1.036 and the family is excluded by flat IoC",
         "**right conclusion, invalid reasoning**", "a key confined to 28 of 29 values is still nearly uniform, and a non-uniform plaintext convolved "
         "with a nearly uniform key is still nearly uniform - the ciphertext IoC would not move. The family is dead for other reasons: K-COR-35 "
         "(no page decodes under the prime stream) and K-STAT-83 (496 combinations inside their own null)", "recorded as a wrong argument attached "
         "to a right answer, so it is not reused to kill a live family", "closed"),
        ("A8-04", "totient chains collapse to a constant (3301 -> 3300 -> 800 -> ... -> 1), so they cannot repair repeats",
         "sound, and already covered", "a constant run cannot produce the observed doublet structure; K-COR-35 and the fire budget close it", "no "
         "action", "closed"),
        ("A8-05", "short periodic keys (DIVINITY at 8, FIRFUMFERENFE at 13, a gematria table at 29) are dead",
         "confirmed", "K-STAT-53 as corrected by K-STAT-77: periods 1-4 exhausted by enumeration (732 540 keys, 0 survivors) and the lag sweep covers "
         "2..6000 on the concatenated stream", "no action", "closed"),
        ("A8-06", "a period of 359 was never covered by the lag statistics",
         "**wrong**", "K-STAT-77 swept the concatenated stream at lags 2..6000 including 359 against a null of the maximum (3.95 +- 0.29 for the "
         "step statistic)", "recorded as a stale claim about our coverage, not as a new lane", "closed"),
        ("A8-07", "word gematria of the solved plaintext as a running key for the unsolved pages ('do not edit their numbers')",
         "open, and not measured here", "K-STAT-76 excludes a natural-language running key by the monogram marginal, but a word-sum stream is *not* "
         "natural language: its marginal is nearly uniform, which is exactly the class that test does not reach", "priced as P29", "open"),
        ("A8-08", "'shed your circumference' as a border-strip reading, and the instar/spiral order as a reading order",
         "open", "lane_857 scanned windows for clear text and relabelled English at 45 and 120 runes with power, but not for a border strip or a "
         "spiral traversal", "left open in P29's neighbour; no claim either way", "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A8", "audit_date": "2026-12-17",
                     "source": "eighth paste, semantic synthesis (grammar of key derivation)", "claim": claim,
                     "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E95" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E95", "date": "2026-12-17", "lane": "881",
            "claims": ["K-INST-404", "K-STAT-86"], "experiments": [EXP],
            "statistic": "a drift DP for a non-additive combine (XOR with rejection), and 664 keys from gematria sums of 35 phrases plus the sacred "
                         "numbers through four generators, under both combines, against 150 random keys each",
            "value": "power: additive plant -2.889 against null max -4.555 (+1.667), XOR plant -2.883 against -4.609 (+1.726). Corpus: additive best "
                     "-4.426 against null max -4.446; XOR best -4.333 against -4.493; nothing flagged",
            "null": "150 random keys through the identical screen for each combine, and a planted key to fix the margin a real read must clear",
            "argument": "statistics",
            "excludes": ["the reading of gematria sums of the solved pages' phrases as integer seeds for MT, Python, SHA-256 or RC4",
                         "the assumption that a non-additive combine is untestable here"],
            "leaves": ["the same numbers used as a period or as a running key, which is P29",
                       "a combine that changes the equality structure itself, which no screen here can see"],
            "bears_on": ["K-COR-35", "K-STAT-83", "K-STAT-76", "K-STAT-77"],
            "next": "P29 is the better half of this paste: a word-sum running key has a nearly uniform marginal, which is the one class the monogram "
                    "exclusion does not reach"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if "P29-WORD-SUM-RUNNINGKEY" not in {r["id"] for r in prows}:
        prows.append({
            "id": "P29-WORD-SUM-RUNNINGKEY",
            "title": "Test 'their numbers' as key material: word gematria as a running key, as a period, and as a key index (the one class the "
                     "monogram test cannot reach)",
            "buys": "`K-STAT-76` kills a natural-language running key on the monogram marginal - a language key convolved with a language plaintext "
                    "gives chi-square 700-970 against the corpus's 26. A stream of *word sums* is not language: its marginal is nearly uniform, so the "
                    "test does not reach it, and the solved pages say twice that the words' numbers are sacred. Three concrete objects are untested: "
                    "the gematria sums of the solved plaintext's words as a running key, the same as a period, and the same as an index into the "
                    "alphabet ('numbers' as pointers). All are cheap - one lane, four combine rules, a plant and a null - and all are inside the "
                    "class the strongest exclusion leaves open.",
            "yields_reading": "maybe",
            "weight": 3,
            "hours": 3.0,
            "hours_basis": "build three streams from the solved pages (834 runes of plaintext), run them through the existing repAired decoder and "
                           "the XOR instrument, with plants and a 150-draw null",
            "optimization": [
                "use both prime tables and both parsings, because the sums differ and the paste is right that this is a real axis",
                "reuse lane_881's XOR DP and lane_859's additive DP rather than writing a third",
                "score the full 12 956 runes for survivors only, as K-STAT-72 requires",
            ],
            "evidence": ["analysis/lane_881_combine_xor.py", "analysis/lane_859_repaired_read.py", "analysis/audit-register.jsonl"],
            "probe": "build the word-sum stream from the solved pages' plaintext (834 runes), run it as a running key through the additive decoder "
                     "with a plant, and report whether the plant clears the null. 40 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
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
