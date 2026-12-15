"""Lane 790 — the probe P4-CLOCK asks for: what does one key-page decision cost, and how big is the space?

The plan row's probe is explicit and cheap: count how many reachable keys the current screen decides per CPU-second, multiply by the size of the
space, and if the product exceeds a day on this host the lane is a compute purchase rather than a measurement. Fifteen minutes.

Two numbers define the space, and neither is invented here:

  * the window. The eight authenticated author timestamps span 1356827461 .. 1357273113, which is 445 653 seconds. That span is the defensible
    clock window: every second in which the author is known to have been writing something, and nothing outside it.
  * the families. Three keystream families are on the map - MT19937 output mod 29, SHA-256 in counter mode, drand48 - so the space is
    445 653 x 3 = 1 336 959 keys.

Cost is measured, not assumed: the same pipeline lane 313 used (dp_two_draws for the repair, phrase_score for the certificate) is timed on real
pages and real keys drawn from that window, and the mean cost per (key, page) decision is reported with its spread. The multiplication is then
arithmetic.

    python3 analysis/lane_790_clock_probe.py [--keys N] [--pages N]
"""
import argparse
import json
import os
import statistics
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lane_264_lp2_prime_scan as m264  # noqa: E402
import lane_277_master_gpos as m277  # noqa: E402
import lane_clock_families as cf  # noqa: E402
from lane_302_two_draws import dp_two_draws  # noqa: E402
from lane_289_key_search import render  # noqa: E402
from lane_301_phrase_certificate import phrase_score  # noqa: E402
from lane_293_certificate import lexicon  # noqa: E402

READABLE = {1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 73}
STAMP_LO, STAMP_HI = 1356827461, 1357273113
FAMILIES = ("mt", "sha256", "drand48")
MAXLEN = 900
Q = 0.775


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", type=int, default=6, help="keys timed per family")
    ap.add_argument("--pages", type=int, default=3, help="unsolved pages timed per key")
    ap.add_argument("--out", default=os.path.join(HERE, "lane_790_clock_probe.json"))
    a = ap.parse_args()

    t_setup = time.time()
    tab = m264.bigram_table()
    log = tab.reshape(29, 29).astype(np.float64)
    lex = lexicon()
    pages = m277.parse_master()
    idx = m277.IDX
    block = []
    for n, txt in enumerate(pages, start=1):
        if n in READABLE or len(txt) < 40:
            continue
        block.append((n, np.array([idx[ch] for ch in txt], dtype=np.int32)))
    setup_s = time.time() - t_setup

    # evenly spaced seconds across the authenticated window, so the sample is not clustered on one day
    span = STAMP_HI - STAMP_LO
    seconds = [STAMP_LO + int(span * (i + 0.5) / a.keys) for i in range(a.keys)]
    page_sample = block[:a.pages]

    per_family = {}
    all_costs = []
    for fam in FAMILIES:
        fn = getattr(cf, "%s_keys" % fam)
        keys = fn(seconds, MAXLEN)
        costs = []
        for ks in keys:
            ks = [int(x) for x in ks]
            for n, c in page_sample:
                t0 = time.time()
                s2, path2 = dp_two_draws(c, ks, log)
                text = render(path2)
                phrase_score(text, lex)
                costs.append(time.time() - t0)
        per_family[fam] = {"keys": len(keys), "pages": len(page_sample),
                           "mean_s": round(statistics.mean(costs), 5),
                           "median_s": round(statistics.median(costs), 5),
                           "max_s": round(max(costs), 5), "n": len(costs)}
        all_costs += costs
        print("%-8s %d keys x %d pages: mean %.4f s per (key,page) decision"
              % (fam, len(keys), len(page_sample), statistics.mean(costs)), flush=True)

    keys_total = (STAMP_HI - STAMP_LO + 1) * len(FAMILIES)
    per_key_s = statistics.mean(all_costs) * len(block)     # a key is decided only when every unsolved page is read
    wall_s = per_key_s * keys_total
    print("\nspace: %d seconds x %d families = %d keys; %d unsolved pages per key"
          % (STAMP_HI - STAMP_LO + 1, len(FAMILIES), keys_total, len(block)))
    print("cost : %.5f s per (key,page); %.2f s per key; %.2f h for the space"
          % (statistics.mean(all_costs), per_key_s, wall_s / 3600.0))
    print("verdict: %s" % ("measurement (under a day)" if wall_s < 86400 else "compute purchase (over a day)"))

    out = {"setup_s": round(setup_s, 2), "families": per_family,
           "window": {"lo": STAMP_LO, "hi": STAMP_HI, "seconds": STAMP_HI - STAMP_LO + 1},
           "unsolved_pages": len(block),
           "keys_total": keys_total, "s_per_keypage": statistics.mean(all_costs),
           "s_per_key": per_key_s, "wall_hours": wall_s / 3600.0,
           "under_a_day": wall_s < 86400,
           "note": "timed while the round-27 sweep held twelve of sixteen threads, so these costs are if anything pessimistic"}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("wrote %s" % os.path.relpath(a.out, os.path.dirname(HERE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
