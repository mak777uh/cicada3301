#!/usr/bin/env python3
"""The Lean core must be re-checkable, and its axiom footprint must not grow by accident.

The formal core is the project's strongest asset: `strict_keyskip_cannot_print_corpus` excludes a whole construction family by proof
rather than by search, and `any_plaintext_fits_corpus` says no test on the printed runes can rule out a plaintext. Both were reported with
"no sorry, minimum axioms" - and until now that sentence was prose. A formal core that nobody re-checks is prose with extra steps: a
`sorry` added in a hurry, or a `native_decide` fact that quietly becomes the whole proof, would be invisible in every review.

So this gate rebuilds the library and reads what Lean itself says:

  1. `lake build` must succeed, with the toolchain named in `lean-toolchain`;
  2. the axiom footprint of every theorem must match `lean/lp2/AXIOMS.txt`, which is the pinned record of what was true when the core
     was last checked;
  3. `sorryAx` may not appear anywhere - in the build output or in the sources - and neither may `sorry`/`admit`.

The allowed axioms are the ordinary three (`propext`, `Classical.choice`, `Quot.sound`) plus the `native_decide` auxiliaries, which are
lemmas about specific closed computations (`corpus_len`, `corpus_has_doublet`, `skipVal_shift_29`, `corpus_all_lt`). Those auxiliaries are
what "corpus facts by native_decide, honestly declared" means in practice, and pinning them by name is what stops the declaration from
quietly widening.

If the toolchain is not installed, the gate says so and pins nothing - it does not pretend to have checked. Install with `elan` and
toolchain `leanprover/lean4:v4.36.0-rc2` (the version in `lean-toolchain`) to make it live.

    python3 analysis/lane_756_lean_axioms.py            # check
    python3 analysis/lane_756_lean_axioms.py --pin      # rewrite the pinned record
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEAN = os.path.join(ROOT, "lean", "lp2")
PIN = os.path.join(LEAN, "AXIOMS.txt")
ELAN_BIN = "/root/.elan/bin"
FORBIDDEN = ("sorryAx", "sorry", "admit")
AXIOM_LINE = re.compile(r"depends on axioms: \[(.*?)\]", re.S)
NO_AXIOM_LINE = re.compile(r"'([\w.]+)' does not depend on any axioms")


def env_with_lean():
    env = dict(os.environ)
    if os.path.isdir(ELAN_BIN):
        env["PATH"] = ELAN_BIN + ":" + env.get("PATH", "")
    return env


def toolchain_present(env):
    for cand in (os.path.join(ELAN_BIN, "lake"),):
        if os.path.exists(cand):
            return True
    try:
        return subprocess.run(["lake", "--version"], capture_output=True, timeout=60, env=env).returncode == 0
    except Exception:
        return False


def build_and_collect(env):
    r = subprocess.run(["lake", "build"], cwd=LEAN, capture_output=True, text=True, timeout=1800, env=env)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def footprint(output):
    out = {}
    for m in AXIOM_LINE.finditer(output):
        names = [n.strip() for n in m.group(1).split(",") if n.strip()]
        # the theorem name precedes the line in Lean's own info message
        head = output[:m.start()].rstrip().splitlines()[-1] if output[:m.start()].strip() else ""
        theo = re.findall(r"'([\w.]+)'", head)
        if theo:
            out[theo[-1]] = sorted(names)
    for m in NO_AXIOM_LINE.finditer(output):
        out.setdefault(m.group(1), [])
    return out


def main():
    pin = "--pin" in sys.argv
    env = env_with_lean()
    if not toolchain_present(env):
        print("SKIP: no Lean toolchain on this host; the core is not re-checked here (see lean-toolchain)")
        return 0
    code, output = build_and_collect(env)
    if code != 0:
        print("  RED  lake build failed")
        print("\n".join(output.strip().splitlines()[-12:]))
        return 1
    fp = footprint(output)
    bad = []
    for name, axs in sorted(fp.items()):
        for ax in axs:
            if ax.startswith("sorryAx"):
                bad.append("%s depends on sorryAx" % name)
    blob = output
    for src in sorted(os.listdir(os.path.join(LEAN, "LP2"))):
        if src.endswith(".lean"):
            text = open(os.path.join(LEAN, "LP2", src), encoding="utf-8").read()
            for tok in ("sorry", "admit"):
                if re.search(r"\b%s\b" % tok, text):
                    bad.append("%s contains %s" % (src, tok))
    # Coverage: every theorem declared in the sources must be pinned. Without this the gate checks
    # only the theorems somebody remembered to list in Main.lean, so a new proof is invisible by
    # default - which is the failure this project writes against, in the one place it trusts most.
    declared = []
    for src in sorted(os.listdir(os.path.join(LEAN, "LP2"))):
        if not src.endswith(".lean"):
            continue
        for line in open(os.path.join(LEAN, "LP2", src), encoding="utf-8"):
            m = re.match(r"^(?:theorem|lemma)\s+([A-Za-z0-9_'.]+)", line)
            if m:
                declared.append("LP2." + m.group(1))
    if not pin:
        for d in declared:
            if d not in fp:
                bad.append("%s is declared in the sources but has no pinned axiom footprint - add `#print axioms` for it in LP2/Main.lean" % d)
    lines = ["%s : %s" % (n, (", ".join(a) if a else "none")) for n, a in sorted(fp.items())]
    if pin:
        open(PIN, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print("pinned %d theorems -> lean/lp2/AXIOMS.txt" % len(fp))
    else:
        if not os.path.exists(PIN):
            print("  RED  no pinned record at lean/lp2/AXIOMS.txt (run with --pin once)")
            return 1
        old = [l.strip() for l in open(PIN, encoding="utf-8").read().splitlines() if l.strip()]
        if old != lines:
            print("  RED  axiom footprint differs from the pinned record")
            for l in lines:
                if l not in old:
                    print("      new: %s" % l)
            for l in old:
                if l not in lines:
                    print("      gone: %s" % l)
            bad.append("footprint drift")
    for b in bad:
        print("  RED  %s" % b)
    print("%d theorems, %d axioms total, build %s" %
          (len(fp), sum(len(a) for a in fp.values()), "re-pinned" if pin else "verified"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
