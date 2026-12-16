"""Recount of the seventh audit's channels, and the register rows re-pointed at our own numbers.

`lane_877` reproduces the audit's arithmetic: acrostics 1.0028 / 1.0889, skip-reading 1.078 against a max-null of 1.066 +- (p 0.255), positions
1.003 / 1.064 / 1.008, the doublets read as a message 1.016 / 1.271 / 0.976 / 1.055, and page-pair key reuse 1.292 - the audit's number to three
decimals - against a null whose *mean* is already 1.373. Two of its figures differ from ours for a definitional reason (Fibonacci and prime index
sets), and that is recorded rather than smoothed over.
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402

REG = os.path.join(HERE, "audit-register.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
STAT = "2. Statistics of the corpus and what they exclude"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_877_creative_checks.json"), encoding="utf-8"))
    ac, sk, po, dm, kr = d["acrostic"], d["skip"], d["positions"], d["doublets_as_message"], d["key_reuse"]

    once(map_ledger.record_claim, "K-STAT-84",
         "The seventh audit's creative channels reproduce here, and the strongest of them runs below its own null: page-pair key reuse reads "
         "IoC 1.292 against a null maximum whose mean is already 1.373",
         detail="Recounted on the pin rather than read. **Acrostics:** word openings %d at IoC 29 = %s, line openings %d at %s - the audit's 1.003 "
                "and 1.090 to three decimals; the page-opening column is not measurable this way because the transcription's `%%` marks precede the "
                "page rather than follow it, which is a small gap in this lane and not a result. **Skip-reading** every k-th rune for k = 2..64: the "
                "maximum is %s at step %d, against a max-null of %s over %d filtered-iid draws whose 95th percentile is %s, p %s. **Special "
                "positions:** primes %s, squares %s, Fibonacci %s (the last differs from the audit's 0.916 because the two index sets differ in "
                "where they start, which is worth stating rather than averaging). **The 86 doublet positions as a message:** gaps mod 29 %s, mod 26 "
                "%s, the runes after them %s, the positions mod 29 %s - noise in all four readings, which matches `K-STAT-62`'s finding that the "
                "positions carry no stationary structure while their spacing does. **Page-pair key reuse:** the maximum over %d pairs and two signs "
                "is %s at pages %s, exactly the audit's figure, and the null's *mean* is already %s with a maximum of %s, p %s - so the corpus sits "
                "below what shuffled pages produce, which is the strongest form this negative can take."
                % (ac["word_initial"]["n"], ac["word_initial"]["ioc29"], ac["line_initial"]["n"], ac["line_initial"]["ioc29"],
                   sk["max_ioc29"], sk["at_step"], sk["null_max_mean"], 200, sk["null_max_p95"], sk["p_upper"],
                   po["prime"], po["square"], po["fibonacci"],
                   dm["gaps_mod29_ioc29"], dm["gaps_mod26_ioc29"], dm["runes_after_ioc29"], dm["positions_mod29_ioc29"],
                   kr["pairs_tested"], kr["max_ioc29"], kr["at"], kr["null_max_mean"], kr["null_max_max"], kr["p_upper"]),
         epistemic="established",
         evidence=["analysis/lane_877_creative_checks.py", "analysis/lane_877_creative_checks.json"],
         section=STAT, lane="877")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    add = {
        "A7-01": "K-STAT-84 recounts it: word openings 3 367 at 1.0028 and line openings 604 at 1.0889 - the audit's 1.003 / 1.090. The "
                 "page-opening column needs a different parser (the `%` marks precede each page) and is left unmeasured rather than guessed",
        "A7-02": "K-STAT-84: maximum 1.078 at step 64 against a max-null of 1.066 with a 95th percentile of 1.113, p 0.255 - inside, and the "
                 "max-null is the right null, exactly as the audit argues for its own indicator statistic",
        "A7-03": "K-STAT-84: primes 1.003, squares 1.008, Fibonacci 1.064. The audit's Fibonacci figure (0.916) differs because the index sets "
                 "start differently - recorded as a definitional difference, not a disagreement",
        "A7-04": "K-STAT-84: gaps mod 29 1.016, mod 26 1.271, the runes after 0.976, the positions mod 29 1.055 - noise in all four, matching the "
                 "audit, while the spacing carries the signal (K-STAT-62, K-STAT-81)",
        "A7-06": "K-STAT-84: 2 970 pairs, maximum IoC 1.292 at pages 30 and 55 with the negative sign - the audit's number exactly - against a "
                 "null whose mean is 1.373 and whose maximum is 1.582, p 0.9",
    }
    for r in rows:
        if r["id"] in add:
            r["evidence"] = add[r["id"]] + " | " + r["evidence"]
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E92" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E92", "date": "2026-12-17", "lane": "877",
            "claims": ["K-STAT-84"], "experiments": [],
            "statistic": "acrostics at word, line and page openings; skip-reading at every step to 64; prime, Fibonacci and square positions; the 86 "
                         "doublet positions read as a message; and page-pair key reuse over 2 970 pairs and two signs, each against a null of the max",
            "value": "word openings 1.0028, line 1.0889; skip max 1.078 at step 64 against null max 1.066 (p95 1.113, p 0.255); primes 1.003, "
                     "squares 1.008, Fibonacci 1.064; doublet gaps mod 29 1.016, mod 26 1.271, runes after 0.976, positions 1.055; key reuse 1.292 at "
                     "pages 30/55 against a null whose mean is 1.373 and maximum 1.582 (p 0.9)",
            "null": "200 filtered-iid corpora for the skip scan, taking the maximum over the 63 steps as the statistic, and 60 shuffled-page corpora "
                    "for the pair test",
            "argument": "statistics",
            "excludes": ["a second plaintext in the openings of words, lines or pages",
                         "a short key reused between any two pages, at either sign",
                         "a message written in the positions, gaps or aftermath of the 86 doublets"],
            "leaves": ["the page-opening acrostic, which needs the transcription's page delimiters read before the page rather than after it",
                       "the spacing of the doublets, which is the one channel of this set that is not flat"],
            "bears_on": ["K-STAT-62", "K-STAT-81", "K-STAT-19", "K-STAT-78"],
            "next": "nothing here: six channels closed with nulls of the max, and the seventh (doublet spacing) is P24's subject"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    for lane in ("analysis/map_ledger.py",):
        subprocess.run(["python3", lane, "build"], check=True)
    for lane in ("analysis/audit_register.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/build_positive.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
