#!/usr/bin/env python3
"""The runtime rule must be a file, not a memory: check that it is still written where agents read it.

PROTOCOL.md 1a and AGENTS.md carry the fifteen-minute budget, and analysis/parallel.py is the helper that makes it cheap to obey.
A rule that can be dropped in a refactor is not a rule, so this check fails if any of the three is missing, if the number is gone
from the prose, or if the helper no longer exposes parallel_map. It is a real check with a real failure mode: delete a sentence and
preflight goes red.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = {
    "AGENTS.md": [r"fifteen minutes", r"parallel_map", r"1\s?400"],
    "PROTOCOL.md": [r"fifteen minutes", r"1a\.", r"parallel\.py"],
    "LESSONS.md": [r"fifteen minutes"],
    "analysis/parallel.py": [r"def parallel_map", r"get_context\(\"fork\"\)"],
}


def main():
    bad = []
    for name, patterns in REQUIRED.items():
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            bad.append("%s: missing" % name)
            continue
        text = open(path, encoding="utf-8").read()
        for pat in patterns:
            if not re.search(pat, text):
                bad.append("%s: does not mention %r" % (name, pat))
    if bad:
        print("the runtime rule has drifted out of the tree:")
        for b in bad:
            print("  " + b)
        return 1
    print("runtime rule present in AGENTS.md, PROTOCOL.md 1a, LESSONS.md 11 and analysis/parallel.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
