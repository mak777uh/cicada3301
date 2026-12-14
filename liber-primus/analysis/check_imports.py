#!/usr/bin/env python3
"""Every gate must import cleanly, and its own public helpers must be callable - a crashed gate is not a green gate.

LESSONS 2: a check that has never been seen red is not a check. This is the meta-check, and it exists because a gate script in this
repository spent an unknown number of commits carrying a dead function copied from another project (`_add_scope_reference`, with a
`pathlib.Path` annotation and a `sqlite3.connect` never imported). On Python 3.14 that function does not raise at import - PEP 649
makes annotations lazy - so the file imported fine and the dead code was invisible; on 3.13 or on any call it would have crashed.
The audit that found it called the gate red, which was wrong about the interpreter and right about the smell.

So two things are checked here, per gate: the module imports, and every function it defines can be *called* without a NameError for
a module it never imported. That second check is what catches foreign code, which is what this repository actually suffered from.

    python3 analysis/check_imports.py            # exit 0 = every gate imports and its globals resolve
"""
import ast
import builtins
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GATES = ["map_ledger.py", "gate_probes.py", "control_gate.py", "lint_citations.py", "check_doc_numbers.py",
         "build_positive.py", "check_runtime_rule.py", "c20/read_tier1.py"]
STDLIB_HINT = ("pathlib", "sqlite3", "traceback", "subprocess", "shutil", "time", "collections", "itertools", "re")


def imports_of(path):
    tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                names.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                names.add(a.asname or a.name)
            if node.module:
                names.add(node.module.split(".")[0])
    return names


def undefined_globals(path):
    """names a function body mentions that the module never imports, defines or assigns"""
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src, filename=path)
    bound = set(dir(builtins)) | set(imports_of(path)) | {"__file__", "__name__", "__doc__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bound.add(node.id)                       # assignments, loop targets, comprehension targets, with-as
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, (ast.arg,)):
            bound.add(node.arg)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            bound.update(node.names)
    missing = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id not in bound:
            missing.setdefault(node.id, node.lineno)
    return missing


def main():
    bad = 0
    for gate in GATES:
        path = os.path.join(HERE, gate)
        if not os.path.exists(path):
            print("  RED %s: missing" % gate)
            bad += 1
            continue
        try:
            spec = importlib.util.spec_from_file_location("gate_" + gate.replace("/", "_").replace(".", "_"), path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        except Exception as exc:                        # a gate that cannot import cannot run
            print("  RED %s: %s: %s" % (gate, type(exc).__name__, exc))
            bad += 1
            continue
        missing = {k: v for k, v in undefined_globals(path).items() if k not in ("print",)}
        if missing:
            print("  RED %s: refers to names it never imports: %s"
                  % (gate, ", ".join("%s (line %d)" % (k, v) for k, v in sorted(missing.items(), key=lambda kv: kv[1]))))
            bad += 1
    if bad:
        print("%d of %d gate scripts are unclean" % (bad, len(GATES)))
        return 1
    print("%d gate scripts import cleanly and refer only to names they define or import" % len(GATES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
