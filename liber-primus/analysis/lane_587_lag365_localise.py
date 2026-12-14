"""Lane 587: where the lag-365 spike comes from, and the multiple-of-the-period test that decides it.

Lane 586 found the body's coincidence at lag 365 at z = +3.919, quiet neighbours, present in both halves, and rare enough
that none of 400 independent-key plants reached it.  Two explanations survive that, and they make different predictions:

  a keystream period of 365   then lag 730 must be elevated too, since it is the second multiple.  It also has to explain
                              why the retry filter - which shifts the cursor by one at roughly 2.8 % of positions, about
                              ten times over 365 runes - did not scramble a 365-long alignment.
  repeated content            then the excess is concentrated in particular block pairs, and lag 730 is flat because
                              repetition is a property of the passage, not of a period.

So this lane reports the multiples, and localises every matching pair at 365 to its (block, block) pair with its own
expected count and z.  The blocks are ~250 runes, so almost all pairs at lag 365 cross a block boundary, which is why the
localisation matters: duplicated material would show as one or two block pairs carrying the excess.
"""
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_520_families as l520  # noqa: E402
import lane_583_lagscreen as l583  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_587_lag365_localise.json")
LAGS = (365, 730, 1095)


def main():
    pages = l520.pages_ct()
    body, origin = [], []
    for p in sorted(pages):
        for v in pages[p]:
            v = int(v)
            if v != F:
                body.append(v)
                origin.append(p)
    body = np.asarray(body, dtype=np.int64)
    origin = np.asarray(origin, dtype=np.int64)

    out = {"runes": int(len(body)), "blocks": len(pages), "multiples": {}}
    p0 = 1.0 / N
    for lag in LAGS:
        if lag >= len(body) - 100:
            continue
        n = len(body) - lag
        obs = float(np.mean(body[:n] == body[lag:lag + n]))
        z = (obs - p0) / float(np.sqrt(p0 * (1 - p0) / n))
        out["multiples"]["lag%d" % lag] = dict(pairs=int(n), coinc=round(obs, 5), z=round(z, 3))
        print("lag %-5d pairs %5d coinc %.5f z %+.3f" % (lag, n, obs, z), flush=True)

    lag = 365
    i = np.nonzero(body[:-lag] == body[lag:])[0]
    pairs = Counter((int(origin[a]), int(origin[a + lag])) for a in i)
    # (nothing)
    # (nothing)
    # (nothing)
    total_pairs = len(body) - lag
    out["matching_pairs"] = int(len(i))
    out["expected_pairs"] = round(total_pairs * p0, 1)
    rows = []
    for (b1, b2), k in pairs.most_common(12):
        n_b = int(np.sum(origin[:total_pairs] == b1))
        e = n_b * p0
        z = (k - e) / float(np.sqrt(e * (1 - p0))) if e > 0 else 0.0
        rows.append(dict(from_block=b1, to_block=b2, matches=int(k), expected=round(e, 1), z=round(z, 2)))
    out["top_block_pairs"] = rows
    for r in rows:
        print("  block %2d -> %2d  matches %2d  expected %5.1f  z %+.2f"
              % (r["from_block"], r["to_block"], r["matches"], r["expected"], r["z"]), flush=True)

    # how much of the excess the top pair carries
    excess = len(i) - out["expected_pairs"]
    out["excess_pairs"] = round(excess, 1)
    out["top_pair_share"] = round((rows[0]["matches"] - rows[0]["expected"]) / excess, 3) if excess > 0 else None
    m730 = out["multiples"].get("lag730", {}).get("z")
    out["verdict"] = (
        "lag 365 carries %d matches against %.1f expected (z %+.3f); the second multiple, lag 730, reads z %s, and the "
        "first block pair alone supplies %s of the excess, so the spike %s"
        % (len(i), out["expected_pairs"], out["multiples"]["lag365"]["z"], m730,
           ("%.0f %%" % (100 * out["top_pair_share"]) if out["top_pair_share"] is not None else "none"),
           "is repeated content rather than a keystream period"
           if (m730 is not None and m730 < 2.0) else "is not explained by repeated content alone"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
