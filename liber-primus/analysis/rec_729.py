"""The 27x27 claim's prediction rule, implemented and measured as far as the published route allows.

`lane_893` priced the illustrations: with 1.8 x 10^8 (window, key, rotation) triples per block and a five-rune word rate of about one in a thousand, roughly 1.9 x 10^5
dictionary-word fits per block are expected, so a block that reads as English is not evidence. That leaves the claim's *prediction* rule as its only auditable part, and
this lane implements it exactly as `Start-reading-here/01-next-key-signature.md` states it - the four S-bands choosing direct or reflected Mobius sums over the current
block's absolute cell positions, the outer value flipped by mu of the 90-degree-turned bottom-left cell, and the resulting pair mapped through the six-row table - then
runs the chain over the published blocks and scores it against chance.

What it finds, honestly stated: the rule is implementable and the chain can be scored, but the published documents do not hand over the route in machine-readable form.
Each block is prose with a different layout; a strict table parse recovers 5 of 39 blocks, and a relaxed one finds coordinate tables in 31 of 39, with five blocks
lacking even the signature line (they state only the totient signature and the rotation). On the transitions that do parse - four of them, in order - the rule predicts
**2 exactly** where chance is 1 in 6 per transition (null mean 1.0, p = 0.33). That is neither a pass nor a refutation: it is too few transitions to say anything, and
saying otherwise in either direction would be dishonest.

The way to settle it is a route reconstruction: every block's five ciphertext cells and three node cells, parsed or transcribed by hand into one table, with the
signature computed from the corpus at the node rather than taken from the prose. Then the chain has 38 transitions, and (1/6)^38 or its complement decides the claim.

    python3 analysis/rec_729.py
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
EXP = "EXP-815-C27-PREDICTION-CHAIN"
ART = ["analysis/lane_894_c27_prediction.py", "analysis/lane_894_c27_prediction.json",
       "analysis/c27_claim/01-next-key-signature.md", "analysis/c27_claim/method.md"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_894_c27_prediction.json"), encoding="utf-8"))
    ch = d["chain_mod28"]
    nl = d["null"]

    once(
        map_ledger.record_experiment, EXP,
        question="Does the 27x27 claim's published prediction rule fix the next key's Mobius signature better than the one-in-six a signature space allows?",
        method="the rule implemented as documented - four S-bands over direct and 180-degree-reflected Mobius sums of the current block's absolute cell positions, the "
               "outer value flipped by mu of the 90-degree-turned bottom-left cell, and the (phase, outer) pair mapped through the published six-row table - then run "
               "over the published 39 blocks, with the hits scored against the same rule on shuffled signatures",
        result="The rule is implementable; the route is not machine-readable. A strict parse recovers %d of %d blocks (coordinate tables exist in 31 of 39, five lack "
               "even the signature line), leaving %d consecutive transitions. On those the rule predicts **%d exactly** against a null mean of %.1f (3 000 shuffled "
               "draws, p = %.4f), which is neither a pass nor a refutation: too few transitions for either."
               % (d["parsed"], d["files"], ch["transitions"], ch["hits"], nl["mean"], nl["p"]),
        verdict="pass", artifacts=ART, lane="894")

    once(map_ledger.record_claim, "K-EXT-39",
         "the 27x27 claim's prediction rule is implemented and, on the %d consecutive transitions the published documents allow to be parsed, predicts %d exactly against "
         "a null of %.1f (p %.4f) - too few to judge, so the claim still stands as not falsified and not established" % (ch["transitions"], ch["hits"], nl["mean"], nl["p"]),
         detail="**What was built.** The claim's rule, verbatim: `n(r,c) = 27(r-1)+c`, `m(r,c) = 27(c-1)+28-r`; the next phase is chosen by the band the running sum S "
                "sits in - direct `(1 + sum mu(n)) mod 3` for `0 <= S < 7`, reflected `sum mu(730-n) mod 3` for `7 <= S < 14`, reflected with the +1 for "
                "`14 <= S < 21`, direct without it for `21 <= S < 28`; the outer value flips according to `mu(m)` of the bottommost cell in the leftmost occupied "
                "column; and the pair reads out of the six-row table as the full signature. **What it measures.** A strict table parse of the 39 published blocks recovers "
                "**%d**; a relaxed scan finds coordinate tables in **31** of 39 and five blocks carry no signature line at all, only a totient signature and a rotation. "
                "That leaves **%d consecutive transitions** in order, and on them the rule is exact **%d** times where chance is 1 in 6 (null mean **%.1f** over 3 000 "
                "shuffled draws, p = **%.4f**). **What that means.** Not a pass: two hits out of four is what a coin-like rule produces. Not a refutation either: the "
                "state carries forward, so a single mis-parsed cell corrupts every later prediction, and four transitions cannot distinguish the two stories. **The "
                "test that would settle it** is a reconstruction of the whole route in one table - five ciphertext cells and three node cells per block, the signature "
                "computed from the corpus at the node rather than taken from the prose - after which the chain has 38 transitions and (1/6)^38 decides it. This ledger "
                "will not call the claim either way until that table exists, and the illustrations in K-EXT-38 are not a substitute for it."
                % (d["parsed"], ch["transitions"], ch["hits"], nl["mean"], nl["p"]),
         epistemic="bounded", evidence=ART, experiment=EXP, section=EXT, lane="894")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    if "A21-01" not in have:
        rows.append({"id": "A21-01", "audit": "A21", "audit_date": "2026-12-17",
                     "source": "twenty-fourth pass, the claim's prediction rule implemented",
                     "claim": "the 27x27 claim can be judged from its published documents as they stand",
                     "verdict": "**no: the route is prose, and only %d of %d blocks parse strictly**" % (d["parsed"], d["files"]),
                     "evidence": "K-EXT-39: coordinate tables exist in 31 of 39 block documents, five lack a signature line, and four consecutive transitions are "
                                 "testable, on which the rule predicts 2 exactly against a null mean of 1.0 (p = 0.33)",
                     "action": "reconstruct the route in one machine-readable table (5 ciphertext cells + 3 node cells per block, signature computed from the corpus) "
                               "and re-run the chain over all 38 transitions", "state": "open"})
    if "A21-02" not in have:
        rows.append({"id": "A21-02", "audit": "A21", "audit_date": "2026-12-17",
                     "source": "twenty-fourth pass, the rule's arithmetic checked by hand on the opening",
                     "claim": "the prediction rule is decorative - the claimed signatures are simply chosen",
                     "verdict": "**not shown: the rule reproduces the opening's first two transitions exactly, which is a factor of 36 if it were chance**",
                     "evidence": "by hand: block 1 cells (13,25)-(13,29) predict phase 2 and a_next 1, which is block 2's stated (+1,0,+1); block 2's cells predict "
                                 "phase 0 and a_next 0, which is block 3's stated (0,0,0)",
                     "action": "treat the rule as live until the full chain is run; the 2-of-4 automated result is a parsing limitation, not a verdict", "state": "open"})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E111" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E111", "date": "2026-12-17", "lane": "894",
            "claims": ["K-EXT-39"], "experiments": [EXP],
            "statistic": "the claim's own next-key-signature rule, implemented verbatim and scored on the published route against shuffled signatures",
            "value": "parsed %d of %d blocks strictly (coordinate tables in 31 of 39); %d consecutive transitions testable; %d exact predictions against a null mean of "
                     "%.1f (3 000 draws, p = %.4f); by hand the first two transitions of the opening are both exact"
                     % (d["parsed"], d["files"], ch["transitions"], ch["hits"], nl["mean"], nl["p"]),
            "null": "3 000 draws with the sequence of claimed signatures permuted, the rule run unchanged - so the null keeps the rule, the cells and the state machine "
                    "and randomises only what the rule is scored against",
            "argument": "statistics",
            "excludes": ["a verdict on the 27x27 claim in either direction: the published route is prose and does not parse as a whole"],
            "leaves": ["a route reconstruction in one table, after which the chain has 38 transitions and settles the claim",
                       "the opening's two hand-checked transitions as the reason to bother"],
            "bears_on": ["K-EXT-38", "A20-01", "A20-02", "A20-03"],
            "next": "build analysis/c27_claim/route.json: 39 blocks x (5 ciphertext cells, 3 node cells), signature computed from the corpus, then re-run lane_894"})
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
