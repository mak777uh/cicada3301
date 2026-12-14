#!/usr/bin/env python3
"""Run the plant-and-recover gates without pytest, because the instrument box does not have it.

`benchmark/test_gates.py` is written as a pytest file, and pytest is not installed in this WSL image - so the gates that decide
whether the decoders can see a planted signal at all were not being run by anything. That is F5 of the 2026-12 external audit: the
fork's preflight certified the fork's own bookkeeping and left the inherited instruments unmeasured.

This runs every `test_*` function in that file the way pytest would, in a fresh process, and reports the count. The gate itself is
unchanged.

    python3 analysis/run_bench.py            # exit 0 = every plant-and-recover gate passed
"""
import importlib.util
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARGET = os.path.join(ROOT, "benchmark", "test_gates.py")


def main():
    sys.path.insert(0, os.path.join(ROOT, "benchmark"))
    sys.path.insert(0, os.path.join(ROOT, "src"))
    spec = importlib.util.spec_from_file_location("bench_test_gates", TARGET)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    tests = sorted(n for n in dir(mod) if n.startswith("test_") and callable(getattr(mod, n)))
    failed = []
    for name in tests:
        try:
            getattr(mod, name)()
        except Exception as exc:
            failed.append((name, exc))
            traceback.print_exc(limit=2)
    print("%d/%d plant-and-recover gates passed" % (len(tests) - len(failed), len(tests)))
    for name, exc in failed:
        print("  RED %s: %s: %s" % (name, type(exc).__name__, exc))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
