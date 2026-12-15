"""Lane 869 - mechanism edges, not rate edges.

Lane 868 closed the rate channel: no split of the 12 956 runes makes two constant rates fit better than one (max LLR 2.37, null max 8.82),
while a planted s->0 boundary shows LLR 45-55 at the right place. So if the ciphertext is made of several pieces, the pieces do not differ in
*how many* doublets they contain.

But \(K-STAT-62\) says the gaps between doublets are not geometric: ac(1) +0.3800 over 85 gaps, z 3.69. Two objects can have the same mean and
different memory. This lane asks the question that matches that fact: is the *memory* homogeneous? For every split point it compares the two
halves on two dispersion statistics - the index of dispersion of the gaps and their serial correlation - and asks whether the observed
difference in the two halves is larger than what a random reordering of the same 85 gaps produces. Reordering keeps each half's rate and gap
multiset intact, so the test is about *where* the long and short gaps sit, which is exactly the locality question.

Plants: a half generated with bursty repair (s alternating between 0.807 and 0.95 in 500-rune blocks, so the same mean rate but real memory)
must be found; a half generated with a plain lower s must be told apart from a memory change.

    python3 analysis/lane_869_mechanism_edges.py          (~2 min)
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

N = 29
PERM = 4000
STEP = 25


def gaps_of(pos, n):
    pos = np.asarray(pos, dtype=np.int64)
    return np.diff(np.concatenate(([0], pos, [n]))).astype(float)


def stats_left_right(gaps, edges, split):
    """Dispersion and serial correlation of the gaps on each side of a split in rune coordinates."""
    g = gaps
    cum = np.cumsum(g)
    k = int(np.searchsorted(cum, split))
    left, right = g[:k], g[k:]
    out = []
    for half in (left, right):
        m = half.mean() if len(half) else np.nan
        v = half.var(ddof=1) if len(half) > 1 else np.nan
        disp = v / m if m and m > 0 else np.nan
        a1 = np.nan
        if len(half) > 3:
            h = half - half.mean()
            denom = (h * h).sum()
            if denom > 0:
                a1 = float((h[1:] * h[:-1]).sum() / denom)
        out.append({"n_gaps": int(len(half)), "mean": round(float(m), 2) if m == m else None,
                    "disp": round(float(disp), 3) if disp == disp else None,
                    "ac1": round(float(a1), 3) if a1 == a1 else None})
    return out


def scan(gaps, n, splits):
    res = []
    for sp in splits:
        lr = stats_left_right(gaps, None, sp)
        l, r = lr
        d_disp = abs((l["disp"] or 0) - (r["disp"] or 0))
        d_ac1 = abs((l["ac1"] or 0) - (r["ac1"] or 0))
        d_rate = abs((1.0 / l["mean"] if l["mean"] else 0) - (1.0 / r["mean"] if r["mean"] else 0))
        res.append({"at": int(sp), "d_disp": round(float(d_disp), 3), "d_ac1": round(float(d_ac1), 3),
                    "d_rate": round(float(d_rate), 7), "left": l, "right": r})
    return res


def max_stats(res):
    return (max(x["d_disp"] for x in res), max(x["d_ac1"] for x in res), max(x["d_rate"] for x in res))


def main():
    runes, pages = cc.load()
    a = np.asarray(runes, dtype=np.int64)
    n = len(a)
    pos = np.flatnonzero(a[1:] == a[:-1]) + 1
    g = gaps_of(pos, n)
    splits = np.arange(500, n - 500 + 1, STEP)
    res = scan(g, n, splits)
    obs_disp, obs_ac1, obs_rate = max_stats(res)
    top_disp = sorted(res, key=lambda x: -x["d_disp"])[:5]
    top_ac1 = sorted(res, key=lambda x: -x["d_ac1"])[:5]

    rng = np.random.default_rng(869)
    null_disp, null_ac1 = [], []
    for _ in range(PERM):
        gp = rng.permutation(g)
        rr = scan(gp, n, splits[::7])
        md, ma, _ = max_stats(rr)
        null_disp.append(md)
        null_ac1.append(ma)
    null_disp = np.asarray(null_disp)
    null_ac1 = np.asarray(null_ac1)
    out = {
        "n": n, "doublets": int(len(pos)), "gaps": int(len(g)), "perm": PERM,
        "observed": {"max_d_disp": round(float(obs_disp), 3), "max_d_ac1": round(float(obs_ac1), 3),
                     "max_d_rate": round(float(obs_rate), 7),
                     "p_disp": round(float((null_disp >= obs_disp).mean()), 4),
                     "p_ac1": round(float((null_ac1 >= obs_ac1).mean()), 4),
                     "perm_basis": "gaps reordered at random, so each side keeps its own multiset of gaps; splits subsampled 1 in 7 for speed"},
        "null": {"disp_mean": round(float(null_disp.mean()), 3), "disp_p99": round(float(np.percentile(null_disp, 99)), 3),
                 "ac1_mean": round(float(null_ac1.mean()), 3), "ac1_p99": round(float(np.percentile(null_ac1, 99)), 3)},
        "top_disp_splits": top_disp, "top_ac1_splits": top_ac1,
        "all_splits": res,
    }
    print("observed:", json.dumps(out["observed"], ensure_ascii=False), flush=True)
    print("null:", json.dumps(out["null"], ensure_ascii=False), flush=True)
    print("top dispersion split:", json.dumps(top_disp[0], ensure_ascii=False), flush=True)
    print("top ac1 split:", json.dumps(top_ac1[0], ensure_ascii=False), flush=True)

    # ---- plants
    plants = {}
    def build(kind):
        r = np.random.default_rng(4242)
        sim = np.empty(n, dtype=np.int64)
        prev = -1
        for i in range(n):
            if kind == "bursty_right":
                supp = 0.8785 if (i // 500) % 2 else 0.7365   # mean 0.8075, real block memory
                if i < 6400:
                    supp = 0.8075
            elif kind == "lower_right":
                supp = 0.8075 if i < 6400 else 0.95
            elif kind == "quiet_left":
                supp = 0.95 if i < 6400 else 0.8075
            else:
                supp = 0.8075
            c = int(r.integers(N))
            while c == prev and r.random() < supp:
                c = int(r.integers(N))
            sim[i] = c
            prev = c
        return sim

    for kind in ("bursty_right", "lower_right", "quiet_left"):
        sim = build(kind)
        p2 = np.flatnonzero(sim[1:] == sim[:-1]) + 1
        g2 = gaps_of(p2, n)
        r2 = scan(g2, n, splits)
        md, ma, _ = max_stats(r2)
        plants[kind] = {"doublets": int(len(p2)), "max_d_disp": round(float(md), 3), "max_d_ac1": round(float(ma), 3),
                        "bar_disp": round(float(np.percentile(null_disp, 99)), 3),
                        "bar_ac1": round(float(np.percentile(null_ac1, 99)), 3),
                        "disp_flag": bool(md > np.percentile(null_disp, 99)),
                        "ac1_flag": bool(ma > np.percentile(null_ac1, 99)),
                        "best_split": max(r2, key=lambda x: x["d_disp"])["at"]}
        print("plant", kind, json.dumps(plants[kind], ensure_ascii=False), flush=True)
    out["plants"] = plants

    with io.open(os.path.join(HERE, "lane_869_mechanism_edges.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("\nwritten: analysis/lane_869_mechanism_edges.json")


if __name__ == "__main__":
    main()
