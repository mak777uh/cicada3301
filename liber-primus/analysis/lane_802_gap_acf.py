"""Reconcile the one surviving number with the two tests that came back null: is the drift local clustering or slow modulation?

The map now holds three statements that look contradictory and are not, and the difference between them is the length scale:

  * gap autocorrelation at lag 1: **+0.384**, z ~ +3.9 against the constant-strength filter's own null (E06);
  * change-point scan: no boundary, z = -0.04, with a plant recovered 38 of 40 times (E20);
  * gap periodogram: no rhythm, z = -0.10 against 400 memory-one chains (E21).

A change point looks for a *mean shift* over long segments and a periodogram looks for *sinusoids*; neither is sensitive to a correlation
that dies within a few gaps. So the three are compatible if and only if the correlation is local - short gap follows short gap, and the memory
is only a few events deep. That is a claim with a shape, and the shape is measurable: the autocorrelation function of the gaps, at every lag,
against the same memory-one null.

Two outcomes, and both are useful:

  * if ac(h) decays to zero within a few lags, the drift is a *clustered* process with a short correlation length - a Cox process rather than
    a rhythm - and the map's three rows are consistent;
  * if ac(h) stays up, the correlation is long-ranged and the change point and periodogram were both underpowered, which would put their
    negatives in doubt rather than the correlation.

    python3 analysis/lane_802_gap_acf.py
"""
import json
import math
import os

import numpy as np

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
N = 29
UNSOLVED_RUNES = 12956
KMAX = 12
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load_pages():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, tot = [], 0
    for chunk in txt.split("%"):
        words, cur = [], []
        for ch in chunk:
            if ch in RS:
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                cur = []
        if cur:
            words.append("".join(cur))
        L = sum(len(w) for w in words)
        if tot + L > UNSOLVED_RUNES:
            break
        pages.append(np.asarray([RUNES.index(c) for w in words for c in w], dtype=np.int64))
        tot += L
    return pages, tot


def corpus_gaps(pages):
    out, off = [], 0
    for x in pages:
        eq = np.flatnonzero(x[1:] == x[:-1])
        out.extend((eq + off).tolist())
        off += len(x)
    return np.diff(np.asarray(out, dtype=np.int64)).astype(np.float64)


def acf(g, kmax=KMAX):
    g = g - g.mean()
    den = float((g * g).sum())
    if den <= 0:
        return np.zeros(kmax)
    return np.asarray([float((g[:-h] * g[h:]).sum()) / den for h in range(1, kmax + 1)])


def chain_gaps(lens, q, rng):
    ev, off = [], 0
    for L in lens:
        x = np.empty(L + 1, dtype=np.int64)
        x[0] = rng.integers(0, N)
        for i in range(1, L + 1):
            if rng.random() < q:
                x[i] = x[i - 1]
            else:
                v = int(rng.integers(0, N - 1))
                x[i] = v if v < x[i - 1] else v + 1
        ev.extend((np.flatnonzero(x[1:] == x[:-1]) + off).tolist())
        off += L + 1
    return np.diff(np.asarray(ev, dtype=np.int64)).astype(np.float64)


def main():
    pages, tot = load_pages()
    lens = [len(x) for x in pages]
    g = corpus_gaps(pages)
    obs = acf(g)
    rng = np.random.default_rng(9)
    sims = []
    for _ in range(400):
        gg = chain_gaps(lens, 86 / 12901.0, rng)
        if len(gg) > KMAX + 4:
            sims.append(acf(gg))
    sims = np.asarray(sims)
    mu = sims.mean(axis=0)
    sd = sims.std(axis=0)
    z = (obs - mu) / np.where(sd > 0, sd, 1.0)
    out = {
        "corpus": {"pages": len(pages), "runes": tot, "gaps": int(len(g)),
                   "gap_mean": round(float(g.mean()), 2), "gap_sd": round(float(g.std()), 2)},
        "acf": [{"lag": h + 1, "ac": round(float(obs[h]), 4), "null_mean": round(float(mu[h]), 4),
                 "null_sd": round(float(sd[h]), 4), "z": round(float(z[h]), 2)} for h in range(KMAX)],
        "null_runs": int(sims.shape[0]),
        "half_life": None,
        "verdict": {},
    }
    half = None
    for h in range(KMAX):
        if abs(z[h]) < 1.0:
            half = h + 1
            break
    out["half_life"] = half
    out["verdict"] = {
        "ac1_z": round(float(z[0]), 2),
        "lags_beyond_2sigma": [h + 1 for h in range(KMAX) if abs(z[h]) > 2.0],
        "first_lag_inside_1sigma": half,
        "statement": (
            ("The correlation is local: ac(1) is %+.3f (z %+.2f) and it is inside one sigma by lag %s, with only lags %s beyond two sigma. "
             "So 'short gap follows short gap' holds over a few events and dies, which is a clustered process with a short correlation length "
             "rather than a rhythm or a regime - and that is exactly why the change point (which needs a mean shift over long segments) and "
             "the periodogram (which needs sinusoids) both came back null. The three rows are consistent, and the drift is now named."
             % (obs[0], z[0], str(half), str([h + 1 for h in range(KMAX) if abs(z[h]) > 2.0]) or "none"))
            if (abs(z[0]) > 2.0 and half is not None and half <= 4) else
            ("The correlation does not die quickly: ac(1) is %+.3f and lags %s sit beyond two sigma, with no return inside one sigma within "
             "%d lags. That makes the change point's and the periodogram's negatives suspect rather than the correlation, and the next step is "
             "power for both against a long-ranged plant."
             % (obs[0], str([h + 1 for h in range(KMAX) if abs(z[h]) > 2.0]) or "none", KMAX))),
    }
    open(os.path.join(HERE, "lane_802_gap_acf.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
