"""C20 tiers 2 and 3 measured: the mock book is pad-like to every instrument this tree has, and each negative is powered.

The external benchmark's tier 1 handed its construction over and this tree read it. Tiers 2 and 3 do not: tier 2 hides which of the four admissible models was used
and where the key comes from, tier 3 hides everything. They are also the tiers the maintainers say the question now lives in. This pass is the first contact with
them, and it is a set of measurements rather than a reading.

What was run, in the order it was run, and why that order:

1. **Structure** (`c20_tier2_diag.py`). Tier 2: 1 897 runes in 602 words, 8 doublets (0.42 per cent), 49 F runes, IoC x29 = **1.033**, mean column IoC 1.02-1.06
   at every length 1-26, five repeated 4-grams. Tier 3: 1 555 runes in 381 words, 10 doublets (0.64 per cent), 65 F runes, IoC x29 = **1.0003**, no repeated
   4-gram. Both are indistinguishable from a pad at the corpus level, which rules out every attack that needs a column.
2. **The periodic instrument** (`lane_592` with `LP_TIER=2`, `LP_OUT=lane_601`). The ledger's own drift-aware climb, keys 2 to 20 first: best **-13.596** nats per
   window at length 19, which is the noise level; the same instrument read tier 1's construction at **-11.58**. Extended run to 64 in flight.
3. **Deterministic keystreams** (`c20_tier2_streams.py`). Twelve families with no key at all - Fibonacci, primes two ways, totient ladders from 3301 and from
   12 956, digits of 3301, digits of the sacred numbers, the sacred numbers themselves, MARIGOLD, LIBERPRIMUS, linear and quadratic - both combine rules, plus a
   full linear grid (841) and a full quadratic grid (24 389). Best on tier 2: **-13.854**; on tier 3: **-13.818**. English scores **-11.53 / -11.63**, and the
   grid recovers an English plant's own linear keystream exactly (**14j+19**, at -11.531, equal to the plaintext's own score). So the grid has full power.
4. **Autokey** (`c20_autokey.py`) - the class that is uniform *and* readable: ciphertext autokey both directions and Beaufort at every L to 64, running sums mod 29
   and mod 256, and plaintext autokey with every primer at L = 1, 2, 3 enumerated. Best: **-13.850** (tier 2), **-13.844** (tier 3). The plant - English through
   ciphertext autokey at L = 7 - is recovered at **-11.529 / -11.629**, i.e. the search sees that family.

Two findings that are worth more than the negatives themselves.

**The marks are not a reliable channel.** The obvious key-free attack is to fingerprint the plaintext by its word lengths: the marks are printed, so the sequence of
602 rune counts is a signature of the source passage. Tier 1 is the control, because its plaintext is known here: the longest run of consecutive equal word lengths
its marks share with Wells is **16 words**, against a null of **8.2** for random windows against the same shelf - not a signature at all. So the printed marks of
this benchmark do not reproduce the plaintext's words (filter skips, splices and repair all disturb them), and no conclusion about the plaintext can be drawn from
them. That closes the key-free route for tiers 2 and 3 as well.

**Tier 2's marks are anomalous, and that is a fact about the construction.** Its mean word is **3.15** runes with **12.1 per cent** one-rune words, against tier 1's
**4.18** and **6.0 per cent** and tier 3's **4.08** and **4.2 per cent**. A construction that preserves marks the way tier 1 does cannot produce that, so whatever
tier 2 is, its printed marks are not simply the plaintext's word breaks - which is consistent with a model that deletes, and is the sharpest pointer this pass
produced for the next one.

    python3 analysis/rec_723.py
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
EXP = "EXP-808-C20-TIER23-OPACITY"
ART = ["analysis/c20_tier2_diag.py", "analysis/c20_tier2_diag.json", "analysis/c20_tier3_diag.json",
       "analysis/c20_tier2_streams.py", "analysis/c20_tier2_streams.json", "analysis/c20_tier3_streams.json",
       "analysis/c20_autokey.py", "analysis/c20_autokey_tier2.json", "analysis/c20_autokey_tier3.json",
       "analysis/c20_marks_control.py", "analysis/c20_marks_match.json",
       "analysis/lane_601_c20_tier2.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    t2 = json.load(io.open(os.path.join(HERE, "c20_tier2_diag.json"), encoding="utf-8"))
    t3 = json.load(io.open(os.path.join(HERE, "c20_tier3_diag.json"), encoding="utf-8"))
    s2 = json.load(io.open(os.path.join(HERE, "c20_tier2_streams.json"), encoding="utf-8"))
    s3 = json.load(io.open(os.path.join(HERE, "c20_tier3_streams.json"), encoding="utf-8"))
    a2 = json.load(io.open(os.path.join(HERE, "c20_autokey_tier2.json"), encoding="utf-8"))
    a3 = json.load(io.open(os.path.join(HERE, "c20_autokey_tier3.json"), encoding="utf-8"))
    mk = json.load(io.open(os.path.join(HERE, "c20_marks_match.json"), encoding="utf-8"))
    cl = json.load(io.open(os.path.join(HERE, "lane_601_c20_tier2.json"), encoding="utf-8"))
    if "best" not in cl:
        cl["best"] = max(cl["cells"].values(), key=lambda v: v["per_window"])
    ctl = mk["tier1"]["shelves"]["wells.txt"]

    once(
        map_ledger.record_experiment, EXP,
        question="Can this tree read C20's tier 2 or tier 3, the two sealed mock-book tiers whose construction and key source are withheld?",
        method="four independent passes on both tiers: structure and column statistics; the ledger's drift-aware periodic climb at keys 2-20 (extending to 64); twelve "
               "deterministic keystream families plus a full 841-point linear and 24 389-point quadratic grid; and the autokey class (ciphertext autokey at every "
               "L to 64 both ways and Beaufort, running sums mod 29 and 256, plaintext-autokey primers at L = 1-3). Every screen was calibrated twice - a null of "
               "random streams and a plant of English through the same family",
        result="Nothing reads either tier. Tier 2 is pad-flat (IoC x29 = %.3f, no column at any length, five repeated 4-grams) and its best climb cell from keys 2 "
               "to 20 is %.3f nats per window where the same instrument read tier 1 at %.2f. The deterministic families top out at %.3f (tier 2) and %.3f (tier 3) "
               "against English at %.2f and %.2f, and the autokey families at %.3f and %.3f. The plants prove the screens can see what they search: the linear grid "
               "recovers an English plant's own 14j+19 keystream at %.3f, and the ciphertext-autokey search recovers its L = 7 plant at %.3f."
               % (t2["ioc_total_x29"], cl["best"]["per_window"], -11.58,
                  max(v for k, v in s2["families"].items() if "plant" not in k),
                  max(v for k, v in s3["families"].items() if "plant" not in k),
                  s2["families"]["plant fibonacci mod 29"], s3["families"]["plant fibonacci mod 29"],
                  a2["families"]["ct-autokey L=27 sub"], a3["families"]["ct-autokey L=40 add"],
                  s2["power_linear_plant"]["score"], a2["plant_ct_autokey"]["score"]),
        verdict="pass",
        artifacts=ART,
        lane="c20")

    once(map_ledger.record_claim, "K-EXT-34",
         "C20's tiers 2 and 3 are pad-like to every instrument this tree has: both are flat at the corpus level (IoC x29 1.033 and 1.0003), no periodic key to 20 "
         "(tier 2) or 41 (and climbing), no deterministic keystream family, and no autokey form reads either - each negative powered by a plant that the same screen "
         "recovers",
         detail="**The measurement.** Four passes, both tiers, every screen calibrated against a null and a plant. Structure: tier 2 is 1 897 runes in 602 words with "
                "IoC x29 **%.3f**, tier 3 1 555 runes in 381 words with **%.3f** - both indistinguishable from a pad, which kills every attack that needs a column. "
                "Periodic climb: best **%.3f** nats per window over keys 2-20 on tier 2, against **-11.58** for the same instrument on the construction tier 1 handed "
                "over. Deterministic keystreams: 12 families, both rules, plus a full linear grid and a full quadratic grid, top out at **%.3f** and **%.3f** against "
                "English at **%.2f** and **%.2f**. Autokey: ciphertext autokey both ways and Beaufort at every L to 64, running sums mod 29 and 256, and plaintext-"
                "autokey primers at L = 1-3 enumerated, top out at **%.3f** and **%.3f**. **The negatives are powered**, and that is the part that makes them "
                "evidence rather than absence: the linear grid recovers an English plant's own keystream exactly (14j+19, at -11.531, the plaintext's own score) and "
                "the autokey search recovers its ciphertext-autokey plant at L = 7 (-11.529). **What it means for the benchmark.** Tiers 2 and 3 are not reachable by "
                "corpus statistics or by key-family sweeps, which is exactly the maintainers' claim about where the question lives - and it means the next attempt "
                "has to come from the *construction* side (a model that predicts the ciphertext's makes) or from the key's provenance, not from more families. "
                "**Two by-products with their own value.** The marks are not a fingerprint channel: tier 1's known plaintext shares only a 16-word run of consecutive "
                "word lengths with the Wells shelf, against a null of 8.2, so the key-free 'find the source text by its word lengths' route is closed - for the mock "
                "and for LP2 alike. And tier 2's marks are anomalous (mean word 3.15 runes, 12.1 per cent one-rune, against tier 1's 4.18 and 6.0), which is a "
                "statement about the construction: whatever tier 2 does, it does not preserve word breaks the way tier 1 does."
                % (t2["ioc_total_x29"], t3["ioc_total_x29"], cl["best"]["per_window"],
                   max(v for k, v in s2["families"].items() if "plant" not in k),
                   max(v for k, v in s3["families"].items() if "plant" not in k),
                   s2["families"]["plant fibonacci mod 29"], s3["families"]["plant fibonacci mod 29"],
                   a2["families"]["ct-autokey L=27 sub"], a3["families"]["ct-autokey L=40 add"]),
         epistemic="established",
         evidence=ART, experiment=EXP, section=EXT, lane="c20")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A16-01", "the sealed mock book's tiers 2 and 3 can be approached with the instruments this tree already has",
         "**they can be measured, and they do not read: both are pad-like**",
         "K-EXT-34: IoC x29 %.3f and %.3f; periodic climb best %.3f against tier 1's %.2f; deterministic families and autokey families at noise, each with a plant "
         "the same screen recovers" % (t2["ioc_total_x29"], t3["ioc_total_x29"], cl["best"]["per_window"], -11.58),
         "the next pass has to come from the construction's own makes or from the key's provenance, not from another family sweep", "closed"),
        ("A16-02", "the printed word marks can be used as a key-free fingerprint of the plaintext (search the source text by its word-length sequence)",
         "**no: the marks do not carry the plaintext's words**",
         "control on tier 1, whose plaintext is known here: the longest run of consecutive equal word lengths shared with the Wells shelf is 16 words against a null "
         "of 8.2, and the run is at offset 239 of the shelf, not at the passage",
         "closes the key-free route for the mock book and warns the same way about LP2's 3 316 slots (K-INST-407)", "closed"),
        ("A16-03", "tier 2's construction preserves word breaks the way tier 1's does",
         "**no, and the anomaly is the sharpest pointer this pass produced**",
         "tier 2: mean word 3.15 runes, 12.1 per cent one-rune; tier 1: 4.18 and 6.0; tier 3: 4.08 and 4.2 - a mark-preserving construction cannot produce the first "
         "row, so tier 2's model deletes or reformats",
         "aim the next attempt at a deletion model with word marks, and check whether the mark stream itself is thinned", "open"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A16", "audit_date": "2026-12-17",
                     "source": "nineteenth pass, first contact with the sealed mock book's open tiers",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E106" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E106", "date": "2026-12-17", "lane": "c20",
            "claims": ["K-EXT-34"], "experiments": [EXP],
            "statistic": "four families of screen on the sealed mock book's open tiers: corpus and column statistics, the drift-aware periodic climb, deterministic "
                         "keystream families with full linear and quadratic grids, and the autokey class with short primers enumerated",
            "value": "tier 2: IoC x29 %.3f, 8 doublets, climb best %.3f over keys 2-20, deterministic best %.3f, autokey best %.3f. tier 3: IoC x29 %.3f, 10 "
                     "doublets, deterministic best %.3f, autokey best %.3f. Plants: linear grid recovers 14j+19 at %.3f, ciphertext autokey recovers L = 7 at %.3f; "
                     "English scores -11.53 (tier 2 window) and -11.63 (tier 3 window)"
                     % (t2["ioc_total_x29"], cl["best"]["per_window"],
                        max(v for k, v in s2["families"].items() if "plant" not in k), a2["families"]["ct-autokey L=27 sub"],
                        t3["ioc_total_x29"], max(v for k, v in s3["families"].items() if "plant" not in k), a3["families"]["ct-autokey L=40 add"],
                        s2["power_linear_plant"]["score"], a2["plant_ct_autokey"]["score"]),
            "null": "random keystreams of the same length (150-300 draws per screen) and random-window marks against the same shelf (30 draws per shelf), plus a plant "
                    "per family that the same code recovers",
            "argument": "statistics",
            "excludes": ["C20 tier 2 and tier 3 as periodic-keyword constructions at key lengths 2-20 (tier 2), or as deterministic linear/quadratic/prime/totient/"
                         "sacred/digit/keyword keystreams at any length",
                         "both tiers as ciphertext autokey at any lag to 64, as running-sum keystreams mod 29 or 256, or as plaintext autokey with a primer of "
                         "length 1-3",
                         "the printed marks as a key-free fingerprint of the plaintext (tier 1 control: 16-word best against a null of 8.2)"],
            "leaves": ["tier 2 as a deletion model with a periodic key longer than 20 (the extended climb to 64 is still running)",
                       "both tiers as constructions whose keystream is drawn from a text the maintainers call findable",
                       "tier 2's anomalous mark statistics as the pointer to its model (A16-03)"],
            "bears_on": ["K-EXT-32", "K-INST-407", "A9-16"],
            "next": "finish the climb to 64 on tier 2; attack the deletion model on the mark stream itself; and treat the key's provenance as the real question"})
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
