"""Why does the sha256 plant die at the screen?  Instrument the plant's own fire pattern.

The clock sweep (lane 819) reported "A plant failed the screen, so the sweep is unreadable"
for sha256 and drand48, which is the gate working: a negative from a screen that cannot read
its own plant is not a negative.  This lane finds the reason instead of broadening the gate.

It replays each family's plant exactly as `encode` builds it, records the number of fires at
every position, and compares that distribution with the multiplicity the drift DP allows
(`MAXFIRE = 2`): a position with three or more fires has no transition in the DP, so the true
path is unrepresentable from that position on and every prefix that covers it must die.

    python3 analysis/lane_822_plant_diagnosis.py
"""
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_819_clock_repair as L  # noqa: E402
import lane_clock_families as cf  # noqa: E402


def replay(plain, ks):
    """The encoder of lane 819, instrumented: printed stream plus the fires at each position."""
    rng = random.Random(5)
    out, mult, fires_run = [], [], 0
    for i, p in enumerate(plain):
        k = 0
        j = i + fires_run
        c = (p + int(ks[j])) % L.N
        while out and c == out[-1] and rng.random() < L.SUPP and k < 40:
            k += 1
            fires_run += 1
            j = i + fires_run
            c = (p + int(ks[j])) % L.N
        mult.append(k)
        out.append(c)
    return out, mult, fires_run


def main():
    text = L.letters(L.KJV, 40000)
    logp, logu = L.trigram_model(text[20000:])
    plain = text[:L.LEN]
    seed = (L.STAMP_LO + L.STAMP_HI) // 2
    for fam in ("mt", "sha256", "drand48"):
        fn = cf.FAMILIES[fam]
        ks = np.asarray(fn([seed], L.LEN + L.DRIFT_CAP + 4))[0]
        ct, mult, fires = replay(plain, ks)
        hist = {}
        for k in mult:
            hist[k] = hist.get(k, 0) + 1
        over = [i for i, k in enumerate(mult) if k > L.MAXFIRE]
        print(f"{fam}: {fires} fires at {len(mult)} positions, multiplicity {dict(sorted(hist.items()))}")
        print(f"   positions above MAXFIRE={L.MAXFIRE}: {len(over)}"
              + (f", first at {over[0]}" if over else ""))
        for n in (64, 256, 1024):
            alive, _ = L.screen_batch(ct[:n], ks.reshape(1, -1), logp, logu)
            first = next((i for i in over if i < n), None)
            print(f"   prefix {n}: survives {bool(alive[0])}; "
                  f"max multiplicity {max(mult[:n])}; first unrepresentable position {first}")
        alive, _ = L.screen_batch(ct, ks.reshape(1, -1), logp, logu)
        print(f"   full: survives {bool(alive[0])}")
        print()


if __name__ == "__main__":
    main()
