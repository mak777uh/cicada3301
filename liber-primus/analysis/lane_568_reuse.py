"""Lane 568: is the keystream reused between two pages?  A gap the map's own argument leaves open.

K-STAT-17 concludes that the key "is not reused anywhere in the book" because the ciphertext holds no repeated 8-gram.
That conclusion does not follow. A repeated ciphertext substring needs a repeated *plaintext* as well as a repeated key:
if two pages share a keystream but carry different text, then c_i - c_j = p_i - p_j at every aligned position and the
ciphertext shows no repetition at all.  Reuse with different plaintext is precisely the classic two-time pad, and it is
the one attack that turns a stream cipher into a solvable puzzle without any key search.

K-INST-209 and K-INST-210 do not cover it either: they use another block's ciphertext, or the book's known plaintext, as
the *key* of a rigid running-key read.  Here the difference itself is the object.

The statistic.  Under independent keystreams the difference d = c_i - c_j is uniform over 29 values.  Under a shared
keystream it is the difference of two English texts, so its distribution is the difference of two monogram distributions -
visibly more peaked than uniform.  Its second moment separates the two cases, and because the peaks are language-shaped
rather than at a single value, chi-square over the 29 bins is the natural form.

Power first.  The lane calibrates the detector on plants before touching the corpus: pairs of distinct English texts at
the corpus's own overlap lengths, enciphered half with a shared stream and half with independent streams, so the
threshold is set by measurement and the corpus answer is read against the null's own maximum rather than against a
guess.  A pair is a candidate only above that maximum, because the corpus scan makes 21 675 comparisons and a per-test
band would be meaningless at that multiplicity.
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
import lane_558_floor as l558  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_568_reuse.json")
DATASET = os.path.join(ROOT, "dataset", "liber_primus.json")
SOLVED = (0, 1, 3, 5, 6, 14)
OFFSETS = tuple(range(-8, 9))
TRIALS = 400


def body_blocks():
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


def chi2_of_diff(a, b, offset):
    """chi-square of the difference distribution over the aligned overlap."""
    if offset >= 0:
        x, y = a[offset:], b[:len(a) - offset]
    else:
        x, y = a[:len(a) + offset], b[-offset:]
    m = min(len(x), len(y))
    if m < 60:
        return None, 0
    d = (x[:m] - y[:m]) % N
    c = np.bincount(d, minlength=N).astype(float)
    exp = m / float(N)
    return float(((c - exp) ** 2 / exp).sum()), int(m)


def main():
    lib = l558.l553.library()
    pool = np.concatenate([lib[k] for k in sorted(lib)])
    rs = np.random.default_rng(3301)

    # 1. power: same-length English pairs under a shared stream and under independent streams
    shared, indep = [], []
    for _ in range(TRIALS):
        n = int(rs.integers(85, 278))
        s1 = int(rs.integers(0, len(pool) - n - 1))
        s2 = int(rs.integers(0, len(pool) - n - 1))
        p1 = pool[s1:s1 + n]
        p2 = pool[s2:s2 + n]
        k = rs.integers(0, N, size=n)
        c1, c2_shared = (p1 + k) % N, (p2 + k) % N
        c2_indep = (p2 + rs.integers(0, N, size=n)) % N
        v, m = chi2_of_diff(c1, c2_shared, 0)
        if v is not None:
            shared.append(v)
        v, m = chi2_of_diff(c1, c2_indep, 0)
        if v is not None:
            indep.append(v)
    shared, indep = np.asarray(shared), np.asarray(indep)
    thr = float(np.percentile(indep, 99.99))
    power = float((shared > thr).mean())
    print("shared-stream chi2: median %.1f, 5th pct %.1f" % (np.median(shared), np.percentile(shared, 5)))
    print("independent    chi2: median %.1f, 99.99th pct %.1f, max %.1f"
          % (np.median(indep), thr, indep.max()))
    print("power at the null's 99.99th percentile (%.1f): %.3f" % (thr, power))

    # 2. the corpus
    blocks = body_blocks()
    pages = sorted(blocks)
    hits = []
    best = []
    for ii in range(len(pages)):
        for jj in range(ii + 1, len(pages)):
            a, b = blocks[pages[ii]], blocks[pages[jj]]
            top = (0.0, 0, 0)
            for off in OFFSETS:
                v, m = chi2_of_diff(a, b, off)
                if v is not None and v > top[0]:
                    top = (v, off, m)
            best.append((top[0], pages[ii], pages[jj], top[1], top[2]))
            if top[0] > max(thr, float(indep.max())):
                hits.append(best[-1])
    best.sort(reverse=True)
    print("\n%d page pairs, %d offsets each, %d comparisons" % (len(best), len(OFFSETS), len(best) * len(OFFSETS)))
    print("closest five (chi2, page_i, page_j, offset, overlap):")
    for row in best[:5]:
        print("  %.1f  pages %-2d/%-2d  offset %+d  overlap %d" % row)
    print("candidates above the null maximum %.1f: %d" % (float(indep.max()), len(hits)))
    for row in hits:
        print("  HIT %.1f pages %d/%d offset %+d overlap %d" % row)

    out = dict(power=dict(trials=TRIALS, shared_median=round(float(np.median(shared)), 2),
                          independent_median=round(float(np.median(indep)), 2),
                          independent_max=round(float(indep.max()), 2), threshold=round(thr, 2),
                          power_at_threshold=round(power, 4)),
               pairs=len(best), comparisons=len(best) * len(OFFSETS),
               closest=[dict(chi2=round(r[0], 2), page_a=r[1], page_b=r[2], offset=r[3], overlap=r[4])
                        for r in best[:10]],
               candidates=[dict(chi2=round(r[0], 2), page_a=r[1], page_b=r[2], offset=r[3], overlap=r[4])
                           for r in hits],
               verdict=("no reuse: no pair reaches the null's own maximum, so the two-time pad door is closed with a "
                        "measured detector rather than with an argument about repeated grams"
                        if not hits else "reuse candidates found - %d pairs" % len(hits)))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n" + out["verdict"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
