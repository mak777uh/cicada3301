"""The third kind of research as a loop: what the theorems have closed, and what the next one has to say.

This project runs three kinds of work and they are cheap in different currencies. Mining what the community has already published
costs network attention. Sweeps cost machine time: a lane is hours, a clock space is 1 742 hours. Lean costs seconds to build and
nothing to run twice, and it is the only one of the three that can remove a whole class *without* searching it. So it should be
polled every cycle the way the sweep is, and this lane is that poll.

What it enforces, in the order a reader would want it:

  1. Every excluded class that claims a *theorem* must name one that exists in the tree and has a pinned footprint. A class
     labelled "proved" with no theorem behind it is the exact failure this ledger keeps finding in prose, and it is refusable
     mechanically.
  2. Every theorem that carries weight must be in AXIOMS.txt, so a reader can see what it rests on - the kernel alone, propext,
     or a compiled `native_decide` computation.
  3. The numbers that follow from a theorem and a measurement are computed here rather than restated, so the derived constraint
     on a construction (how many positions it has to touch) cannot drift from the numbers it came from.
  4. The open classes are listed with the lemma that would move each one, so the next half hour of Lean has a target instead of a
     mood.

    python3 analysis/lane_794_lean_loop.py            # regenerate docs/LEAN-LOOP.md
    python3 analysis/lane_794_lean_loop.py --check    # fail if the page or the mapping is stale
"""
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEAN = os.path.join(ROOT, "lean", "lp2")
PAGE = os.path.join(ROOT, "docs", "LEAN-LOOP.md")
MAP = os.path.join(HERE, "lane_791_closure_map.json")
AXIOMS = os.path.join(LEAN, "AXIOMS.txt")
LEDGER = os.path.join(HERE, "map-ledger.jsonl")
ENGLISH = os.path.join(HERE, "lane_792_english_doublets.json")

THEOREM = re.compile(r"^(theorem|lemma)\s+([A-Za-z0-9_.']+)")
EXAMPLE = re.compile(r"^example\s")

#: Which theorem carries each class the closure map labels `T` (a theorem), and what it says in one line. A class here with no
#: theorem in the tree is what this lane refuses: the label is a claim about the tree, so the tree gets to answer it.
CARRIERS = {
    "Monoalphabetic substitution, any key": (
        "adjCount_map_of_injective",
        "an injective relabelling preserves the number of adjacent equal pairs exactly, at any key"),
    "Strict keyskip, no deletion": (
        "strict_keyskip_cannot_print_corpus",
        "a keyskip print that keeps every position cannot reproduce the corpus at all"),
    "Periodic key": (
        "cycleSymbol_period",
        "a periodic key repeats its symbol cycle, so the stream it prints carries the period"),
    "Strict anti-repeat filter as the encoder": (
        "not_in_range",
        "the filter removes every adjacent repeat, which is strictly stronger than the deficit the corpus shows"),
}

#: The next lemma each surviving class needs, and what it would buy. Judgement, written down so it can be argued with - not a
#: claim, and deliberately not cited by anything that is one.
NEXT = [
    ("V-DELETE", "`adjCount_delete_iter` — **proved** in `LP2/DeletionIter.lean`: a chain of d deletions moves the count by at most 2d",
     "the queue's first entry, and it closed in one sitting - the argument for the queue's order. What remains for this class is "
     "the other direction: that d deletions chosen by a *rule* rather than adversarially destroy close to d repeats, which would turn "
     "the 1.17 per cent incidence from a floor into an estimate"),
    ("V-SILENT", "`silentPrint_join_bound` — **proved** in `LP2/SilentJoin.lean`: silence is a filter, so a sublist bound "
     "gives it the same 2d as deletion, and `silent_incidence` puts it at the same 152-position floor",
     "the queue's second entry, and it closed as a corollary rather than a second induction: `silentPrint_eq_filter` shows "
     "the printed stream is `l.filter p`, `List.filter_sublist` makes that a sublist, and E50's k-fold bound does the rest. "
     "What remains is the other side of the same count - printed doublets at most one per hidden *run* rather than one per "
     "hidden symbol - which needs positions and would tighten what a threshold can produce, not what it can destroy"),
    ("V-TWOLAYER", "`adjCount_comp` — **proved** in `LP2/TwoLayer.lean`: composition in the right variable, and it buys "
     "nothing - an injective relabelling costs zero, two deletions in series are one sublist, so the price stays two per "
     "removed position rather than two per layer",
     "the queue's third entry. `two_layer_incidence` puts V-TWOLAYER on the same 152-position floor as one-layer deletion, "
     "so a two-layer fit below 1.17 per cent is excluded by arithmetic. What is left for this class is not a bound but a "
     "discriminator: nothing here says which of the two layers is which, and that is a question for a statistic, not for a "
     "count"),
    ("Plaintext-dependent feedback (autokey-class)", "`adjCount_feedback_injective` — a map whose action per position is injective given "
     "the prefix leaves the count where it was",
     "this is the family the corpus's own structure points at (doublet-regime clustering), and it is the only surviving class with no "
     "theorem aimed at it at all"),
    ("External one-time pad, not from this CD-ROM", "nothing formal, by construction",
     "no theorem can exclude an information-theoretic pad; Lean's contribution is to say so precisely rather than to attack it"),
]


def theorems_in_tree():
    names, examples = set(), 0
    for f in sorted(os.listdir(os.path.join(LEAN, "LP2"))):
        if not f.endswith(".lean"):
            continue
        for line in io.open(os.path.join(LEAN, "LP2", f), encoding="utf-8"):
            m = THEOREM.match(line)
            if m:
                names.add(m.group(2))
            elif EXAMPLE.match(line):
                examples += 1
    return names, examples


def pinned():
    out = {}
    if not os.path.exists(AXIOMS):
        return out
    for line in io.open(AXIOMS, encoding="utf-8"):
        line = line.strip()
        if not line or " : " not in line:
            continue
        name, axioms = line.split(" : ", 1)
        out[name.split(".")[-1]] = [a.strip() for a in axioms.split(",") if a.strip()]
    return out


def claims():
    out = {}
    for line in io.open(LEDGER, encoding="utf-8"):
        line = line.strip()
        if line:
            r = json.loads(line)
            if r.get("type") == "claim" or "epistemic" in r:
                out[r["id"]] = r
    return out


def derived():
    """The numbers a construction has to hit, computed from the theorem's bound and the measured English rate."""
    corpus_doublets, pairs = 86, 12901
    english = json.load(io.open(ENGLISH, encoding="utf-8")) if os.path.exists(ENGLISH) else None
    rows = []
    if english:
        for k, v in english["english"].items():
            rows.append((k, v["rate"], v["expected_doublets_at_corpus_length"]))
    need = [int(round(v[2] - corpus_doublets)) for v in rows]
    # adjCount_delete_bounds: one deleted position moves the count by at most ONE, so destroying N repeats needs at least N positions.
    positions = [int(math.ceil(n / 1.0)) for n in need]
    # adjCount_delete_iter: a chain of d deletions moves it by at most TWO d, so the k-fold bound halves that requirement - the same
    # 2d that lets a chain of deletions share the slack the one-deletion bound has to reserve for each position separately.
    positions_iter = [int(math.ceil(n / 2.0)) for n in need]
    return {"corpus": corpus_doublets, "pairs": pairs, "english": rows, "to_destroy": need,
            "min_positions": positions,
            "min_incidence": [round(p / 12956.0 * 100, 2) for p in positions],
            "min_positions_iter": positions_iter,
            "min_incidence_iter": [round(p / 12956.0 * 100, 2) for p in positions_iter]}


def build():
    ex = json.load(io.open(MAP, encoding="utf-8"))
    names, examples = theorems_in_tree()
    pin = pinned()
    led = claims()
    problems, resolved = [], []

    for cls in ex["excluded"]:
        if "T" not in cls["type"]:
            continue
        carrier = CARRIERS.get(cls["class"])
        if carrier is None:
            problems.append("%s claims a theorem and this lane knows no carrier for it" % cls["class"])
            continue
        name, what = carrier
        if name not in names:
            problems.append("%s: carrier `%s` is not in the tree" % (cls["class"], name))
            continue
        if name not in pin:
            problems.append("%s: carrier `%s` has no pinned footprint in AXIOMS.txt" % (cls["class"], name))
            continue
        missing = [c for c in cls["cites"] if c not in led]
        if missing:
            problems.append("%s: cites %s, which is not a live claim" % (cls["class"], ", ".join(missing)))
            continue
        resolved.append({"class": cls["class"], "theorem": name, "what": what, "axioms": pin[name],
                         "scope": cls["scope"], "cites": cls["cites"]})

    # a theorem with no pinned footprint is not wrong, it is unreadable: say so rather than hide it
    unpinned = sorted(n for n in names if n not in pin)
    d = derived()

    lines = []
    add = lines.append
    add("# Lean as a loop, not a folder")
    add("")
    add("Generated from `analysis/map-ledger.jsonl`, `lean/lp2` and `analysis/lane_791_closure_map.json` by "
        "`analysis/lane_794_lean_loop.py`. Do not edit by hand.")
    add("")
    add("This project has three kinds of research and they are paid for in different currencies. Mining what the community has "
        "published costs network attention. A sweep costs machine time, and the clock space is priced at 1 742 hours on this host. "
        "Lean costs **seconds** - the core builds without Mathlib - and it is the only one of the three that removes a class "
        "without searching it. So it is polled every cycle like the sweep, and this is the poll.")
    add("")
    add("`%d` theorems and lemmas, `%d` examples, `%d` with a pinned footprint." % (len(names), examples, len(pin)))
    add("")
    add("## The excluded classes that rest on a theorem, and the theorem")
    add("")
    add("| class | theorem | what it says | footprint |")
    add("|---|---|---|---|")
    for r in resolved:
        ax = "kernel and propext" if set(r["axioms"]) <= {"propext", "Quot.sound"} else ", ".join(r["axioms"])
        add("| %s | `%s` | %s | %s |" % (r["class"], r["theorem"], r["what"], ax))
    add("")
    add("A footprint of *kernel and propext* is the strong case: the statement is checked by Lean's kernel against the definition, "
        "with no compiled computation to take on trust. Anything listing a `native_decide` axiom is a decided computation and is "
        "labelled as such in `AXIOMS.txt`, which is the whole reason that file is pinned.")
    add("")
    add("## The numbers that follow from a theorem and a measurement")
    add("")
    add("The count is bounded locally, so the corpus's gap becomes a constraint on the construction rather than a remark:")
    add("")
    add("| construction | theorem | constraint it produces |")
    add("|---|---|---|")
    add("| monoalphabetic substitution | `adjCount_map_of_injective` | none is possible at any key: the count is invariant, and the "
        "corpus sits %s times below English |" % "4.5-4.9")
    if d["english"]:
        cells = ", ".join("%s %.3f%%" % (k, r * 100) for k, r, _ in d["english"])
        add("| any deletion or silence, one position | `adjCount_delete_bounds` | at most one adjacent repeat destroyed per touched "
            "position, so reaching the corpus's %d from English (%s) needs at least %s positions - an incidence of %s per cent of "
            "12 956 |"
            % (d["corpus"], cells, "/".join(str(p) for p in d["min_positions"]),
               "-".join(str(i) for i in d["min_incidence"])))
        add("| any deletion or silence, a chain | `adjCount_delete_iter` | the k-fold bound: a chain of d deletions moves the count by at "
            "most 2d, so the requirement halves - at least %s positions, an incidence of %s per cent, and the pair of numbers is the "
            "test a V-DELETE fit has to pass |"
            % ("/".join(str(p) for p in d["min_positions_iter"]),
               "-".join(str(i) for i in d["min_incidence_iter"])))
    add("")
    add("The deletion row is the one that is *testable*, and it is testable against the plants this project already runs: a "
        "V-DELETE fit whose fitted rate sits below that incidence cannot reach the corpus's count, and one well above it has to "
        "explain where the extra destruction goes. That is a prediction about a construction, made from arithmetic and a lemma, "
        "which is the shape of result worth having.")
    add("")
    add("## The next lemma each surviving class needs")
    add("")
    add("Judgement, written down so it can be argued with, and cited by nothing that is a claim:")
    add("")
    add("| class | the lemma that would move it | what it buys |")
    add("|---|---|---|")
    for cls, lemma, buys in NEXT:
        add("| %s | %s | %s |" % (cls, lemma, buys))
    add("")
    add("## What this loop refuses")
    add("")
    for p in problems:
        add("- **%s**" % p)
    if not problems:
        add("- nothing: every theorem-backed class resolves to a theorem in the tree with a pinned footprint")
    add("")
    if unpinned:
        add("Theorems with no pinned footprint (`AXIOMS.txt` is what makes a claim readable, so these are listed rather than "
            "hidden): %s." % ", ".join("`%s`" % n for n in unpinned[:12]))
        add("")
    return "\n".join(lines) + "\n", problems


def main():
    text, problems = build()
    check = "--check" in sys.argv
    old = io.open(PAGE, encoding="utf-8").read() if os.path.exists(PAGE) else None
    if check:
        if problems:
            for p in problems:
                print("  RED  %s" % p)
            return 1
        if old != text:
            print("  RED  docs/LEAN-LOOP.md is stale (run analysis/lane_794_lean_loop.py)")
            return 1
        print("lean loop: every theorem-backed class resolves, page current")
        return 0
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(text)
    for p in problems:
        print("  RED  %s" % p)
    print("wrote docs/LEAN-LOOP.md (%d lines)%s" % (text.count("\n"), "" if not problems else ", with problems"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
