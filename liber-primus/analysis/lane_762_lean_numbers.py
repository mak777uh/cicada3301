"""The numbers in the Lean README are computed, not typed - and the check fails when they drift.

This is the pattern from marfagenez `laws/README.md`, adopted because it solves a problem this project has hit before: a page states
"8 theorems" or "21 axioms", the library grows, and the page keeps saying 8 with total confidence. A number a reader cannot reproduce is
prose, and a number that contradicts the tree is worse than no number.

    python3 analysis/lane_762_lean_numbers.py --write    # fill the live markers from the tree
    python3 analysis/lane_762_lean_numbers.py --check    # fail if any marker disagrees with the tree

What is counted, and why each one is worth a marker:

  modules       files under lean/lp2/LP2 - the surface a reader has to trust
  theorems      `theorem` and `lemma` lines - the claims
  examples      `example` lines - the decided sanity checks; if this grows while theorems do not, something is being tested rather than proved
  axioms        total distinct axiom entries across the pinned footprints in lean/lp2/AXIOMS.txt
  kernel_only   theorems whose footprint carries no native_decide auxiliary, i.e. proved by the kernel alone
  native        theorems whose footprint carries one, i.e. backed by a compiled computation and honestly labelled as such

`kernel_only` is the number that matters most and the one a page is most tempted to inflate. `native_decide` checks a closed computation
through the compiler rather than through the kernel; a theorem that depends on it is true, but a reader has to take the compiler's word for
the computation, and that difference has to be visible in the table rather than discovered in an appendix.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEAN = os.path.join(ROOT, "lean", "lp2")
README = os.path.join(LEAN, "README.md")
PIN = os.path.join(LEAN, "AXIOMS.txt")
MARKER = re.compile(r"<!-- live:([a-z_]+) -->.*?<!-- /live -->")


def count_sources():
    files = sorted(f for f in os.listdir(os.path.join(LEAN, "LP2")) if f.endswith(".lean"))
    theorems = examples = defs = 0
    for f in files:
        for line in io.open(os.path.join(LEAN, "LP2", f), encoding="utf-8"):
            if re.match(r"^(theorem|lemma) ", line):
                theorems += 1
            elif re.match(r"^example ", line):
                examples += 1
            elif re.match(r"^(noncomputable )?def ", line):
                defs += 1
    return {"lean_modules": len(files), "lean_theorems": theorems, "lean_examples": examples, "lean_defs": defs}


def count_axioms():
    if not os.path.exists(PIN):
        return {"lean_axioms": 0, "lean_kernel_only": 0, "lean_native": 0}
    lines = [l.strip() for l in io.open(PIN, encoding="utf-8") if l.strip()]
    total = sum(len([a for a in l.split(":", 1)[1].split(",") if a.strip()]) for l in lines)
    native = sum(1 for l in lines if "_native" in l)
    return {"lean_axioms": total, "lean_kernel_only": len(lines) - native, "lean_native": native}


def live():
    out = count_sources()
    out.update(count_axioms())
    return out


def main():
    numbers = live()
    text = io.open(README, encoding="utf-8").read()
    stale = []
    for key in MARKER.findall(text):
        if key not in numbers:
            stale.append("marker %r has no counter" % key)
    for key, val in numbers.items():
        if ("live:%s " % key) not in text and ("live:%s-->" % key) not in text and ("live:%s" % key) not in text:
            stale.append("no marker for %r" % key)
    if "--write" in sys.argv:
        def repl(m):
            key = m.group(1)
            if key in numbers:
                return "<!-- live:%s -->%d<!-- /live -->" % (key, numbers[key])
            return m.group(0)
        io.open(README, "w", encoding="utf-8", newline="\n").write(MARKER.sub(repl, text))
        print("wrote live numbers into lean/lp2/README.md: " + ", ".join("%s=%d" % kv for kv in sorted(numbers.items())))
        return 0
    problems = list(stale)
    for m in MARKER.finditer(text):
        key = m.group(1)
        if key in numbers:
            got = re.search(r"<!-- live:%s -->(.*?)<!-- /live -->" % key, m.group(0)).group(1).strip()
            if got != str(numbers[key]):
                problems.append("%s: page says %s, tree says %d" % (key, got or "(empty)", numbers[key]))
    for p in problems:
        print("  RED  %s" % p)
    if problems:
        return 1
    print("lean numbers: " + ", ".join("%s=%d" % kv for kv in sorted(numbers.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
