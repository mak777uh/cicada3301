"""Lane 591: continuity at its smallest scale - one page boundary, carried, against index 0.

K-STAT-19 says the stream runs continuously across the body. Every generator read in this map decodes each block against a
stream starting at index 0, which under continuity is the wrong slice for every block but the first. The full-length test
is out of reach at the moment: the repair-aware decoder is validated on a few hundred runes and its cost grows with the
repair window, so a 12 441-rune decode is not a measurement but a budget. One boundary is inside its validated regime and
is the whole question in miniature: does carrying the index across a page boundary buy a read that index 0 cannot make?

Two arms, plants first.

  power   a pair of blocks enciphered with one continuous stream, the boundary crossed without a reset, decoded twice -
          once with the index carried and once with both halves restarted at 0. The difference is what the instrument can
          see, and if it is not there the lane cannot answer its question on the corpus.
  corpus  every adjacent pair of unsolved blocks, both ways, over the same families, seeds and signs.

The bar is the carried decode of the plant, and a hit means a corpus pair whose carried read reaches it.
"""
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import pscreen  # noqa: E402
import lane_520_families as l520  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402
from lane_519b_stream import decode_stream2  # noqa: E402
from lane_519_stream_repair import encode_stream  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, os.environ.get("LP_OUT") or "lane_591_continuity_pair.json")
SEEDS = int(os.environ.get("LP_SEEDS") or 50)
WORKERS = int(os.environ.get("LP_WORKERS") or 6)
P_RETRY = 0.82
FAMILIES = l520.FAMILIES

_QLOG = None
_PAIRS = None


def qlog():
    global _QLOG
    if _QLOG is None:
        _QLOG = pscreen.mixture()
    return _QLOG


def blocks():
    pages = l520.pages_ct()
    return [np.asarray([int(v) for v in pages[p] if int(v) != F], dtype=np.int64) for p in sorted(pages)]


def pair_scores(a, b, st):
    """the two reads of one pair: index carried across the boundary, and both halves restarted at 0"""
    n = len(a) + len(b)
    ab = np.concatenate([a, b])
    _t, sc_carried, _r = decode_stream2(ab, st[:n + 64], qlog())
    _t1, sc_a, _r1 = decode_stream2(a, st[:len(a) + 64], qlog())
    _t2, sc_b, _r2 = decode_stream2(b, st[:len(b) + 64], qlog())
    pairs = max(1, n - 3)
    return (sc_carried / pairs, (sc_a + sc_b) / max(1, pairs))


def plant_pair(a, b, family, seed):
    n = len(a) + len(b)
    t = l583.runic(os.path.join(ROOT, "data", "kjv.txt"), "collapsed")
    t = t[t != F]
    while len(t) < n:
        t = np.concatenate([t, t])
    pt = np.asarray(t[:n], dtype=np.int64)
    st = np.asarray(l520.family_stream(family, seed, n + n // 10 + 256), dtype=np.int64)
    ct, repairs = encode_stream(pt, st, reps=P_RETRY, seed=7)
    return pt, ct, st


def work(args):
    family, seed, sign = args
    tot_c, tot_i = 0.0, 0.0
    for a, b in _PAIRS:
        n = len(a) + len(b)
        st = np.asarray(l520.family_stream(family, seed, n + 256), dtype=np.int64)
        if sign < 0:
            st = (N - st) % N
        c, i = pair_scores(a, b, st)
        tot_c += c
        tot_i += i
    k = len(_PAIRS)
    return family, seed, sign, tot_c / k, tot_i / k


def init(pairs):
    global _PAIRS
    _PAIRS = pairs


def main():
    t0 = time.time()
    bl = blocks()
    pairs = list(zip(bl[:-1], bl[1:]))
    out = {"blocks": len(bl), "pairs": len(pairs), "seeds": SEEDS, "families": list(FAMILIES)}

    # power: does carrying the index across a boundary beat restarting, on a pair built continuously?
    a, b = pairs[0]
    pt, ct, st = plant_pair(a, b, "mt19937", 7)
    n = len(a) + len(b)
    _t, sc, _r = decode_stream2(ct, st[:n + 64], qlog())
    carried = sc / max(1, n - 3)
    _t1, s1, _r1 = decode_stream2(ct[:len(a)], st[:len(a) + 64], qlog())
    _t2, s2, _r2 = decode_stream2(ct[len(a):], st[len(a):len(a) + len(b) + 64], qlog())
    restarted = (s1 + s2) / max(1, n - 3)
    # and the honest control: the same pair, both halves restarted at 0, which is what index-0 reads do
    _t3, s3, _r3 = decode_stream2(ct[:len(a)], st[:len(a) + 64], qlog())
    _t4, s4, _r4 = decode_stream2(ct[len(a):], st[:len(b) + 64], qlog())
    index0 = (s3 + s4) / max(1, n - 3)
    out["power"] = dict(pair="%d-%d" % (1, 2), runes=int(n), carried=round(carried, 4),
                        restarted_at_true_slice=round(restarted, 4), index0_both_halves=round(index0, 4),
                        gain_of_carrying=round(carried - index0, 4))
    print("power: %d-rune pair built continuously -> carried %.4f, true slice restarted %.4f, index 0 %.4f"
          % (n, carried, restarted, index0), flush=True)
    if carried - index0 < 0.6:
        out["verdict"] = ("carrying the index across a boundary buys only %.2f nats on a pair that was built that way, so "
                          "this lane cannot see continuity even when it is there" % (carried - index0))
        json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
        print(out["verdict"])
        return 0
    bar = carried

    jobs = [(f, s, sg) for f in FAMILIES for s in range(SEEDS) for sg in (1, -1)]
    print("%d cells x %d pairs, %d workers" % (len(jobs), len(pairs), WORKERS), flush=True)
    best = {"carried": -1e30, "gain": -1e30}
    with mp.Pool(WORKERS, initializer=init, initargs=(pairs,)) as pool:
        for family, seed, sign, carried_m, index0_m in pool.imap_unordered(work, jobs, chunksize=2):
            gain = carried_m - index0_m
            if gain > best["gain"]:
                best = dict(carried=round(carried_m, 4), index0=round(index0_m, 4), family=family, seed=int(seed),
                            sign=sign, gain=round(gain, 4), gap=round(bar - carried_m, 4))
            json.dump({**out, "best": best}, open(OUT, "w"), indent=2, sort_keys=True)
    out["best"] = best
    out["power"]["gain"] = round(carried - index0, 4)
    out["verdict"] = ("the best gain over %d families x %d seeds x 2 signs and %d pairs is %.4f nats (%s/%d/%+d), "
                      "against a continuous plant's own gain of %.4f and a bar of %.4f; the best carried read reaches "
                      "%.4f, which is %.4f short of that bar"
                      % (len(FAMILIES), SEEDS, len(pairs), best["gain"], best["family"], best["seed"], best["sign"],
                         out["power"]["gain"], bar, best["carried"], best["gap"]))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
