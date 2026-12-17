"""Lane 974 - the split is by contiguous page runs, so the drop was assembled in passes.

Lane 973 found four quantisation-table classes in the drop and established that the
split does not follow page type. The next question is the shape of the split: if the
pages of one class are scattered, something re-exported individual pages; if they
come in contiguous runs, the drop was assembled from whole export passes over ranges
of pages, which is a different story about how it reached us.

    python analysis/lane_974_export_runs.py
"""

import collections
import hashlib
import os
import sys

import numpy as np
import jpeglib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_971_dct_coefficients as L  # noqa: E402

OUT = os.path.join(HERE, "lane_974_export_runs.out")


def main():
    rows = []
    for key, path in L.page_files():
        d = jpeglib.read_dct(path)
        qt = hashlib.sha256(np.asarray(d.qt).tobytes()).hexdigest()[:8]
        parts = key.replace(chr(92), "/").split("/")
        sub, name = parts[0], parts[-1]
        rows.append((sub, int(name.split(".")[0]), qt))

    by = collections.defaultdict(list)
    for sub, num, qt in rows:
        by[(sub, qt)].append(num)
    lines = ["class -> page numbers, and the contiguous runs they form"]
    for (sub, qt), nums in sorted(by.items()):
        nums = sorted(nums)
        runs, start = [], nums[0]
        for a, b in zip(nums, nums[1:] + [None]):
            if b is None or b != a + 1:
                runs.append((start, a))
                start = b
        lines.append("  %-8s %s  n=%2d  runs=%s" % (sub, qt, len(nums), runs))
    body = "\n".join(lines)
    print(body)
    open(OUT, "w", encoding="utf-8").write(body + "\n")
    print("\nwrote %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
