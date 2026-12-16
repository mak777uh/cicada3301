"""The pasted battery, run: four combines instead of two, and the one genuinely new fact turned out to carry no information.

The paste could not run its own battery and asked for the numbers. Running it does two things at once - it answers the request, and it separates the
claims from the instrument:

* **the two combines the ledger lacked are now covered.** `lane_881` screened `c - k` and `c XOR k` over the seed family; the paste's instrument adds
  `k - c` (Beaufort) and `c + k` (variant). All four are run here over 550 keys each, with a plant per combine built from that combine's own ciphertext,
  so the margin is honest: ADD **+0.59**, BEAUFORT **+0.63**, VARIANT **+0.67**, XOR **+0.95** nats. Nothing flags, and the negatives are powered.
* **the missing bigram is real and empty.** 840 of 841 pairs occur; the one absent is **ᛒᛒ** (B-B). But 86 doublets occupy 28 of the 29 pairs, and if
  they were spread at random over the pairs the expected number of empty ones is **1.42** - so one absent pair is exactly the prediction, not a
  discovery. The paste's explanation is also the wrong one: the filter law predicts a *deficit* of doublets, not which pair is absent. That is a
  statement about the plaintext's own double letters, and English has almost no BB.
* **four of its six "new facts" are rows in this register already**, and its claim that gematria sums as seeds are "probably not covered" is stale by two
  passes: `K-STAT-86` measured 664 such keys under two combines. Its script would also have overwritten `lane_854`, which is taken.

    python3 analysis/rec_717.py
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
STAT = "2. Statistics of the corpus and what they exclude"
INST = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
EXP = "EXP-800-SEMANTIC-BATTERY-PASTE"
ART = ["analysis/lane_886_semantic_battery.py", "analysis/lane_886_semantic_battery.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_886_semantic_battery.json"), encoding="utf-8"))
    b, cb = d["bigrams"], d["combines"]
    names = list(cb)

    once(
        map_ledger.record_experiment, EXP,
        question="Do the two combine rules the paste adds - Beaufort k-c and variant c+k - read anything when the sacred and gematria-sum seeds drive "
                 "the key, and is the corpus's one absent bigram a fact about the filter?",
        method="the paste's own battery settings (256-rune block, drift 24, five generators, both prime tables, both parsings, 110 distinct seeds = 550 "
               "keys) run under four combines, each with a plant built from that combine's own ciphertext and a null of 550 random keys; plus a full "
               "841-pair bigram census and the expected number of empty doublet pairs under independence",
        result="No combine flags. Best candidate against its null maximum: %s %+.4f vs %+.4f, %s %+.4f vs %+.4f, %s %+.4f vs %+.4f, %s %+.4f vs %+.4f; "
               "plant margins %+.2f, %+.2f, %+.2f and %+.2f nats, so all four arms are powered. Bigrams: %d of %d occur, the absent one is %s, and %d "
               "doublets occupy %d of the 29 pairs against %.2f empty pairs expected under independence - so the absent pair is the prediction, not a "
               "discovery."
               % (names[0], cb[names[0]]["best"], cb[names[0]]["null_max"], names[1], cb[names[1]]["best"], cb[names[1]]["null_max"],
                  names[2], cb[names[2]]["best"], cb[names[2]]["null_max"], names[3], cb[names[3]]["best"], cb[names[3]]["null_max"],
                  cb[names[0]]["plant_margin"], cb[names[1]]["plant_margin"], cb[names[2]]["plant_margin"], cb[names[3]]["plant_margin"],
                  b["observed_pairs"], b["possible_pairs"], b["missing_names"][0], b["doublets_total"], b["doublet_pairs_observed"],
                  b["doublet_pairs_empty_expected_under_independence"]),
        verdict="pass",
        artifacts=ART,
        lane="886")

    once(map_ledger.record_claim, "K-STAT-89",
         "The corpus's 841st bigram is absent and it is the B doublet - but one absent pair of 29 is what independence predicts (1.42), so the fact "
         "carries no information and its cause is the plaintext's own double letters, not the filter",
         detail="A census of all 29x29 pairs over the pinned block finds **840 of 841** present and exactly one absent: **ᛒᛒ**. That is a true statement "
                "about the corpus and it was not in the ledger, so it is recorded. What it is not: evidence about the filter. Two numbers settle that. "
                "The **86** doublets sit on **28** of the 29 diagonal pairs, and if 86 draws were spread over 29 pairs at random the expected number of "
                "empty pairs is **%.2f** - observing one is the prediction itself. And the filter's law is a *deficit* of doublets, not a choice among "
                "them; which pair is missing is a statement about the plaintext's double letters, and English has almost no BB. The paste's framing - "
                "'the filter law predicts exactly this' - inverts the two."
                % b["doublet_pairs_empty_expected_under_independence"],
         epistemic="established",
         evidence=ART,
         experiment=EXP, section=STAT, lane="886")

    once(map_ledger.record_claim, "K-STAT-90",
         "The seed family is negative under all four combines, including the two this ledger had never run: Beaufort k-c and variant c+k, with powered "
         "plants of +0.63 and +0.67 nats",
         detail="`K-STAT-86` screened `c - k` and `c XOR k`. The paste's instrument adds the two rearrangements - **Beaufort** (`p = k - c`) and "
                "**variant** (`p = c + k`) - and they are now measured over the same 550 keys (110 seeds, five generators), each with a plant built from "
                "that combine's own ciphertext and a null of 550 random keys. Corpus against null maximum: ADD %+.4f vs %+.4f, BEAUFORT %+.4f vs %+.4f, "
                "VARIANT %+.4f vs %+.4f, XOR %+.4f vs %+.4f. Plant margins **+%.2f, +%.2f, +%.2f, +%.2f**. So two more cells of the combine-by-keystream "
                "table are filled with powered negatives rather than left as 'not tried', and the whole seed route now stands on four rules instead of "
                "two."
                % (cb[names[0]]["best"], cb[names[0]]["null_max"], cb[names[1]]["best"], cb[names[1]]["null_max"],
                   cb[names[2]]["best"], cb[names[2]]["null_max"], cb[names[3]]["best"], cb[names[3]]["null_max"],
                   cb[names[0]]["plant_margin"], cb[names[1]]["plant_margin"], cb[names[2]]["plant_margin"], cb[names[3]]["plant_margin"]),
         epistemic="bounded",
         evidence=ART,
         experiment=EXP, section=INST, lane="886")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A10-01", "the missing bigram of the 841 is a new fact about the filter",
         "**a new fact, and not about the filter**", "K-STAT-89: 840 of 841 pairs occur and the absent one is ᛒᛒ, but 86 doublets on 28 of 29 pairs give "
         "1.42 empty pairs expected under independence; the filter predicts a deficit, not which pair", "recorded as a corpus fact with its information "
         "content stated as nil; no lane follows from it", "closed"),
        ("A10-02", "the combine rules Beaufort (k-c) and variant (c+k) have never been run over the seed family",
         "**true, and now measured**", "K-STAT-90: 550 keys each, plants +0.63 and +0.67 nats, corpus level with its null in both arms",
         "the combine-by-keystream table gains two powered cells; whatever is left of the seed route now stands on four rules", "closed"),
        ("A10-03", "the coverage hole at periods 277..4000 is newly found and newly closed",
         "**already in this register as A5-10, and closed**", "A5-10 records the same hole: page-local scans reach only 276, and the zone 277..4000 was "
         "untested; K-STAT-77 then swept the concatenated stream at lags 2..6000", "no action; the paste is two passes behind on this row", "closed"),
        ("A10-04", "the filter's continuity across word, line and page boundaries (word-initial 0.784 %) is a new powered negative",
         "**already in this register as A5-12**", "A5-12 states it with the same figure, against the 3.45 per cent a boundary reset would give",
         "no action", "closed"),
        ("A10-05", "gematria sums as short seeds for a uniform generator are probably not covered yet",
         "**wrong, by two passes**", "K-STAT-86 (lane_881): 664 keys from 166 numbers, four generators, both prime tables, both parsings, under two "
         "combines; the paste's own script would also have overwritten lane_854, which is taken",
         "recorded because a stale coverage claim invites a duplicate sweep; the reference audit's rule about secondary numbers applies to instruments "
         "too", "closed"),
        ("A10-06", "an instrument delivered inside a paste can be trusted to be new",
         "**no - check it against the tree first**", "this one carries a filename this tree already uses, four claims that are existing rows, and one "
         "claim three passes stale; its genuinely new part is the pair of combine rules, which is why it was worth running",
         "the rule this makes mechanical: a pasted instrument is read for what it adds, not for what it asserts", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A10", "audit_date": "2026-12-17",
                     "source": "thirteenth pass, the pasted semantic battery run and its claims adjudicated",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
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
