"""The re-partition, tested on the property that matters: no seed counted twice, none forgotten, no band dropped.

The engine refuses a resume across a different worker count because bands and cursors are a function of it (K-INST-339). The re-partition is the
sanctioned way past that refusal, so it carries the burden: if it can lose a seed, the 1.5x it buys is bought with the lane's integrity.

    python3 tests/test_reband.py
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
sys.path.insert(0, os.path.join(ROOT, "analysis"))

import reband  # noqa: E402

TOTAL = 4_294_967_296


def status(n, covered_fraction=0.4):
    """a checkpoint whose bands tile the lane and whose coverage is exactly the requested fraction"""
    step = TOTAL // n
    covered = int(TOTAL * covered_fraction)
    workers = []
    for i in range(n):
        s = i * step
        e = TOTAL if i == n - 1 else (i + 1) * step
        want = min(max(covered - s, 0), e - s)
        workers.append({"worker": i, "band_start": s, "band_end": e, "cursor": s + want,
                        "seeds_done": want, "seeds_skipped_excluded": 0,
                        "best_pmax": 7.0 + i, "best_word": 1000 + i, "n_candidates": 10 + i,
                        "flagged_survivors": [], "done": s + want >= e})
    return {"engine": "grind27", "current_lane": "S2", "from": 0, "to": TOTAL,
            "workers": workers,
            "aggregate": {"lane_coverage_fraction": covered_fraction}}


class RePartition(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="reband-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, st):
        with open(os.path.join(self.tmp, "STATUS.json"), "w", encoding="utf-8") as fh:
            json.dump(st, fh)

    def run_tool(self, n):
        return subprocess.run([sys.executable, os.path.join(ROOT, "analysis", "reband.py"),
                               "--run-dir", self.tmp, "--workers", str(n)],
                              capture_output=True, text=True)

    def test_coverage_is_preserved_exactly(self):
        for old, new in ((6, 12), (12, 6), (6, 16), (8, 3)):
            st = status(old, 0.4634)
            before = reband.invariants(st)
            pieces = reband.plan(st, new)
            after = reband.invariants(dict(st, workers=pieces))
            self.assertEqual(before["covered"], after["covered"], "%d->%d moved coverage" % (old, new))
            self.assertEqual(before["done"], after["done"])
            self.assertEqual(before["cands"], after["cands"])
            self.assertEqual(before["best"], after["best"])

    def test_bands_still_tile_the_lane(self):
        for old, new in ((6, 12), (6, 16), (3, 7), (2, 9)):
            pieces = reband.plan(status(old, 0.9), new)
            bands = [(p["band_start"], p["band_end"]) for p in pieces]
            self.assertEqual(len(pieces), new)
            self.assertTrue(reband.tiling_ok(bands, 0, TOTAL), "%d->%d left a gap or an overlap" % (old, new))

    def test_shrinking_is_refused_rather_than_faked(self):
        # Splitting adds bands; merging two finished bands would have to reconcile their candidate counts and best pmax, and a merge that kept
        # one of the two is how a lane loses work. The tool refuses the direction it cannot do honestly.
        self.write(status(6, 0.4))
        with open(os.path.join(self.tmp, "hist_S2.u64"), "wb") as fh:
            fh.write(b"\x00" * (6 * 2600 * 8))
        r = self.run_tool(5)
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        with open(os.path.join(self.tmp, "STATUS.json"), encoding="utf-8") as fh:
            self.assertEqual(len(json.load(fh)["workers"]), 6, "a refused re-partition must not touch the checkpoint")

    def test_no_band_is_pushed_past_its_cursor(self):
        pieces = reband.plan(status(6, 0.4634), 12)
        for p in pieces:
            self.assertLessEqual(p["cursor"], p["band_end"])
            self.assertGreaterEqual(p["cursor"], p["band_start"])

    def test_complete_bands_stay_complete(self):
        st = status(6, 0.5)
        pieces = reband.plan(st, 12)
        done_seeds = sum(p["seeds_done"] for p in pieces)
        self.assertEqual(done_seeds, int(TOTAL * 0.5))

    def test_tool_refuses_a_histogram_it_cannot_split(self):
        self.write(status(6, 0.4))
        with open(os.path.join(self.tmp, "hist_S2.u64"), "wb") as fh:
            fh.write(b"\x00" * 64)          # wrong size on purpose
        r = self.run_tool(12)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("REFUSING", r.stdout)

    def test_tool_writes_a_usable_checkpoint(self):
        self.write(status(6, 0.4))
        with open(os.path.join(self.tmp, "hist_S2.u64"), "wb") as fh:
            fh.write(b"\x00" * (6 * 2600 * 8))
        r = self.run_tool(12)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(self.tmp, "STATUS.json"), encoding="utf-8") as fh:
            new = json.load(fh)
        self.assertEqual(len(new["workers"]), 12)
        self.assertAlmostEqual(new["aggregate"]["lane_coverage_fraction"], 0.4, places=6)
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "STATUS.json.pre-reband-6")),
                        "the previous checkpoint must be kept, not overwritten")
        self.assertEqual(os.path.getsize(os.path.join(self.tmp, "hist_S2.u64")), 12 * 2600 * 8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
