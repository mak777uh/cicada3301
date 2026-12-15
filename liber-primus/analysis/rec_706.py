"""The maintainer's adjudication of 2026-12-15, recorded because it changes what our negatives mean.

Four results of this tree were accepted into the public ledger on 2026-12-15, and one of them closes a caveat that every LP2 negative in this tree has
carried since the beginning: that no pipeline here had ever been shown to rediscover a construction end to end without being handed the key. The C21
blind run did, on two fresh maintainer seeds. Recording it is not bookkeeping - it is the difference between "our screen found nothing" and "our
screen, calibrated blind, found nothing".

Two offers are also on the table and are *not* taken here, because publishing to another repository needs the owner's word: the maintainer asks for
`lane_811_repaired_periods.py` and `lane_813_ioc_blind.py` as a PR to open two credited rows.

    python3 analysis/rec_706.py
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
EXT = "9. External results and what the field has already established"


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    once(map_ledger.record_claim, "K-EXT-30",
         "The blind LP1 calibration closes the standing caveat on every LP2 negative here: our screen can rediscover Cicada's own constructions "
         "from 60 unlabelled runes, verified by the maintainer on two fresh seeds",
         detail="On 2026-12-15 the public ledger graded our challenge entry on two fresh maintainer seeds, neither of them in our reported set: seed "
                "16677930011475692482 and seed 2048226524169118358, window 60, 12 of 12 keys recovered with mean longest-common-subsequence 1.000, "
                "9.6 s of a 900 s budget, and 12 of 12 again at windows 120 and 0; per class at window 60 plain shift 5/5, atbash 3/3, keyed "
                "Vigenere with the F interrupter 3/3, arithmetic keystream 1/1. Recorded as `R49-C21-BLIND-LP1` with the code at "
                "`challenges/examples/c21_blind_yao/`. The maintainer states the consequence better than we have: 'every LP2 negative in the ledger "
                "rested on pipelines that were handed the key, and the standing caveat was that nobody had shown the tooling could rediscover "
                "Cicada's own methods blind. That caveat is now closed by a committed, reproducible pipeline.' So the negatives of this tree are no "
                "longer discountable as never calibrated end to end - which is the one form of doubt that a negative can still answer, and it has "
                "been answered. What it does not do: it says nothing about a construction outside the four LP1 classes, and those are precisely what "
                "the ledger's open column contains.",
         epistemic="established",
         evidence=["analysis/lane_811_repaired_periods.json", "analysis/lane_813_ioc_blind.json"],
         section=EXT, lane="811")

    once(map_ledger.record_claim, "K-EXT-31",
         "Three further results were adjudicated the same day: the reach bound on lag screens, the period 5 exhaustion, and the exclusion of the "
         "sixth root of the lag-6 map",
         detail="The same set of comments records three acceptances with their reasoning. (1) **The reach bound.** Our claim that the lag-family "
                "negatives cover repaired periodic keys out to about 57 symbols and are blind above it was accepted as the measured statement, with "
                "the maintainer re-deriving the arithmetic: fires at 2.77 % of positions mean phases agree over a gap p with probability "
                "(1 - 0.0277)^p, and 0.686 * (1 - 0.0277)^57 = 0.139, the 3 sigma threshold, so p =< 57 is the right order-of-magnitude reach - "
                "simultaneously a strengthening (repaired periodics up to 57 were covered all along, which no one had shown) and a ceiling. (2) "
                "**Periods 1-4 exhausted** with 732 540 keys, 0 survivors, plants decoded first, with period 5 to follow. (3) **The lag-6 map.** "
                "F(x) = (24 - 2x) mod 29 is a 28-cycle plus the fixed point 8, a 28-cycle is an odd permutation, and sign(G^6) = sign(G)^6 = +1, so no "
                "G has G^6 = F; independently, a 28-cycle under a sixth power would need a cycle of length L = 28d with gcd(L, 6) = d, and the only "
                "candidate that fits in 29 symbols is L = 28 with gcd 2, so the exclusion is doubly watertight. Recorded in their hall of fame and "
                "closed as adjudicated-confirmed, with the scope we asked for: an intermittent repair, a position-dependent step or hidden state are "
                "untouched, and no plaintext is implied either way. **What is on offer and not taken:** a credited row for the reach bound and one for "
                "the period =< 5 exhaustion, conditional on us PR-ing `lane_811_repaired_periods.py` and `lane_813_ioc_blind.py` into the public tree "
                "with their artifacts. That is a publication, so it waits for the owner of this tree to say so.",
         epistemic="established",
         evidence=["analysis/lane_811_repaired_periods.json", "analysis/lane_813_ioc_blind.json"],
         section=EXT, lane="811")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    ids = {r["id"] for r in erows}
    if "E91" not in ids:
        erows.append({
            "id": "E91", "date": "2026-12-17", "lane": "811",
            "claims": ["K-EXT-30", "K-EXT-31"], "experiments": [],
            "statistic": "an external adjudication, not a measurement here: the public ledger's blind calibration run on two fresh maintainer seeds, "
                         "the re-derivation of the reach bound's arithmetic, and the group-theoretic exclusion of the sixth root of the lag-6 map",
            "value": "C21 blind LP1 crossed on seeds 16677930011475692482 and 2048226524169118358, 12/12 keys, mean LCS 1.000, 9.6 s of 900, also "
                     "12/12 at windows 120 and 0, classes 5/5 shift, 3/3 atbash, 3/3 keyed Vigenere+F, 1/1 arithmetic; reach bound accepted with "
                     "0.686*(1-0.0277)^57 = 0.139 -> p =< 57; periods 1-4 exhausted, 732 540 keys, 0 survivors; F(x) = (24-2x) mod 29 has no sixth "
                     "root, doubly confirmed (parity and cycle type)",
            "null": "the maintainer's own independent re-derivation with stock Python, and fresh seeds outside the set we reported",
            "argument": "external",
            "excludes": ["the doubt that this tree's negatives come from pipelines that were never calibrated end to end",
                         "the reading of the lag-6 map as a fixed one-rune permutation step applied six times, on the visible alphabet"],
            "leaves": ["constructions outside the four LP1 classes, which the calibration says nothing about",
                       "an intermittent repair, a position-dependent step or hidden state behind the lag-6 association"],
            "bears_on": ["K-STAT-41", "K-STAT-53", "K-STAT-77", "OTP-class"],
            "next": "the two credited rows wait on a PR of lane_811 and lane_813 into the public tree, which needs the owner's authorisation"})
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
