"""Lane 954 - the periodic tail: the 180 runes after the corpus, and the 800 before the plaintext.

Lane 952 found the strongest periodicity anywhere in the master in the 180 runes
that follow the corpus (lag max 0.3214 over lags 2-64, against 0.0404 for the
corpus), and found that the 800 runes of front matter between the mirror-decoded
warning and the plaintext chapter list read under neither identity nor mirror.
Both are the right size to be an additive cipher with a repeating key, and that
is a two-minute test when done properly.

Done properly means Friedman's test and not the equality autocorrelation: under
c_i = p_i + k_i with a key that repeats at period q, the difference stream
d_i = c_i - c_{i+q} is p_i - p_{i+q} with no key in it, so its IoC is the
*plaintext's* (about 1.7 for English in runes) where the ciphertext's is 1.0. A
period therefore shows up as a spike in the difference IoC, and nothing else
does - not a constant shift, not a symbol permutation.

The null is simulated per length, since a 180-rune segment has a wide sampling
distribution and an asymptotic formula would lie about it.

    python analysis/lane_954_period_hunt.py
"""

import json
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc
import lane_934_word_anchored_decode as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_954_period_hunt.json")
N = 29
NAMES = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO",
         "P", "Z", "S", "T", "B", "E", "M", "L", "NG", "OE", "D", "A", "AE",
         "Y", "IA", "IO"]
SEED = 3301
NSIM = 400


def master():
    txt = open(os.path.join(tempfile.gettempdir(), "lp_master_15933.txt"), encoding="utf-8").read()
    return np.array([cc.IDX[c] for c in txt if c in cc.IDX], dtype=np.int64)


def ioc(a):
    n = len(a)
    if n < 2:
        return 0.0
    c = np.bincount(a, minlength=N)
    return float((c * (c - 1)).sum() / (n * (n - 1))) * N


def period_profile(a, maxlag):
    out = []
    for q in range(1, maxlag + 1):
        if len(a) - q < 20:
            break
        out.append((q, ioc((a[q:] - a[:-q]) % N)))
    return out


def null_profile(n, maxlag, rng):
    mat = np.empty((NSIM, maxlag))
    for r in range(NSIM):
        y = rng.integers(0, N, size=n)
        for q in range(1, maxlag + 1):
            mat[r, q - 1] = ioc((y[q:] - y[:-q]) % N)
    return mat.mean(axis=0), mat.std(axis=0)


def main():
    m = master()
    runes, _ = cc.load()
    corpus = np.asarray(runes, dtype=np.int64)
    o = corpus[:400]
    off = max(range(0, len(m) - len(o) + 1), key=lambda s: float((m[s:s + len(o)] == o).mean()))
    sections = {
        "suffix_180": m[off + len(corpus):],
        "front_200_1000": m[200:1000],
        "front_1000_1600": m[1000:1600],
        "front_2400_2797": m[2400:off],
        "corpus_control": corpus[:4000],
    }
    rng = np.random.default_rng(SEED)
    res = {"lane": "954", "corpus_offset": int(off), "sections": {}}

    for name, seg in sections.items():
        maxlag = min(60, len(seg) // 4)
        prof = period_profile(seg, maxlag)
        nul_m, nul_s = null_profile(len(seg), maxlag, rng)
        rows = []
        for (q, v), mu, sd in zip(prof, nul_m, nul_s):
            rows.append({"period": q, "difference_ioc": round(v, 4),
                         "null_mean": round(float(mu), 4), "null_sd": round(float(sd), 4),
                         "z": round(float((v - mu) / sd), 2) if sd else None})
        rows.sort(key=lambda r: -r["z"])
        res["sections"][name] = {"runes": int(len(seg)), "ioc": round(ioc(seg), 4),
                                 "top_periods": rows[:6], "all": rows}
        print("\n%s: %d runes, IoC x29 %.3f" % (name, len(seg), ioc(seg)))
        print("   IoC of the difference stream at the top periods (plaintext-level is ~1.7):")
        for r in rows[:6]:
            print("     period %2d  diff IoC %.3f  (null %.3f +- %.3f, z %+.2f)" % (
                r["period"], r["difference_ioc"], r["null_mean"], r["null_sd"], r["z"]))

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("\nartifact -> %s" % os.path.basename(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
