"""Calibrate the tier-2 search before believing any of its negatives.

lane_693 returned -14.6 for tier 2 at period 8.  That number means nothing until the same machinery is pointed at a plant
whose answer is known: tier 1 is read, so its plaintext can be re-enciphered under the strict filter with a fresh period-8
key, and the climb can be asked to find that key again.  Three numbers come out of it - the score of real English, the
score the climb reaches on a plant, and whether the key is recovered - and they set the bar tier 2 has to beat.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import qscreen  # noqa: E402
from lane_693_tier2_keyskip import beam, trace  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")
tab = np.exp(qscreen.quad_table())
tab /= tab.sum()
logt = np.log(tab + 1e-12)


def quad(seq):
    a = np.asarray(seq, dtype=np.int64)
    idx = a[:-3] * N ** 3 + a[1:-2] * N ** 2 + a[2:-1] * N + a[3:]
    return float(logt[idx].mean())


def strict_enc(P, K):
    out, j, cp = [], 0, None
    for p in P:
        while (p + K[j % len(K)]) % N == cp:
            j += 1
        cp = (p + K[j % len(K)]) % N
        out.append(cp)
        j += 1
    return out


def climb(C, period, restarts=3, passes=2, seed=5, width=8):
    rng = np.random.default_rng(seed)
    best = None
    for r in range(restarts):
        K = [int(x) for x in rng.integers(0, N, size=period)]
        sc = beam(C, K, width)
        for _ in range(passes):
            improved = False
            for j in range(period):
                keep, keep_sc, keep_v = K[j], sc, K[j]
                for v in range(N):
                    if v == keep:
                        continue
                    K[j] = v
                    s2 = beam(C, K, width)
                    if s2 > keep_sc:
                        keep_sc, keep_v = s2, v
                K[j] = keep_v
                if keep_v != keep:
                    improved, sc = True, keep_sc
            if not improved:
                break
        if best is None or sc > best[0]:
            best = (sc, K[:])
    return best


def main():
    P = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    print("tier-1 plaintext: %d runes, quadgram score %.4f  (real English under this table)" % (len(P), quad(P)))
    C2 = gp.runes_to_indices(open(os.path.join(C20, "tier2.txt"), encoding="utf-8").read())
    print("tier-2 ciphertext as printed: %d runes, score %.4f  (the null a wrong key must beat)" % (len(C2), quad(C2)))

    rng = np.random.default_rng(1)
    for trial in range(2):
        K = [int(x) for x in rng.integers(0, N, size=8)]
        C = strict_enc(P, K)
        print("\nplant %d: key %s, %d printed runes (from %d plaintext)" % (trial, K, len(C), len(P)))
        print("  score of the plant ciphertext: %.4f" % quad(C))
        print("  score of the true key, by beam: %.4f" % beam(C, K))
        sc, Kf = climb(C, 8)
        print("  climb: %.4f, key %s, recovered %s" % (sc, Kf, Kf == K))
        pl = trace(C, Kf)
        agree = sum(1 for a, b in zip(pl, P) if a == b) / max(1, len(pl))
        print("  plaintext agreement with truth: %.3f" % agree)


if __name__ == "__main__":
    main()
