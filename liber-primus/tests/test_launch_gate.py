"""The launch gate, tested in both directions: a script that starts the sweep on its own is caught, and the gate's own path is not.

The gate is the answer to a run that was started before anything about it had been measured - the cost of that is not the eight hours, it is
that the eight hours were spent without knowing whether six minutes on the other device would have done. A check that cannot fail would not
prevent a repeat, so the failing direction is the one that is tested first.

    python3 tests/test_launch_gate.py
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis"))

import check_launch_gate as gate  # noqa: E402


class BypassScan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="launch-gate-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_direct_sweep_call_is_caught(self):
        self.write("sweep_now.py", "subprocess.run(['grind27', '--plan', '../sweep_plan.json'])\n")
        self.assertTrue(gate.scan(self.tmp), "a direct --plan call was not caught")

    def test_mode_sweep_spelling_is_caught(self):
        self.write("run.sh", "analysis/round27/P1-engine/grind27 --mode sweep --run-dir run\n")
        self.assertTrue(gate.scan(self.tmp), "the --mode sweep spelling was not caught")

    def test_gate_itself_is_allowed(self):
        self.write("launch.py", "cmd = ['grind27', '--plan', plan]\n")
        self.assertEqual(gate.scan(self.tmp), [])

    def test_a_script_that_logs_through_the_gate_is_allowed(self):
        self.write("long_run.py", "gate = 'analysis/launch.py'\ncmd = ['grind27', '--plan', plan]\n")
        self.assertEqual(gate.scan(self.tmp), [])

    def test_unrelated_scripts_are_ignored(self):
        self.write("stats.py", "print('no engine here')\n")
        self.assertEqual(gate.scan(self.tmp), [])


class DecisionAudit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="launch-log-")
        self.log = os.path.join(self.tmp, "run-plan.jsonl")
        self._saved = gate.LOG
        gate.LOG = self.log

    def tearDown(self):
        gate.LOG = self._saved
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, records):
        with open(self.log, "w", encoding="utf-8") as fh:
            for r in records:
                fh.write(json.dumps(r) + "\n")

    def test_missing_log_is_a_failure(self):
        self.assertTrue(gate.audit(), "an absent log must not pass: no run has been through the gate")

    def test_record_without_projection_is_refused(self):
        self.put([{"task": "stage_a_screen", "budget": 900}])
        self.assertTrue(any("projection" in p for p in gate.audit()))

    def test_over_budget_without_slice_is_refused(self):
        self.put([{"task": "stage_a_screen", "budget": 900, "projected_s": 23940.0, "slice_s": 0}])
        self.assertTrue(any("no slice" in p for p in gate.audit()))

    def test_over_budget_with_slice_passes(self):
        self.put([{"task": "stage_a_screen", "budget": 900, "projected_s": 23940.0, "slice_s": 900}])
        self.assertEqual(gate.audit(), [])

    def test_inside_budget_needs_no_slice(self):
        self.put([{"task": "keystream_only", "budget": 900, "projected_s": 60.0, "slice_s": 0}])
        self.assertEqual(gate.audit(), [])


class CommandParsing(unittest.TestCase):
    """The gate once decided correctly and then launched nothing, because argparse had eaten the `--` separator: a green decision with no
    run behind it is the exact failure mode the check exists for, so the parsing is pinned here."""

    def run_gate(self, argv):
        import subprocess
        return subprocess.run([sys.executable, os.path.join(ROOT, "analysis", "launch.py")] + argv,
                              capture_output=True, text=True, cwd=ROOT)

    def test_dry_run_decides_without_launching(self):
        r = self.run_gate(["--task", "keystream_only", "--units", "1000", "--dry"])
        self.assertEqual(r.returncode, 0)
        self.assertIn("LAUNCH GATE", r.stdout)
        self.assertNotIn("launching:", r.stdout)

    def test_empty_command_is_an_error_not_a_silent_success(self):
        r = self.run_gate(["--task", "keystream_only", "--units", "1000"])
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("nothing to launch", r.stdout)

    def test_command_after_separator_is_taken_verbatim(self):
        r = self.run_gate(["--task", "keystream_only", "--units", "1000", "--budget", "9000",
                           "--", "/bin/echo", "RAN"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("launching:", r.stdout)
        self.assertIn("RAN", r.stdout)

    def test_leading_literal_extra_is_tolerated(self):
        r = self.run_gate(["--task", "keystream_only", "--units", "1000", "--budget", "9000",
                           "--", "extra", "/bin/echo", "RAN"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("RAN", r.stdout)
        self.assertNotIn("launching: extra", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
