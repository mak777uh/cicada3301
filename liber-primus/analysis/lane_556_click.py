"""Lane 556: the click - an additive keystream that advances by a fixed step modulo 29.

Why this family, and why it is the one the corrected null points at.  A progression k_i = (a*i + b) mod 29 is a period-29
key whose period is the alphabet itself, so it is neither a keyword (periods 1-18 are closed) nor a PRNG nor a text.  The
map has no record of it: zero hits for "progressive" or "period 29", and the nearest neighbour it does have - K-INST-192's
cumulative offsets - is about where a page *starts*, not about a stream that moves every rune.

The doublet identity from lane 544/545 says a keystream's adjacent-difference distribution decides the corpus's 0.70 %
doublet rate, and for a progression the difference is one value, a.  So the rate a progression predicts is q(-a), the
plaintext's own frequency of that difference - and only the steps where q(-a) lands near 0.70 % are candidates at all.
That is the statistic used as a prior instead of as a verdict, which is what K-INST-203 asked for.

What is read.  All 29 steps x 29 intercepts = 841 streams (b absorbs the page phase, so every alignment is covered), both
signs, on each block: a rigid quadgram screen first, because for a known keystream the plaintext is determined and only the
repairs remain - then the exact repair-aware decoder on the block's best few candidates.  Under the interrupter-skipped
convention as well, since K-INST-215 showed the convention decides the object.

Gate: a block enciphered with a known (a, b) must come back with that pair first in the screen, and the predicted rate for
each step is printed beside its measurement so a miss is visible as a miss.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402
from lane_519b_stream import decode_stream2  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_556_click.json")


def progression_matrix(n):
    """all 841 streams of length n, row index = a*29 + b"""
    i = np.arange(n, dtype=np.int64)
    a = np.arange(N, dtype=np.int64)[:, None, None]
    b = np.arange(N, dtype=np.int64)[None, :, None]
    K = (a * i[None, None, :] + b) % N            # (a, b, n)
    return K.reshape(N * N, n)


def screen_block(ct, K, QLOG, sign, keep=6):
    n = len(ct)
    Kx = K[:, :n]
    P = (sign * (ct[None, :] - Kx)) % N
    idx = P[:, :-3] * N ** 3 + P[:, 1:-2] * N ** 2 + P[:, 2:-1] * N + P[:, 3:]
    sc = QLOG[idx].sum(axis=1) / float(n - 3)
    top = np.argsort(-sc)[:keep]
    return [(int(t) // N, int(t) % N, float(sc[t])) for t in top]


def predict_rates():
    """q(-a) from the book's own plaintext: what each step predicts for the doublet rate"""
    from lane_548b_prose_keys import key_library
    lib = key_library()
    pool = np.concatenate([lib[k] for k in sorted(lib)])
    d = [(pool[i] - pool[i - 1]) % N for i in range(1, len(pool))]
    cnt = np.bincount(np.asarray(d), minlength=N).astype(float) / len(d)
    return {a: round(float(cnt[(-a) % N]), 5) for a in range(N)}, int(len(pool)), round(float(cnt[0]), 5)


def main():
    QLOG = pscreen.mixture()
    rates, npool, q0 = predict_rates()
    near = sorted([a for a in range(N) if abs(rates[a] - 0.00698) < 0.004], key=lambda a: abs(rates[a] - 0.00698))
    out = {"pool_runes": npool, "q_zero": q0, "body_rate": 0.00698,
           "predicted_rate_by_step": rates,
           "steps_predicted_near_the_body_rate": near,
           "note": "the doublet identity says a progression's own difference is a, so it predicts q(-a) for the corpus"}

    maxn = max(len(v) for v in l520.pages_ct().values())
    K = progression_matrix(maxn)

    # gate: known (a, b) must come back first in the screen
    pt = np.asarray(l477.cleartext(2400), dtype=np.int64)[:240]
    a_true, b_true = 7, 11
    ks = (a_true * np.arange(len(pt)) + b_true) % N
    ct = (pt + ks) % N
    top = screen_block(ct, K, QLOG, +1)
    out["gate"] = dict(a_true=a_true, b_true=b_true, top=top[:3],
                       recovered=bool(top[0][0] == a_true and top[0][1] == b_true))
    print("gate (a=%d,b=%d): top %s -> %s" % (a_true, b_true, top[:2], out["gate"]["recovered"]), flush=True)
    if not out["gate"]["recovered"]:
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        print("gate failed - no corpus read")
        return 1

    pages = l520.pages_ct()
    # the ceiling must be a PLANT, not the corpus's own maximum.  The first version of this lane used the maximum over all
    # corpus blocks and signs, which made page 72 a "hit" at 0.0294 by construction - a cell cannot be closer to a bar that
    # is made of the cells.  The bar is now a progression plant at the longest block length, decoded by the same instrument.
    longest = max(len(v) for v in pages.values())
    pt_long = np.asarray(l477.cleartext(longest + 40), dtype=np.int64)[:longest]
    ks_long = ((7 * np.arange(longest) + 11) % N).astype(np.int64)
    ct_long = (pt_long + ks_long) % N
    _, s2_long, nr_long = decode_stream2(ct_long, ks_long, QLOG)
    ceiling = float(s2_long) / max(1, longest - 3)
    out["plant_bar"] = dict(length=int(longest), a=7, b=11, decode_per_window=round(ceiling, 4),
                            repairs=int(nr_long))
    print("plant bar at the longest block: %.4f (%d runes, a=7 b=11, %d repairs)\n"
          % (ceiling, longest, nr_long), flush=True)
    _ = K

    for convention, strip in (("raw", False), ("F stripped", True)):
        cells = {}
        for page in sorted(pages):
            ct = np.asarray(pages[page], dtype=np.int64)
            if strip:
                ct = np.asarray([v for v in ct if v != 0], dtype=np.int64)
            best = (-1e30, None)
            for sign in (+1, -1):
                for a, b, sc1 in screen_block(ct, K, QLOG, sign, keep=3):
                    ks = ((a * np.arange(len(ct)) + b) % N).astype(np.int64)
                    if sign < 0:
                        ks = (N - ks) % N
                    _, s2, nr = decode_stream2(ct, ks, QLOG)
                    w = float(s2) / max(1, len(ct) - 3)
                    if w > best[0]:
                        best = (w, dict(a=a, b=b, sign=sign, screen=round(sc1, 4), repairs=int(nr),
                                        predicted=rates[a]))
            if best[1] is None:
                continue
            cells[str(page)] = dict(n=int(len(ct)), decode_per_window=round(best[0], 4),
                                    gap=round(ceiling - best[0], 4), hit=bool(best[0] >= ceiling - 0.05), **best[1])
        rows = list(cells.values())
        out["cells_" + convention.replace(" ", "_")] = cells
        out["summary_" + convention.replace(" ", "_")] = dict(
            blocks=len(rows), hits=sum(1 for r in rows if r["hit"]),
            closest_gap=round(min(r["gap"] for r in rows), 4),
            best_step=sorted(cells.items(), key=lambda kv: -kv[1]["decode_per_window"])[0])
        print("%-11s %d blocks, %d hits, closest gap %+.4f (best %s)"
              % (convention, len(rows), out["summary_" + convention.replace(" ", "_")]["hits"],
                 out["summary_" + convention.replace(" ", "_")]["closest_gap"],
                 out["summary_" + convention.replace(" ", "_")]["best_step"][0]), flush=True)
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
