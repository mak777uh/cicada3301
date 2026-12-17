"""Preflight - one command that says whether this tree is in a state an outside reader may audit.

A reviewer's point, taken literally: reproducibility is the law, and nobody checks the mathematics while the ledger reports problems. This script runs
the gates that can run anywhere and reports a single verdict, so a green line means the corpus is the one the ledger describes, the ledger is
internally consistent, the mathematics regenerates to the same numbers, and the certified scorer still separates English from noise, and the instrument
still reads the book's own known-plaintext page while calling the corpus noise. The positive-control gate is
included because a ledger of negatives is worthless if the instrument cannot read anything; the Lean gate is
reported separately and honestly: it needs a Lean toolchain, and if none is installed the verdict says so instead of pretending.

    python analysis/preflight.py            # every gate that needs no Lean toolchain
    python analysis/preflight.py --fast      # skip the three slowest (dossier, scorer, control)
    python analysis/preflight.py --lean      # add `lake build`, which needs a Lean toolchain and takes minutes

Exit code 0 only when every gate that ran passed and none was skipped for a missing toolchain, i.e. PREFLIGHT_GREEN.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = sys.executable


def run(args, timeout=600):
    """Run one gate script with this interpreter, from the repository root."""
    p = subprocess.run([PY] + args, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def run_external(argv, cwd, timeout=600):
    """Run a binary from PATH - used for the Lean toolchain, which is not a Python script."""
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError as exc:
        return 127, str(exc)


def gate_corpus():
    code, out = run(["analysis/corpus_canonical.py"])
    ok = code == 0 and "12956 runes" in out
    return ok, (out.strip().splitlines() or ["no output"])[-1]


def gate_ledger():
    code, out = run(["analysis/map_ledger.py", "check"])
    tail = [l for l in out.strip().splitlines() if l.strip()]
    return code == 0, tail[-1] if tail else "no output"


def gate_dossier():
    code, out = run(["analysis/lane_936_math_dossier.py"])
    line = [l for l in out.splitlines() if l.startswith("monogram")]
    return code == 0 and bool(line), line[0] if line else "dossier did not report"


def gate_scorer():
    code, out = run(["analysis/lane_934_word_anchored_decode.py"])
    ref = [l for l in out.splitlines() if l.startswith("references:")]
    ok = code == 0 and bool(ref) and "-2.965" in ref[0]
    return ok, ref[0] if ref else "scorer did not report its references"


def gate_fingerprint():
    """The corpus's own fingerprint, so a transcription swap cannot pass silently."""
    sys.path.insert(0, HERE)
    import numpy as np
    import corpus_canonical as cc
    a = np.asarray(cc.load()[0], dtype=np.int64)
    doublets = int((a[1:] == a[:-1]).sum())
    s = (1 - 29 * (doublets / (len(a) - 1))) / (1 - doublets / (len(a) - 1))
    return (len(a) == 12956 and doublets == 86), "%d runes, %d doublets, filter s = %.5f" % (len(a), doublets, s)


def gate_control():
    """The positive control: the same instrument must read a real plaintext page and call the corpus noise."""
    code, out = run(["analysis/lane_955_positive_control.py"])
    line = [l for l in out.splitlines() if l.startswith("positive control:")]
    return code == 0 and bool(line), (line[0] if line else out.strip().splitlines()[-1] if out.strip() else "no output")


def gate_lean():
    """Lean is the one gate that needs a toolchain the host may not have; it reports a skip rather than a failure."""
    lake = shutil.which("lake")
    lean = shutil.which("lean")
    if not lake or not lean:
        return None, "no Lean toolchain on this host (install elan, or use the container in Dockerfile)"
    code, out = run_external([lake, "build"], cwd=os.path.join(ROOT, "lean", "lp2"), timeout=1800)
    tail = [l for l in out.strip().splitlines() if l.strip()]
    return code == 0, tail[-1] if tail else "lake build produced no output"


def main():
    fast = "--fast" in sys.argv
    gates = [("corpus", gate_corpus), ("fingerprint", gate_fingerprint), ("ledger", gate_ledger)]
    if not fast:
        gates += [("scorer", gate_scorer), ("dossier", gate_dossier), ("control", gate_control)]
    if "--lean" in sys.argv:
        gates.append(("lean", gate_lean))

    results = []
    for name, fn in gates:
        try:
            ok, detail = fn()
        except Exception as exc:  # noqa: BLE001
            ok, detail = False, "gate raised: %s" % exc
        results.append({"gate": name, "ok": ok, "detail": detail})
        mark = "pass" if ok is True else ("skip" if ok is None else "FAIL")
        print("  %-11s %-4s %s" % (name, mark, detail))

    failed = [r for r in results if r["ok"] is False]
    skipped = [r for r in results if r["ok"] is None]
    lean_note = "" if "--lean" in sys.argv else "; the Lean gate was not requested (--lean)"
    verdict = "PREFLIGHT_GREEN" if not failed and not skipped else ("PREFLIGHT_RED" if failed else "PREFLIGHT_PARTIAL")
    print("%s  (%d gates, %d failed, %d skipped%s)" % (verdict, len(results), len(failed), len(skipped), lean_note))
    json.dump({"verdict": verdict, "gates": results}, open(os.path.join(HERE, "preflight.json"), "w"), indent=1)
    return 0 if verdict == "PREFLIGHT_GREEN" else 1


if __name__ == "__main__":
    sys.exit(main())
