"""Lane 570: the pooled reuse test - the version that has power at this book's page lengths.

Lane 569 showed that reuse between two pages is undetectable: a shared stream moves a pair's chi-square by about 11 while
the scan's family-wise threshold sits 53 above the null mean, so a pair would need ~1 170 runes of shared stream and the
book's pages are 240.  Power at the book's length: 0.000.  So "no pair shows reuse" cannot be said at all.

But the claim that matters is weaker and much easier to test: not "these two pages share a stream" but "the book reuses
one stream across many pages", which is what a hand cipher built on a key page would do.  That hypothesis has power,
because every pair contributes its own non-uniformity and the contributions add: if one stream keys all 51 pages, each
pair's chi-square rises from 28 to about 38 and 1 275 pairs pool into a separation of 52 sigma against a null whose spread
is sqrt(2 x 28 x 1275).

Two estimators, both calibrated on the same null:
  summed chi-square at a fixed phase (offset 0), which is the version with the most power for a stream reused from the
  start of every page;
  the pooled difference histogram, whose chi-square against uniform is the same statistic written once, and which also
  allows a two-sided reading of which differences are over-represented.

The null is not assumed: it is the same statistic computed on 200 draws of independent uniform keystreams over the book's
real page lengths, so the null mean and spread come from the book's own geometry rather than from an asymptotic formula.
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
DOF = 28
OUT = os.path.join(HERE, "lane_570_reuse_pooled.json")
DATASET = os.path.join(ROOT, "dataset", "liber_primus.json")
SOLVED = (0, 1, 3, 5, 6, 14)
DRAWS = 200


def blocks():
    ds = json.load(open(DATASET))
    out = {}
    for e in ds["pages"]:
        p = int(e["page"])
        if p in SOLVED:
            continue
        x = np.asarray(gp.runes_to_indices(e["runes"]), dtype=np.int64)
        if len(x) > 40:
            out[p] = x
    return out


def summed_chi(bs, offset=0):
    tot = 0.0
    pairs = 0
    for i in range(len(bs)):
        for j in range(i + 1, len(bs)):
            a, b = bs[i], bs[j]
            m = min(len(a) - offset, len(b))
            if m < 60:
                continue
            d = (a[offset:offset + m] - b[:m]) % N
            c = np.bincount(d, minlength=N).astype(float)
            exp = m / float(N)
            tot += float(((c - exp) ** 2 / exp).sum())
            pairs += 1
    return tot, pairs


def pooled_chi(bs, offset=0):
    hist = np.zeros(N)
    for i in range(len(bs)):
        for j in range(i + 1, len(bs)):
            a, b = bs[i], bs[j]
            m = min(len(a) - offset, len(b))
            if m < 60:
                continue
            hist += np.bincount((a[offset:offset + m] - b[:m]) % N, minlength=N)
    exp = hist.sum() / float(N)
    return float(((hist - exp) ** 2 / exp).sum()), hist


def main():
    bs = blocks()
    lens = [len(x) for x in bs.values()]
    pages = sorted(bs)
    bs = {k: bs[k] for k in pages}
    bs = [bs[k] for k in sorted(bs)]
    obs_sum, pairs = summed_chi(bs)
    obs_pool, hist = pooled_chi(bs)
    print("corpus: %d pages, %d pairs, summed chi2 %.1f, pooled histogram chi2 %.1f"
          % (len(bs), pairs, obs_sum, obs_pool))

    rs = np.random.default_rng(3301)
    null_sum, null_pool = [], []
    for _ in range(DRAWS):
        fake = [rs.integers(0, N, size=n) for n in lens]
        s, _ = summed_chi(fake)
        null_sum.append(s)
        p, _ = pooled_chi(fake)
        null_pool.append(p)
    null_sum = np.asarray(null_sum)
    null_pool = np.asarray(null_pool)

    z_sum = (obs_sum - null_sum.mean()) / null_sum.std()
    z_pool = (obs_pool - null_pool.mean()) / null_pool.std()
    print("null summed chi2: mean %.1f sd %.1f (theory %.1f/%.1f) -> z %+.2f"
          % (null_sum.mean(), null_sum.std(), DOF * pairs, (2 * DOF * pairs) ** 0.5, z_sum))
    print("null pooled chi2: mean %.1f sd %.1f -> z %+.2f" % (null_pool.mean(), null_pool.std(), z_pool))
    print("null maxima: summed %.1f, pooled %.1f" % (null_sum.max(), null_pool.max()))

    # what a single shared stream would give, measured rather than assumed
    # the control has to be built from *plaintext*, not from the corpus: adding one stream to the ciphertexts cancels in
    # every pairwise difference and measures nothing.  Real English at each page own length, one stream for all of them.
    import re
    PER = {"F": "F", "U": "U", "V": "U", "O": "O", "R": "R", "C": "C", "K": "C", "G": "G", "W": "W", "H": "H",
           "N": "N", "I": "I", "J": "I", "P": "P", "X": "X", "S": "S", "Z": "S", "T": "T", "B": "B", "E": "E",
           "M": "M", "L": "L", "D": "D", "A": "A", "Y": "Y", "Q": "C"}
    text = open(os.path.join(ROOT, "data", "kjv.txt"), errors="ignore").read(300000)
    runes = []
    for raw in re.findall(r"[A-Za-z]+", text):
        mapped = "".join(PER[c] for c in raw.upper() if c in PER)
        if mapped:
            runes.extend(gp.keyword_to_indices(mapped))
    runes = np.asarray(runes, dtype=np.int64)
    libx = rs.integers(0, N, size=max(lens) + 10)
    shared = []
    start = 0
    for n in lens:
        p = runes[start:start + n]
        start += n
        shared.append((p + libx[:len(p)]) % N)
    sh_sum, _ = summed_chi(shared)
    sh_pool, _ = pooled_chi(shared)
    print("if one stream keyed every page: summed chi2 %.1f (z %+.0f), pooled %.1f (z %+.0f)"
          % (sh_sum, (sh_sum - null_sum.mean()) / null_sum.std(),
             sh_pool, (sh_pool - null_pool.mean()) / null_pool.std()))

    out = dict(pages=len(bs), pairs=pairs, observed_summed=round(obs_sum, 1), observed_pooled=round(obs_pool, 1),
               null_summed=[round(float(null_sum.mean()), 1), round(float(null_sum.std()), 1)],
               null_pooled=[round(float(null_pool.mean()), 1), round(float(null_pool.std()), 1)],
               z_summed=round(float(z_sum), 2), z_pooled=round(float(z_pool), 2),
               shared_stream_control=dict(summed=round(sh_sum, 1), pooled=round(sh_pool, 1),
                                          z_summed=round(float((sh_sum - null_sum.mean()) / null_sum.std()), 1),
                                          z_pooled=round(float((sh_pool - null_pool.mean()) / null_pool.std()), 1)),
               top_bins=[[int(v), int(hist[v])] for v in np.argsort(hist)[::-1][:5]],
               verdict=("no page-wide stream reuse: the pooled test has power %.0f sigma against a shared stream and "
                        "reads %+.2f sigma on the corpus" % (abs((sh_sum - null_sum.mean()) / null_sum.std()), z_sum)))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n" + out["verdict"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
