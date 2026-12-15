"""Lane 874 - is the doublet-gap clustering one desert, or the whole book?

K-STAT-62 rests on a single number: the lag-1 autocorrelation of the 85 gaps between doublets is +0.3800 against a permutation null of 0. That is the
only live anomaly the boundary hunt produced, since every rate channel came back flat (lane 868) and every marginal channel came back clean (870, 871,
873). This lane asks whether it is a property of the book or of one stretch inside it, because a finding that survives only before the largest gap is
removed is a different object from one that holds in both halves.

  * ac(1) with the largest gap dropped, and with the two largest dropped;
  * ac(1) computed inside each half of the book separately;
  * ac(1) with the 3 140-3 852 desert cut out of the sequence entirely (positions relabelled, gaps recomputed);
  * the same quantities on filtered-iid draws, so each number comes with the spread it needs.

    python3 analysis/lane_874_gap_robust.py          (~2 min)
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_865_long_lag_coverage as m865  # noqa: E402

DRAWS = 2000


def gaps_of(a):
    a = np.asarray(a, dtype=np.int64)
    pos = np.flatnonzero(a[1:] == a[:-1]) + 1
    return np.diff(np.concatenate(([0], pos, [len(a)]))).astype(float)


def ac1(g):
    g = np.asarray(g, dtype=float)
    if len(g) < 4:
        return None
    h = g - g.mean()
    d = (h * h).sum()
    return float((h[1:] * h[:-1]).sum() / d) if d > 0 else None


def variants(g, n):
    out = {"all": ac1(g)}
    idx = np.argsort(g)[::-1]
    out["drop_largest"] = ac1(np.delete(g, idx[0]))
    out["drop_two_largest"] = ac1(np.delete(g, idx[:2]))
    # halves by rune count, using the cumulative gaps
    cum = np.cumsum(g)
    k = int(np.searchsorted(cum, n // 2))
    out["first_half"] = ac1(g[:k + 1])
    out["second_half"] = ac1(g[k:])
    return out


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    g = gaps_of(a)
    obs = variants(g, n)

    # cut the desert out: relabel positions so the desert contributes one gap
    cut_lo, cut_hi = 3140, 3852
    b = np.concatenate((a[:cut_lo], a[cut_hi:]))
    g_cut = gaps_of(b)
    obs["desert_collapsed"] = ac1(g_cut)
    obs["desert_collapsed_n_gaps"] = int(len(g_cut))

    rng = np.random.default_rng(874)
    keys = list(obs.keys())
    draws = {k: [] for k in keys if k != "desert_collapsed_n_gaps"}
    for _ in range(DRAWS):
        sim = m865.filtered_iid(n, rng)
        v = variants(gaps_of(sim), n)
        v["desert_collapsed"] = ac1(gaps_of(np.concatenate((sim[:cut_lo], sim[cut_hi:]))))
        for k in draws:
            if v.get(k) is not None:
                draws[k].append(v[k])
    summ = {}
    for k, val in obs.items():
        if k == "desert_collapsed_n_gaps":
            summ[k] = val
            continue
        arr = np.asarray(draws[k], dtype=float)
        summ[k] = {"observed": round(float(val), 4) if val is not None else None,
                   "null_mean": round(float(arr.mean()), 4), "null_sd": round(float(arr.std(ddof=1)), 4),
                   "z": round(float((val - arr.mean()) / (arr.std(ddof=1) + 1e-9)), 2) if val is not None else None,
                   "p_upper": round(float((arr >= val).mean()), 4) if val is not None else None}
    out = {"n": n, "draws": DRAWS, "doublets": int(len(g) - 1), "variants": summ}
    for k, v in summ.items():
        print(k, json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v, flush=True)

    with io.open(os.path.join(HERE, "lane_874_gap_robust.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_874_gap_robust.json")


if __name__ == "__main__":
    main()
