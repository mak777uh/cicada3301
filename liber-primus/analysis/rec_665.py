"""K-OPEN-25: the general silent bound is still unproved, and the next attempt should not start where this one did.

Silent.lean decides `doublets <= hidden` exhaustively over 243 five-symbol streams and names the general statement as
the next step. This cycle's Lean attempt did not land it, and the failure is worth recording precisely, because it
cost four build iterations and a future session should not pay for them again.

What was proved, in the module that was then reverted rather than left in the tree:

    annot_printed        the printed projection of an annotated stream equals what silentPrint prints
    annot_hidden         the annotation's total equals the number silentPrint hides
    annot_first_gap      the front gap of the annotation is the count of symbols hidden before the first printed one

What blocked the main theorem: the counting needs "two adjacent printed symbols that are equal cannot have a zero gap
between them", and a zero gap of the *first pair of the tail* is not the same expression as the tail's front gap, so
every case split turns into a rewriting problem about projections of a `let`-bound triple. Two shapes were tried -
an `Ok` predicate over the annotated list, and an equation-compiler lemma carrying the decomposition - and both stall
on that projection rather than on the mathematics.

The next attempt should avoid the pairing lemma altogether. The cheaper formulation, which the failed attempt
suggests and which needs no annotation at all:

    dbl last l  =  the number of adjacent equal printed pairs in the silent printing of l, given that `last` is the
                   printed symbol just before it: recursion `if printed then (if last = some a then 1 else 0) +
                   dbl (some a) t else dbl last t`

with the invariant "if a symbol was printed last and nothing was hidden since, that symbol is the previous input
symbol". Then a printed step can never add a doublet when the gap is zero (NoAdj forbids it), and the bound falls out
by structural induction with no gap bookkeeping, because the hidden count is the recursion's own second argument.

    K-OPEN-25 is open until that theorem is in the kernel.
"""
import subprocess

LED = ["python3", "analysis/map_ledger.py"]

TEXT = ("The general silent bound - a printer that hides symbols cannot print more adjacent equal pairs than it hides, "
        "for an input with no adjacent equal symbols - is still not in the kernel. Silent.lean decides it on 243 "
        "five-symbol streams and names it as the next step; this cycle's attempt proved the annotation lemmas "
        "(annot_printed, annot_hidden, annot_first_gap) and then stalled on the case split, because a zero gap in the "
        "first pair of the tail is not syntactically the tail's front gap and every branch becomes a projection rewrite. "
        "The module was reverted rather than committed with a hole, and the record keeps the obstruction and the shape "
        "that avoids it.")

DETAIL = ("Why open rather than bounded: nothing about the cipher is in doubt here - the bound is what makes the silent "
          "class's budget arithmetic a theorem instead of an estimate, and K-STAT-46 is the reason it now matters, since "
          "it excluded a printed null rune and left exactly this class standing. The next attempt is specified: a "
          "`dbl last l` recursion that carries the previous printed symbol and the hidden count as its own arguments, whose "
          "invariant is 'a printed symbol with nothing hidden since is the previous input symbol', so the doublet indicator "
          "is zero exactly where NoAdj forbids it and no annotation, no projection and no pairing lemma are needed. Cost "
          "estimate from this attempt: the annotation route is half a day of kernel wrestling; the recursion route should "
          "be an hour.")

cmd = (LED + ["claim", "--id", "K-OPEN-25", "--section", "4. Mechanism recovery", "--lane", "829",
              "--epistemic", "open", "--text", TEXT, "--detail", DETAIL,
              "--evidence", "lean/lp2/LP2/Silent.lean"])
subprocess.run(cmd, check=True)
subprocess.run(LED + ["build"], check=True)
subprocess.run(LED + ["check"], check=False)
for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
             "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
             "analysis/three_lanes.py", "analysis/repin.py"):
    subprocess.run(["python3", lane], check=True)
print("recorded K-OPEN-25")
