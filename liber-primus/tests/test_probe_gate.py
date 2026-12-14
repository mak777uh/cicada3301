"""The probe gate, tested in both directions: a plan row without a cheap probe is refused, and a clean plan passes.

This exists so the discipline does not depend on a script that only prints. The measured history behind the rule is three retirements - the
beam ranking (two minutes against three hours), the loader rewrite, and the folklore score bar - and a rule that lives only in prose would
have been the fourth item nobody checked.

    python3 tests/test_probe_gate.py
"""
import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis"))

import build_plan  # noqa: E402


def rows():
    with open(os.path.join(ROOT, "analysis", "plan-by-impact.jsonl"), encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


class ProbeGate(unittest.TestCase):
    def test_clean_plan_passes(self):
        self.assertEqual(build_plan.validate(rows()), [])

    def test_missing_probe_is_refused(self):
        items = copy.deepcopy(rows())
        victim = items[0]
        del victim["probe"]
        bad = build_plan.validate(items)
        self.assertTrue(any("no probe" in b for b in bad), bad)

    def test_done_status_needs_a_log_entry(self):
        items = copy.deepcopy(rows())
        victim = next(r for r in items if r.get("probe_status") == "pending")
        victim["probe_status"] = "done"
        bad = build_plan.validate(items)
        self.assertTrue(any("probe-log.jsonl" in b for b in bad), bad)

    def test_not_applicable_needs_a_blocked_reason(self):
        items = copy.deepcopy(rows())
        victim = next(r for r in items if r.get("probe_status") == "pending")
        victim["probe_status"] = "not_applicable"
        bad = build_plan.validate(items)
        self.assertTrue(any("blocked" in b for b in bad), bad)

    def test_unknown_status_is_refused(self):
        items = copy.deepcopy(rows())
        items[0]["probe_status"] = "later"
        bad = build_plan.validate(items)
        self.assertTrue(any("probe_status" in b for b in bad), bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
