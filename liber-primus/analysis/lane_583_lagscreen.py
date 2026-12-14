"""Lane 583: the lag-coincidence screen for a periodic key, its null, and its power at 29 runes.

The climb is the ladder's only instrument and lane 581 measured its ceiling at a 19-rune period on a 175-rune block and
22 on a 233-rune one.  A coincidence screen is the cheap alternative and it reaches any period, so the question is power:
under a key of period L, positions L apart share a key rune, so c[i] == c[i+L] exactly when p[i] == p[i+L].  The screen's
signal is therefore the *plaintext's* coincidence rate at lag L minus 1/29, and its size depends entirely on how much
structure the transliteration leaves - which is a number, not an opinion, so this lane measures it under two models:

  collapsed  the library's transliteration, where digraphs become single runes (TH, NG and the rest).  This concentrates
             the marginal, so its coincidence rate is well above 1/29 and the screen should be strong.
  one-to-one every letter its own rune, F reserved as the word mark and dropped, which is the flattest the book's own
             alphabet can be.  K-STAT-31 measured 3.19 % adjacent equal runes for English this way, just under 1/29.

Then the screen is run on the body: the largest lag statistic anywhere in 2..400, against the largest one an independent-key
plant of the same length produces, and against the same plant built with the retry filter at its measured firing rate.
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
import lane_520_families as l520  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_583_lagscreen.json")
PER = {"F": "F", "U": "U", "V": "U", "O": "O", "R": "R", "C": "C", "K": "C", "G": "G", "W": "W", "H": "H",
       "N": "N", "I": "I", "J": "J", "P": "P", "X": "X", "S": "S", "Z": "S", "T": "T", "B": "B", "E": "E",
       "M": "M", "L": "L", "D": "D", "A": "A", "Y": "Y", "Q": "C"}
LENGTHS = (6, 12, 20, 40, 80, 160, 320)
DMAX = 400
P_RETRY = 0.82


def runic(path, model, want=16000):
    out, buf = [], ""
    with open(path, errors="ignore") as fh:
        for line in fh:
            for ch in line.upper():
                if ch not in PER:
                    continue
                if model == "collapsed":
                    buf += PER[ch]
                    if len(buf) >= 2:
                        out.extend(gp.keyword_to_indices(buf))
                        buf = ""
                else:
                    if PER[ch] == "F":
                        continue
                    out.extend(gp.keyword_to_indices(PER[ch]))
                if len(out) > want:
                    return np.asarray(out, dtype=np.int64)
    return np.asarray(out, dtype=np.int64)


def coinc(x, d):
    n = len(x) - d
    if n < 50:
        return float("nan"), float("nan")
    p0 = 1.0 / N
    obs = float(np.mean(x[:n] == x[d:d + n]))
    return obs, (obs - p0) / float(np.sqrt(p0 * (1 - p0) / n))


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
    out = {"dmax": DMAX, "plaintext": {}, "plants": {}, "null": {}, "corpus": {}}
    texts = {}
    for model in ("collapsed", "one_to_one"):
        t = runic(os.path.join(ROOT, "data", "kjv.txt"), model)
        t = t[t != F] if model == "collapsed" else t
        texts[model] = t
        lags = [float(np.mean(t[:-d] == t[d:])) for d in (1, 2, 3, 5, 8, 13, 21, 34)]
        out["plaintext"][model] = dict(runes=int(len(t)), coinc_lag1=round(lags[0], 5),
                                       coinc_lags=[round(v, 5) for v in lags],
                                       x29=round(lags[0] * N, 4))
        print("%-10s %6d runes  lag-1 coincidence %.5f (x29 %.3f)  lags 1,2,3,5,8,13,21,34 -> %s"
              % (model, len(t), lags[0], lags[0] * N, [round(v, 4) for v in lags]), flush=True)

    body = []
    pages = l520.pages_ct()
    for page in sorted(pages):
        body.extend([int(v) for v in pages[page] if int(v) != F])
    body = np.asarray(body, dtype=np.int64)
    out["corpus"] = dict(runes=int(len(body)), pages=len(pages))
    print("body core %d runes across %d blocks (F stripped)" % (len(body), len(pages)), flush=True)

    rng = np.random.default_rng(583)
    n = len(body)
    for model in ("collapsed", "one_to_one"):
        base = texts[model][:n]
        thr = []
        for _ in range(10):
            otp = encipher(base, max(1, n // 2), rng)
            thr.append(float(np.nanmax([coinc(otp, d)[1] for d in range(2, DMAX + 1)])))
        out["null"][model] = dict(plants=len(thr), max_z_mean=round(float(np.mean(thr)), 3),
                                  max_z_sd=round(float(np.std(thr)), 3),
                                  max_z_max=round(float(np.max(thr)), 3))
        print("null %-10s max z over lags 2..%d = %.3f +- %.3f (worst %.3f)"
              % (model, DMAX, np.mean(thr), np.std(thr), np.max(thr)), flush=True)
        for L in LENGTHS:
            for tag, fp in (("no_filter", 0.0), ("retry_082", P_RETRY)):
                zs, obs = [], []
                for k in range(5):
                    ct = encipher(base, L, rng, filter_p=fp)
                    o, z = coinc(ct, L)
                    obs.append(o)
                    zs.append(z)
                beat = float(np.mean(np.asarray(zs) > np.mean(thr)))
                out["plants"]["%s/L%d/%s" % (model, L, tag)] = dict(
                    coinc=round(float(np.mean(obs)), 5), z=round(float(np.mean(zs)), 3),
                    z_sd=round(float(np.std(zs)), 3), beats_null=bool(beat >= 0.99), power=round(beat, 2))
                print("  %-10s L=%-3d %-9s coinc %.5f  z %+7.3f  power %.2f (%.0fs)"
                      % (model, L, tag, np.mean(obs), np.mean(zs), beat, time.time() - t0), flush=True)
                json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)

    zc = [coinc(body, d)[1] for d in range(2, DMAX + 1)]
    zc = np.asarray(zc, dtype=float)
    top = int(np.argmax(zc)) + 2
    out["corpus"].update(max_z=round(float(zc.max()), 3), argmax_lag=int(top),
                         z_at_argmax=round(float(zc.max()), 3),
                         null_max_z=round(float(max(v["max_z_mean"] for v in out["null"].values())), 3),
                         exceeds_null=bool(zc.max() > max(v["max_z_mean"] for v in out["null"].values())),
                         n_lags=int(DMAX - 1))
    out["verdict"] = ("the body's largest lag statistic over 2..%d is z = %+.3f at lag %d, against a null maximum of "
                      "%+.3f; the screen is powered for periods up to %s and blind from %s onward under the retry "
                      "filter" % (DMAX, zc.max(), top,
                                  max(v["max_z_mean"] for v in out["null"].values()),
                                  min(L for L in LENGTHS
                                      if out["plants"]["collapsed/L%d/no_filter" % L]["beats_null"]),
                                  min([L for L in LENGTHS
                                       if not out["plants"]["collapsed/L%d/retry_082" % L]["beats_null"]] or [999])))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print(out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
