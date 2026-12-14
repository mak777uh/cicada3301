"""Diagnostic: how the decoder's phase path lines up with the plaintext, so recovery can be measured correctly."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import pscreen  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402
from lane_503_em_climb import decode_align  # noqa: E402
from lane_533_sparse_align import climb_batch  # noqa: E402

N, F = 29, 0
QLOG = pscreen.mixture()

t = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")
t = t[t != F][:240]
pt = np.asarray(t, dtype=np.int64)
L = 6
rs = np.random.default_rng(7)
key_true = rs.integers(0, N, size=L)
ct = np.asarray([(int(p) + int(key_true[i % L])) % N for i, p in enumerate(pt)], dtype=np.int64)

for label, k in (("true key", key_true), ("climbed", None)):
    if k is None:
        _val, k = climb_batch(ct, L, QLOG, restarts=128, seed=11)
        k = np.asarray(k, dtype=np.int64)
    val, phi, kinds = decode_align(ct, k, QLOG)
    phi = np.asarray(phi, dtype=np.int64)
    print("%s: val %.1f  phi[:8] %s  key %s" % (label, val, phi[:8].tolist(), np.asarray(k).tolist()))
    best = (0.0, None)
    for r in range(L):
        for shift in (0, -1, 1, -2, 2):
            idx = np.clip(np.arange(len(pt)) + shift, 0, len(pt) - 1)
            rec = (ct - k[(phi[idx] + r) % L]) % N
            m = float(np.mean(rec == pt))
            if m > best[0]:
                best = (m, (r, shift))
    print("   best recovery %.4f at rotation %s shift %s" % (best[0], best[1][0], best[1][1]))
    # and the plaintext's own score, as the reference the climb should reach
    direct = np.asarray([(int(c) - int(k[i % L])) % N for i, c in enumerate(ct)], dtype=np.int64)
    print("   naive decrypt (no phase path) recovery %.4f" % float(np.mean(direct == pt)))
