"""Lane 583: can a lag-coincidence test find a periodic key in a 29-rune alphabet at all?

The climb is the only instrument the periodic ladder has, and lane 581 just measured its ceiling: at 2048 restarts it
reaches a 19-rune period on 175-rune blocks and a 22-rune period on 233-rune blocks, and nothing beyond.  Before spending
compute on a stronger search, the cheap alternative deserves a number: the index of coincidence at lag L, which costs
nothing and reaches any period.

The arithmetic that decides it is not about the search at all.  Under a key with period L, the pairs at distance L share
a key rune, so c[i] == c[i+L] exactly when p[i] == p[i+L]: the coincidence rate at the true lag tends to the plaintext's
own IoC, not to 1/29.  So the signal is IoC_plain - 1/29, and if the transliterated language is flat in Gematria Primus
that difference is zero, and no amount of data makes the test work.

What runs: the plaintext IoC measured on a large runic English text; plants enciphered the book's way at several periods,
with and without the retry filter at its measured firing rate; and the null the test must beat - the maximum lag
statistic over 400 lags of an OTP plant.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_583_lagpower.json")
PER = {"F": "F", "U": "U", "V": "U", "O": "O", "R": "R", "C": "C", "K": "C", "G": "G", "W": "W", "H": "H",
       "N": "N", "I": "I", "J": "J", "P": "P", "X": "X", "S": "S", "Z": "S", "T": "T", "B": "B", "E": "E",
       "M": "M", "L": "L", "D": "D", "A": "A", "Y": "Y", "Q": "C"}
LENGTHS = (6, 12, 20, 40, 80)
DMAX = 400
P_RETRY = 0.82


def runic(path, want=40000):
    out, buf = [], ""
    with open(path, errors="ignore") as fh:
        for line in fh:
            for ch in line.upper():
                if ch in PER:
                    buf += PER[ch]
                    if len(buf) >= 2:
                        out.extend(gp.keyword_to_indices(buf))
                        buf = ""
                if len(out) > want:
                    return np.asarray(out, dtype=np.int64)
    return np.asarray(out, dtype=np.int64)


def ioc(x):
    x = np.asarray(x, dtype=np.int64)
    if len(x) < 2:
        return float("nan")
    return float(np.mean(x[1:] == x[:-1]))


def lagstat(c, d):
    """coincidence rate at one lag, and its z against an independent-key null"""
    n = len(c) - d
    if n < 50:
        return float("nan"), float("nan")
    obs = float(np.mean(c[:n] == c[d:d + n]))
    p0 = 1.0 / N
    z = (obs - p0) / float(np.sqrt(p0 * (1 - p0) / n))
    return obs, z


def encipher(pt, L, rng, filter_p=0.0):
    key = rng.integers(0, N, size=L)
    ct, prev, j = [], None, 0
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and filter_p > 0.0 and rng.random() < filter_p:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        j += 1
    return np.asarray(ct, dtype=np.int64)


def main():
    t0 = time.time()
    out = {"plaintext": {}, "plants": {}, "null": {}, "dmax": DMAX}
    kjv = runic(os.path.join(ROOT, "data", "kjv.txt"))
    core = kjv[kjv != F]
    out["plaintext"] = dict(text="kjv.txt", runes=int(len(core)), ioc_lag1=round(ioc(core), 6),
                            uniform=round(1.0 / N, 6), ioc_x29=round(ioc(core) * N, 5))
    print("plaintext IoC %.6f x29 = %.5f (uniform %.6f) over %d runes"
          % (ioc(core), ioc(core) * N, 1.0 / N, len(core)), flush=True)

    # the test's own threshold: the largest lag statistic anywhere in 2..400 on a plant whose key is independent
    rng = np.random.default_rng(583)
    n_plant = 11744
    base = core[:n_plant]
    null_max, null_true = [], []
    for _ in range(12):
        otp = encipher(base, max(1, n_plant), rng)
        zs = [lagstat(otp, d)[1] for d in range(2, DMAX + 1)]
        null_max.append(float(np.nanmax(zs)))
        null_true.append(lagstat(otp, 97)[1])
    thr = float(np.mean(null_max))
    out["null"] = dict(plants=len(null_max), n=int(len(base)), max_z_mean=round(thr, 3),
                       max_z_sd=round(float(np.std(null_max)), 3),
                       z_at_lag97_mean=round(float(np.mean(null_true)), 3),
                       z_at_lag97_sd=round(float(np.std(null_true)), 3))
    print("null: max z over lags 2..%d = %.3f +- %.3f ; z at a random lag = %.3f +- %.3f"
          % (DMAX, thr, np.std(null_max), np.mean(null_true), np.std(null_true)), flush=True)

    for L in LENGTHS:
        for tag, fp in (("no_filter", 0.0), ("retry_082", P_RETRY)):
            zs, obs = [], []
            for k in range(6):
                ct = encipher(base, L, rng, filter_p=fp)
                o, z = lagstat(ct, L)
                obs.append(o)
                zs.append(z)
            out["plants"]["L%d/%s" % (L, tag)] = dict(n=int(len(base)), pairs=int(len(base) - L),
                                                      obs=round(float(np.mean(obs)), 6),
                                                      z_true=round(float(np.mean(zs)), 3),
                                                      z_true_sd=round(float(np.std(zs)), 3),
                                                      beats_null=bool(np.mean(zs) > thr),
                                                      power=round(float(np.mean(np.asarray(zs) > thr)), 3))
            p = out["plants"]["L%d/%s" % (L, tag)]
            print("L=%-3d %-9s coincidence at lag L %.5f  z %+7.3f  threshold %+6.3f  beats null %s (%.0fs)"
                  % (L, tag, p["obs"], p["z_true"], thr, p["beats_null"], time.time() - t0), flush=True)
            json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    corpus = None
    out["verdict"] = ("the lag test's signal is IoC_plain - 1/29 = %.5f; over a %d-rune corpus that is z = %.2f at the "
                      "true lag, against a null maximum of %.2f, so the test %s"
                      % (ioc(core) - 1.0 / N, n_plant,
                         (ioc(core) - 1.0 / N) / float(np.sqrt((1 / N) * (1 - 1 / N) / n_plant)), thr,
                         "has no power for a periodic key at any length" if ioc(core) < 1.0 / N + 0.0005 else
                         "has marginal power"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
