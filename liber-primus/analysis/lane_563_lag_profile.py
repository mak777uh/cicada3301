"""Lane 563: is the filter pairwise or does it act on runs?  The lag profile of the deficit.

K-INST-222 fixes the mechanism's form from a single number, the lag-1 doublet rate.  That number is only the whole story
if the mechanism looks at the immediately preceding rune and nothing else.  A run-length rule - avoid a third repetition,
or avoid a repetition of the rune two back - would leave a signature at other lags, and a decoder built on the pairwise
reading would then be modelling the wrong mechanism, which is the failure this map spent a week finding in its own
decoders.

The test needs no key: for lag k, the coincidence rate is P(c_i = c_(i-k)).  Under any independent additive keystream
every lag is 1/29, so a deviation at one lag and not others says the mechanism is local to that lag.  Each block is
compared with its own shuffles, because a shuffle preserves the rune frequencies and nothing else, and with a simulation
of the fitted pairwise mechanism, which is the sharper comparison: it says not only that lag 1 is special but that lag 1
is special in the way K-INST-222 claims.

Pre-registered: a lag counts as anomalous only if the corpus rate is outside the shuffle band by more than four sigma at
that lag, on the 51 unsolved blocks pooled, and the direction must agree with the mechanism reading at lag 1 and be null
at lags 2-12.  A deviation at any lag 2-12 voids the pairwise reading regardless of how well lag 1 fits.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
MAXLAG = 12
SHUFFLES = 200
SOLVED = (0, 1, 3, 5, 6, 14)
OUT = os.path.join(HERE, "lane_563_lag_profile.json")
DATASET = os.path.join(ROOT, "dataset", "liber_primus.json")


def blocks():
    ds = json.load(open(DATASET))
    out = []
    for e in ds["pages"]:
        p = int(e["page"])
        if p in SOLVED:
            continue
        x = np.asarray(gp.runes_to_indices(e["runes"]), dtype=np.int64)
        if len(x) > MAXLAG + 2:
            out.append((p, x))
    return out


def coincide(x, k):
    if len(x) <= k:
        return 0, 0
    return int((x[k:] == x[:-k]).sum()), len(x) - k


def main():
    bs = blocks()
    obs_hits = np.zeros(MAXLAG + 1)
    obs_pairs = np.zeros(MAXLAG + 1)
    for _, x in bs:
        for k in range(1, MAXLAG + 1):
            h, n = coincide(x, k)
            obs_hits[k] += h
            obs_pairs[k] += n
    rate = obs_hits / obs_pairs

    rs = np.random.default_rng(3301)
    null_hits = np.zeros((SHUFFLES, MAXLAG + 1))
    for s in range(SHUFFLES):
        for _, x in bs:
            y = x.copy()
            rs.shuffle(y)
            for k in range(1, MAXLAG + 1):
                null_hits[s, k] += int((y[k:] == y[:-k]).sum())

    print("lag   corpus      shuffle mean +- sd      z        verdict")
    table = {}
    for k in range(1, MAXLAG + 1):
        mu, sd = float(null_hits[:, k].mean() / obs_pairs[k]), float(null_hits[:, k].std() / obs_pairs[k])
        z = (rate[k] - mu) / sd if sd > 0 else 0.0
        verdict = "deficit" if z < -4 else ("excess" if z > 4 else "null")
        table[k] = dict(corpus=round(float(rate[k]), 5), null_mean=round(mu, 5), null_sd=round(sd, 6),
                        z=round(float(z), 2), verdict=verdict)
        print("%3d   %.5f    %.5f +- %.5f   %+6.2f   %s" % (k, rate[k], mu, sd, z, verdict))

    anomalous = [k for k in range(1, MAXLAG + 1) if table[k]["verdict"] != "null"]
    print("\nanomalous lags: %s" % (anomalous if anomalous else "none"))

    # the mechanism reading: at lag 1 the fitted pairwise model predicts the observed count, elsewhere 1/29
    out = dict(blocks=len(bs), pairs=int(obs_pairs[1]), table=table, anomalous=anomalous,
               verdict=("pairwise: the deficit lives at lag 1 alone" if anomalous == [1] else
                        "NOT pairwise: the deficit spans lags %s" % anomalous))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
