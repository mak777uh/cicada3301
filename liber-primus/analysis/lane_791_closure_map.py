"""Lane 791 — the closure map: what the exclusions imply, what they do not, and which classes remain.

Every negative in this project was earned one class at a time, and the classes were never read as a structure. Read together they say more than
they do alone, in three ways this file makes explicit.

 1. **Not all exclusions are the same kind of statement.** A theorem excludes a class inside a formalized model; a full-coverage sweep excludes it
    on this data at a calibrated bar; a statistic excludes it without any sweep; and a negative from an instrument that could not have seen the
    target is not an exclusion at all. Mixing the four is how a map acquires false confidence, so each row carries its type.

 2. **Some exclusions were reopened by later work.** K-EX-18 excluded every plaintext-independent keystream by the doublet rate and is filed as
    *bounded*, not established; K-OPEN-18 records why - under a re-draw the statistic belongs to the filter, not the stream. Any family excluded
    with a straight scan on that basis is therefore a candidate for re-examination, not a closed door.

 3. **The exclusions imply new ones.** A monoalphabetic substitution is an injective relabelling of runes, and `adjCount_map_of_injective` (added
    this cycle, kernel-checked) says the number of adjacent equal pairs is invariant under it: the corpus's 86 doublets cannot come from
    English's ~445 that way, at any key. That excludes a whole family by proof, with no sweep, and it is derived from what was already known
    rather than from a new measurement.

The file is a renderer with a curated table: every row cites ledger ids and Lean theorem names, and the script refuses to run if a citation does
not resolve. The numbers it prints (claim counts, the reopened block) are computed from the ledger, not typed in.

    python3 analysis/lane_791_closure_map.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
LEAN = os.path.join(ROOT, "lean", "lp2", "LP2")
DOC = os.path.join(ROOT, "docs", "CLOSURE-MAP.md")
OUT = os.path.join(HERE, "lane_791_closure_map.json")

# Argument types, strongest first. The distinction is the point of the map.
TYPES = {
    "T": "theorem — excluded inside a formalized model, kernel-checked",
    "C": "coverage — a space swept end to end, judged at a calibrated bar",
    "S": "separation — a measured statistic excludes the class without a sweep",
    "U": "unreadable — the negative rests on an instrument that could not have seen the target",
}

# The theorem names each row rests on, checked against the Lean sources. Explicit rather than inferred from the prose: a
# checker that guesses which words are theorem names fails on prose and trains the author to write around it.
THEOREMS = {
    "Monoalphabetic substitution, any key": ["adjCount_map_of_injective"],
    "Strict anti-repeat filter as the encoder": ["go_noAdj", "not_in_range"],
    "Strict keyskip, no deletion": ["strict_keyskip_cannot_print_corpus"],
    "Periodic key": ["cycleSymbol_period", "checkPeriodic_sound"],
    "V-DELETE — deletion of plaintext runes under a feedback filter": ["delete_middle_creates", "deletion_delta"],
    "V-SILENT — runes hidden by a value threshold": ["silentPrint_accounts", "silent_one_hidden_joins"],
    "V-TWOLAYER — two applied constructions": ["not_in_range"],
}

# class, type, coverage/scope, citations, what it rests on, what it implies
EXCLUDED = [
    ("Monoalphabetic substitution, any key", "T", "the whole family, no sweep",
     ["K-STAT-20"], "theorem adjCount_map_of_injective: an injective relabelling preserves the adjacent-equal count exactly",
     "New this cycle. English carries ~445 doublets in this corpus's length; LP2 carries 86. No alphabet permutation can move one number to the other."),
    ("Strict anti-repeat filter as the encoder", "T", "the whole family",
     ["K-INST-331"], "theorem not_in_range / go_noAdj (Filter.lean): a filter that never repeats cannot print a corpus that contains a doublet",
     "LP2 has 86 doublets, so the encoder's filter cannot be strict - it must reject with probability below one. The measured strength is supp = 0.80-0.83."),
    ("Strict keyskip, no deletion", "T", "the whole family",
     [], "theorem strict_keyskip_cannot_print_corpus (Corpus.lean)",
     "A strict skip-on-repeat decoder cannot produce the printed corpus, so the answer is not in that construction; the deletion and silent classes carry it."),
    ("Periodic key", "T", "the family, plus a decided negative on the real corpus",
     ["K-COR-69"], "theorem cycleSymbol_period / checkPeriodic (Periodic.lean), plus the C20 tier-1 cycle read as a decided negative",
     "A periodic key also fails the difference spectrum: the one lag that appeared (11) was retired family-wise."),
    ("Public pad — the Marsaglia CD-ROM", "C", "100.0000% of the pad space, 17 639 963 712 offsets",
     ["K-INST-351"], "all 756 units, best score_norm -6.738686 against a binding bar of -5.3844",
     "The outer member of the OTP-class dilemma: a published random stream as the key is excluded at full coverage, not at the 8.73% an older summary recorded."),
    ("32-bit MT seed under the pair relation (keyskip2)", "C", "the full 2^32 seed space",
     ["K-GEN-07"], "S1 completed; three claim-bar crossers, every one adjudicated NOISE-CROSSER",
     "With the same relation's exact-relation lane still running, this is the derived-key branch's most complete coverage."),
    ("Additive keystream spread over all 29 differences", "S", "the whole additive family, by statistic",
     ["K-INST-335"], "the doublet rate of any additive stream is 1/29 whatever the plaintext; measured 0.03441 against the corpus's 16.3 sigma below it",
     "This is the sharpest single result in the map: it says the deficit cannot be produced on the key side alone, so the construction needs output feedback."),
    ("Key-side deletion", "S", "the whole family", ["K-INST-335"],
     "follows from the additive floor - deleting on the key side cannot move the plaintext-side adjacency rate",
     "Rules out the cheapest way to explain the deficit without feedback."),
    ("Page-restarting keys", "S", "the whole family", ["K-STAT-19"],
     "no two pages share a keystream", "A class that resets per page is out before any sweep."),
    ("Number-theoretic streams (n, n^2, index*prime, phi, primes, pi(n), sigma(n), tau(n), gaps, n!)", "S+C",
     "12 of 16 by statistic, 4 by partial sweep", ["K-EX-13", "K-EX-14"],
     "twelve cannot produce a flat ciphertext at all (IoC x 29 up to 28.9); the four that survive the prefilter were swept with and without the interrupter mechanism",
     "Partial coverage: the interrupter sweep is the weaker half."),
    ("RNG and hash families as direct keystreams (PHP mt_rand, glibc, drand48, SHA-256 counter, py27, tex)", "S?",
     "partial sweeps, and now a reopened question", ["K-EX-07", "K-GEN-04", "K-COR-60", "K-EX-18", "K-OPEN-18"],
     "each was excluded at or below the wrong-key score level, and K-EX-18's general argument is bounded because a re-draw makes the statistic the filter's",
     "This row is why the map has an 'open' column: the exclusions are real for the seeds swept and not admissible as a general closure."),
]

# surviving classes, ordered by prior, with the invariant set each must satisfy and what would settle it
INVARIANTS = [
    "marginals uniform: IoC x 29 = 1.000, entropy maximal",
    "doublet rate 0.66% where English in this alphabet carries ~3.4% and the ciphertext's own uniform baseline is 3.45%",
    "no period in the difference spectrum over the measured range",
    "no page restarts the key",
    "the additive floor forbids explaining the deficit on the key side, so the construction needs output feedback",
    "no repeated substring longer than 6 runes, and no 8-gram repeat",
]

SURVIVORS = [
    ("V-DELETE — deletion of plaintext runes under a feedback filter", "highest",
     "it is the only family whose mechanism can create the deficit: delete_middle_creates says equal neighbours survive a deletion as a doublet, and "
     "deletion_delta gives the exact change in count, so the observed 86 is reachable without touching the key side",
     "a full-coverage sweep under a decoder whose recovery on plants is measured first; plants already recover at rank 1 of 4 096",
     "P1-DECODER — the blocker is decoder power, not the hypothesis"),
    ("V-SILENT — runes hidden by a value threshold on the printed symbol", "excluded",
     "the enumeration the map asked for was shorter than a sweep, because the rule is deterministic: a symbol at or above "
     "the threshold is never printed, so the printed stream can use only the values below it. The corpus uses all 29 "
     "values, each at least 399 times, so theta = 28 would require 3.55 per cent of the corpus to be misread and every "
     "lower threshold more (E53, K-STAT-50); theta = 29 hides nothing and cannot produce a deficit",
     "run the histogram against the threshold family — done in `analysis/lane_833_threshold_ceiling.py`",
     "excluded as stated. What survives is a threshold on a value that is not the printed symbol's own, which has a free "
     "parameter per position and is therefore a container rather than a hypothesis"),
    ("V-TWOLAYER — two applied constructions", "medium",
     "it can satisfy every invariant by construction, which is exactly why it is hard to exclude; it is the residual class rather than a prediction",
     "one specific pair, pre-registered, with plants; without that it is not a hypothesis but a container",
     "needs its own plants before it can be swept"),
    ("Plaintext-dependent feedback (autokey-class)", "medium",
     "feedback satisfies the additive floor, and plaintext dependence is not excluded by anything in the map",
     "the keyskip sweeps already touch this family at partial coverage; what is missing is a decoder that models the dependence explicitly",
     "partially covered"),
    ("External one-time pad, not from this CD-ROM", "cannot be excluded",
     "an information-theoretically closed construction is indistinguishable from a derived key by any test on the ciphertext",
     "nothing — this is the branch that no measurement can close, which is why the project's verdict is a class and not a cipher",
     "unfalsifiable by construction"),
]


def ledger():
    rows = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    return rows, {r["id"]: r for r in rows}


def lean_theorems():
    names = set()
    for fn in os.listdir(LEAN):
        if not fn.endswith(".lean"):
            continue
        text = open(os.path.join(LEAN, fn), encoding="utf-8", errors="ignore").read()
        names.update(re.findall(r"^\s*theorem\s+(\w+)", text, re.M))
    return names


def main():
    rows, idx = ledger()
    claims = [r for r in rows if r.get("kind") == "claim"]
    theorems = lean_theorems()

    problems = []
    for row in EXCLUDED:
        cls, typ, scope, cites, arg, implies = row
        for c in cites:
            if c not in idx:
                problems.append("%s cites %s, which is not in the ledger" % (cls, c))
        for t in THEOREMS.get(cls, []):
            if t not in theorems:
                problems.append("%s cites theorem %s, which is not in lean/lp2/LP2" % (cls, t))
    for cls, _prior, _why, _settle, _status in SURVIVORS:
        for t in THEOREMS.get(cls, []):
            if t not in theorems:
                problems.append("survivor %s cites theorem %s, which is not in lean/lp2/LP2" % (cls, t))
    if problems:
        for p in problems:
            print("CLOSURE MAP: %s" % p)
        print("REFUSING: the map cites something that does not resolve.")
        return 2

    # the reopened block, counted rather than asserted
    ks = re.compile(r"keystream|stream", re.I)
    repair = re.compile(r"two-draw|two draw|repair|re-draw|redraw", re.I)
    reopened = [r["id"] for r in claims
                if ks.search(r.get("text") or "") and not repair.search(r.get("text") or "")
                and r.get("epistemic") in ("established", "bounded")]

    counts = {}
    for c in claims:
        counts[c.get("epistemic")] = counts.get(c.get("epistemic"), 0) + 1

    doc = ["# Closure map — what the exclusions imply", "",
           "Generated by `analysis/lane_791_closure_map.py` from `analysis/map-ledger.jsonl` and the Lean sources. Do not edit by hand.", "",
           "The map exists because the negatives were earned one class at a time and never read as a structure. Three things only appear when they "
           "are read together: that the exclusions are of four different strengths, that one of them was reopened by later work, and that some "
           "classes are excluded *by implication* without ever being swept.", "",
           "## The four kinds of negative", ""]
    for k, v in TYPES.items():
        doc.append("- **%s** — %s" % (k, v))
    doc += ["", "## What is excluded, and on what strength", "",
            "| class | type | scope | evidence | what it rests on | what it implies |", "|---|---|---|---|---|---|"]
    for cls, typ, scope, cites, arg, implies in EXCLUDED:
        doc.append("| %s | **%s** | %s | %s | %s | %s |"
                   % (cls, typ, scope, ", ".join("`%s`" % c for c in cites) or "—", arg, implies))

    doc += ["", "## The reopened block", "",
            "`K-EX-18` excluded every plaintext-independent keystream by the doublet rate, and it is **bounded**, not established: `K-OPEN-18` records "
            "that under a re-draw the statistic belongs to the filter rather than to the stream. So any family excluded that way with a straight "
            "scan is a candidate for re-examination. Counted mechanically, **%d** live claims talk about a keystream without mentioning the repair "
            "model:" % len(reopened), "", "    " + ", ".join(sorted(reopened)[:24]) + (" …" if len(reopened) > 24 else ""), "",
            "The high-value ones are the families that were cheapest to exclude and would be expensive to re-scan: the arithmetic streams, the PHP "
            "and glibc generators, and the hash-expanded secrets. Only the eight authenticated timestamps x three families have been re-scanned "
            "under the repair model (`K-COR-60`), and the rest of that space was priced this cycle at 1 742 hours (`K-INST-352`).", "",
            "## What the exclusions imply, that no single exclusion says", ""]
    derived = [
        "**Substitution is out by proof, at any key.** `adjCount_map_of_injective` (added this cycle) says an injective relabelling preserves the "
        "number of adjacent equal pairs exactly. The corpus carries 86 doublets; an English text of its length carries ~445, and the substitution "
        "gets whichever its plaintext has. No key search over that family can succeed, so none should be run.",
        "**Reordering alone is out by the multiset.** A transposition preserves the rune frequencies, and the expected doublet count of a random "
        "permutation is a function of those frequencies alone - about 3.5% here, against 0.66% observed, a factor of 5.2 (`K-STAT-20`). What "
        "survives of the classical families is only a composition that changes the multiset.",
        "**The deficit cannot be made on the key side.** The additive floor (`K-INST-335`) forces output feedback, which is what turns the search "
        "from 'which keystream' into 'which feedback rule' - and it is why every surviving class in the next section is a feedback construction.",
        "**A strict filter cannot be the encoder, and a soft one can.** The Filter theorems and the measured 86 doublets together pin the filtering "
        "strength at supp = 0.80-0.83 rather than leaving it open, which is a constraint on the survivors rather than a class of its own.",
    ]
    for d in derived:
        doc.append("- " + d)

    doc += ["", "## What each survivor has to satisfy", ""]
    for i in INVARIANTS:
        doc.append("- " + i)
    doc += ["", "## Survivors, ranked by prior", "",
            "| class | prior | why it survives | what would settle it | status |", "|---|---|---|---|---|"]
    for cls, prior, why, settle, status in SURVIVORS:
        doc.append("| %s | **%s** | %s | %s | %s |" % (cls, prior, why, settle, status))

    doc += ["", "## Where the map points", "",
            "1. **Decoder power before any further sweep.** `P1-DECODER` is not a rival to the sweeps, it is their precondition: with 2-4% recovery "
            "on plants, a null from a feedback class would be unreadable, which is the `U` column of this map.",
            "2. **V-SILENT was tried and did not survive being tried.** It was ranked first last cycle as the cheapest finite family; the "
            "enumeration took a histogram rather than a sweep and closed it (`K-STAT-50`, E53), because a threshold prints only the values "
            "below it and the corpus uses all 29. What a silent fit must now specify is which value it thresholds - a threshold on the "
            "printed symbol is excluded by inspection.",
            "3. **Re-price the reopened block, do not assume it closed.** The clock-space figure is the template: 1 742 hours for one window "
            "(`K-INST-352`), which is what an honest re-scan costs.",
            "", "---", "",
            "Ledger at generation: **%d claims** (%s). Theorems in `lean/lp2/LP2`: **%d**, all kernel-checked by "
            "`analysis/lane_756_lean_axioms.py`." % (
                len(claims), ", ".join("%s %d" % (k, counts[k]) for k in sorted(counts, key=lambda x: -counts[x])), len(theorems))]
    with open(DOC, "w", encoding="utf-8") as fh:
        fh.write("\n".join(doc) + "\n")

    out = {"claims": counts, "reopened_block": sorted(reopened), "reopened_count": len(reopened),
           "excluded": [{"class": c, "type": t, "scope": s, "cites": ci} for c, t, s, ci, _a, _i in EXCLUDED],
           "survivors": [{"class": c, "prior": p} for c, p, _w, _s, _st in SURVIVORS],
           "theorems": len(theorems), "doc": os.path.relpath(DOC, ROOT)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)

    print("claims by epistemic: %s" % ", ".join("%s %d" % (k, counts[k]) for k in sorted(counts, key=lambda x: -counts[x])))
    print("excluded classes: %d   survivors ranked: %d   theorems cited: %d" % (len(EXCLUDED), len(SURVIVORS), len(theorems)))
    print("reopened block (keystream claims with no repair language): %d" % len(reopened))
    print("wrote %s" % os.path.relpath(DOC, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
