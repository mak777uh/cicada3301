"""Where the stream is flat and where it is not: the repeat rate at every lag, not only at lag one.

Every negative in this project is a statement about one statistic at one lag. The doublet deficit is lag 1 and it is 17 sigma deep. What
has not been asked is what happens at lag 2, lag 3, lag 12 - and that is the question that separates the mechanisms still standing,
because they predict different *shapes*:

  M1  a local repair (the soft anti-repeat filter): the base stream is iid, so only the lag-1 transition is disturbed and every
      R(k), k >= 2, sits at 1/29. The shape is one spike downwards at k = 1, flat elsewhere.
  M2  a window rule (no symbol repeats within the last w positions): R(k) = 0 for k <= w, then 1/29. The shape is a plateau of
      emptiness whose width is the window.
  M3  a deletion family (V-DELETE, V-SILENT): positions are removed, so a pair at original lag m lands at printed lag k with a geometric
      spread and the lag-1 deficit decays smoothly as rho^k with the deletion rate. The shape is a geometric tail, not a step.
  M4  a substitution (excluded by theorem, kept as a control): the profile is the plaintext's own - English has an elevated repeat
      rate at several lags, nothing like a single spike.

Pairs are counted inside pages only, never across a page break, and each null is simulated with the corpus's own page lengths so the pair
counts match at every lag.

    python3 analysis/lane_795_lag_profile.py
"""
import json
import math
import os

import numpy as np

RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
RS = set(RUNES)
N = 29
UNSOLVED_RUNES = 12956
KMAX = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load_pages():
    txt = open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
    pages, tot = [], 0
    for chunk in txt.split("%"):
        idx, cur = [], 0
        for ch in chunk:
            if ch in RS:
                cur += 1
            elif cur:
                idx.extend([0] * 0)
                cur = 0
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


def profile(pages, kmax=KMAX):
    out = []
    for k in range(1, kmax + 1):
        hits = pairs = 0
        for x in pages:
            if len(x) <= k:
                continue
            a, b = x[:-k], x[k:]
            hits += int((a == b).sum())
            pairs += int(len(a))
        out.append({"lag": k, "hits": hits, "pairs": pairs, "rate": hits / pairs if pairs else 0.0})
    return out


def null_iid(pages, seed=7, runs=200, kmax=KMAX):
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(runs):
        sim = [rng.integers(0, N, size=len(x)) for x in pages]
        rows.append([p["rate"] for p in profile(sim, kmax)])
    rows = np.asarray(rows)
    return rows.mean(axis=0), rows.std(axis=0)


def null_repair(pages, supp=0.807, seed=11, runs=40, kmax=KMAX):
    """M1: draw uniform; if the draw would repeat the previous printed symbol, suppress it with probability `supp` and draw again."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(runs):
        sim = []
        for x in pages:
            y = np.empty(len(x), dtype=np.int64)
            y[0] = rng.integers(0, N)
            for i in range(1, len(x)):
                v = int(rng.integers(0, N))
                tries = 0
                while v == y[i - 1] and rng.random() < supp and tries < 40:
                    v = int(rng.integers(0, N))
                    tries += 1
                y[i] = v
            sim.append(y)
        rows.append([p["rate"] for p in profile(sim, kmax)])
    rows = np.asarray(rows)
    return rows.mean(axis=0), rows.std(axis=0)


def main():
    pages, tot = load_pages()
    obs = profile(pages)
    rates = np.asarray([p["rate"] for p in obs])
    mu, sd = null_iid(pages)
    m1, m1sd = null_repair(pages)
    zs = [(r - m) / s if s > 0 else 0.0 for r, m, s in zip(rates, mu, sd)]
    out = {
        "corpus": {"pages": len(pages), "runes": tot, "lag1_hits": obs[0]["hits"], "lag1_pairs": obs[0]["pairs"],
                   "lag1_rate": round(obs[0]["rate"], 6)},
        "profile": [{**p, "rate": round(p["rate"], 6), "z_vs_iid": round(z, 2)} for p, z in zip(obs, zs)],
        "nulls": {"iid": {"mean": [round(v, 6) for v in mu], "sd": [round(v, 6) for v in sd]},
                  "local_repair_supp_0.807": {"mean": [round(v, 6) for v in m1], "sd": [round(v, 6) for v in m1sd]}},
    }
    tail = rates[1:]
    out["tail"] = {
        "lags": [2, KMAX],
        "mean_rate": round(float(tail.mean()), 6),
        "iid_mean_rate": round(float(mu[1:].mean()), 6),
        "fraction_of_lags_above_iid": round(float((tail > mu[1:]).mean()), 3),
        "lags_beyond_3sigma": [int(p["lag"]) for p, z in zip(obs[1:], zs[1:]) if abs(z) > 3],
        "max_abs_z": round(float(max(abs(z) for z in zs[1:])), 2),
    }
    # the shape verdict, decided by the tail's average rather than by one lag
    excess = float(tail.mean()) - float(mu[1:].mean())
    out["verdict"] = {
        "lag1_z_vs_iid": round(zs[0], 2),
        "lag1_z_vs_local_repair": round((rates[0] - m1[0]) / m1sd[0], 2) if m1sd[0] > 0 else None,
        "tail_excess_rate": round(excess, 6),
        "shape": ("one spike at lag 1 and a flat tail: a local repair on an iid base" if abs(excess) < 0.001
                  else ("elevated tail: repeats are more frequent than iid at lags 2+ and a local repair alone cannot produce it"
                        if excess > 0 else "depressed tail: the stream avoids repeats at a distance as well")),
    }
    open(os.path.join(HERE, "lane_795_lag_profile.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1) + "\n")
    print(json.dumps({"corpus": out["corpus"], "tail": out["tail"], "verdict": out["verdict"]}, indent=1))


if __name__ == "__main__":
    main()
