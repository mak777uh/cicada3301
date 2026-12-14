"""Isolate lane 593's own functions on one cell, to see whether the metric or the plant is at fault."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_593_filtered_plant as l593  # noqa: E402

n, L = 240, 6
pt = l593.cleartext(n)
core, full, k = l593.encipher(pt, L, seed=5930 + n + L + 0, p_retry=0.0, p_f=0.0)
ct = full[full != 0]
print("planted key", np.asarray(k).tolist(), "ct len", len(ct), "pt len", len(pt))
print("first 12 ct", ct[:12].tolist())
print("first 12 pt", pt[:12].tolist())
r, per = l593.recovery(ct, L, pt, 128, seed=593 + L + 0)
print("lane recovery %.4f per window %.4f" % (r, per))
direct = np.asarray([(int(c) - int(k[i % L])) % 29 for i, c in enumerate(ct)], dtype=np.int64)
print("true-key decrypt recovery %.4f" % float(np.mean(direct == pt[:len(ct)])))
