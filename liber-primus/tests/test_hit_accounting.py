"""The probe the plan asked for: after a restart, the hit counter must equal the number of distinct seeds on file.

The defect this exists for is the one that cost a week of confusion in December: the counter lived in memory and reset on every restart, while
the hit file persisted, so STATUS.json reported zero hits beside a HIT-CANDIDATE.json flagging one. The December fix made the file the source of
truth, but it counted *lines*, and lines are not seeds - a seed re-scored after an interruption between the append and the cursor update appends
a second line. So the check has three parts, and the third is the one that matters:

  1. a log with three lines and two distinct seeds must report two hits;
  2. the raw line count is reported beside it, so a duplicate is visible rather than silent;
  3. the in-memory counter, rebuilt from the log at start, must agree with the file - which is the property that failed in December.

The fixture is a copy of the live run directory with an injected log, and the engine is run against it for a few seconds so the accounting is
exercised by the real restart path rather than by a re-implementation of it.

    python3 tests/test_hit_accounting.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(ROOT, "analysis", "round27", "P1-engine")
ENGINE = os.path.join(P1, "grind27")
LIVE = os.path.join(P1, "run")


def engine_ready():
    return os.path.isfile(ENGINE) and os.path.isfile(os.path.join(LIVE, "STATUS.json"))


@unittest.skipUnless(engine_ready(), "needs the built engine and the live round-27 run directory")
class HitAccounting(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hitfixture-")
        self.run = os.path.join(self.tmp, "run")
        shutil.copytree(LIVE, self.run)
        with open(os.path.join(self.run, "STATUS.json"), encoding="utf-8") as fh:
            self.st = json.load(fh)
        # three lines, two distinct seeds: exactly the shape a re-score after an interruption produces
        with open(os.path.join(self.run, "hits_%s.jsonl" % self.st["current_lane"]), "w", encoding="utf-8") as fh:
            fh.write('{"lane": "S2", "seed": 111111, "pmax": 7.9}\n')
            fh.write('{"lane": "S2", "seed": 111111, "pmax": 7.9}\n')
            fh.write('{"lane": "S2", "seed": 222222, "pmax": 7.8}\n')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def restart(self, seconds=4):
        threads = str(len(self.st["workers"]))
        env = dict(os.environ, GRIND27_S2_CONTROL_OK="1")
        return subprocess.run([ENGINE, "--plan", "../sweep_plan.json", "--run-dir", self.run,
                               "--seconds", str(seconds), "--threads", threads],
                              cwd=P1, capture_output=True, text=True, env=env)

    def test_restart_counts_seeds_not_lines(self):
        r = self.restart()
        self.assertIn("restored", r.stdout + r.stderr, r.stdout + r.stderr)
        with open(os.path.join(self.run, "STATUS.json"), encoding="utf-8") as fh:
            st = json.load(fh)
        agg = st["aggregate"]
        self.assertEqual(agg["n_claim_bar_hits"], 2, "distinct seeds, not lines: %r" % agg)
        self.assertEqual(agg.get("n_hit_lines"), 3, "the raw line count must stay visible: %r" % agg)
        self.assertEqual(agg["n_claim_bar_hits_memory"], 2,
                         "the counter rebuilt from the log must agree with the file - the December failure")

    def test_a_second_restart_does_not_inflate(self):
        self.restart()
        self.restart()
        with open(os.path.join(self.run, "STATUS.json"), encoding="utf-8") as fh:
            agg = json.load(fh)["aggregate"]
        self.assertEqual(agg["n_claim_bar_hits"], 2)
        self.assertEqual(agg["n_claim_bar_hits_memory"], 2)
        self.assertEqual(agg["n_hit_lines"], 3, "no restart may append a duplicate line")

    def test_hit_file_still_says_what_the_counter_says(self):
        self.restart()
        with open(os.path.join(self.run, "HIT-CANDIDATE.json"), encoding="utf-8") as fh:
            hits = json.load(fh)["hits"]
        seeds = sorted({h["seed"] for h in hits})
        self.assertEqual(seeds, [111111, 222222], "HIT-CANDIDATE.json must list the same distinct seeds")


if __name__ == "__main__":
    unittest.main(verbosity=2)
